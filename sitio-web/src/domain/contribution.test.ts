import { describe, expect, it } from "vitest";
import { MIN_CONTRIBUTION, meetsMinimumContribution } from "./contribution";
import { CurrencyMismatchError, mxn, usd } from "./money";

describe("RN-02 minimum contribution", () => {
  it("is $50 pesos", () => {
    expect(MIN_CONTRIBUTION).toEqual(mxn(5_000));
  });

  it("accepts $50 pesos or more and rejects less", () => {
    expect(meetsMinimumContribution(mxn(5_000))).toBe(true);
    expect(meetsMinimumContribution(mxn(250_000))).toBe(true);
    expect(meetsMinimumContribution(mxn(4_999))).toBe(false);
  });

  it("only applies to amounts in pesos", () => {
    expect(() => meetsMinimumContribution(usd(5_000))).toThrow(CurrencyMismatchError);
  });
});
