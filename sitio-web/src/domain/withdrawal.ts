import type { Account } from "./account";
import { MOVEMENT_KIND, appendEntries, createEntry, pocketBalance } from "./ledger";
import { CURRENCY, assertCurrency, subtractMoney, usd, type Money } from "./money";
import type { PayoutAccount } from "./payout-account";
import { POCKET, type Pocket } from "./pocket";

/** RN-16: protects retirement savings from impulsive decisions. RNF-09: configuration, not code. */
export const LONG_TERM_WAITING_DAYS = 10;

const DAY_MS = 24 * 60 * 60 * 1000;

export const WITHDRAWAL_STATUS = {
  /** Long-term withdrawal inside its waiting period: the money stays invested and reserved. */
  PENDING: "pending",
  COMPLETED: "completed",
} as const;

export type WithdrawalStatus = (typeof WITHDRAWAL_STATUS)[keyof typeof WITHDRAWAL_STATUS];

export interface Withdrawal {
  readonly id: string;
  readonly pocket: Pocket;
  /** Dollars taken from the pocket; they arrive in pesos (RN-06). */
  readonly amount: Money;
  readonly destination: PayoutAccount;
  /** ISO-8601 timestamp. */
  readonly requestedAt: string;
  /** ISO-8601 timestamp when the money leaves: right away for emergencies, after the wait for long term. */
  readonly availableAt: string;
  readonly status: WithdrawalStatus;
}

export class InvalidWithdrawalError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "InvalidWithdrawalError";
  }
}

function reservedFor(account: Account, pocket: Pocket): Money {
  return account.withdrawals
    .filter((withdrawal) => withdrawal.pocket === pocket && withdrawal.status === WITHDRAWAL_STATUS.PENDING)
    .reduce((total, withdrawal) => usd(total.cents + withdrawal.amount.cents), usd(0));
}

/** Pocket balance minus withdrawals still waiting, so the same dollars cannot leave twice. */
export function availableToWithdraw(account: Account, pocket: Pocket): Money {
  return subtractMoney(pocketBalance(account.ledger, pocket), reservedFor(account, pocket));
}

export interface RequestWithdrawalInput {
  readonly pocket: Pocket;
  readonly amount: Money;
  readonly destination: PayoutAccount;
  readonly nextId: () => string;
  readonly now: Date;
}

/** F8: RN-15 emergencies leave now; RN-16 long term waits; RN-17 only to the holder's own account. */
export function requestWithdrawal(account: Account, input: RequestWithdrawalInput): Account {
  const { pocket, amount, destination, now } = input;
  assertCurrency(amount, CURRENCY.USD);
  if (amount.cents <= 0) {
    throw new InvalidWithdrawalError("The amount must be greater than zero");
  }
  if (amount.cents > availableToWithdraw(account, pocket).cents) {
    throw new InvalidWithdrawalError("The amount is more than what is available in the pocket");
  }
  if (destination.holderName !== account.identity.holderName) {
    throw new InvalidWithdrawalError("Money only leaves to an account in the holder's name");
  }

  const isLongTerm = pocket === POCKET.LONG_TERM;
  const requestedAt = now.toISOString();
  const withdrawal: Withdrawal = {
    id: input.nextId(),
    pocket,
    amount,
    destination,
    requestedAt,
    availableAt: isLongTerm ? new Date(now.getTime() + LONG_TERM_WAITING_DAYS * DAY_MS).toISOString() : requestedAt,
    status: isLongTerm ? WITHDRAWAL_STATUS.PENDING : WITHDRAWAL_STATUS.COMPLETED,
  };

  const ledger = isLongTerm
    ? account.ledger
    : appendEntries(account.ledger, [
        createEntry({ id: input.nextId(), pocket, kind: MOVEMENT_KIND.WITHDRAWAL, amount, occurredAt: requestedAt }),
      ]);

  return { ...account, ledger, withdrawals: [...account.withdrawals, withdrawal] };
}

/** RN-16: long-term withdrawals whose waiting period is over leave the wallet, dated that day. */
export function settleDueWithdrawals(account: Account, now: Date, nextId: () => string): Account {
  const isDue = (withdrawal: Withdrawal) =>
    withdrawal.status === WITHDRAWAL_STATUS.PENDING && new Date(withdrawal.availableAt).getTime() <= now.getTime();
  const due = account.withdrawals.filter(isDue);
  if (due.length === 0) return account;

  const entries = due.map((withdrawal) =>
    createEntry({
      id: nextId(),
      pocket: withdrawal.pocket,
      kind: MOVEMENT_KIND.WITHDRAWAL,
      amount: withdrawal.amount,
      occurredAt: withdrawal.availableAt,
    }),
  );
  return {
    ...account,
    ledger: appendEntries(account.ledger, entries),
    withdrawals: account.withdrawals.map((withdrawal) =>
      isDue(withdrawal) ? { ...withdrawal, status: WITHDRAWAL_STATUS.COMPLETED } : withdrawal,
    ),
  };
}
