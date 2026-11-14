import { describe, expect, it } from "vitest";
import { mxn, usd } from "./money";
import {
  FUND_ANNUAL_FEE_PERCENT,
  InvalidProjectionError,
  PROJECTION_ASSUMPTIONS,
  RETIREMENT_AGE,
  annualFundFee,
  projectRetirement,
  projectionPath,
} from "./projection";

describe("projection at 65 (RF-08, RN-14)", () => {
  it("is a range, net of the fund fee, with its assumptions", () => {
    const projection = projectRetirement({ currentBalance: usd(100_000), annualContribution: usd(0), currentAge: 63 });

    // Two years: $1,000 × (1 + 0.02 − 0.0053)² and × (1 + 0.06 − 0.0053)²
    expect(projection.years).toBe(2);
    expect(projection.low).toEqual(usd(102_962));
    expect(projection.high).toEqual(usd(111_239));
    expect(projection.assumptions).toEqual(PROJECTION_ASSUMPTIONS);
    expect(FUND_ANNUAL_FEE_PERCENT).toBe(0.53);
    expect(RETIREMENT_AGE).toBe(65);
  });

  it("adds the yearly contribution at the end of each year", () => {
    const projection = projectRetirement({ currentBalance: usd(0), annualContribution: usd(65_000), currentAge: 64 });

    expect(projection.low).toEqual(usd(65_000));
    expect(projection.high).toEqual(usd(65_000));
  });

  it("the low end never exceeds the high end", () => {
    const projection = projectRetirement({
      currentBalance: usd(50_000),
      annualContribution: usd(65_000),
      currentAge: 30,
    });

    expect(projection.years).toBe(35);
    expect(projection.low.cents).toBeLessThan(projection.high.cents);
  });

  it("rejects ages outside 18 to 64 and non-dollar amounts", () => {
    expect(() => projectRetirement({ currentBalance: usd(0), annualContribution: usd(0), currentAge: 17 })).toThrow(
      InvalidProjectionError,
    );
    expect(() => projectRetirement({ currentBalance: usd(0), annualContribution: usd(0), currentAge: 65 })).toThrow(
      InvalidProjectionError,
    );
    expect(() => projectRetirement({ currentBalance: mxn(0), annualContribution: usd(0), currentAge: 40 })).toThrow();
  });
});

describe("annual fund fee in money (RF-14 CA3, RN-23)", () => {
  it("is 0.53 % of the balance, rounded to cents", () => {
    expect(annualFundFee(usd(100_000))).toEqual(usd(530));
    expect(annualFundFee(usd(1_000))).toEqual(usd(5));
    expect(annualFundFee(usd(0))).toEqual(usd(0));
  });
});

describe("yearly projection path (chart for RF-08)", () => {
  const input = { currentBalance: usd(70_000), annualContribution: usd(65_000), currentAge: 60 };

  it("starts at today's balance and ends at the same range as the projection", () => {
    const path = projectionPath(input);
    const final = projectRetirement(input);

    expect(path).toHaveLength(6);
    expect(path[0]).toEqual({ age: 60, low: usd(70_000), high: usd(70_000) });
    expect(path.at(-1)).toEqual({ age: 65, low: final.low, high: final.high });
  });

  it("keeps the low end at or below the high end every year", () => {
    expect(projectionPath({ ...input, currentAge: 30 }).every((point) => point.low.cents <= point.high.cents)).toBe(
      true,
    );
  });

  it("rejects the same ages as the projection", () => {
    expect(() => projectionPath({ ...input, currentAge: 65 })).toThrow(InvalidProjectionError);
  });
});
