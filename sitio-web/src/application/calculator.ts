import { meetsMinimumContribution } from "@/domain/contribution";
import { quoteMxnToUsd, type ExchangeQuote } from "@/domain/exchange";
import { CURRENCY, type Money } from "@/domain/money";
import { annualSavingAmount, type SavingFrequency } from "@/domain/scheduled-saving";
import type { PricingPort } from "./ports/pricing-port";

export interface CalculatorDeps {
  readonly pricing: PricingPort;
}

export const CALCULATOR_ERROR = {
  INVALID_AMOUNT: "invalid_amount",
  BELOW_MINIMUM: "below_minimum",
} as const;

export type CalculatorErrorReason = (typeof CALCULATOR_ERROR)[keyof typeof CALCULATOR_ERROR];

export class CalculatorError extends Error {
  constructor(readonly reason: CalculatorErrorReason) {
    super(`Cannot estimate the saving: ${reason}`);
    this.name = "CalculatorError";
  }
}

export interface SavingEstimateInput {
  /** What the visitor would save each time, in pesos or dollars. */
  readonly amount: Money;
  readonly frequency: SavingFrequency;
}

export interface SavingEstimate {
  /** Dollars saved each time; savings live in dollars (RN-06). */
  readonly perCharge: Money;
  /** Dollars a year, the contribution of the projection (RF-08). */
  readonly annualContribution: Money;
  /** The conversion of a saving in pesos (RN-08), or null for dollars. */
  readonly quote: ExchangeQuote | null;
}

/** RF-22 calculator: turns a regular saving into the yearly dollars the range at 65 is built on (RN-14). */
export async function estimateSaving(deps: CalculatorDeps, input: SavingEstimateInput): Promise<SavingEstimate> {
  if (input.amount.cents <= 0) throw new CalculatorError(CALCULATOR_ERROR.INVALID_AMOUNT);

  let quote: ExchangeQuote | null = null;
  let perCharge = input.amount;
  if (input.amount.currency === CURRENCY.MXN) {
    if (!meetsMinimumContribution(input.amount)) throw new CalculatorError(CALCULATOR_ERROR.BELOW_MINIMUM);
    const rates = await deps.pricing.contributionRates();
    quote = quoteMxnToUsd(input.amount, rates.appliedRate, rates.referenceRate);
    perCharge = quote.target;
  }

  return {
    perCharge,
    annualContribution: annualSavingAmount({ amount: perCharge, frequency: input.frequency }),
    quote,
  };
}
