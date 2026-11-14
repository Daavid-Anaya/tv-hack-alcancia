"use client";

import { Cell, Pie, PieChart } from "recharts";
import type { FactorContribution, Holdings } from "@/domain/strategy-results";
import { formatIsoDate, formatPercent } from "@/lib/format";
import { IDIOSYNCRATIC_FACTOR, factorLabel, sectorLabel } from "@/lib/strategy-labels";
import { cn } from "@/lib/utils";

/** Validated categorical slots for the largest sectors; the rest fold into one neutral slice. */
const SECTOR_COLORS = ["var(--series-strategy)", "var(--series-orange)", "var(--series-aqua)"] as const;
const OTHER_COLOR = "var(--series-reference)";

interface Slice {
  readonly label: string;
  readonly weight: number;
  readonly color: string;
}

function sectorSlices(holdings: Holdings): Slice[] {
  const bySector = new Map<string, number>();
  for (const position of holdings.positions) {
    bySector.set(position.sector, (bySector.get(position.sector) ?? 0) + position.weight);
  }
  const sorted = [...bySector.entries()].sort((a, b) => b[1] - a[1]);
  const top = sorted.slice(0, SECTOR_COLORS.length).map(([sector, weight], i) => ({
    label: sectorLabel(sector),
    weight,
    color: SECTOR_COLORS[i],
  }));
  const rest = sorted.slice(SECTOR_COLORS.length).reduce((sum, [, weight]) => sum + weight, 0);
  return [...top, { label: "Otros sectores y efectivo", weight: rest + holdings.cashWeight, color: OTHER_COLOR }];
}

/** README block 8: the latest portfolio by weight, cash last, and a donut by sector. */
export function HoldingsSection({ holdings }: { readonly holdings: Holdings }) {
  const slices = sectorSlices(holdings);
  const largest = Math.max(...holdings.positions.map((position) => position.weight), holdings.cashWeight);
  const rows = [
    ...holdings.positions.map((position) => ({ ...position, sector: sectorLabel(position.sector) })),
    { ticker: "—", name: "Efectivo", sector: "—", weight: holdings.cashWeight },
  ];

  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_16rem] lg:items-start">
      <div className="max-h-[28rem] overflow-auto">
        <table className="w-full min-w-[30rem] text-sm">
          <caption className="sr-only">Cartera al {formatIsoDate(holdings.date)}, ordenada por peso</caption>
          <thead className="sticky top-0 bg-card text-muted-foreground">
            <tr>
              <th scope="col" className="py-1.5 pr-3 text-left font-normal">
                Ticker
              </th>
              <th scope="col" className="py-1.5 pr-3 text-left font-normal">
                Nombre
              </th>
              <th scope="col" className="py-1.5 pr-3 text-left font-normal">
                Sector
              </th>
              <th scope="col" className="py-1.5 text-right font-normal">
                Peso
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {rows.map((row) => (
              <tr key={`${row.ticker}-${row.name}`}>
                <th scope="row" className="py-2 pr-3 text-left font-mono text-xs font-medium">
                  {row.ticker}
                </th>
                <td className="py-2 pr-3">{row.name}</td>
                <td className="py-2 pr-3 text-muted-foreground">{row.sector}</td>
                <td className="py-2">
                  <div className="flex items-center justify-end gap-2">
                    <span className="h-1.5 w-20 overflow-hidden rounded-full bg-muted" aria-hidden>
                      <span
                        className="block h-full rounded-full bg-primary"
                        style={{ width: `${(row.weight / largest) * 100}%` }}
                      />
                    </span>
                    <span className="w-14 text-right tabular-nums">{formatPercent(row.weight)}</span>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <figure className="flex flex-col items-center gap-3">
        <div aria-hidden className="size-44">
          <PieChart style={{ width: "100%", height: "100%" }} accessibilityLayer={false}>
            <Pie
              data={slices}
              dataKey="weight"
              nameKey="label"
              innerRadius="62%"
              outerRadius="100%"
              stroke="var(--color-card)"
              strokeWidth={2}
              isAnimationActive={false}
            >
              {slices.map((slice) => (
                <Cell key={slice.label} fill={slice.color} />
              ))}
            </Pie>
          </PieChart>
        </div>
        <figcaption className="w-full">
          <p className="sr-only">Peso por sector:</p>
          <ul className="flex flex-col gap-1 text-sm">
            {slices.map((slice) => (
              <li key={slice.label} className="flex items-center gap-2">
                <span className="size-3 shrink-0 rounded-sm" style={{ background: slice.color }} aria-hidden />
                <span>{slice.label}</span>
                <span className="ml-auto tabular-nums text-muted-foreground">{formatPercent(slice.weight)}</span>
              </li>
            ))}
          </ul>
        </figcaption>
      </figure>
    </div>
  );
}

const points = new Intl.NumberFormat("es-MX", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function formatPoints(value: number): string {
  return `${value < 0 ? "−" : "+"}${points.format(Math.abs(value))}`;
}

/** README block 9: where the return came from, by factor, with the strategy's own selection highlighted. */
export function AttributionBars({
  factors,
  unit,
}: {
  readonly factors: readonly FactorContribution[];
  readonly unit: string;
}) {
  const largest = Math.max(...factors.map((factor) => Math.abs(factor.value)));
  return (
    <div className="flex flex-col gap-3">
      <p className="text-xs text-muted-foreground">Contribución en {unit}.</p>
      <ul className="flex flex-col gap-1.5">
        {factors.map(({ factor, value }) => {
          const isSelection = factor === IDIOSYNCRATIC_FACTOR;
          const width = `${(Math.abs(value) / largest) * 50}%`;
          return (
            <li
              key={factor}
              className={cn(
                "grid grid-cols-[minmax(7rem,11rem)_1fr_4.5rem] items-center gap-3 rounded-md px-2 py-1 text-sm",
                isSelection && "bg-primary/8 font-medium ring-1 ring-primary/30",
              )}
            >
              <span className="truncate" title={factorLabel(factor)}>
                {factorLabel(factor)}
              </span>
              <span className="relative h-2.5" aria-hidden>
                <span className="absolute inset-y-[-3px] left-1/2 w-px bg-border" />
                <span
                  className={cn(
                    "absolute inset-y-0 rounded-sm",
                    isSelection ? "bg-primary" : value < 0 ? "bg-destructive/70" : "bg-positive/70",
                  )}
                  style={value < 0 ? { right: "50%", width } : { left: "50%", width }}
                />
              </span>
              <span className="text-right tabular-nums">{formatPoints(value)}</span>
            </li>
          );
        })}
      </ul>
      <p className="text-xs text-muted-foreground">
        Resaltado: lo que aporta la selección de acciones más allá de los factores.
      </p>
    </div>
  );
}
