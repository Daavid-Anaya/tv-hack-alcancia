import { describe, expect, it } from "vitest";
import {
  CURRENCY,
  CurrencyMismatchError,
  InvalidAmountError,
  addMoney,
  money,
  mxn,
  subtractMoney,
  usd,
} from "./money";

describe("money", () => {
  it("stores amounts as integer cents with their currency", () => {
    expect(usd(12_345)).toEqual({ cents: 12_345, currency: CURRENCY.USD });
    expect(mxn(5_000)).toEqual({ cents: 5_000, currency: CURRENCY.MXN });
  });

  it("rejects fractional cents so floats never reach the domain", () => {
    expect(() => money(10.5, CURRENCY.USD)).toThrow(InvalidAmountError);
    expect(() => usd(Number.NaN)).toThrow(InvalidAmountError);
    expect(() => usd(Number.MAX_SAFE_INTEGER + 1)).toThrow(InvalidAmountError);
  });

  it("adds and subtracts amounts of the same currency", () => {
    expect(addMoney(usd(3_000), usd(7_000))).toEqual(usd(10_000));
    expect(subtractMoney(usd(10_000), usd(30_000))).toEqual(usd(-20_000));
  });

  it("refuses to mix currencies", () => {
    expect(() => addMoney(usd(100), mxn(100))).toThrow(CurrencyMismatchError);
    expect(() => subtractMoney(mxn(100), usd(100))).toThrow(CurrencyMismatchError);
  });
});
