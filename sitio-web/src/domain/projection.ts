import { CURRENCY, assertCurrency, usd, type Money } from "./money";

export const RETIREMENT_AGE = 65;

const MINIMUM_AGE = 18;

/** RN-23: annual fund fee over the balance. */
export const FUND_ANNUAL_FEE_PERCENT = 0.53;

/**
 * Example assumptions for the demo, not backtest results (RN-13).
 * Gross annual returns of the low and high ends of the range.
 */
export const PROJECTION_ASSUMPTIONS = {
  lowGrossAnnualReturnPercent: 2,
  highGrossAnnualReturnPercent: 6,
  fundAnnualFeePercent: FUND_ANNUAL_FEE_PERCENT,
  retirementAge: RETIREMENT_AGE,
} as const;

export interface ProjectionInput {
  /** Balance invested today. */
  readonly currentBalance: Money;
  /** Contributions per year, added at the end of each year. */
  readonly annualContribution: Money;
  readonly currentAge: number;
}

/** RN-14: always a range, never a single figure. */
export interface RetirementProjection {
  readonly years: number;
  readonly low: Money;
  readonly high: Money;
  readonly assumptions: typeof PROJECTION_ASSUMPTIONS;
}

export class InvalidProjectionError extends Error {
  constructor(reason: string) {
    super(`Cannot project: ${reason}`);
    this.name = "InvalidProjectionError";
  }
}

/** Unrounded balance in cents at the end of every year, from today (index 0) to `years`. */
function growthPath(input: ProjectionInput, years: number, grossReturnPercent: number): number[] {
  const netRate = (grossReturnPercent - FUND_ANNUAL_FEE_PERCENT) / 100;
  const path = [input.currentBalance.cents];
  for (let year = 0; year < years; year += 1) {
    path.push(path[year] * (1 + netRate) + input.annualContribution.cents);
  }
  return path;
}

function grow(input: ProjectionInput, years: number, grossReturnPercent: number): Money {
  return usd(Math.round(growthPath(input, years, grossReturnPercent)[years]));
}

/** RF-08: projected savings at 65, net of the fund fee (RN-14). */
export function projectRetirement(input: ProjectionInput): RetirementProjection {
  assertCurrency(input.currentBalance, CURRENCY.USD);
  assertCurrency(input.annualContribution, CURRENCY.USD);
  if (!Number.isInteger(input.currentAge) || input.currentAge < MINIMUM_AGE || input.currentAge >= RETIREMENT_AGE) {
    throw new InvalidProjectionError(`age must be between ${MINIMUM_AGE} and ${RETIREMENT_AGE - 1}`);
  }

  const years = RETIREMENT_AGE - input.currentAge;
  return {
    years,
    low: grow(input, years, PROJECTION_ASSUMPTIONS.lowGrossAnnualReturnPercent),
    high: grow(input, years, PROJECTION_ASSUMPTIONS.highGrossAnnualReturnPercent),
    assumptions: PROJECTION_ASSUMPTIONS,
  };
}

/** RF-14 CA3 / RN-23: what the fund fee costs in a year, in money. */
export function annualFundFee(balance: Money): Money {
  assertCurrency(balance, CURRENCY.USD);
  return usd(Math.round((balance.cents * FUND_ANNUAL_FEE_PERCENT) / 100));
}

/** One year of the projected range, for the chart. */
export interface ProjectionPoint {
  readonly age: number;
  readonly low: Money;
  readonly high: Money;
}

/** RF-08 / RN-14: the same range as `projectRetirement`, year by year from today to 65. */
export function projectionPath(input: ProjectionInput): readonly ProjectionPoint[] {
  const { years } = projectRetirement(input);
  const low = growthPath(input, years, PROJECTION_ASSUMPTIONS.lowGrossAnnualReturnPercent);
  const high = growthPath(input, years, PROJECTION_ASSUMPTIONS.highGrossAnnualReturnPercent);
  return low.map((cents, year) => ({
    age: input.currentAge + year,
    low: usd(Math.round(cents)),
    high: usd(Math.round(high[year])),
  }));
}
