"use client";

import { useMemo, useState } from "react";
import { Area, ComposedChart, CartesianGrid, Line, LineChart, Tooltip, XAxis, YAxis } from "recharts";
import {
  STRATEGY_SERIES,
  rangeStartIndex,
  rebase,
  type PricingResults,
  type SeriesInfo,
} from "@/domain/strategy-results";
import { formatIsoDate, formatPercent, formatWholeDollars } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { SeriesStyle } from "./series-style";

const CHART = {
  grid: "var(--color-border)",
  axis: "var(--color-muted-foreground)",
  drawdown: "var(--color-destructive)",
} as const;

const RANGES = [
  { label: "1A", years: 1 },
  { label: "5A", years: 5 },
  { label: "10A", years: 10 },
  { label: "Todo", years: null },
] as const;

type RangeYears = (typeof RANGES)[number]["years"];

const compactDollars = new Intl.NumberFormat("es-MX", { notation: "compact", maximumFractionDigits: 1 });
const monthYear = new Intl.DateTimeFormat("es-MX", { month: "short", year: "numeric", timeZone: "UTC" });

type Row = { readonly date: string } & Record<string, number | string>;

function axisDate(date: string, short: boolean): string {
  return short ? monthYear.format(new Date(`${date}T00:00:00Z`)).replace(".", "") : date.slice(0, 4);
}

/** One tick where the year changes (or the month, for short ranges), so labels never repeat. */
function axisTicks(dates: readonly string[], short: boolean): string[] {
  const length = short ? 7 : 4;
  return dates.filter((date, i) => i > 0 && date.slice(0, length) !== dates[i - 1].slice(0, length));
}

