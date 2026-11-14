import Link from "next/link";
import { MoneyBreakdown } from "@/components/money-breakdown";
import { Button, buttonVariants } from "@/components/ui/button";
import type { Money } from "@/domain/money";
import type { PocketAllocation } from "@/domain/pocket";
import type { Remittance } from "@/domain/remittance";
import { formatMoney } from "@/lib/format";
import { PAYOUT_METHOD_LABEL, PAYOUT_REQUIREMENT } from "@/lib/labels";

export type SendResult =
  | { readonly kind: "recipient"; readonly remittance: Remittance }
  | { readonly kind: "own_wallet"; readonly amount: Money; readonly allocation: PocketAllocation }
  | { readonly kind: "family_wallet"; readonly amount: Money; readonly receiverName: string };

interface SendDoneProps {
  readonly result: SendResult;
  readonly onSendAgain: () => void;
}

/** F2 step 6: the "Listo" screen with the summary. */
export function SendDone({ result, onSendAgain }: SendDoneProps) {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2" role="status">
        <p className="text-4xl" aria-hidden>
          ✓
        </p>
        <h1 className="text-2xl font-normal tracking-tight">¡Listo!</h1>
        {result.kind === "recipient" ? (
          <p className="text-muted-foreground">
            Le avisamos a {result.remittance.recipientName} por WhatsApp que ya puede cobrar.
          </p>
        ) : result.kind === "family_wallet" ? (
          <p className="text-muted-foreground">
            Depositaste {formatMoney(result.amount)} en la cartera de {result.receiverName}. Le avisamos por WhatsApp.
          </p>
        ) : (
          <p className="text-muted-foreground">Tu ahorro ya está en tu cartera.</p>
        )}
      </div>

      {result.kind === "recipient" ? (
        <>
          <MoneyBreakdown
            rows={[
              { label: "Enviaste", value: formatMoney(result.remittance.quote.sent) },
              { label: "Pagaste en total", value: formatMoney(result.remittance.quote.totalCharged) },
              { label: "Cobra en", value: PAYOUT_METHOD_LABEL[result.remittance.payoutMethod] },
              {
                label: `${result.remittance.recipientName} recibe`,
                value: formatMoney(result.remittance.quote.exchange.target),
                emphasis: true,
              },
            ]}
          />
          <p className="text-sm text-muted-foreground">{PAYOUT_REQUIREMENT[result.remittance.payoutMethod]}</p>
        </>
      ) : result.kind === "family_wallet" ? null : (
        <MoneyBreakdown
          rows={[
            { label: "Aportaste", value: formatMoney(result.amount) },
            { label: "A emergencias", value: formatMoney(result.allocation.emergency) },
            { label: "A largo plazo", value: formatMoney(result.allocation.longTerm), emphasis: true },
          ]}
        />
      )}

      <div className="flex flex-col gap-2">
        <Link href="/cuenta" className={buttonVariants()}>
          Ir a mi cuenta
        </Link>
        <Button variant="ghost" onClick={onSendAgain}>
          Hacer otro envío
        </Button>
      </div>
    </div>
  );
}
