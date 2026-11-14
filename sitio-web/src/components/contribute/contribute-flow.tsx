"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { MoneyBreakdown } from "@/components/money-breakdown";
import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  confirmContributionPaid,
  previewContributionSplit,
  quoteContribution,
  requestPaymentInstructions,
} from "@/application/contribute";
import type { PaymentInstructions } from "@/application/ports/payment-gateway-port";
import type { Account } from "@/domain/account";
import { MIN_CONTRIBUTION } from "@/domain/contribution";
import { PAYMENT_METHOD, type DepositQuote, type PaymentMethod } from "@/domain/deposit";
import { pocketBalance, totalBalance } from "@/domain/ledger";
import { mxn, type Money } from "@/domain/money";
import { POCKET, type Pocket, type PocketAllocation } from "@/domain/pocket";
import { getDemoServices } from "@/infrastructure/demo-container";
import { formatDateTime, formatMoney, formatRate, parseAmountToCents } from "@/lib/format";
import { PAYMENT_METHOD_HINT, PAYMENT_METHOD_LABEL, POCKET_LABEL } from "@/lib/labels";
import { panelVariants } from "@/components/panel";
import { cn } from "@/lib/utils";
import { ChartPie } from "lucide-react";
import { PAYMENT_METHOD_ICON, POCKET_ICON } from "@/lib/icons";

const QUICK_AMOUNTS = [mxn(5_000), mxn(10_000), mxn(20_000), mxn(50_000)];
const PAYMENT_METHODS = [PAYMENT_METHOD.OXXO_CASH, PAYMENT_METHOD.TRANSFER, PAYMENT_METHOD.DEBIT_CARD];
const SPLIT = "split";
type PocketChoice = Pocket | typeof SPLIT;

type FlowState =
  | { readonly step: "amount" }
  | { readonly step: "how"; readonly amount: Money }
  | {
      readonly step: "review";
      readonly quote: DepositQuote;
      readonly pocket: Pocket | null;
      readonly split: PocketAllocation;
    }
  | {
      readonly step: "pay";
      readonly quote: DepositQuote;
      readonly pocket: Pocket | null;
      readonly instructions: PaymentInstructions;
    }
  | { readonly step: "done"; readonly quote: DepositQuote; readonly allocation: PocketAllocation; readonly at: string };

type AccountState = { readonly status: "loading" } | { readonly status: "ready"; readonly account: Account | null };

function groupDigits(reference: string): string {
  return reference.replace(/(\d{4})(?=\d)/g, "$1 ");
}

