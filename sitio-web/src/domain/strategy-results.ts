/**
 * Hypothetical backtest results of a strategy, as delivered by the backtest engine (RN-13, RF-16).
 * Every figure comes from the engine export; nothing here is written by hand.
 */

/** Series key the engine uses for the strategy itself; every other series is a comparison. */
export const STRATEGY_SERIES = "strategy";

export const CRITERION_RESULT = {
  PASSES: "passes",
  FAILS: "fails",
  NOT_EVIDENCED: "not_evidenced",
} as const;

export type CriterionResult = (typeof CRITERION_RESULT)[keyof typeof CRITERION_RESULT];

/** Rates are fractions: 0.0769 is 7.69 %. Costs are dollars, null for benchmarks. */
export interface SeriesStatistics {
  readonly cagr: number;
  readonly volatility: number;
  readonly sharpe: number;
  readonly sortino: number;
  readonly maxDrawdown: number;
  readonly endBalance: number;
  readonly netReturn: number;
  readonly commissions: number | null;
  readonly slippage: number | null;
  readonly financing: number | null;
}

export interface SeriesInfo {
  readonly key: string;
  readonly label: string;
}

export interface AnnualReturn {
  readonly year: number;
  readonly values: Readonly<Record<string, number>>;
}

export interface MonthlyReturn {
  readonly year: number;
  readonly month: number;
  readonly value: number;
}

/** One cost assumption ("pricing") with its curves sampled weekly. */
export interface PricingResults {
  readonly key: string;
  readonly label: string;
  readonly statistics: Readonly<Record<string, SeriesStatistics>>;
  /** Last trading day of each week, ISO date. */
  readonly dates: readonly string[];
  /** Dollars at the end of each week, per series. */
  readonly equity: Readonly<Record<string, readonly number[]>>;
  /** Deepest drawdown within each week, per series (negative fraction), so the worst drop is kept. */
  readonly drawdown: Readonly<Record<string, readonly number[]>>;
  readonly annualReturns: readonly AnnualReturn[];
  readonly monthlyReturns: readonly MonthlyReturn[];
}

export interface StrategyMeta {
  readonly name: string;
  readonly experiment: string;
  readonly oneLine: string;
  readonly status: string;
  readonly trials: number;
  readonly disclaimer: string;
  readonly generated: string;
  readonly windowStart: string;
  readonly windowEnd: string;
  readonly years: number;
  readonly initialCapital: number;
  readonly currency: string;
  readonly headlinePricing: string;
}

export interface SubPeriod {
  /** The engine's own label for the cost assumption of this row, shown as delivered. */
  readonly pricingLabel: string;
  readonly period: string;
  readonly strategySharpe: number;
  readonly controlSharpe: number;
  readonly strategyCagr: number;
  readonly controlCagr: number;
  readonly beatsControlOnBoth: boolean;
}

export interface VerdictCriterion {
  readonly pricingLabel: string;
  readonly criterion: string;
  readonly result: CriterionResult;
  readonly evidence: string;
}

export interface Holding {
  readonly ticker: string;
  readonly weight: number;
  readonly name: string;
  readonly sector: string;
}

export interface Holdings {
  readonly date: string;
  readonly cashWeight: number;
  readonly positions: readonly Holding[];
}

export interface FactorContribution {
  readonly factor: string;
  readonly value: number;
}

export interface StrategyReport {
  readonly meta: StrategyMeta;
  /** True while the app shows the engine's example instead of this strategy's own results. */
  readonly isSample: boolean;
  /** Display order; the strategy first. */
  readonly series: readonly SeriesInfo[];
  /** Key of the main benchmark, shown under each indicator for comparison. */
  readonly benchmark: string;
  readonly pricings: readonly PricingResults[];
  readonly subPeriods: readonly SubPeriod[];
  readonly verdict: readonly VerdictCriterion[];
  readonly holdings: Holdings;
  readonly attribution: { readonly unit: string; readonly factors: readonly FactorContribution[] };
}

/** What client screens need to compare strategies, without the curves (RF-15, RF-16). */
export interface StrategySummary {
  readonly reportId: string;
  readonly isSample: boolean;
  readonly name: string;
  readonly experiment: string;
  readonly oneLine: string;
  readonly status: string;
  readonly trials: number;
  readonly disclaimer: string;
  readonly windowStart: string;
  readonly windowEnd: string;
  readonly years: number;
  readonly pricingLabel: string;
  readonly cagr: number;
  readonly maxDrawdown: number;
}

export function headlinePricing(report: StrategyReport): PricingResults {
  const pricing = report.pricings.find((candidate) => candidate.key === report.meta.headlinePricing);
  if (!pricing) {
    throw new Error(`Headline pricing ${report.meta.headlinePricing} is missing`);
  }
  return pricing;
}

export function summarize(report: StrategyReport, reportId: string): StrategySummary {
  const pricing = headlinePricing(report);
  const statistics = pricing.statistics[STRATEGY_SERIES];
  const { meta } = report;
  return {
    reportId,
    isSample: report.isSample,
    name: meta.name,
    experiment: meta.experiment,
    oneLine: meta.oneLine,
    status: meta.status,
    trials: meta.trials,
    disclaimer: meta.disclaimer,
    windowStart: meta.windowStart,
    windowEnd: meta.windowEnd,
    years: meta.years,
    pricingLabel: pricing.label,
    cagr: statistics.cagr,
    maxDrawdown: statistics.maxDrawdown,
  };
}

/** The last year is partial unless the window ends on December 31: shown as "YTD". */
export function isPartialYear(year: number, windowEnd: string): boolean {
  return year === Number(windowEnd.slice(0, 4)) && !windowEnd.endsWith("-12-31");
}

/** Re-normalizes a curve so it starts at `base` on `startIndex`, for a narrower visible range. */
export function rebase(values: readonly number[], startIndex: number, base: number): number[] {
  const start = values[startIndex];
  return values.slice(startIndex).map((value) => (value / start) * base);
}

/** Index of the first date inside the last `years` of the curve; 0 for the whole window (`null`). */
export function rangeStartIndex(dates: readonly string[], years: number | null): number {
  if (years === null || dates.length === 0) return 0;
  const last = dates[dates.length - 1];
  const cutoff = `${Number(last.slice(0, 4)) - years}${last.slice(4)}`;
  const index = dates.findIndex((date) => date >= cutoff);
  return Math.max(index, 0);
}

export interface MonthlyGridRow {
  readonly year: number;
  /** January to December; null where the engine has no return for that month. */
  readonly months: readonly (number | null)[];
  /** The strategy's return for the calendar year, from the annual returns. */
  readonly total: number | null;
}

/** Monthly returns as a years × months grid for the heat map, each row closed by the year's total. */
export function monthlyGrid(monthly: readonly MonthlyReturn[], annual: readonly AnnualReturn[]): MonthlyGridRow[] {
  const years = [...new Set(monthly.map((entry) => entry.year))].sort((a, b) => a - b);
  return years.map((year) => {
    const months: (number | null)[] = Array.from({ length: 12 }, () => null);
    for (const entry of monthly) {
      if (entry.year === year) months[entry.month - 1] = entry.value;
    }
    const total = annual.find((entry) => entry.year === year)?.values[STRATEGY_SERIES] ?? null;
    return { year, months, total };
  });
}
