"use client";

import { Hourglass } from "lucide-react";
import { useState } from "react";
import { IconBadge } from "@/components/icon-badge";
import { panelVariants } from "@/components/panel";
import { Button } from "@/components/ui/button";
import { LONG_TERM_WAITING_DAYS, type Withdrawal } from "@/domain/withdrawal";
import { advanceDemoDays } from "@/infrastructure/demo-container";
import { formatDateTime, formatMoney } from "@/lib/format";
import { POCKET_LABEL } from "@/lib/labels";
import { cn } from "@/lib/utils";

/** RN-16: long-term withdrawals inside their waiting period, with the presenter's shortcut. */
export function PendingWithdrawals({
  withdrawals,
  onAdvanced,
}: {
  readonly withdrawals: readonly Withdrawal[];
  /** Called after the demo clock moved, so the screen can reload. */
  readonly onAdvanced: () => void;
}) {
  const [isAdvancing, setIsAdvancing] = useState(false);
  if (withdrawals.length === 0) return null;

  const advance = async () => {
    setIsAdvancing(true);
    try {
      await advanceDemoDays(LONG_TERM_WAITING_DAYS);
      onAdvanced();
    } finally {
      setIsAdvancing(false);
    }
  };

  return (
    <section className={cn(panelVariants(), "flex flex-col gap-3")} aria-labelledby="pending-title">
      <h2 id="pending-title" className="font-medium">
        Retiros en espera
      </h2>
      <ul className="flex flex-col divide-y divide-border">
        {withdrawals.map((withdrawal) => (
          <li key={withdrawal.id} className="flex items-center gap-3 py-3">
            <IconBadge icon={Hourglass} tone="muted" />
            <span className="flex flex-1 flex-col">
              <span>
                {POCKET_LABEL[withdrawal.pocket]} · {formatMoney(withdrawal.amount)}
              </span>
              <span className="text-sm text-muted-foreground">
                Se procesa el {formatDateTime(withdrawal.availableAt)} · {withdrawal.destination.label}
              </span>
            </span>
          </li>
        ))}
      </ul>
      <p className="text-sm text-muted-foreground">Mientras espera, tu dinero sigue invertido.</p>
      <Button variant="outline" onClick={() => void advance()} disabled={isAdvancing}>
        Modo demo: adelantar {LONG_TERM_WAITING_DAYS} días
      </Button>
    </section>
  );
}
