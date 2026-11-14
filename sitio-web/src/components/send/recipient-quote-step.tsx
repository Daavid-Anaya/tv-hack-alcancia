"use client";

import { useState } from "react";
import { ChoiceCard } from "@/components/choice-card";
import { MoneyBreakdown } from "@/components/money-breakdown";
import { Button } from "@/components/ui/button";
import { PAYOUT_METHOD, type PayoutMethod, type Recipient } from "@/domain/recipient";
import type { RemittanceQuote } from "@/domain/remittance";
import { formatMoney, formatRate } from "@/lib/format";
import { PAYOUT_METHOD_HINT, PAYOUT_METHOD_LABEL, PAYOUT_REQUIREMENT } from "@/lib/labels";

const PAYOUT_METHODS = [PAYOUT_METHOD.SPIN_OXXO, PAYOUT_METHOD.FINABIEN, PAYOUT_METHOD.BANK_DEPOSIT];

interface RecipientQuoteStepProps {
  readonly recipient: Recipient;
  readonly quote: RemittanceQuote;
  readonly onConfirm: (payoutMethod: PayoutMethod) => Promise<void>;
  readonly onBack: () => void;
}

/** F2 step 3 (RF-05, RF-06, RN-08, RN-21): payout method and every cost in money before confirming. */
export function RecipientQuoteStep({ recipient, quote, onConfirm, onBack }: RecipientQuoteStepProps) {
  const [payoutMethod, setPayoutMethod] = useState<PayoutMethod>(recipient.payoutMethod);
  const [isSending, setIsSending] = useState(false);

  const confirm = async () => {
    setIsSending(true);
    try {
      await onConfirm(payoutMethod);
    } finally {
      setIsSending(false);
    }
  };

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">Envío a {recipient.name}</h1>
        <p className="text-muted-foreground">Revisa todo antes de confirmar.</p>
      </div>

      <fieldset className="flex flex-col gap-3">
        <legend className="mb-2 text-sm font-medium">¿Dónde va a cobrar?</legend>
        {PAYOUT_METHODS.map((method) => (
          <ChoiceCard
            key={method}
            name="payoutMethod"
            value={method}
            checked={payoutMethod === method}
            onChange={() => setPayoutMethod(method)}
            title={PAYOUT_METHOD_LABEL[method]}
            hint={PAYOUT_METHOD_HINT[method]}
          />
        ))}
      </fieldset>

      <MoneyBreakdown
        rows={[
          { label: "Envías", value: formatMoney(quote.sent) },
          { label: "Comisión del envío", value: formatMoney(quote.fee) },
          { label: "Pagas en total", value: formatMoney(quote.totalCharged) },
          { label: "Tipo de cambio aplicado", value: formatRate(quote.exchange.appliedRate) },
          { label: "Tipo de cambio de referencia (FIX de Banxico)", value: formatRate(quote.exchange.referenceRate) },
          { label: "Margen cambiario", value: formatMoney(quote.exchange.margin) },
          { label: `${recipient.name} recibe`, value: formatMoney(quote.exchange.target), emphasis: true },
        ]}
      />

      <p className="text-sm text-muted-foreground">
        El margen cambiario es la diferencia en pesos entre el tipo de referencia y el aplicado.{" "}
        {PAYOUT_REQUIREMENT[payoutMethod]}
      </p>
      <p className="text-xs text-muted-foreground">Demo: comisión y tipos de cambio son cifras de ejemplo.</p>

      <div className="flex flex-col gap-2">
        <Button onClick={() => void confirm()} disabled={isSending}>
          {isSending ? "Enviando…" : `Enviar ${formatMoney(quote.sent)}`}
        </Button>
        <Button variant="ghost" onClick={onBack} disabled={isSending}>
          Cambiar destino
        </Button>
      </div>
    </div>
  );
}