/** F5: Rosa saves from $50 pesos, in cash at OXXO, by transfer or with her card. */
export function ContributeFlow() {
  const [accountState, setAccountState] = useState<AccountState>({ status: "loading" });
  const [flow, setFlow] = useState<FlowState>({ step: "amount" });
  const [amountText, setAmountText] = useState("");
  const [amountError, setAmountError] = useState<string | null>(null);
  const [method, setMethod] = useState<PaymentMethod>(PAYMENT_METHOD.OXXO_CASH);
  const [pocket, setPocket] = useState<PocketChoice>(SPLIT);
  const [cardLast4, setCardLast4] = useState("");
  const [cardError, setCardError] = useState<string | null>(null);
  const [isWorking, setIsWorking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadAccount = async () => {
    const account = await getDemoServices().accounts.load();
    setAccountState({ status: "ready", account });
  };

  useEffect(() => {
    let active = true;
    void getDemoServices()
      .accounts.load()
      .then((account) => {
        if (active) setAccountState({ status: "ready", account });
      });
    return () => {
      active = false;
    };
  }, []);

  if (accountState.status === "loading") {
    return <p className="text-muted-foreground">Cargando…</p>;
  }
  const { account } = accountState;
  if (!account) {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-normal tracking-tight">Primero abre tu cuenta</h1>
        <p className="text-muted-foreground">Para ahorrar necesitas verificar tu identidad. Toma unos minutos.</p>
        <Link href="/registro" className={buttonVariants()}>
          Empezar a ahorrar
        </Link>
      </div>
    );
  }

  const run = async (action: () => Promise<void>) => {
    setError(null);
    setIsWorking(true);
    try {
      await action();
    } catch {
      setError("No pudimos completar la operación. Inténtalo otra vez o habla con una persona.");
    } finally {
      setIsWorking(false);
    }
  };

  const submitAmount = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const cents = parseAmountToCents(amountText);
    if (cents === null || cents < MIN_CONTRIBUTION.cents) {
      setAmountError(`Puedes ahorrar desde ${formatMoney(MIN_CONTRIBUTION)}.`);
      return;
    }
    setAmountError(null);
    setFlow({ step: "how", amount: mxn(cents) });
  };

  const review = (amount: Money) =>
    run(async () => {
      const chosen = pocket === SPLIT ? null : pocket;
      const quote = await quoteContribution(getDemoServices(), amount, method);
      const split = await previewContributionSplit(getDemoServices(), quote.exchange.target, chosen);
      setFlow({ step: "review", quote, pocket: chosen, split });
    });

  const getInstructions = (quote: DepositQuote, chosen: Pocket | null) =>
    run(async () => {
      const instructions = await requestPaymentInstructions(getDemoServices(), quote);
      setFlow({ step: "pay", quote, pocket: chosen, instructions });
    });

  const paymentArrived = (quote: DepositQuote, chosen: Pocket | null) =>
    run(async () => {
      const allocation = await confirmContributionPaid(getDemoServices(), { quote, chosenPocket: chosen });
      await loadAccount();
      setFlow({ step: "done", quote, allocation, at: getDemoServices().clock.now().toISOString() });
    });

  const payByCard = (quote: DepositQuote, chosen: Pocket | null) => {
    if (!/^\d{4}$/.test(cardLast4)) {
      setCardError("Escribe los últimos 4 números de tu tarjeta.");
      return;
    }
    setCardError(null);
    void paymentArrived(quote, chosen);
  };

  return (
    <div className="flex flex-col gap-6">
      {flow.step === "amount" ? (
        <form onSubmit={submitAmount} className="flex flex-col gap-6" noValidate>
          <div className="flex flex-col gap-2">
            <h1 className="text-2xl font-normal tracking-tight">Ahorrar para mí</h1>
            <p className="text-muted-foreground">
              Desde $50 pesos, cuando puedas. ¿Prefieres que sea automático?{" "}
              <Link href="/ahorro-programado" className="font-medium text-primary underline-offset-4 hover:underline">
                Ahorro programado
              </Link>
            </p>
          </div>
          <div className="grid grid-cols-4 gap-2">
            {QUICK_AMOUNTS.map((quick) => (
              <Button
                key={quick.cents}
                type="button"
                variant={parseAmountToCents(amountText) === quick.cents ? "default" : "outline"}
                onClick={() => {
                  setAmountText(String(quick.cents / 100));
                  setAmountError(null);
                }}
              >
                ${quick.cents / 100}
              </Button>
            ))}
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="contributionAmount">Otro monto en pesos (MXN)</Label>
            <Input
              id="contributionAmount"
              inputMode="decimal"
              placeholder="50"
              value={amountText}
              onChange={(event) => setAmountText(event.target.value)}
              aria-invalid={Boolean(amountError)}
              aria-describedby="contributionAmount-error"
            />
            <FieldError id="contributionAmount-error" message={amountError ?? undefined} />
          </div>
          <Button type="submit">Continuar</Button>
        </form>
      ) : null}

      {flow.step === "how" ? (
        <div className="flex flex-col gap-6">
          <h1 className="text-2xl font-normal tracking-tight">Ahorras {formatMoney(flow.amount)}</h1>
          <fieldset className="flex flex-col gap-3">
            <legend className="mb-2 text-sm font-medium">¿Cómo pagas?</legend>
            {PAYMENT_METHODS.map((option) => (
              <ChoiceCard
                key={option}
                name="paymentMethod"
                value={option}
                checked={method === option}
                onChange={() => setMethod(option)}
                title={PAYMENT_METHOD_LABEL[option]}
                hint={PAYMENT_METHOD_HINT[option]}
                icon={PAYMENT_METHOD_ICON[option]}
              />
            ))}
          </fieldset>
          <fieldset className="flex flex-col gap-3">
            <legend className="mb-2 text-sm font-medium">¿A qué bolsa va?</legend>
            <ChoiceCard
              name="pocket"
              value={SPLIT}
              checked={pocket === SPLIT}
              onChange={() => setPocket(SPLIT)}
              title="Que se reparta sola"
              icon={ChartPie}
              hint="30 % a emergencias y 70 % a largo plazo, hasta completar tu meta de emergencias."
            />
            {[POCKET.EMERGENCY, POCKET.LONG_TERM].map((option) => (
              <ChoiceCard
                key={option}
                name="pocket"
                value={option}
                checked={pocket === option}
                onChange={() => setPocket(option)}
                title={`Todo a ${POCKET_LABEL[option].toLowerCase()}`}
                icon={POCKET_ICON[option]}
                hint={
                  option === POCKET.EMERGENCY
                    ? "No se invierte; lo sacas cuando lo necesites."
                    : "Se invierte para tu retiro."
                }
              />
            ))}
          </fieldset>
          <div className="flex flex-col gap-2">
            <Button onClick={() => void review(flow.amount)} disabled={isWorking}>
              Ver costos
            </Button>
            <Button variant="ghost" onClick={() => setFlow({ step: "amount" })}>
              Cambiar el monto
            </Button>
          </div>
        </div>
      ) : null}

      {flow.step === "review" ? (
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-2">
            <h1 className="text-2xl font-normal tracking-tight">Revisa antes de pagar</h1>
            <p className="text-muted-foreground">{PAYMENT_METHOD_LABEL[flow.quote.method]}</p>
          </div>
          <MoneyBreakdown
            rows={[
              { label: "Ahorras", value: formatMoney(flow.quote.amount) },
              ...(flow.quote.thirdPartyFee.cents > 0
                ? [{ label: "Comisión de OXXO (la cobra la tienda)", value: formatMoney(flow.quote.thirdPartyFee) }]
                : []),
              { label: "Comisión de Alcancía", value: formatMoney(mxn(0)) },
              { label: "Pagas en total", value: formatMoney(flow.quote.totalToPay) },
              { label: "Tipo de cambio aplicado", value: formatRate(flow.quote.exchange.appliedRate) },
              {
                label: "Tipo de cambio de referencia (FIX de Banxico)",
                value: formatRate(flow.quote.exchange.referenceRate),
              },
              { label: "Margen cambiario", value: formatMoney(flow.quote.exchange.margin) },
              { label: "Llega a tu cartera", value: formatMoney(flow.quote.exchange.target), emphasis: true },
            ]}
          />
          <p className="text-sm text-muted-foreground">
            Emergencias {formatMoney(flow.split.emergency)} · Largo plazo {formatMoney(flow.split.longTerm)}
          </p>
          <p className="text-xs text-muted-foreground">
            Demo: comisión de OXXO y tipos de cambio son cifras de ejemplo.
          </p>
          <div className="flex flex-col gap-2">
            <Button onClick={() => void getInstructions(flow.quote, flow.pocket)} disabled={isWorking}>
              {flow.quote.method === PAYMENT_METHOD.OXXO_CASH
                ? "Obtener mi código de OXXO"
                : flow.quote.method === PAYMENT_METHOD.TRANSFER
                  ? "Ver mi CLABE"
                  : "Pagar con tarjeta"}
            </Button>
            <Button variant="ghost" onClick={() => setFlow({ step: "how", amount: flow.quote.amount })}>
              Cambiar forma de pago o bolsa
            </Button>
          </div>
        </div>
      ) : null}

      {flow.step === "pay" ? (
        <div className="flex flex-col gap-6">
          {flow.instructions.reference ? (
            <>
              <h1 className="text-2xl font-normal tracking-tight">
                {flow.quote.method === PAYMENT_METHOD.OXXO_CASH ? "Tu código de OXXO" : "Tu CLABE personal"}
              </h1>
              <p className={cn(panelVariants({ tone: "highlight" }), "text-center font-mono text-2xl tracking-wider")}>
                {groupDigits(flow.instructions.reference)}
              </p>
              <p className="text-muted-foreground">
                {flow.quote.method === PAYMENT_METHOD.OXXO_CASH
                  ? `Muéstralo en la caja de cualquier OXXO y paga ${formatMoney(flow.quote.totalToPay)} en efectivo.`
                  : `Transfiere ${formatMoney(flow.quote.totalToPay)} desde la app de tu banco. Esta CLABE es solo tuya.`}
              </p>
              <p className="text-sm text-muted-foreground">
                Alcancía nunca te pedirá que deposites a otra persona ni a otra cuenta.
              </p>
              <Button
                variant="outline"
                onClick={() => void paymentArrived(flow.quote, flow.pocket)}
                disabled={isWorking}
              >
                Modo demo: simular que llegó el pago
              </Button>
            </>
          ) : (
            <>
              <h1 className="text-2xl font-normal tracking-tight">Paga {formatMoney(flow.quote.totalToPay)}</h1>
              <div className="flex flex-col gap-2">
                <Label htmlFor="contributionCard">Últimos 4 números de tu tarjeta de débito</Label>
                <Input
                  id="contributionCard"
                  inputMode="numeric"
                  maxLength={4}
                  value={cardLast4}
                  onChange={(event) => setCardLast4(event.target.value)}
                  aria-invalid={Boolean(cardError)}
                  aria-describedby="contributionCard-error"
                />
                <FieldError id="contributionCard-error" message={cardError ?? undefined} />
              </div>
              <Button onClick={() => payByCard(flow.quote, flow.pocket)} disabled={isWorking}>
                {isWorking ? "Pagando…" : `Pagar ${formatMoney(flow.quote.totalToPay)}`}
              </Button>
            </>
          )}
        </div>
      ) : null}

      {flow.step === "done" ? (
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-2" role="status">
            <p className="text-4xl" aria-hidden>
              ✓
            </p>
            <h1 className="text-2xl font-normal tracking-tight">¡Recibimos tu pago!</h1>
            <p className="text-muted-foreground">
              {formatDateTime(flow.at)} · {PAYMENT_METHOD_LABEL[flow.quote.method]}
            </p>
          </div>
          <MoneyBreakdown
            rows={[
              { label: "Pagaste", value: formatMoney(flow.quote.totalToPay) },
              { label: "A emergencias", value: formatMoney(flow.allocation.emergency) },
              { label: "A largo plazo", value: formatMoney(flow.allocation.longTerm) },
              { label: "Tu saldo ahora", value: formatMoney(totalBalance(account.ledger)), emphasis: true },
            ]}
          />
          <p className="text-sm text-muted-foreground">
            Emergencias {formatMoney(pocketBalance(account.ledger, POCKET.EMERGENCY))} · Largo plazo{" "}
            {formatMoney(pocketBalance(account.ledger, POCKET.LONG_TERM))}
          </p>
          <div className="flex flex-col gap-2">
            <Link href="/cuenta" className={buttonVariants()}>
              Ir a mi cuenta
            </Link>
            <Button
              variant="ghost"
              onClick={() => {
                setAmountText("");
                setCardLast4("");
                setFlow({ step: "amount" });
              }}
            >
              Ahorrar otra vez
            </Button>
          </div>
        </div>
      ) : null}

      {error ? (
        <p role="alert" className="text-sm text-destructive">
          {error}
        </p>
      ) : null}
    </div>
  );
}
