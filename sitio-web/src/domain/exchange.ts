import { CURRENCY, assertCurrency, mxn, usd, type Money } from "./money";

/** RN-08: what the user sees before confirming any conversion. */
export interface ExchangeQuote {
  readonly source: Money;
  readonly target: Money;
  /** Pesos per dollar applied to this operation. */
  readonly appliedRate: number;
  /** Pesos per dollar of the reference rate (Banxico FIX). */
  readonly referenceRate: number;
  /** FX margin in pesos: the difference against the reference rate. */
  readonly margin: Money;
}

export class InvalidExchangeRateError extends Error {
  constructor(rate: number) {
    super(`Exchange rates must be positive finite numbers, received ${rate}`);
    this.name = "InvalidExchangeRateError";
  }
}

function assertRate(rate: number): void {
  if (!Number.isFinite(rate) || rate <= 0) {
    throw new InvalidExchangeRateError(rate);
  }
}

/** Contributions in pesos converted to the dollar savings (RN-06, RN-08). */
export function quoteMxnToUsd(amount: Money, appliedRate: number, referenceRate: number): ExchangeQuote {
  assertCurrency(amount, CURRENCY.MXN);
  assertRate(appliedRate);
  assertRate(referenceRate);

  const target = usd(Math.round(amount.cents / appliedRate));
  const pesosAtReference = Math.round(target.cents * referenceRate);

  return {
    source: amount,
    target,
    appliedRate,
    referenceRate,
    margin: mxn(amount.cents - pesosAtReference),
  };
}

/** Dollars sent or withdrawn that arrive in pesos (RN-08, F2, F8). */
export function quoteUsdToMxn(amount: Money, appliedRate: number, referenceRate: number): ExchangeQuote {
  assertCurrency(amount, CURRENCY.USD);
  assertRate(appliedRate);
  assertRate(referenceRate);

  const target = mxn(Math.round(amount.cents * appliedRate));
  const pesosAtReference = Math.round(amount.cents * referenceRate);

  return {
    source: amount,
    target,
    appliedRate,
    referenceRate,
    margin: mxn(pesosAtReference - target.cents),
  };
}
