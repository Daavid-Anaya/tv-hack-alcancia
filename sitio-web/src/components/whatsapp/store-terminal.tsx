"use client";

import { useState, type FormEvent } from "react";
import { FieldError } from "@/components/field-error";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { mxn, type Money } from "@/domain/money";
import { formatMoney, parseAmountToCents } from "@/lib/format";
import { panelVariants } from "@/components/panel";
import { cn } from "@/lib/utils";

/** Example store for the demo. */
export const DEMO_STORE = "OXXO Centro, Puebla";

interface StoreTerminalProps {
  readonly receiverName: string;
  readonly cardBalance: Money;
  readonly cardBlocked: boolean;
  readonly onCashOut: (amount: Money) => Promise<void>;
}

/** F3 steps 2–3: simulates the store terminal where she says the amount and types her PIN (RN-20). */
export function StoreTerminal({ receiverName, cardBalance, cardBlocked, onCashOut }: StoreTerminalProps) {
  const [amount, setAmount] = useState("");
  const [pin, setPin] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isPaying, setIsPaying] = useState(false);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const cents = parseAmountToCents(amount);
    if (!cents) {
      setError("Escribe cuántos pesos quiere sacar.");
      return;
    }
    if (!/^\d{4}$/.test(pin)) {
      setError("El NIP tiene 4 números.");
      return;
    }
    setError(null);
    setIsPaying(true);
    try {
      await onCashOut(mxn(cents));
      setAmount("");
    } finally {
      // The PIN only lives in the terminal: it is never stored nor sent to WhatsApp.
      setPin("");
      setIsPaying(false);
    }
  };

  return (
    <section className={cn(panelVariants({ tone: "dashed" }), "flex flex-col gap-4")} aria-labelledby="store-title">
      <div className="flex flex-col gap-1">
        <h2 id="store-title" className="text-lg font-medium">
          Simulación: {receiverName} en el OXXO
        </h2>
        <p className="text-sm text-muted-foreground">
          {DEMO_STORE} · Saldo en su tarjeta Spin: <strong>{formatMoney(cardBalance)}</strong>
          {cardBlocked ? " · Tarjeta bloqueada" : ""}
        </p>
      </div>

      <form onSubmit={(event) => void submit(event)} className="flex flex-col gap-3" noValidate>
        <div className="flex flex-col gap-2">
          <Label htmlFor="cashOutAmount">¿Cuánto quiere sacar? (pesos)</Label>
          <Input
            id="cashOutAmount"
            inputMode="decimal"
            placeholder="1000"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
          />
        </div>
        <div className="flex flex-col gap-2">
          <Label htmlFor="pin">NIP en la terminal</Label>
          <Input
            id="pin"
            type="password"
            inputMode="numeric"
            maxLength={4}
            autoComplete="off"
            value={pin}
            onChange={(e) => setPin(e.target.value)}
            className="w-32 font-mono tracking-widest"
          />
          <p className="text-xs text-muted-foreground">
            El NIP solo se escribe en la terminal. Nadie de Alcancía te lo pedirá.
          </p>
        </div>
        <FieldError message={error ?? undefined} />
        <Button type="submit" variant="secondary" disabled={isPaying}>
          {isPaying ? "Procesando…" : "Retirar efectivo"}
        </Button>
      </form>
    </section>
  );
}
