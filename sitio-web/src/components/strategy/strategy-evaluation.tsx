import { CircleCheck, CircleHelp, CircleX, type LucideIcon } from "lucide-react";
import {
  CRITERION_RESULT,
  type CriterionResult,
  type SubPeriod,
  type VerdictCriterion,
} from "@/domain/strategy-results";
import { formatPercent, formatRatio } from "@/lib/format";
import { cn } from "@/lib/utils";

function groupByPricing<T extends { readonly pricingLabel: string }>(rows: readonly T[]): [string, T[]][] {
  const groups = new Map<string, T[]>();
  for (const row of rows) {
    groups.set(row.pricingLabel, [...(groups.get(row.pricingLabel) ?? []), row]);
  }
  return [...groups.entries()];
}

/** The engine labels these rows with its own cost assumptions, shown as delivered. */
function PricingCaption({ label }: { readonly label: string }) {
  return (
    <p className="text-xs text-muted-foreground">
      Supuesto de costos del motor: <span lang="en">{label}</span>
    </p>
  );
}

/** README block 7: in which periods the strategy beat its control on Sharpe and on CAGR. */
export function SubPeriodsTable({ rows }: { readonly rows: readonly SubPeriod[] }) {
  return (
    <div className="flex flex-col gap-5">
      {groupByPricing(rows).map(([pricingLabel, group]) => (
        <div key={pricingLabel} className="flex flex-col gap-2">
          <PricingCaption label={pricingLabel} />
          <div className="overflow-x-auto">
            <table className="w-full min-w-[34rem] text-sm tabular-nums">
              <thead className="text-muted-foreground">
                <tr className="text-right">
                  <th scope="col" className="py-1.5 pr-3 text-left font-normal">
                    Periodo
                  </th>
                  <th scope="col" className="py-1.5 pr-3 font-normal">
                    Sharpe estrategia
                  </th>
                  <th scope="col" className="py-1.5 pr-3 font-normal">
                    Sharpe control
                  </th>
                  <th scope="col" className="py-1.5 pr-3 font-normal">
                    CAGR estrategia
                  </th>
                  <th scope="col" className="py-1.5 pr-3 font-normal">
                    CAGR control
                  </th>
                  <th scope="col" className="py-1.5 text-left font-normal">
                    ¿Le ganó en ambos?
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {group.map((row) => (
                  <tr key={row.period} className="text-right">
                    <th scope="row" className="py-2 pr-3 text-left font-medium">
                      {row.period}
                    </th>
                    <td className="py-2 pr-3">{formatRatio(row.strategySharpe)}</td>
                    <td className="py-2 pr-3">{formatRatio(row.controlSharpe)}</td>
                    <td className="py-2 pr-3">{formatPercent(row.strategyCagr, { signed: true })}</td>
                    <td className="py-2 pr-3">{formatPercent(row.controlCagr, { signed: true })}</td>
                    <td className="py-2 text-left">
                      <ResultMark
                        result={row.beatsControlOnBoth ? CRITERION_RESULT.PASSES : CRITERION_RESULT.FAILS}
                        labels={BEATS_LABEL}
                      />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ))}
    </div>
  );
}

const RESULT_MARK: Record<CriterionResult, { readonly icon: LucideIcon; readonly tone: string }> = {
  [CRITERION_RESULT.PASSES]: { icon: CircleCheck, tone: "text-positive" },
  [CRITERION_RESULT.FAILS]: { icon: CircleX, tone: "text-destructive" },
  [CRITERION_RESULT.NOT_EVIDENCED]: { icon: CircleHelp, tone: "text-muted-foreground" },
};

const BEATS_LABEL: Record<CriterionResult, string> = {
  [CRITERION_RESULT.PASSES]: "Sí",
  [CRITERION_RESULT.FAILS]: "No",
  [CRITERION_RESULT.NOT_EVIDENCED]: "Sin evidencia",
};

const VERDICT_LABEL: Record<CriterionResult, string> = {
  [CRITERION_RESULT.PASSES]: "Cumple",
  [CRITERION_RESULT.FAILS]: "No cumple",
  [CRITERION_RESULT.NOT_EVIDENCED]: "Sin evidencia",
};

/** Icon plus text, so the result never depends on color alone. */
function ResultMark({
  result,
  labels,
}: {
  readonly result: CriterionResult;
  readonly labels: Record<CriterionResult, string>;
}) {
  const { icon: Icon, tone } = RESULT_MARK[result];
  const text = labels[result];
  return (
    <span className="inline-flex items-center gap-1.5 whitespace-nowrap">
      <Icon className={cn("size-4 shrink-0", tone)} aria-hidden />
      {text}
    </span>
  );
}

/** README block 11: each evaluation criterion with ✓, ✗ or "sin evidencia" and its evidence on demand. */
export function VerdictList({ criteria }: { readonly criteria: readonly VerdictCriterion[] }) {
  return (
    <div className="flex flex-col gap-5">
      {groupByPricing(criteria).map(([pricingLabel, group]) => (
        <div key={pricingLabel} className="flex flex-col gap-2">
          <PricingCaption label={pricingLabel} />
          <ul className="flex flex-col divide-y divide-border">
            {group.map((row) => (
              <li key={row.criterion} className="flex flex-col gap-1 py-2.5">
                <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
                  <span lang="en" className="font-medium">
                    {row.criterion}
                  </span>
                  <span className="text-sm">
                    <ResultMark result={row.result} labels={VERDICT_LABEL} />
                  </span>
                </div>
                <details className="text-sm text-muted-foreground">
                  <summary className="cursor-pointer text-primary">Ver evidencia</summary>
                  <p lang="en" className="mt-1 break-words">
                    {row.evidence}
                  </p>
                </details>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}
