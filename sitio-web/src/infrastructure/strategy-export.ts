// Runtime imports here are relative with a .ts extension: scripts/build-strategies.mjs runs this file with Node directly.
import {
  CRITERION_RESULT,
  STRATEGY_SERIES,
  type AnnualReturn,
  type CriterionResult,
  type FactorContribution,
  type Holdings,
  type MonthlyReturn,
  type PricingResults,
  type SeriesInfo,
  type SeriesStatistics,
  type StrategyMeta,
  type StrategyReport,
  type SubPeriod,
  type VerdictCriterion,
} from "../domain/strategy-results.ts";

/** The teammates' export (`strategy.json`) does not match what this adapter reads. */
export class InvalidStrategyExportError extends Error {
  constructor(path: string, problem: string) {
    super(`strategy.json ${path}: ${problem}`);
    this.name = "InvalidStrategyExportError";
  }
}

type Json = Record<string, unknown>;

/** Attribution rows that are sums of the others, left out of the chart. */
const ATTRIBUTION_TOTALS = new Set(["total_excess", "total_factors"]);

function object(value: unknown, path: string): Json {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new InvalidStrategyExportError(path, "expected an object");
  }
  return value as Json;
}

function list(value: unknown, path: string): unknown[] {
  if (!Array.isArray(value)) throw new InvalidStrategyExportError(path, "expected a list");
  return value;
}

function text(value: unknown, path: string): string {
  if (typeof value !== "string") throw new InvalidStrategyExportError(path, "expected text");
  return value;
}

function num(value: unknown, path: string): number {
  if (typeof value !== "number" || !Number.isFinite(value)) {
    throw new InvalidStrategyExportError(path, "expected a number");
  }
  return value;
}

function optionalNum(value: unknown, path: string): number | null {
  return value === null || value === undefined ? null : num(value, path);
}

function round(value: number, decimals: number): number {
  const factor = 10 ** decimals;
  return Math.round(value * factor) / factor;
}

function readMeta(raw: Json): { meta: StrategyMeta; series: SeriesInfo[] } {
  const meta = object(raw.meta, "meta");
  const labels = object(meta.series_labels, "meta.series_labels");
  const series = Object.entries(labels).map(([key, label]) => ({
    key,
    label: text(label, `meta.series_labels.${key}`),
  }));
  if (!series.some((entry) => entry.key === STRATEGY_SERIES)) {
    throw new InvalidStrategyExportError("meta.series_labels", `missing "${STRATEGY_SERIES}"`);
  }
  series.sort((a, b) => Number(b.key === STRATEGY_SERIES) - Number(a.key === STRATEGY_SERIES));
  return {
    series,
    meta: {
      name: text(meta.name, "meta.name"),
      experiment: text(meta.experiment, "meta.experiment"),
      oneLine: text(meta.one_line, "meta.one_line"),
      status: text(meta.status, "meta.status"),
      trials: num(meta.trials, "meta.trials"),
      disclaimer: text(meta.disclaimer, "meta.disclaimer"),
      generated: text(meta.generated, "meta.generated"),
      windowStart: text(meta.window_start, "meta.window_start"),
      windowEnd: text(meta.window_end, "meta.window_end"),
      years: num(meta.years, "meta.years"),
      initialCapital: num(meta.initial_capital, "meta.initial_capital"),
      currency: text(meta.currency, "meta.currency"),
      headlinePricing: text(meta.headline_pricing, "meta.headline_pricing"),
    },
  };
}

function readStatistics(raw: unknown, path: string): SeriesStatistics {
  const stats = object(raw, path);
  return {
    cagr: num(stats.cagr, `${path}.cagr`),
    volatility: num(stats.volatility, `${path}.volatility`),
    sharpe: num(stats.sharpe, `${path}.sharpe`),
    sortino: num(stats.sortino, `${path}.sortino`),
    maxDrawdown: num(stats.max_drawdown, `${path}.max_drawdown`),
    endBalance: num(stats.end_balance, `${path}.end_balance`),
    netReturn: num(stats.net_return, `${path}.net_return`),
    commissions: optionalNum(stats.commissions, `${path}.commissions`),
    slippage: optionalNum(stats.slippage, `${path}.slippage`),
    financing: optionalNum(stats.financing, `${path}.financing`),
  };
}

/** Monday of the UTC week of an ISO date, as the week's grouping key. */
function weekKey(isoDate: string): string {
  const date = new Date(`${isoDate}T00:00:00Z`);
  const sinceMonday = (date.getUTCDay() + 6) % 7;
  date.setUTCDate(date.getUTCDate() - sinceMonday);
  return date.toISOString().slice(0, 10);
}

