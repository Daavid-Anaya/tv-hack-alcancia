"use client";

import { Area, AreaChart, CartesianGrid, Tooltip, XAxis, YAxis } from "recharts";
import type { ProjectionPoint } from "@/domain/projection";
import { formatMoney } from "@/lib/format";

/** Recharts takes colors as props, not classes: theme variables keep it in light and dark mode. */
const CHART_COLORS = {
  band: "var(--color-chart-1)",
  grid: "var(--color-border)",
  axis: "var(--color-muted-foreground)",
  tooltipBackground: "var(--color-card)",
  tooltipBorder: "var(--color-border)",
} as const;

const compact = new Intl.NumberFormat("es-MX", { notation: "compact", maximumFractionDigits: 1 });

interface ChartPoint {
  readonly age: number;
  readonly range: readonly [number, number];
  readonly point: ProjectionPoint;
}

/** RN-14: the range widens every year; the exact figures are written next to it, so this is decorative. */
export function ProjectionChart({ path }: { readonly path: readonly ProjectionPoint[] }) {
  const data: ChartPoint[] = path.map((point) => ({
    age: point.age,
    range: [point.low.cents / 100, point.high.cents / 100],
    point,
  }));

  return (
    <div aria-hidden className="-mx-1">
      <AreaChart
        responsive
        accessibilityLayer={false}
        style={{ width: "100%", height: 200 }}
        data={data}
        margin={{ top: 8, right: 8, bottom: 0, left: 0 }}
      >
        <defs>
          <linearGradient id="projection-band" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={CHART_COLORS.band} stopOpacity={0.35} />
            <stop offset="100%" stopColor={CHART_COLORS.band} stopOpacity={0.1} />
          </linearGradient>
        </defs>
        <CartesianGrid vertical={false} stroke={CHART_COLORS.grid} />
        <XAxis
          dataKey="age"
          tickLine={false}
          axisLine={false}
          tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
          minTickGap={24}
        />
        <YAxis
          width={52}
          tickLine={false}
          axisLine={false}
          tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
          tickFormatter={(value: number) => `$${compact.format(value)}`}
        />
        <Tooltip
          cursor={{ stroke: CHART_COLORS.grid }}
          content={({ active, payload }) => {
            const entry = payload?.[0]?.payload as ChartPoint | undefined;
            if (!active || !entry) return null;
            return (
              <div
                className="rounded-lg border px-3 py-2 text-sm shadow-panel"
                style={{ background: CHART_COLORS.tooltipBackground, borderColor: CHART_COLORS.tooltipBorder }}
              >
                <p className="text-muted-foreground">A los {entry.age} años</p>
                <p className="font-medium tabular-nums">
                  {formatMoney(entry.point.low)} – {formatMoney(entry.point.high)}
                </p>
              </div>
            );
          }}
        />
        <Area
          type="monotone"
          dataKey="range"
          stroke={CHART_COLORS.band}
          strokeWidth={2}
          fill="url(#projection-band)"
          isAnimationActive={false}
        />
      </AreaChart>
    </div>
  );
}
