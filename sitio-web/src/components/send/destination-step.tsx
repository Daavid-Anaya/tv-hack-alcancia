"use client";

import { useState } from "react";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { RecipientStep } from "@/components/registration/recipient-step";
import { Button } from "@/components/ui/button";
import type { RecipientInput } from "@/application/registration";
import type { Money } from "@/domain/money";
import type { Recipient } from "@/domain/recipient";
import { formatMoney } from "@/lib/format";
import { PAYOUT_METHOD_LABEL } from "@/lib/labels";
import { User, Wallet } from "lucide-react";

const OWN_WALLET = "own-wallet";

export type DestinationChoice =
  { readonly kind: "recipient"; readonly recipient: Recipient } | { readonly kind: "own_wallet" };

interface DestinationStepProps {
  readonly amount: Money;
  readonly recipients: readonly Recipient[];
  readonly onSelect: (destination: DestinationChoice) => void;
  readonly onAddRecipient: (recipient: RecipientInput) => Promise<Recipient>;
  readonly onBack: () => void;
}

/** F2 step 2 (RF-07): one destination per operation, never split. */
export function DestinationStep({ amount, recipients, onSelect, onAddRecipient, onBack }: DestinationStepProps) {
  const [selected, setSelected] = useState<string | null>(recipients[0]?.id ?? null);
  const [isAdding, setIsAdding] = useState(false);
  const [showError, setShowError] = useState(false);

  if (isAdding) {
    return (
      <div className="flex flex-col gap-4">
        <RecipientStep
          submitLabel="Guardar"
          pendingLabel="Guardando…"
          skipLabel="Cancelar"
          onSubmit={async (recipient) => {
            if (recipient) {
              const added = await onAddRecipient(recipient);
              setSelected(added.id);
              setShowError(false);
            }
            setIsAdding(false);
          }}
        />
      </div>
    );
  }

  const confirm = () => {
    if (selected === OWN_WALLET) {
      onSelect({ kind: "own_wallet" });
      return;
    }
    const recipient = recipients.find((candidate) => candidate.id === selected);
    if (!recipient) {
      setShowError(true);
      return;
    }
    onSelect({ kind: "recipient", recipient });
  };

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">¿A dónde van los {formatMoney(amount)}?</h1>
        <p className="text-muted-foreground">Elige un solo destino para este envío.</p>
      </div>

      <fieldset className="flex flex-col gap-3">
        <legend className="mb-2 text-sm font-medium">Destino</legend>
        {recipients.map((recipient) => (
          <ChoiceCard
            key={recipient.id}
            name="destination"
            value={recipient.id}
            checked={selected === recipient.id}
            onChange={() => setSelected(recipient.id)}
            title={recipient.name}
            icon={User}
            hint={`Cobra con ${PAYOUT_METHOD_LABEL[recipient.payoutMethod]}`}
          />
        ))}
        <ChoiceCard
          name="destination"
          value={OWN_WALLET}
          checked={selected === OWN_WALLET}
          onChange={() => setSelected(OWN_WALLET)}
          title="Mi cartera de ahorro"
          icon={Wallet}
          hint="Se guarda a tu nombre, en dólares y sin comisión."
        />
        <FieldError message={showError ? "Elige a dónde va el dinero." : undefined} />
      </fieldset>

      <Button type="button" variant="outline" onClick={() => setIsAdding(true)}>
        Agregar a un familiar
      </Button>

      <div className="flex flex-col gap-2">
        <Button onClick={confirm}>Continuar</Button>
        <Button variant="ghost" onClick={onBack}>
          Cambiar el monto
        </Button>
      </div>
    </div>
  );
}