/**
 * Daily rows to one point per week: the last value of the week for the equity curve and the deepest
 * value of the week for the drawdown, so the chart keeps the worst drop the indicators report.
 */
function weekly(
  equityRows: unknown[],
  drawdownRows: unknown[],
  keys: readonly string[],
  path: string,
): Pick<PricingResults, "dates" | "equity" | "drawdown"> {
  if (equityRows.length !== drawdownRows.length) {
    throw new InvalidStrategyExportError(path, "equity_curve and drawdown have different lengths");
  }
  const dates: string[] = [];
  const equity: Record<string, number[]> = Object.fromEntries(keys.map((key) => [key, []]));
  const drawdown: Record<string, number[]> = Object.fromEntries(keys.map((key) => [key, []]));
  let currentWeek: string | null = null;

  equityRows.forEach((rawEquity, index) => {
    const equityRow = object(rawEquity, `${path}.equity_curve[${index}]`);
    const drawdownRow = object(drawdownRows[index], `${path}.drawdown[${index}]`);
    const date = text(equityRow.date, `${path}.equity_curve[${index}].date`);
    if (drawdownRow.date !== date) {
      throw new InvalidStrategyExportError(`${path}.drawdown[${index}]`, `date differs from equity_curve (${date})`);
    }
    const week = weekKey(date);
    const isNewWeek = week !== currentWeek;
    currentWeek = week;
    if (isNewWeek) dates.push(date);
    else dates[dates.length - 1] = date;

    for (const key of keys) {
      const value = Math.round(num(equityRow[key], `${path}.equity_curve[${index}].${key}`));
      const drop = round(num(drawdownRow[key], `${path}.drawdown[${index}].${key}`), 5);
      if (isNewWeek) {
        equity[key].push(value);
        drawdown[key].push(drop);
      } else {
        const last = equity[key].length - 1;
        equity[key][last] = value;
        drawdown[key][last] = Math.min(drawdown[key][last], drop);
      }
    }
  });
  return { dates, equity, drawdown };
}

function readPricing(key: string, raw: unknown, seriesKeys: readonly string[]): PricingResults {
  const path = `pricings.${key}`;
  const pricing = object(raw, path);
  const statsRaw = object(pricing.statistics, `${path}.statistics`);
  const statistics = Object.fromEntries(
    seriesKeys.map((series) => [series, readStatistics(statsRaw[series], `${path}.statistics.${series}`)]),
  );
  const annualReturns: AnnualReturn[] = list(pricing.annual_returns, `${path}.annual_returns`).map((rawRow, i) => {
    const row = object(rawRow, `${path}.annual_returns[${i}]`);
    return {
      year: num(row.year, `${path}.annual_returns[${i}].year`),
      values: Object.fromEntries(
        seriesKeys.map((series) => [series, num(row[series], `${path}.annual_returns[${i}].${series}`)]),
      ),
    };
  });
  const monthlyReturns: MonthlyReturn[] = list(
    pricing.monthly_returns_strategy,
    `${path}.monthly_returns_strategy`,
  ).map((rawRow, i) => {
    const row = object(rawRow, `${path}.monthly_returns_strategy[${i}]`);
    return {
      year: num(row.year, `${path}.monthly_returns_strategy[${i}].year`),
      month: num(row.month, `${path}.monthly_returns_strategy[${i}].month`),
      value: num(row.return, `${path}.monthly_returns_strategy[${i}].return`),
    };
  });
  return {
    key,
    label: text(pricing.label, `${path}.label`),
    statistics,
    ...weekly(
      list(pricing.equity_curve, `${path}.equity_curve`),
      list(pricing.drawdown, `${path}.drawdown`),
      seriesKeys,
      path,
    ),
    annualReturns,
    monthlyReturns,
  };
}

/** "2000 to 2008" → "2000–2008"; any other text is kept as delivered. */
function period(value: string): string {
  return value.replace(/^(\d{4}) to (\d{4})$/, "$1–$2");
}

/** The engine writes booleans as "True" / "False" and 1.0 / 0.0. */
function flag(value: unknown, path: string): boolean {
  if (value === true || value === "True" || value === 1) return true;
  if (value === false || value === "False" || value === 0) return false;
  throw new InvalidStrategyExportError(path, `unexpected value ${JSON.stringify(value)}`);
}

