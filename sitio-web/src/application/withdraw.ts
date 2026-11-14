import type { Account } from "@/domain/account";
import { quoteUsdToMxn, type ExchangeQuote } from "@/domain/exchange";
import { pocketBalance } from "@/domain/ledger";
import type { Money } from "@/domain/money";
import { cardPayoutAccount, type PayoutAccount } from "@/domain/payout-account";
import { DEFAULT_EMERGENCY_GOAL, POCKET, needsReplenishment, type Pocket } from "@/domain/pocket";
import {
  LONG_TERM_WAITING_DAYS,
  WITHDRAWAL_STATUS,
  availableToWithdraw,
  requestWithdrawal,
  settleDueWithdrawals,
  type Withdrawal,
} from "@/domain/withdrawal";
import type { AccountRepository } from "./ports/account-repository";
import type { OtpChallenge, OtpPort } from "./ports/otp-port";
import type { PricingPort } from "./ports/pricing-port";
import type { Clock, IdGenerator } from "./ports/system-ports";
import { NoAccountError } from "./send-money";

export interface WithdrawDeps {
  readonly accounts: AccountRepository;
  readonly pricing: PricingPort;
  readonly otp: OtpPort;
  readonly clock: Clock;
  readonly ids: IdGenerator;
}

export const WITHDRAWAL_CHECK = {
  CODE: "code",
  SELFIE: "selfie",
  LONG_TERM_CONFIRMATION: "long_term_confirmation",
} as const;

export type WithdrawalCheck = (typeof WITHDRAWAL_CHECK)[keyof typeof WITHDRAWAL_CHECK];

/** Strong verification (RN-17) or the additional long-term confirmation (RN-16) is missing. */
export class WithdrawalVerificationError extends Error {
  constructor(readonly check: WithdrawalCheck) {
    super(`Withdrawal not verified: ${check}`);
    this.name = "WithdrawalVerificationError";
  }
}

/** Long-term withdrawals whose wait is over leave the wallet; returns the up-to-date account. */
export async function settleWithdrawals(deps: WithdrawDeps): Promise<Account | null> {
  const account = await deps.accounts.load();
  if (!account) return null;
  const settled = settleDueWithdrawals(account, deps.clock.now(), () => deps.ids.next());
  if (settled !== account) {
    await deps.accounts.save(settled);
  }
  return settled;
}

async function requireSettledAccount(deps: WithdrawDeps): Promise<Account> {
  const account = await settleWithdrawals(deps);
  if (!account) {
    throw new NoAccountError();
  }
  return account;
}

export interface WithdrawalOptions {
  /** RN-17: the only name money can leave to. */
  readonly holderName: string;
  readonly available: Readonly<Record<Pocket, Money>>;
  /** The card already authorized for scheduled saving, if any. */
  readonly savedCard: PayoutAccount | null;
  /** Long-term withdrawals inside their waiting period. */
  readonly pending: readonly Withdrawal[];
  readonly waitingDays: number;
}

/** F8 steps 1 and 3: what each pocket allows and where the money can go. */
export async function loadWithdrawalOptions(deps: WithdrawDeps): Promise<WithdrawalOptions> {
  const account = await requireSettledAccount(deps);
  const holderName = account.identity.holderName;
  return {
    holderName,
    available: {
      [POCKET.EMERGENCY]: availableToWithdraw(account, POCKET.EMERGENCY),
      [POCKET.LONG_TERM]: availableToWithdraw(account, POCKET.LONG_TERM),
    },
    savedCard: account.scheduledSaving ? cardPayoutAccount(account.scheduledSaving.chargeAccount, holderName) : null,
    pending: account.withdrawals.filter((withdrawal) => withdrawal.status === WITHDRAWAL_STATUS.PENDING),
    waitingDays: LONG_TERM_WAITING_DAYS,
  };
}

/** F8 step 7 (RN-06, RN-08): the dollars arrive in pesos at the applied rate, shown against FIX. */
export async function quoteWithdrawal(deps: WithdrawDeps, amount: Money): Promise<ExchangeQuote> {
  const { appliedRate, referenceRate } = await deps.pricing.current();
  return quoteUsdToMxn(amount, appliedRate, referenceRate);
}

/** F8 step 4: the one-time code goes to the holder's own phone. */
export async function sendWithdrawalCode(deps: WithdrawDeps): Promise<OtpChallenge> {
  const account = await requireSettledAccount(deps);
  return deps.otp.send(account.phone);
}

export interface ConfirmWithdrawalInput {
  readonly pocket: Pocket;
  readonly amount: Money;
  readonly destination: PayoutAccount;
  readonly code: string;
  /** Reference to the captured selfie; empty when none was taken. */
  readonly selfie: string;
  /** RN-16: she read that this is her retirement saving and still wants it. */
  readonly longTermConfirmed: boolean;
}

export interface WithdrawalReceipt {
  readonly withdrawal: Withdrawal;
  readonly quote: ExchangeQuote;
  /** RN-03: recommend replenishing; the 30/70 split is active again. */
  readonly emergencyBelowGoal: boolean;
}

/** F8 steps 4–7. Local checks come first so a missing confirmation does not burn the code. */
export async function confirmWithdrawal(deps: WithdrawDeps, input: ConfirmWithdrawalInput): Promise<WithdrawalReceipt> {
  if (input.pocket === POCKET.LONG_TERM && !input.longTermConfirmed) {
    throw new WithdrawalVerificationError(WITHDRAWAL_CHECK.LONG_TERM_CONFIRMATION);
  }
  if (input.selfie.trim() === "") {
    throw new WithdrawalVerificationError(WITHDRAWAL_CHECK.SELFIE);
  }
  const account = await requireSettledAccount(deps);
  if (!(await deps.otp.verify(account.phone, input.code.trim()))) {
    throw new WithdrawalVerificationError(WITHDRAWAL_CHECK.CODE);
  }

  const updated = requestWithdrawal(account, {
    pocket: input.pocket,
    amount: input.amount,
    destination: input.destination,
    nextId: () => deps.ids.next(),
    now: deps.clock.now(),
  });
  const quote = await quoteWithdrawal(deps, input.amount);
  await deps.accounts.save(updated);

  return {
    withdrawal: updated.withdrawals[updated.withdrawals.length - 1],
    quote,
    emergencyBelowGoal:
      input.pocket === POCKET.EMERGENCY &&
      needsReplenishment(pocketBalance(updated.ledger, POCKET.EMERGENCY), DEFAULT_EMERGENCY_GOAL),
  };
}
