import { describe, expect, it } from "vitest";
import { InvalidExchangeRateError, quoteMxnToUsd, quoteUsdToMxn } from "./exchange";
import { CurrencyMismatchError, mxn, usd } from "./money";

describe("RN-08 exchange quotes", () => {
  it("converts pesos to dollars at the applied rate and shows the margin against FIX in pesos", () => {
    const quote = quoteMxnToUsd(mxn(100_000), 20, 19.5);

    expect(quote).toEqual({
      source: mxn(100_000),
      target: usd(5_000),
      appliedRate: 20,
      referenceRate: 19.5,
      margin: mxn(2_500),
    });
  });

  it("converts dollars to pesos at the applied rate and shows the margin against FIX in pesos", () => {
    const quote = quoteUsdToMxn(usd(10_000), 18, 18.5);

    expect(quote).toEqual({
      source: usd(10_000),
      target: mxn(180_000),
      appliedRate: 18,
      referenceRate: 18.5,
      margin: mxn(5_000),
    });
  });

  it("rounds converted amounts to whole cents", () => {
    expect(quoteMxnToUsd(mxn(5_000), 18.3, 18.3).target).toEqual(usd(273));
  });

  it("rejects amounts in the wrong currency", () => {
    expect(() => quoteMxnToUsd(usd(100), 18, 18)).toThrow(CurrencyMismatchError);
    expect(() => quoteUsdToMxn(mxn(100), 18, 18)).toThrow(CurrencyMismatchError);
  });

  it("rejects rates that are not positive finite numbers", () => {
    expect(() => quoteMxnToUsd(mxn(100), 0, 18)).toThrow(InvalidExchangeRateError);
    expect(() => quoteUsdToMxn(usd(100), 18, Number.NaN)).toThrow(InvalidExchangeRateError);
  });
});
