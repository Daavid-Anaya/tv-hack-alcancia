import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { CRITERION_RESULT, STRATEGY_SERIES, summarize } from "@/domain/strategy-results";
import { InvalidStrategyExportError, toStrategyReport } from "./strategy-export";

const options = { benchmark: "index", isSample: true };

function stats(cagr: number, maxDrawdown: number, costs: number | null) {
  return {
    cagr,
    volatility: 0.2,
    sharpe: 0.3,
    sortino: 0.5,
    max_drawdown: maxDrawdown,
    end_balance: 1_500_000.4,
    net_return: 0.5,
    commissions: costs,
    slippage: costs,
    financing: costs,
  };
}

/** Mon 2026-01-05 … Fri 2026-01-09, then Mon 2026-01-12 and Tue 2026-01-13. */
const days = ["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08", "2026-01-09", "2026-01-12", "2026-01-13"];

function pricing(label: string) {
  return {
    label,
    statistics: { index: stats(0.08, -0.5, null), strategy: stats(0.0769, -0.0783, 100) },
    equity_curve: days.map((date, i) => ({ date, index: 1_000_000 + i, strategy: 1_000_000.6 + i * 10 })),
    drawdown: days.map((date, i) => ({ date, index: -0.01 * i, strategy: i === 2 ? -0.0783 : -0.001 })),
    annual_returns: [{ year: 2026, index: 0.01, strategy: 0.02 }],
    monthly_returns_strategy: [{ year: 2026, month: 1, return: 0.02 }],
  };
}

function rawExport() {
  return {
    meta: {
      name: "Golden Flow",
      experiment: "Experimento 1",
      one_line: "Una línea.",
      status: "A prueba",
      trials: 152,
      disclaimer: "Hipotético.",
      generated: "2026-11-13",
      window_start: "2026-01-05",
      window_end: "2026-01-13",
      years: 0.02,
      initial_capital: 1_000_000,
      currency: "USD",
      headline_pricing: "flat_5bp",
      series_labels: { index: "Índice", strategy: "Estrategia" },
    },
    pricings: { spread_model: pricing("Spread estimado"), flat_5bp: pricing("Spread fijo") },
    sub_periods: [
      {
        "Unnamed: 0": "flat 5 bp",
        "Unnamed: 1": "2000 to 2008",
        "rule Sharpe": -0.5,
        "control Sharpe": -0.6,
        "rule CAGR": -0.11,
        "control CAGR": -0.19,
        "beats the control on both": 1.0,
      },
      {
        "Unnamed: 0": "flat 5 bp",
        "Unnamed: 1": "2009 to 2017",
        "rule Sharpe": 0.69,
        "control Sharpe": 0.79,
        "rule CAGR": 0.11,
        "control CAGR": 0.15,
        "beats the control on both": 0.0,
      },
    ],
    verdict: [
      { pricing: "flat 5 bp", criterion: "1, beats", passes: "False", evidence: "Sharpe 0.220" },
      { pricing: "flat 5 bp", criterion: "2, alpha", passes: "not evidenced", evidence: "gap" },
      { pricing: "flat 5 bp", criterion: "4, costs", passes: "True", evidence: "rows" },
    ],
    holdings_latest: {
      date: "2026-01-13",
      cash_weight: 0.02,
      positions: [
        { ticker: "AAPL", weight: 0.05, name: "APPLE INC", sector: "Technology" },
        { ticker: "MU", weight: 0.2, name: "MICRON TECHNOLOGY INC", sector: "Technology" },
      ],
    },
    attribution: {
      unit: "puntos porcentuales acumulados en la ventana",
      factor_contributions: {
        beta: -218,
        market: 533.6,
        total_excess: 676.96,
        total_factors: 395.09,
        idiosyncratic: 281.87,
      },
      brinson_fachler: [],
    },
  };
}

