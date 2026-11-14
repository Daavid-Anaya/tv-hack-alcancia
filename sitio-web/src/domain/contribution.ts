import { CURRENCY, assertCurrency, mxn, type Money } from "./money";

/** RN-02: the minimum contribution is $50 pesos. */
export const MIN_CONTRIBUTION = mxn(5_000);

export function meetsMinimumContribution(amount: Money): boolean {
  assertCurrency(amount, CURRENCY.MXN);
  return amount.cents >= MIN_CONTRIBUTION.cents;
}
