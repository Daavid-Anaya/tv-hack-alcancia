import type { Account } from "./account";
import { quoteUsdToMxn, type ExchangeQuote } from "./exchange";
import { CURRENCY, addMoney, assertCurrency, type Money } from "./money";
import type { PayoutMethod } from "./recipient";

/** Prices of the licensed remitter (IE-01) and the live rate (IE-08) at quote time. */
export interface RemittancePricing {
  /** Flat fee in dollars per transfer, charged on top of the amount sent. */
  readonly sendFee: Money;
  readonly appliedRate: number;
  readonly referenceRate: number;
}

/** RF-05: everything the sender sees, in money, before confirming. */
export interface RemittanceQuote {
  readonly sent: Money;
  readonly fee: Money;
  readonly totalCharged: Money;
  /** Conversion of the amount sent; its target is what the recipient receives. */
  readonly exchange: ExchangeQuote;
}

export const REMITTANCE_STATUS = {
  /** Sent and waiting to be cashed out (F3). */
  AVAILABLE: "available",
  CASHED_OUT: "cashed_out",
} as const;

export type RemittanceStatus = (typeof REMITTANCE_STATUS)[keyof typeof REMITTANCE_STATUS];

export interface Remittance {
  readonly id: string;
  readonly recipientId: string;
  /** Kept so the history stays readable if the recipient is edited later. */
  readonly recipientName: string;
  readonly payoutMethod: PayoutMethod;
  readonly quote: RemittanceQuote;
  readonly status: RemittanceStatus;
  /** ISO-8601 timestamp. */
  readonly sentAt: string;
}

export class InvalidRemittanceError extends Error {
  constructor(reason: string) {
    super(`Invalid remittance: ${reason}`);
    this.name = "InvalidRemittanceError";
  }
}

export class UnknownRecipientError extends Error {
  constructor(recipientId: string) {
    super(`The account has no recipient ${recipientId}`);
    this.name = "UnknownRecipientError";
  }
}

export function quoteRemittance(amount: Money, pricing: RemittancePricing): RemittanceQuote {
  assertCurrency(amount, CURRENCY.USD);
  assertCurrency(pricing.sendFee, CURRENCY.USD);
  if (amount.cents <= 0) {
    throw new InvalidRemittanceError("the amount must be greater than zero");
  }

  return {
    sent: amount,
    fee: pricing.sendFee,
    totalCharged: addMoney(amount, pricing.sendFee),
    exchange: quoteUsdToMxn(amount, pricing.appliedRate, pricing.referenceRate),
  };
}

export interface SendToRecipientInput {
  readonly id: string;
  readonly recipientId: string;
  readonly payoutMethod: PayoutMethod;
  readonly quote: RemittanceQuote;
  readonly sentAt: string;
}

/** RF-07: one operation, one destination. The money leaves the account holder's card, not the wallet. */
export function sendToRecipient(account: Account, input: SendToRecipientInput): Account {
  const recipient = account.recipients.find((candidate) => candidate.id === input.recipientId);
  if (!recipient) {
    throw new UnknownRecipientError(input.recipientId);
  }

  const remittance: Remittance = {
    id: input.id,
    recipientId: recipient.id,
    recipientName: recipient.name,
    payoutMethod: input.payoutMethod,
    quote: input.quote,
    status: REMITTANCE_STATUS.AVAILABLE,
    sentAt: input.sentAt,
  };

  return { ...account, remittances: [...account.remittances, remittance] };
}
