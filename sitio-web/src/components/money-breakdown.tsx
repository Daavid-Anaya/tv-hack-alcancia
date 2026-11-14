import type { ReactNode } from "react";
import { panelVariants } from "@/components/panel";
import { cn } from "@/lib/utils";

export interface BreakdownRow {
  readonly label: ReactNode;
  readonly value: ReactNode;
  /** Highlights the row the user cares about most, such as the amount received. */
  readonly emphasis?: boolean;
}

/** Label/value list for costs and summaries: every cost in money (RF-05 CA3). */
export function MoneyBreakdown({ rows }: { readonly rows: readonly BreakdownRow[] }) {
  return (
    <dl className={cn(panelVariants({ size: "none" }), "flex flex-col divide-y divide-border")}>
      {rows.map((row, index) => (
        <div
          key={index}
          className={
            row.emphasis
              ? "flex items-baseline justify-between gap-4 bg-primary/5 p-4"
              : "flex items-baseline justify-between gap-4 p-4"
          }
        >
          <dt className={row.emphasis ? "font-medium" : "text-muted-foreground"}>{row.label}</dt>
          <dd className={row.emphasis ? "text-right text-lg font-medium" : "text-right font-medium"}>{row.value}</dd>
        </div>
      ))}
    </dl>
  );
}
