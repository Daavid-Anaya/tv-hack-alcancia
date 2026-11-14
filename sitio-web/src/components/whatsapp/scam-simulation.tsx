"use client";

import { useState } from "react";
import { ShieldAlert } from "lucide-react";
import { panelVariants } from "@/components/panel";
import { Button } from "@/components/ui/button";
import { mxn, type Money } from "@/domain/money";
import { cn } from "@/lib/utils";

/** Example place where the scammer tries to cash out in the demo. */
export const SCAMMER_STORE = "OXXO Reforma, CDMX";

/** Example unknown number the scammer writes from. */
const SCAMMER_PHONE = "+52 55 3172 0948";

const SCAMMER_ATTEMPT = mxn(300_000);

interface ScamSimulationProps {
  readonly receiverName: string;
  /** Who the scammer pretends to be: the family member who sends her money. */
  readonly senderName: string | null;
  readonly onAskForHelp: () => void;
  readonly onScammerCashOut: (amount: Money) => Promise<void>;
}

/** F11: someone pretends to be her son and asks for her PIN or money; the verified chat and RN-20 protect her. */
export function ScamSimulation({ receiverName, senderName, onAskForHelp, onScammerCashOut }: ScamSimulationProps) {
  const [isShown, setIsShown] = useState(false);
  const [isTrying, setIsTrying] = useState(false);
  const firstName = receiverName.split(" ")[0];
  const impersonated = senderName?.split(" ")[0] ?? null;

  const tryCashOut = async () => {
    setIsTrying(true);
    try {
      await onScammerCashOut(SCAMMER_ATTEMPT);
    } finally {
      setIsTrying(false);
    }
  };

  return (
    <section className={cn(panelVariants({ tone: "dashed" }), "flex flex-col gap-4")} aria-labelledby="scam-title">
      <div className="flex flex-col gap-1">
        <h2 id="scam-title" className="flex items-center gap-2 text-lg font-medium">
          <ShieldAlert className="size-5 shrink-0 text-destructive" aria-hidden />
          Simulación: intento de fraude
        </h2>
        <p className="text-sm text-muted-foreground">
          Alguien le escribe a {firstName} desde otro número
          {impersonated ? `, haciéndose pasar por ${impersonated}` : ""}.
        </p>
      </div>

      {isShown ? (
        <>
          <figure className="flex flex-col gap-2 rounded-2xl bg-zinc-100 p-3 text-sm dark:bg-zinc-800">
            <figcaption className="text-xs text-muted-foreground">
              {SCAMMER_PHONE} · Número desconocido, sin verificar
            </figcaption>
            <blockquote className="max-w-[90%] rounded-2xl rounded-tl-sm bg-white px-3 py-2 text-zinc-900 shadow-sm dark:bg-zinc-900 dark:text-zinc-50">
              {impersonated ? `Mamá, soy ${impersonated}.` : "Hola, soy tu familiar."} Cambié de número. Me urge: pásame
              el NIP de tu tarjeta y tu código para cobrarlo yo, o deposítame $3,000 a esta cuenta.
            </blockquote>
          </figure>
          <p className="text-sm">
            No es el WhatsApp verificado de Alcancía, y pide justo lo que Alcancía nunca pide: el NIP o que deposite a
            otra persona.
          </p>
          <div className="flex flex-col gap-2">
            <Button onClick={onAskForHelp}>Pedir ayuda con la opción 4</Button>
            <p className="mt-2 text-sm text-muted-foreground">
              ¿Y si el estafador consigue su código y va a un OXXO, sin su tarjeta ni su NIP?
            </p>
            <Button variant="secondary" onClick={() => void tryCashOut()} disabled={isTrying}>
              {isTrying ? "Procesando…" : "Cobrar solo con el código"}
            </Button>
          </div>
        </>
      ) : (
        <Button variant="secondary" onClick={() => setIsShown(true)}>
          Simular el mensaje del estafador
        </Button>
      )}
    </section>
  );
}