describe("toStrategyReport", () => {
  it("keeps the engine's texts and puts the strategy and the headline pricing first", () => {
    const report = toStrategyReport(rawExport(), options);

    expect(report.meta).toMatchObject({
      name: "Golden Flow",
      trials: 152,
      disclaimer: "Hipotético.",
      headlinePricing: "flat_5bp",
    });
    expect(report.series).toEqual([
      { key: STRATEGY_SERIES, label: "Estrategia" },
      { key: "index", label: "Índice" },
    ]);
    expect(report.pricings.map((p) => p.label)).toEqual(["Spread fijo", "Spread estimado"]);
    expect(report.pricings[0].statistics[STRATEGY_SERIES]).toMatchObject({
      cagr: 0.0769,
      maxDrawdown: -0.0783,
      commissions: 100,
    });
    expect(report.pricings[0].statistics.index.commissions).toBeNull();
    expect(report).toMatchObject({ isSample: true, benchmark: "index" });
  });

  it("samples one point per week: the last value and the deepest drawdown of the week", () => {
    const [headline] = toStrategyReport(rawExport(), options).pricings;

    expect(headline.dates).toEqual(["2026-01-09", "2026-01-13"]);
    expect(headline.equity[STRATEGY_SERIES]).toEqual([1_000_041, 1_000_061]);
    expect(headline.drawdown[STRATEGY_SERIES]).toEqual([-0.0783, -0.001]);
    expect(headline.drawdown.index).toEqual([-0.04, -0.06]);
  });

  it("reads sub-periods, verdict and booleans written as text or numbers", () => {
    const report = toStrategyReport(rawExport(), options);

    expect(report.subPeriods.map((row) => [row.pricingLabel, row.period, row.beatsControlOnBoth])).toEqual([
      ["flat 5 bp", "2000–2008", true],
      ["flat 5 bp", "2009–2017", false],
    ]);
    expect(report.verdict.map((row) => row.result)).toEqual([
      CRITERION_RESULT.FAILS,
      CRITERION_RESULT.NOT_EVIDENCED,
      CRITERION_RESULT.PASSES,
    ]);
  });

  it("orders holdings and factors from largest to smallest and leaves out the totals", () => {
    const report = toStrategyReport(rawExport(), options);

    expect(report.holdings.positions.map((p) => p.ticker)).toEqual(["MU", "AAPL"]);
    expect(report.attribution.factors).toEqual([
      { factor: "market", value: 533.6 },
      { factor: "idiosyncratic", value: 281.87 },
      { factor: "beta", value: -218 },
    ]);
  });

  it("summarizes the strategy under the headline pricing for client screens", () => {
    expect(summarize(toStrategyReport(rawExport(), options), "golden-flow")).toEqual({
      reportId: "golden-flow",
      isSample: true,
      name: "Golden Flow",
      experiment: "Experimento 1",
      oneLine: "Una línea.",
      status: "A prueba",
      trials: 152,
      disclaimer: "Hipotético.",
      windowStart: "2026-01-05",
      windowEnd: "2026-01-13",
      years: 0.02,
      pricingLabel: "Spread fijo",
      cagr: 0.0769,
      maxDrawdown: -0.0783,
    });
  });

  it("refuses an export that does not match, naming where", () => {
    const missingTrials = rawExport() as { meta: Record<string, unknown> };
    delete missingTrials.meta.trials;
    expect(() => toStrategyReport(missingTrials, options)).toThrow(/meta\.trials/);
    expect(() => toStrategyReport(rawExport(), { ...options, benchmark: "SPY" })).toThrow(InvalidStrategyExportError);

    const misaligned = rawExport();
    misaligned.pricings.flat_5bp.drawdown[1].date = "2026-02-01";
    expect(() => toStrategyReport(misaligned, options)).toThrow(/drawdown\[1\]/);
  });
});

describe("generated strategy results (pnpm strategies)", () => {
  const root = process.cwd();
  const sources = JSON.parse(readFileSync(join(root, "data/strategies/sources.json"), "utf8")) as Record<
    string,
    { export: string; benchmark: string; isSample: boolean }
  >;
  const summaries = JSON.parse(
    readFileSync(join(root, "src/infrastructure/strategy-results/summaries.json"), "utf8"),
  ) as Record<string, ReturnType<typeof summarize>>;

  it.each(Object.entries(sources))("%s is up to date with its export", (strategyId, source) => {
    const raw = JSON.parse(readFileSync(join(root, "data/strategies", source.export), "utf8"));
    const report = toStrategyReport(raw, { benchmark: source.benchmark, isSample: source.isSample });
    const reportId = summaries[strategyId].reportId;
    const shipped = JSON.parse(
      readFileSync(join(root, "src/infrastructure/strategy-results/reports", `${reportId}.json`), "utf8"),
    );

    expect(shipped).toEqual(JSON.parse(JSON.stringify(report)));
    expect(summaries[strategyId]).toEqual(summarize(report, reportId));
  });

  it("keeps the deepest daily drop of every series in the weekly drawdown curve", () => {
    const raw = JSON.parse(readFileSync(join(root, "data/strategies/golden-flow-example/strategy.json"), "utf8"));
    const report = JSON.parse(
      readFileSync(join(root, "src/infrastructure/strategy-results/reports/golden-flow-example.json"), "utf8"),
    );
    for (const pricing of report.pricings) {
      const daily: Record<string, number>[] = raw.pricings[pricing.key].drawdown;
      for (const { key } of report.series) {
        const deepestDaily = Math.min(...daily.map((row) => row[key]));
        expect(Math.min(...pricing.drawdown[key])).toBe(Math.round(deepestDaily * 1e5) / 1e5);
      }
    }
  });
});
