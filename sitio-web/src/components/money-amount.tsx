import type { Money } from "@/domain/money";
import { formatMoney } from "@/lib/format";
import { cn } from "@/lib/utils";

const AMOUNT_PATTERN = /^(.*)\.(\d{2})(?: (\w+))?$/;

/** Large balance with small raised cents; screen readers hear the plain amount once. */
export function MoneyAmount({ amount, className }: { readonly amount: Money; readonly className?: string }) {
  const text = formatMoney(amount);
  const match = AMOUNT_PATTERN.exec(text);
  if (!match) {
    return <span className={className}>{text}</span>;
  }
  const [, whole, cents, currency] = match;

  return (
    <span className={cn("tabular-nums", className)}>
      <span className="sr-only">{text}</span>
      <span aria-hidden>
        {whole}
        <span className="align-super text-[0.55em]">.{cents}</span>
        {currency ? <span className="ml-1.5 text-[0.45em] text-muted-foreground">{currency}</span> : null}
      </span>
    </span>
  );
}