function criterionResult(value: unknown, path: string): CriterionResult {
  if (value === "not evidenced") return CRITERION_RESULT.NOT_EVIDENCED;
  return flag(value, path) ? CRITERION_RESULT.PASSES : CRITERION_RESULT.FAILS;
}

function readSubPeriods(raw: unknown): SubPeriod[] {
  return list(raw, "sub_periods").map((rawRow, i) => {
    const path = `sub_periods[${i}]`;
    const row = object(rawRow, path);
    return {
      // The export keeps the pandas index columns as "Unnamed: 0" (pricing) and "Unnamed: 1" (period).
      pricingLabel: text(row["Unnamed: 0"] ?? row.pricing, `${path}.pricing`),
      period: period(text(row["Unnamed: 1"] ?? row.period, `${path}.period`)),
      strategySharpe: num(row["rule Sharpe"], `${path}.rule Sharpe`),
      controlSharpe: num(row["control Sharpe"], `${path}.control Sharpe`),
      strategyCagr: num(row["rule CAGR"], `${path}.rule CAGR`),
      controlCagr: num(row["control CAGR"], `${path}.control CAGR`),
      beatsControlOnBoth: flag(row["beats the control on both"], `${path}.beats the control on both`),
    };
  });
}

function readVerdict(raw: unknown): VerdictCriterion[] {
  return list(raw, "verdict").map((rawRow, i) => {
    const path = `verdict[${i}]`;
    const row = object(rawRow, path);
    return {
      pricingLabel: text(row.pricing, `${path}.pricing`),
      criterion: text(row.criterion, `${path}.criterion`),
      result: criterionResult(row.passes, `${path}.passes`),
      evidence: text(row.evidence, `${path}.evidence`),
    };
  });
}

function readHoldings(raw: unknown): Holdings {
  const holdings = object(raw, "holdings_latest");
  const positions = list(holdings.positions, "holdings_latest.positions").map((rawRow, i) => {
    const path = `holdings_latest.positions[${i}]`;
    const row = object(rawRow, path);
    return {
      ticker: text(row.ticker, `${path}.ticker`),
      weight: num(row.weight, `${path}.weight`),
      name: text(row.name, `${path}.name`),
      sector: text(row.sector, `${path}.sector`),
    };
  });
  positions.sort((a, b) => b.weight - a.weight);
  return {
    date: text(holdings.date, "holdings_latest.date"),
    cashWeight: num(holdings.cash_weight, "holdings_latest.cash_weight"),
    positions,
  };
}

function readAttribution(raw: unknown): StrategyReport["attribution"] {
  const attribution = object(raw, "attribution");
  const contributions = object(attribution.factor_contributions, "attribution.factor_contributions");
  const factors: FactorContribution[] = Object.entries(contributions)
    .filter(([factor]) => !ATTRIBUTION_TOTALS.has(factor))
    .map(([factor, value]) => ({ factor, value: num(value, `attribution.factor_contributions.${factor}`) }))
    .sort((a, b) => b.value - a.value);
  return { unit: text(attribution.unit, "attribution.unit"), factors };
}

export interface StrategyExportOptions {
  /** Series key of the main benchmark (the README names `KN_US_Equity_Core`). */
  readonly benchmark: string;
  /** True while the strategy shows the engine's example instead of its own results. */
  readonly isSample: boolean;
}

/** Reads the teammates' `strategy.json` into the light report the app ships. */
export function toStrategyReport(raw: unknown, options: StrategyExportOptions): StrategyReport {
  const root = object(raw, "(root)");
  const { meta, series } = readMeta(root);
  const seriesKeys = series.map((entry) => entry.key);
  if (!seriesKeys.includes(options.benchmark)) {
    throw new InvalidStrategyExportError("meta.series_labels", `missing the benchmark "${options.benchmark}"`);
  }
  const pricings = Object.entries(object(root.pricings, "pricings")).map(([key, pricing]) =>
    readPricing(key, pricing, seriesKeys),
  );
  if (!pricings.some((pricing) => pricing.key === meta.headlinePricing)) {
    throw new InvalidStrategyExportError("meta.headline_pricing", `no pricing "${meta.headlinePricing}"`);
  }
  pricings.sort((a, b) => Number(b.key === meta.headlinePricing) - Number(a.key === meta.headlinePricing));
  return {
    meta,
    isSample: options.isSample,
    series,
    benchmark: options.benchmark,
    pricings,
    subPeriods: readSubPeriods(root.sub_periods),
    verdict: readVerdict(root.verdict),
    holdings: readHoldings(root.holdings_latest),
    attribution: readAttribution(root.attribution),
  };
}
