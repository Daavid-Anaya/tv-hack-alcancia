import { MIN_CONTRIBUTION, meetsMinimumContribution } from "./contribution";
import { quoteMxnToUsd, type ExchangeQuote } from "./exchange";
import { CURRENCY, addMoney, assertCurrency, type Money } from "./money";

/** RF-11 CA2: the three ways to pay a contribution in pesos. */
export const PAYMENT_METHOD = {
  OXXO_CASH: "oxxo_cash",
  TRANSFER: "transfer",
  DEBIT_CARD: "debit_card",
} as const;

export type PaymentMethod = (typeof PAYMENT_METHOD)[keyof typeof PAYMENT_METHOD];

/** F5 step 5: everything in money before confirming. */
export interface DepositQuote {
  readonly method: PaymentMethod;
  /** Pesos that go to the wallet. */
  readonly amount: Money;
  /** RN-09: charged by the store or bank, paid by the user; Alcancía charges nothing (RN-22). */
  readonly thirdPartyFee: Money;
  readonly totalToPay: Money;
  /** Conversion of the amount; its target is what lands in the wallet. */
  readonly exchange: ExchangeQuote;
}

export class BelowMinimumContributionError extends Error {
  constructor(amount: Money) {
    super(`Contributions start at ${MIN_CONTRIBUTION.cents} cents, received ${amount.cents}`);
    this.name = "BelowMinimumContributionError";
  }
}

export interface QuoteDepositInput {
  readonly amount: Money;
  readonly method: PaymentMethod;
  readonly thirdPartyFee: Money;
  readonly appliedRate: number;
  readonly referenceRate: number;
}

export function quoteDeposit(input: QuoteDepositInput): DepositQuote {
  assertCurrency(input.thirdPartyFee, CURRENCY.MXN);
  if (!meetsMinimumContribution(input.amount)) {
    throw new BelowMinimumContributionError(input.amount);
  }
  return {
    method: input.method,
    amount: input.amount,
    thirdPartyFee: input.thirdPartyFee,
    totalToPay: addMoney(input.amount, input.thirdPartyFee),
    exchange: quoteMxnToUsd(input.amount, input.appliedRate, input.referenceRate),
  };
}