function ToggleGroup<T extends string | number | null>({
  label,
  options,
  value,
  onChange,
}: {
  readonly label: string;
  readonly options: readonly { readonly label: string; readonly value: T }[];
  readonly value: T;
  readonly onChange: (value: T) => void;
}) {
  return (
    <div role="group" aria-label={label} className="inline-flex rounded-full bg-muted p-1">
      {options.map((option) => (
        <button
          key={option.label}
          type="button"
          aria-pressed={option.value === value}
          onClick={() => onChange(option.value)}
          className={cn(
            "rounded-full px-3 py-1 text-sm font-medium text-muted-foreground transition-colors focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none",
            option.value === value && "bg-card text-foreground shadow-panel",
          )}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}

function SeriesSwatch({ style }: { readonly style: SeriesStyle }) {
  return (
    <svg width="18" height="8" aria-hidden className="shrink-0">
      <line
        x1="1"
        y1="4"
        x2="17"
        y2="4"
        stroke={style.color}
        strokeWidth={Math.max(style.width, 2)}
        strokeDasharray={style.dash}
        strokeLinecap="round"
      />
    </svg>
  );
}

function ChartTooltip({
  rows,
  series,
  styles,
  format,
}: {
  readonly rows: readonly { readonly key: string; readonly value: number }[];
  readonly series: readonly SeriesInfo[];
  readonly styles: Record<string, SeriesStyle>;
  readonly format: (value: number) => string;
}) {
  return (
    <ul className="flex flex-col gap-0.5">
      {rows.map(({ key, value }) => (
        <li key={key} className="flex items-center gap-2">
          <SeriesSwatch style={styles[key]} />
          <span className="text-muted-foreground">{series.find((entry) => entry.key === key)?.label}</span>
          <span className="ml-auto pl-3 font-medium tabular-nums">{format(value)}</span>
        </li>
      ))}
    </ul>
  );
}

/**
 * README blocks 3 and 4: growth of the initial capital for every series, with log scale, quick ranges and
 * a legend that hides comparisons; the drawdown chart below shares the date axis and the tooltip.
 */
export function PerformanceCharts({
  pricing,
  series,
  styles,
  benchmark,
  initialCapital,
}: {
  readonly pricing: PricingResults;
  readonly series: readonly SeriesInfo[];
  readonly styles: Record<string, SeriesStyle>;
  readonly benchmark: string;
  readonly initialCapital: number;
}) {
  const [range, setRange] = useState<RangeYears>(null);
  const [logScale, setLogScale] = useState(true);
  const [hidden, setHidden] = useState<ReadonlySet<string>>(new Set());

  const start = rangeStartIndex(pricing.dates, range);
  const visible = series.filter((entry) => !hidden.has(entry.key));
  const shortDates = range !== null && range <= 1;

  const { equityRows, drawdownRows, lastValues, domain } = useMemo(() => {
    const rebased = Object.fromEntries(
      series.map(({ key }) => [key, rebase(pricing.equity[key], start, initialCapital)]),
    );
    const dates = pricing.dates.slice(start);
    const equityRows: Row[] = dates.map((date, i) => ({
      date,
      ...Object.fromEntries(series.map(({ key }) => [key, rebased[key][i]])),
    }));
    const drawdownRows: Row[] = dates.map((date, i) => ({
      date,
      [STRATEGY_SERIES]: pricing.drawdown[STRATEGY_SERIES][start + i],
      [benchmark]: pricing.drawdown[benchmark][start + i],
    }));
    const shown = series.filter(({ key }) => !hidden.has(key)).flatMap(({ key }) => rebased[key]);
    return {
      equityRows,
      drawdownRows,
      lastValues: Object.fromEntries(series.map(({ key }) => [key, rebased[key][rebased[key].length - 1]])),
      domain: [Math.min(...shown) * 0.95, Math.max(...shown) * 1.05] as [number, number],
    };
  }, [pricing, series, benchmark, start, initialCapital, hidden]);

  const toggle = (key: string) =>
    setHidden((current) => {
      const next = new Set(current);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });

  const ticks = axisTicks(
    equityRows.map((row) => row.date),
    shortDates,
  );
  const xAxis = (
    <XAxis
      dataKey="date"
      ticks={ticks}
      tickLine={false}
      axisLine={false}
      tick={{ fill: CHART.axis, fontSize: 12 }}
      tickFormatter={(date: string) => axisDate(date, shortDates)}
      minTickGap={36}
    />
  );
  const firstDate = equityRows[0]?.date ?? pricing.dates[0];

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <ToggleGroup
          label="Periodo de la gráfica"
          options={RANGES.map((option) => ({ label: option.label, value: option.years }))}
          value={range}
          onChange={setRange}
        />
        <ToggleGroup
          label="Escala del eje vertical"
          options={[
            { label: "Logarítmica", value: "log" },
            { label: "Lineal", value: "linear" },
          ]}
          value={logScale ? "log" : "linear"}
          onChange={(value) => setLogScale(value === "log")}
        />
      </div>

      <ul className="flex flex-wrap gap-2" aria-label="Series de la gráfica">
        {series.map((entry) => {
          const isStrategy = entry.key === STRATEGY_SERIES;
          const isHidden = hidden.has(entry.key);
          return (
            <li key={entry.key}>
              <button
                type="button"
                aria-pressed={!isHidden}
                disabled={isStrategy}
                onClick={() => toggle(entry.key)}
                className={cn(
                  "flex items-center gap-2 rounded-full border border-border px-3 py-1 text-sm transition-colors focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none disabled:cursor-default",
                  isHidden ? "text-muted-foreground line-through decoration-1" : "bg-card",
                  isStrategy && "font-medium",
                )}
              >
                <SeriesSwatch style={styles[entry.key]} />
                {entry.label}
                <span className="tabular-nums text-muted-foreground">{formatWholeDollars(lastValues[entry.key])}</span>
              </button>
            </li>
          );
        })}
      </ul>
      <p className="text-xs text-muted-foreground">
        Valor de {formatWholeDollars(initialCapital)} invertidos el {formatIsoDate(firstDate)}. Toca una serie para
        ocultarla o mostrarla.
      </p>

      <div
        role="img"
        aria-label={`Crecimiento de ${formatWholeDollars(initialCapital)} desde el ${formatIsoDate(firstDate)}: ${visible
          .map((entry) => `${entry.label} ${formatWholeDollars(lastValues[entry.key])}`)
          .join(", ")}.`}
        className="-mx-1"
      >
        <LineChart
          responsive
          accessibilityLayer={false}
          syncId="strategy-curves"
          style={{ width: "100%", height: 300 }}
          data={equityRows}
          margin={{ top: 8, right: 8, bottom: 0, left: 0 }}
        >
          <CartesianGrid vertical={false} stroke={CHART.grid} />
          {xAxis}
          <YAxis
            width={56}
            scale={logScale ? "log" : "linear"}
            domain={domain}
            allowDataOverflow
            tickLine={false}
            axisLine={false}
            tick={{ fill: CHART.axis, fontSize: 12 }}
            tickFormatter={(value: number) => `$${compactDollars.format(value)}`}
          />
          <Tooltip
            cursor={{ stroke: CHART.axis, strokeDasharray: "3 3" }}
            content={({ active, payload, label }) => {
              if (!active || !payload?.length) return null;
              const rows = visible.map(({ key }) => ({ key, value: Number(payload[0].payload[key]) }));
              return (
                <div className="min-w-56 rounded-lg border border-border bg-card px-3 py-2 text-sm shadow-panel">
                  <p className="mb-1 font-medium">{formatIsoDate(String(label))}</p>
                  <ChartTooltip rows={rows} series={series} styles={styles} format={formatWholeDollars} />
                </div>
              );
            }}
          />
          {[...visible].reverse().map(({ key }) => (
            <Line
              key={key}
              dataKey={key}
              type="linear"
              dot={false}
              activeDot={{ r: 4, strokeWidth: 2, stroke: "var(--color-card)" }}
              stroke={styles[key].color}
              strokeWidth={styles[key].width}
              strokeDasharray={styles[key].dash}
              isAnimationActive={false}
            />
          ))}
        </LineChart>
      </div>

      <h3 className="text-sm font-medium">Caídas desde el máximo previo</h3>
      <div
        role="img"
        aria-label={`Caídas de la estrategia y del índice desde su máximo previo, del ${formatIsoDate(firstDate)} al ${formatIsoDate(pricing.dates[pricing.dates.length - 1])}.`}
        className="-mx-1"
      >
        <ComposedChart
          responsive
          accessibilityLayer={false}
          syncId="strategy-curves"
          style={{ width: "100%", height: 160 }}
          data={drawdownRows}
          margin={{ top: 4, right: 8, bottom: 0, left: 0 }}
        >
          <CartesianGrid vertical={false} stroke={CHART.grid} />
          {xAxis}
          <YAxis
            width={56}
            tickLine={false}
            axisLine={false}
            tick={{ fill: CHART.axis, fontSize: 12 }}
            tickFormatter={(value: number) => `${Math.round(value * 100)}%`}
          />
          <Tooltip
            cursor={{ stroke: CHART.axis, strokeDasharray: "3 3" }}
            content={({ active, payload, label }) => {
              if (!active || !payload?.length) return null;
              const rows = [STRATEGY_SERIES, benchmark].map((key) => ({ key, value: Number(payload[0].payload[key]) }));
              return (
                <div className="min-w-56 rounded-lg border border-border bg-card px-3 py-2 text-sm shadow-panel">
                  <p className="mb-1 font-medium">Semana al {formatIsoDate(String(label))}</p>
                  <ChartTooltip
                    rows={rows}
                    series={series}
                    styles={{ ...styles, [STRATEGY_SERIES]: { color: CHART.drawdown, width: 2 } }}
                    format={(value) => formatPercent(value)}
                  />
                </div>
              );
            }}
          />
          <Area
            dataKey={STRATEGY_SERIES}
            type="linear"
            stroke={CHART.drawdown}
            strokeWidth={1.5}
            fill={CHART.drawdown}
            fillOpacity={0.18}
            baseValue={0}
            isAnimationActive={false}
          />
          <Line
            dataKey={benchmark}
            type="linear"
            dot={false}
            stroke={styles[benchmark].color}
            strokeWidth={1.5}
            isAnimationActive={false}
          />
        </ComposedChart>
      </div>
      <p className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">
        <span className="flex items-center gap-1.5">
          <SeriesSwatch style={{ color: CHART.drawdown, width: 2 }} />
          {series.find((entry) => entry.key === STRATEGY_SERIES)?.label}
        </span>
        <span className="flex items-center gap-1.5">
          <SeriesSwatch style={styles[benchmark]} />
          {series.find((entry) => entry.key === benchmark)?.label}
        </span>
        <span>Cada punto es la caída más honda de esa semana.</span>
      </p>
    </div>
  );
}
