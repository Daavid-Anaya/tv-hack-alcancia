"use client";

import { Bar, BarChart, CartesianGrid, Cell, ReferenceLine, Tooltip, XAxis, YAxis } from "recharts";
import {
  STRATEGY_SERIES,
  isPartialYear,
  monthlyGrid,
  type PricingResults,
  type SeriesInfo,
} from "@/domain/strategy-results";
import { formatPercent } from "@/lib/format";

const CHART = {
  grid: "var(--color-border)",
  axis: "var(--color-muted-foreground)",
  gain: "var(--color-positive)",
  loss: "var(--color-destructive)",
} as const;

/** The benchmark's bars are lighter than the strategy's: identity by tone and order, sign by color. */
const BENCHMARK_OPACITY = 0.35;

const MONTHS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"];

function yearLabel(year: number, windowEnd: string): string {
  return isPartialYear(year, windowEnd) ? `${year} YTD` : String(year);
}

function signColor(value: number): string {
  return value < 0 ? CHART.loss : CHART.gain;
}

/** README block 5: strategy against the index per calendar year, gains green and losses red. */
export function AnnualReturnsChart({
  pricing,
  series,
  benchmark,
  windowEnd,
}: {
  readonly pricing: PricingResults;
  readonly series: readonly SeriesInfo[];
  readonly benchmark: string;
  readonly windowEnd: string;
}) {
  const label = (key: string) => series.find((entry) => entry.key === key)?.label ?? key;
  const rows = pricing.annualReturns.map((entry) => ({
    year: yearLabel(entry.year, windowEnd),
    strategy: entry.values[STRATEGY_SERIES],
    benchmark: entry.values[benchmark],
  }));

  return (
    <div className="flex flex-col gap-3">
      <p className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">
        <span className="flex items-center gap-1.5">
          <span className="flex" aria-hidden>
            <span className="size-3 rounded-l-sm bg-positive" />
            <span className="size-3 rounded-r-sm bg-destructive" />
          </span>
          {label(STRATEGY_SERIES)}
        </span>
        <span className="flex items-center gap-1.5">
          <span className="flex" aria-hidden>
            <span className="size-3 rounded-l-sm bg-positive/35" />
            <span className="size-3 rounded-r-sm bg-destructive/35" />
          </span>
          {label(benchmark)}
        </span>
        <span>Verde: ganancia · rojo: pérdida</span>
      </p>
      <div aria-hidden className="-mx-1">
        <BarChart
          responsive
          accessibilityLayer={false}
          style={{ width: "100%", height: 260 }}
          data={rows}
          barGap={1}
          barCategoryGap="20%"
          margin={{ top: 8, right: 8, bottom: 0, left: 0 }}
        >
          <CartesianGrid vertical={false} stroke={CHART.grid} />
          <XAxis
            dataKey="year"
            tickLine={false}
            axisLine={false}
            tick={{ fill: CHART.axis, fontSize: 12 }}
            minTickGap={16}
          />
          <YAxis
            width={48}
            tickLine={false}
            axisLine={false}
            tick={{ fill: CHART.axis, fontSize: 12 }}
            tickFormatter={(value: number) => `${Math.round(value * 100)}%`}
          />
          <ReferenceLine y={0} stroke={CHART.axis} />
          <Tooltip
            cursor={{ fill: "var(--color-muted)", opacity: 0.6 }}
            content={({ active, payload, label: year }) => {
              const row = payload?.[0]?.payload as (typeof rows)[number] | undefined;
              if (!active || !row) return null;
              return (
                <div className="min-w-52 rounded-lg border border-border bg-card px-3 py-2 text-sm shadow-panel">
                  <p className="mb-1 font-medium">{year}</p>
                  <p className="flex justify-between gap-3">
                    <span className="text-muted-foreground">{label(STRATEGY_SERIES)}</span>
                    <span className="font-medium tabular-nums">{formatPercent(row.strategy, { signed: true })}</span>
                  </p>
                  <p className="flex justify-between gap-3">
                    <span className="text-muted-foreground">{label(benchmark)}</span>
                    <span className="font-medium tabular-nums">{formatPercent(row.benchmark, { signed: true })}</span>
                  </p>
                </div>
              );
            }}
          />
          <Bar dataKey="strategy" radius={3} isAnimationActive={false}>
            {rows.map((row) => (
              <Cell key={row.year} fill={signColor(row.strategy)} />
            ))}
          </Bar>
          <Bar dataKey="benchmark" radius={3} isAnimationActive={false}>
            {rows.map((row) => (
              <Cell key={row.year} fill={signColor(row.benchmark)} fillOpacity={BENCHMARK_OPACITY} />
            ))}
          </Bar>
        </BarChart>
      </div>
      <details className="text-sm">
        <summary className="cursor-pointer font-medium text-primary">Ver la tabla por año</summary>
        <div className="mt-2 max-h-72 overflow-auto">
          <table className="w-full text-left tabular-nums">
            <thead className="sticky top-0 bg-card text-muted-foreground">
              <tr>
                <th scope="col" className="py-1 pr-3 font-normal">
                  Año
                </th>
                <th scope="col" className="py-1 pr-3 text-right font-normal">
                  {label(STRATEGY_SERIES)}
                </th>
                <th scope="col" className="py-1 text-right font-normal">
                  {label(benchmark)}
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {rows.map((row) => (
                <tr key={row.year}>
                  <th scope="row" className="py-1 pr-3 font-normal">
                    {row.year}
                  </th>
                  <td className="py-1 pr-3 text-right">{formatPercent(row.strategy, { signed: true })}</td>
                  <td className="py-1 text-right">{formatPercent(row.benchmark, { signed: true })}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </div>
  );
}

/** Background tint by size of the return, from red to green through no tint at zero; the text keeps the sign. */
function cellTint(value: number, scale: number): string {
  const strength = Math.round(Math.min(Math.abs(value) / scale, 1) * 55);
  const color = value < 0 ? "var(--color-destructive)" : "var(--color-positive)";
  return `color-mix(in oklab, ${color} ${strength}%, transparent)`;
}

/** README block 6: the strategy's monthly returns, years in rows and the year's total at the end. */
export function MonthlyHeatmap({
  pricing,
  windowEnd,
}: {
  readonly pricing: PricingResults;
  readonly windowEnd: string;
}) {
  const grid = monthlyGrid(pricing.monthlyReturns, pricing.annualReturns);
  const scale = Math.max(...pricing.monthlyReturns.map((entry) => Math.abs(entry.value)));

  return (
    <div className="max-h-[32rem] overflow-auto rounded-lg border border-border">
      <table className="w-full min-w-[46rem] border-separate border-spacing-0.5 text-right text-xs tabular-nums">
        <caption className="sr-only">Rendimiento mensual de la estrategia, en porcentaje</caption>
        <thead className="sticky top-0 bg-card text-muted-foreground">
          <tr>
            <th scope="col" className="px-2 py-1.5 text-left font-normal">
              Año
            </th>
            {MONTHS.map((month) => (
              <th key={month} scope="col" className="px-1 py-1.5 font-normal">
                {month}
              </th>
            ))}
            <th scope="col" className="px-2 py-1.5 font-medium text-foreground">
              Total
            </th>
          </tr>
        </thead>
        <tbody>
          {grid.map((row) => (
            <tr key={row.year}>
              <th scope="row" className="px-2 py-1 text-left font-normal whitespace-nowrap text-muted-foreground">
                {yearLabel(row.year, windowEnd)}
              </th>
              {row.months.map((value, month) => (
                <td
                  key={MONTHS[month]}
                  className="rounded-sm px-1 py-1"
                  style={value === null ? undefined : { background: cellTint(value, scale) }}
                >
                  {value === null ? <span className="text-muted-foreground">–</span> : formatPercent(value)}
                </td>
              ))}
              <td className="px-2 py-1 font-medium">{row.total === null ? "–" : formatPercent(row.total)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
