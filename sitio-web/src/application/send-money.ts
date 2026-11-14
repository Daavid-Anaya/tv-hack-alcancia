import { previewContribution, recordContribution, type Account } from "@/domain/account";
import type { Money } from "@/domain/money";
import type { PocketAllocation } from "@/domain/pocket";
import { createRecipient, type PayoutMethod, type Recipient } from "@/domain/recipient";
import { quoteRemittance, sendToRecipient, type Remittance, type RemittanceQuote } from "@/domain/remittance";
import type { AccountRepository } from "./ports/account-repository";
import type { PricingPort } from "./ports/pricing-port";
import type { Clock, IdGenerator } from "./ports/system-ports";
import type { RecipientInput } from "./registration";

export interface SendMoneyDeps {
  readonly accounts: AccountRepository;
  readonly pricing: PricingPort;
  readonly clock: Clock;
  readonly ids: IdGenerator;
}

export class NoAccountError extends Error {
  constructor() {
    super("There is no account to operate on");
    this.name = "NoAccountError";
  }
}

async function requireAccount(deps: SendMoneyDeps): Promise<Account> {
  const account = await deps.accounts.load();
  if (!account) {
    throw new NoAccountError();
  }
  return account;
}

/** F2 step 3: fee, rates and amount received, before confirming (RF-05). */
export async function quoteSend(deps: SendMoneyDeps, amount: Money): Promise<RemittanceQuote> {
  return quoteRemittance(amount, await deps.pricing.current());
}

export interface ConfirmSendToRecipientInput {
  readonly recipientId: string;
  readonly payoutMethod: PayoutMethod;
  /** The quote the sender saw and accepted. */
  readonly quote: RemittanceQuote;
}

/** F2 step 5 for a family member. The simulated orchestrator picks the payment rail. */
export async function confirmSendToRecipient(
  deps: SendMoneyDeps,
  input: ConfirmSendToRecipientInput,
): Promise<Remittance> {
  const account = await requireAccount(deps);
  const id = deps.ids.next();
  const updated = sendToRecipient(account, { id, ...input, sentAt: deps.clock.now().toISOString() });
  await deps.accounts.save(updated);
  return updated.remittances[updated.remittances.length - 1];
}

/** F2 step 4: how the money would land in the own wallet. */
export async function previewSendToOwnWallet(deps: SendMoneyDeps, amount: Money): Promise<PocketAllocation> {
  return previewContribution(await requireAccount(deps), amount);
}

/** F2 step 5 for the own wallet: no fee (RN-22), split between pockets (RN-03). */
export async function confirmSendToOwnWallet(deps: SendMoneyDeps, amount: Money): Promise<PocketAllocation> {
  const account = await requireAccount(deps);
  const allocation = previewContribution(account, amount);
  const updated = recordContribution(account, {
    amount,
    nextId: () => deps.ids.next(),
    occurredAt: deps.clock.now().toISOString(),
  });
  await deps.accounts.save(updated);
  return allocation;
}

/** RF-03: adds the family member when it was skipped during registration. */
export async function addRecipient(deps: SendMoneyDeps, input: RecipientInput): Promise<Recipient> {
  const account = await requireAccount(deps);
  const recipient = createRecipient({ id: deps.ids.next(), ...input });
  await deps.accounts.save({ ...account, recipients: [...account.recipients, recipient] });
  return recipient;
}
