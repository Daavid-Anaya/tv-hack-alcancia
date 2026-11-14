import { previewContribution, recordContribution } from "@/domain/account";
import { quoteDeposit, type DepositQuote, type PaymentMethod } from "@/domain/deposit";
import type { Money } from "@/domain/money";
import type { Pocket, PocketAllocation } from "@/domain/pocket";
import type { AccountRepository } from "./ports/account-repository";
import type { PaymentGatewayPort, PaymentInstructions } from "./ports/payment-gateway-port";
import type { PricingPort } from "./ports/pricing-port";
import type { Clock, IdGenerator } from "./ports/system-ports";
import { NoAccountError } from "./send-money";

export interface ContributeDeps {
  readonly accounts: AccountRepository;
  readonly pricing: PricingPort;
  readonly payments: PaymentGatewayPort;
  readonly clock: Clock;
  readonly ids: IdGenerator;
}

async function requireAccount(deps: ContributeDeps) {
  const account = await deps.accounts.load();
  if (!account) {
    throw new NoAccountError();
  }
  return account;
}

/** F5 steps 2–5 (RF-11): minimum, third-party fee and conversion before confirming. */
export async function quoteContribution(deps: ContributeDeps, amount: Money, method: PaymentMethod): Promise<DepositQuote> {
  const [rates, thirdPartyFee] = await Promise.all([deps.pricing.contributionRates(), deps.payments.fee(method)]);
  return quoteDeposit({ amount, method, thirdPartyFee, ...rates });
}

/** F5 step 6: her OXXO code or personal CLABE, or nothing when paying by card. */
export async function requestPaymentInstructions(deps: ContributeDeps, quote: DepositQuote): Promise<PaymentInstructions> {
  const account = await requireAccount(deps);
  return deps.payments.instructions(quote.method, account.id);
}

/** How the contribution would land, with the pocket she chose or the RN-03 split. */
export async function previewContributionSplit(
  deps: ContributeDeps,
  amount: Money,
  chosenPocket: Pocket | null,
): Promise<PocketAllocation> {
  return previewContribution(await requireAccount(deps), amount, chosenPocket ?? undefined);
}

export interface ConfirmContributionInput {
  readonly quote: DepositQuote;
  /** RF-13: null applies the RN-03 split. */
  readonly chosenPocket: Pocket | null;
}

/** F5 step 7 (RF-11 CA6): once the payment arrives, the dollars land in her wallet. */
export async function confirmContributionPaid(
  deps: ContributeDeps,
  input: ConfirmContributionInput,
): Promise<PocketAllocation> {
  const account = await requireAccount(deps);
  const amount = input.quote.exchange.target;
  const chosenPocket = input.chosenPocket ?? undefined;
  const allocation = previewContribution(account, amount, chosenPocket);
  const updated = recordContribution(account, {
    amount,
    chosenPocket,
    nextId: () => deps.ids.next(),
    occurredAt: deps.clock.now().toISOString(),
  });
  await deps.accounts.save(updated);
  return allocation;
}
