"use client";

import { useState } from "react";
import { MoneyBreakdown } from "@/components/money-breakdown";
import { Button } from "@/components/ui/button";
import type { Money } from "@/domain/money";
import { formatMoney } from "@/lib/format";

interface FamilyWalletStepProps {
  readonly receiverName: string;
  readonly amount: Money;
  readonly onConfirm: () => Promise<void>;
  readonly onBack: () => void;
}

/** F10 step 4 (RF-07, RN-05): a registered contributor deposits into the holder's wallet. */
export function FamilyWalletStep({ receiverName, amount, onConfirm, onBack }: FamilyWalletStepProps) {
  const [isSaving, setIsSaving] = useState(false);
  const firstName = receiverName.split(" ")[0];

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
        <h1 className="text-2xl font-normal tracking-tight">Aportar a la cartera de {receiverName}</h1>
        <p className="text-muted-foreground">
          Eres aportante registrado: puedes depositar, pero el dinero será de {firstName}. No podrás retirarlo ni ver su
          saldo.
        </p>
      </div>

      <MoneyBreakdown
        rows={[
          { label: "Depositas", value: formatMoney(amount) },
          { label: "Comisión de Alcancía", value: formatMoney({ ...amount, cents: 0 }) },
          { label: `Llega a la cartera de ${firstName}`, value: formatMoney(amount), emphasis: true },
        ]}
      />
      <p className="text-sm text-muted-foreground">
        Se reparte entre sus bolsas como cualquier aportación, y le avisamos por WhatsApp.
      </p>

      <div className="flex flex-col gap-2">
        <Button onClick={() => void confirm()} disabled={isSaving}>
          {isSaving ? "Depositando…" : `Depositar ${formatMoney(amount)}`}
        </Button>
        <Button variant="ghost" onClick={onBack}>
          Elegir otro destino
        </Button>
      </div>
    </div>
  );
}
