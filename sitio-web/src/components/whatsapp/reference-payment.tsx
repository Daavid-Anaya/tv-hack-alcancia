"use client";

import { useState, type FormEvent } from "react";
import { FieldError } from "@/components/field-error";
import { panelVariants } from "@/components/panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { PAYMENT_METHOD, type PaymentMethod } from "@/domain/deposit";
import { mxn, type Money } from "@/domain/money";
import { groupDigits, parseAmountToCents } from "@/lib/format";
import { cn } from "@/lib/utils";

interface ReferencePaymentProps {
  readonly receiverName: string;
  readonly method: PaymentMethod;
  readonly reference: string;
  readonly onPay: (amount: Money) => Promise<void>;
}

/** F6 step 4: simulates paying with the code at the store or transferring to the CLABE from her bank. */
export function ReferencePayment({ receiverName, method, reference, onPay }: ReferencePaymentProps) {
  const [amount, setAmount] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isPaying, setIsPaying] = useState(false);
  const isCash = method === PAYMENT_METHOD.OXXO_CASH;

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const cents = parseAmountToCents(amount);
    if (!cents) {
      setError("Escribe cuántos pesos va a aportar.");
      return;
    }
    setError(null);
    setIsPaying(true);
    try {
      await onPay(mxn(cents));
      setAmount("");
    } finally {
      setIsPaying(false);
    }
  };

  return (
    <section className={cn(panelVariants({ tone: "dashed" }), "flex flex-col gap-4")} aria-labelledby="reference-title">
      <div className="flex flex-col gap-1">
        <h2 id="reference-title" className="text-lg font-medium">
          Simulación: {receiverName} {isCash ? "paga en caja de OXXO" : "transfiere desde su banco"}
        </h2>
        <p className="text-sm text-muted-foreground">
          {isCash ? "Código" : "CLABE"}: <span className="font-mono">{groupDigits(reference)}</span>
        </p>
      </div>

      <form onSubmit={(event) => void submit(event)} className="flex flex-col gap-3" noValidate>
        <div className="flex flex-col gap-2">
          <Label htmlFor="referenceAmount">¿Cuánto aporta? (pesos)</Label>
          <Input
            id="referenceAmount"
            inputMode="decimal"
            placeholder="500"
            value={amount}
            onChange={(event) => setAmount(event.target.value)}
            aria-invalid={Boolean(error)}
            aria-describedby="referenceAmount-error"
          />
        </div>
        <FieldError id="referenceAmount-error" message={error ?? undefined} />
        <Button type="submit" variant="secondary" disabled={isPaying}>
          {isPaying ? "Procesando…" : isCash ? "Pagar en caja" : "Hacer la transferencia"}
        </Button>
      </form>
    </section>
  );
}
