"use client";

import { useState } from "react";
import { MoneyBreakdown } from "@/components/money-breakdown";
import { ProjectionRange } from "@/components/projection-range";
import { Button } from "@/components/ui/button";
import { previewContribution, type Account } from "@/domain/account";
import { pocketBalance } from "@/domain/ledger";
import { addMoney, usd, type Money } from "@/domain/money";
import { POCKET } from "@/domain/pocket";
import { SCHEDULED_SAVING_STATUS, annualSavingAmount } from "@/domain/scheduled-saving";
import { formatMoney } from "@/lib/format";

interface OwnWalletStepProps {
  readonly account: Account;
  readonly amount: Money;
  readonly onConfirm: () => Promise<void>;
  readonly onBack: () => void;
}

/** F2 step 4 (RF-08): money saved in the own wallet, with the range at 65. */
export function OwnWalletStep({ account, amount, onConfirm, onBack }: OwnWalletStepProps) {
  const [isSaving, setIsSaving] = useState(false);
  const allocation = previewContribution(account, amount);
  const saving = account.scheduledSaving;
  const annualContribution =
    saving && saving.status === SCHEDULED_SAVING_STATUS.ACTIVE ? annualSavingAmount(saving) : usd(0);

  const confirm = async () => {
    setIsSaving(true);
    try {
      await onConfirm();
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">Ahorro en tu cartera</h1>
        <p className="text-muted-foreground">Queda a tu nombre, en dólares. Alcancía no cobra por aportar.</p>
      </div>

      <MoneyBreakdown
        rows={[
          { label: "Aportas", value: formatMoney(amount) },
          { label: "Comisión", value: formatMoney(usd(0)) },
          { label: "A emergencias", value: formatMoney(allocation.emergency) },
          { label: "A largo plazo", value: formatMoney(allocation.longTerm), emphasis: true },
        ]}
      />

      <ProjectionRange
        longTermBalance={addMoney(pocketBalance(account.ledger, POCKET.LONG_TERM), allocation.longTerm)}
        annualContribution={annualContribution}
      />

      <div className="flex flex-col gap-2">
        <Button onClick={() => void confirm()} disabled={isSaving}>
          {isSaving ? "Guardando…" : `Guardar ${formatMoney(amount)}`}
        </Button>
        <Button variant="ghost" onClick={onBack} disabled={isSaving}>
          Cambiar destino
        </Button>
      </div>
    </div>
  );
}
