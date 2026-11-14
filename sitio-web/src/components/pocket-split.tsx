import type { Money } from "@/domain/money";
import { POCKET } from "@/domain/pocket";
import { formatMoney } from "@/lib/format";
import { POCKET_ICON } from "@/lib/icons";
import { POCKET_LABEL } from "@/lib/labels";
import { cn } from "@/lib/utils";

/** How the balance is split between the two pockets; the legend repeats it in words and money. */
export function PocketSplit({ emergency, longTerm }: { readonly emergency: Money; readonly longTerm: Money }) {
  const total = emergency.cents + longTerm.cents;
  const emergencyShare = total > 0 ? Math.round((emergency.cents / total) * 100) : 0;
  const pockets = [
    { id: POCKET.EMERGENCY, amount: emergency, share: emergencyShare, swatch: "bg-chart-2" },
    { id: POCKET.LONG_TERM, amount: longTerm, share: total > 0 ? 100 - emergencyShare : 0, swatch: "bg-chart-1" },
  ];

  return (
    <div className="flex flex-col gap-3">
      <div className="flex h-2.5 overflow-hidden rounded-full bg-muted" aria-hidden>
        {pockets.map((pocket) =>
          pocket.share > 0 ? (
            <div key={pocket.id} className={pocket.swatch} style={{ width: `${pocket.share}%` }} />
          ) : null,
        )}
      </div>
      <ul className="grid grid-cols-2 gap-3 text-sm">
        {pockets.map((pocket) => {
          const Icon = POCKET_ICON[pocket.id];
          return (
            <li key={pocket.id} className="flex items-start gap-2">
              <span className={cn("mt-1.5 size-2.5 shrink-0 rounded-full", pocket.swatch)} aria-hidden />
              <span className="flex flex-col">
                <span className="flex items-center gap-1.5 text-muted-foreground">
                  <Icon className="size-3.5" aria-hidden strokeWidth={1.75} />
                  {POCKET_LABEL[pocket.id]}
                </span>
                <span className="tabular-nums">
                  <span className="font-medium">{formatMoney(pocket.amount)}</span>
                  <span className="text-muted-foreground"> · {pocket.share} %</span>
                </span>
              </span>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
