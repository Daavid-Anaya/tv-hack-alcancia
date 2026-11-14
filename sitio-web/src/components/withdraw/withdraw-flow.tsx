"use client";

import { CreditCard, Landmark } from "lucide-react";
import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { MoneyBreakdown } from "@/components/money-breakdown";
import { panelVariants } from "@/components/panel";
import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { PendingWithdrawals } from "@/components/withdraw/pending-withdrawals";
import { SelfieButton } from "@/components/withdraw/selfie-button";
import type { OtpChallenge } from "@/application/ports/otp-port";
import { NoAccountError } from "@/application/send-money";
import {
  WITHDRAWAL_CHECK,
  WithdrawalVerificationError,
  confirmWithdrawal,
  loadWithdrawalOptions,
  quoteWithdrawal,
  sendWithdrawalCode,
  type WithdrawalOptions,
  type WithdrawalReceipt,
} from "@/application/withdraw";
import type { ExchangeQuote } from "@/domain/exchange";
import { usd, type Money } from "@/domain/money";
import { InvalidClabeError, clabePayoutAccount, type PayoutAccount } from "@/domain/payout-account";
import { DEFAULT_EMERGENCY_GOAL, POCKET, type Pocket } from "@/domain/pocket";
import { InvalidWithdrawalError, WITHDRAWAL_STATUS } from "@/domain/withdrawal";
import { getDemoServices } from "@/infrastructure/demo-container";
import { formatDateTime, formatMoney, formatRate, maskPhone, parseAmountToCents } from "@/lib/format";
import { POCKET_ICON } from "@/lib/icons";
import { POCKET_LABEL } from "@/lib/labels";
import { cn } from "@/lib/utils";

const NEW_CLABE = "new-clabe";
const SAVED_CARD = "saved-card";
type DestinationChoice = typeof SAVED_CARD | typeof NEW_CLABE;

type FlowState =
  | { readonly step: "pocket" }
  | { readonly step: "amount"; readonly pocket: Pocket }
  | { readonly step: "destination"; readonly pocket: Pocket; readonly amount: Money }
  | {
      readonly step: "review";
      readonly pocket: Pocket;
      readonly amount: Money;
      readonly destination: PayoutAccount;
      readonly quote: ExchangeQuote;
    }
  | {
      readonly step: "verify";
      readonly pocket: Pocket;
      readonly amount: Money;
      readonly destination: PayoutAccount;
      readonly quote: ExchangeQuote;
      readonly challenge: OtpChallenge;
    }
  | { readonly step: "done"; readonly receipt: WithdrawalReceipt };

type LoadState =
  | { readonly status: "loading" }
  | { readonly status: "no-account" }
  | { readonly status: "ready"; readonly options: WithdrawalOptions };

const POCKET_HINT: Record<Pocket, (waitingDays: number) => string> = {
  [POCKET.EMERGENCY]: () => "Sale sin castigo, hoy mismo.",
  [POCKET.LONG_TERM]: (days) => `Es tu ahorro para el retiro: se procesa ${days} días después de pedirlo.`,
};

async function fetchLoadState(): Promise<LoadState> {
  try {
    return { status: "ready", options: await loadWithdrawalOptions(getDemoServices()) };
  } catch (cause) {
    if (cause instanceof NoAccountError) return { status: "no-account" };
    throw cause;
  }
}

/** F8: money leaves only from the web, to an account in the holder's name, with strong verification. */
export function WithdrawFlow() {
  const [load, setLoad] = useState<LoadState>({ status: "loading" });
  const [flow, setFlow] = useState<FlowState>({ step: "pocket" });
  const [pocket, setPocket] = useState<Pocket>(POCKET.EMERGENCY);
  const [amountText, setAmountText] = useState("");
  const [amountError, setAmountError] = useState<string | null>(null);
  const [destinationChoice, setDestinationChoice] = useState<DestinationChoice>(NEW_CLABE);
  const [clabe, setClabe] = useState("");
  const [clabeError, setClabeError] = useState<string | null>(null);
  const [longTermConfirmed, setLongTermConfirmed] = useState(false);
  const [code, setCode] = useState("");
  const [selfieCaptured, setSelfieCaptured] = useState(false);
  const [isWorking, setIsWorking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const reload = async () => setLoad(await fetchLoadState());

  useEffect(() => {
    let active = true;
    // The demo account lives in the browser, so it loads after mount.
    void fetchLoadState().then((next) => {
      if (!active) return;
      setLoad(next);
      if (next.status === "ready" && next.options.savedCard) setDestinationChoice(SAVED_CARD);
    });
    return () => {
      active = false;
    };
  }, []);

  if (load.status === "loading") {
    return <p className="text-muted-foreground">Cargando…</p>;
  }
  if (load.status === "no-account") {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-normal tracking-tight">Primero abre tu cuenta</h1>
        <Link href="/registro" className={buttonVariants()}>
          Empezar a ahorrar
        </Link>
      </div>
    );
  }
  const { options } = load;

  const run = async (action: () => Promise<void>) => {
    setError(null);
    setIsWorking(true);
    try {
      await action();
    } catch (cause) {
      if (cause instanceof WithdrawalVerificationError) {
        setError(
          cause.check === WITHDRAWAL_CHECK.CODE
            ? "El código no es correcto. Revisa el SMS o pide otro."
            : cause.check === WITHDRAWAL_CHECK.SELFIE
              ? "Graba tu selfie para confirmar que eres tú."
              : "Confirma que entiendes que es tu ahorro para el retiro.",
        );
      } else if (cause instanceof InvalidWithdrawalError) {
        setError("Ese monto ya no está disponible. Revisa tu saldo e inténtalo otra vez.");
      } else {
        setError("No pudimos completar la operación. Inténtalo otra vez o habla con una persona.");
      }
    } finally {
      setIsWorking(false);
    }
  };

  const available = (chosen: Pocket) => options.available[chosen];
  const nothingToWithdraw = available(POCKET.EMERGENCY).cents === 0 && available(POCKET.LONG_TERM).cents === 0;

  const submitAmount = (event: FormEvent<HTMLFormElement>, chosen: Pocket) => {
    event.preventDefault();
    const cents = parseAmountToCents(amountText);
    if (cents === null || cents <= 0) {
      setAmountError("Escribe cuánto quieres sacar.");
      return;
    }
    if (cents > available(chosen).cents) {
      setAmountError(`Puedes sacar hasta ${formatMoney(available(chosen))}.`);
      return;
    }
    setAmountError(null);
    setFlow({ step: "destination", pocket: chosen, amount: usd(cents) });
  };

  const chooseDestination = (chosen: Pocket, amount: Money) => {
    let destination: PayoutAccount;
    if (destinationChoice === SAVED_CARD && options.savedCard) {
      destination = options.savedCard;
    } else {
      try {
        destination = clabePayoutAccount(clabe, options.holderName);
      } catch (cause) {
        if (cause instanceof InvalidClabeError) {
          setClabeError("Revisa tu CLABE: son 18 números y el último es de verificación.");
          return;
        }
        throw cause;
      }
    }
    setClabeError(null);
    void run(async () => {
      const quote = await quoteWithdrawal(getDemoServices(), amount);
      setLongTermConfirmed(false);
      setFlow({ step: "review", pocket: chosen, amount, destination, quote });
    });
  };

  const startVerification = (state: Extract<FlowState, { step: "review" }>) =>
    run(async () => {
      const challenge = await sendWithdrawalCode(getDemoServices());
      setCode("");
      setSelfieCaptured(false);
      setFlow({ ...state, step: "verify", challenge });
    });

  const confirm = (state: Extract<FlowState, { step: "verify" }>) =>
    run(async () => {
      const receipt = await confirmWithdrawal(getDemoServices(), {
        pocket: state.pocket,
        amount: state.amount,
        destination: state.destination,
        code,
        selfie: selfieCaptured ? "selfie-demo.jpg" : "",
        longTermConfirmed,
      });
      await reload();
      setFlow({ step: "done", receipt });
    });

  const restart = () => {
    setAmountText("");
    setClabe("");
    setFlow({ step: "pocket" });
  };

  return (
    <div className="flex flex-col gap-6">
      {flow.step === "pocket" ? (
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-2">
            <h1 className="text-2xl font-normal tracking-tight">Sacar dinero</h1>
            <p className="text-muted-foreground">Llega en pesos a una cuenta o tarjeta a tu nombre.</p>
          </div>
          {nothingToWithdraw ? (
            <div className={cn(panelVariants({ tone: "subtle" }), "flex flex-col gap-3")}>
              <p>Todavía no tienes saldo para sacar.</p>
              <Link href="/aportar" className={buttonVariants({ variant: "outline" })}>
                Ahorrar
              </Link>
            </div>
          ) : (
            <>
              <fieldset className="flex flex-col gap-3">
                <legend className="mb-2 text-sm font-medium">¿De qué bolsa?</legend>
                {[POCKET.EMERGENCY, POCKET.LONG_TERM].map((option) => (
                  <ChoiceCard
                    key={option}
                    name="withdrawPocket"
                    value={option}
                    checked={pocket === option}
                    onChange={() => setPocket(option)}
                    disabled={available(option).cents === 0}
                    icon={POCKET_ICON[option]}
                    title={`${POCKET_LABEL[option]} · ${formatMoney(available(option))} disponibles`}
                    hint={POCKET_HINT[option](options.waitingDays)}
                  />
                ))}
              </fieldset>
              <Button
                onClick={() => {
                  setAmountText("");
                  setAmountError(null);
                  setFlow({ step: "amount", pocket });
                }}
                disabled={available(pocket).cents === 0}
              >
                Continuar
              </Button>
            </>
          )}
          <PendingWithdrawals withdrawals={options.pending} onAdvanced={() => void reload()} />
        </div>
      ) : null}

      {flow.step === "amount" ? (
        <form onSubmit={(event) => submitAmount(event, flow.pocket)} className="flex flex-col gap-6" noValidate>
          <div className="flex flex-col gap-2">
            <h1 className="text-2xl font-normal tracking-tight">¿Cuánto quieres sacar?</h1>
            <p className="text-muted-foreground">
              De {POCKET_LABEL[flow.pocket].toLowerCase()}: tienes {formatMoney(available(flow.pocket))} disponibles.
            </p>
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="withdrawAmount">Monto en dólares (USD)</Label>
            <Input
              id="withdrawAmount"
              inputMode="decimal"
              placeholder="100"
              value={amountText}
              onChange={(event) => setAmountText(event.target.value)}
              aria-invalid={Boolean(amountError)}
              aria-describedby="withdrawAmount-error"
            />
            <FieldError id="withdrawAmount-error" message={amountError ?? undefined} />
          </div>
          <Button
            type="button"
            variant="outline"
            onClick={() => {
              setAmountText((available(flow.pocket).cents / 100).toFixed(2));
              setAmountError(null);
            }}
          >
            Todo: {formatMoney(available(flow.pocket))}
          </Button>
          <div className="flex flex-col gap-2">
            <Button type="submit">Continuar</Button>
            <Button type="button" variant="ghost" onClick={() => setFlow({ step: "pocket" })}>
              Cambiar de bolsa
            </Button>
          </div>
        </form>
      ) : null}

      {flow.step === "destination" ? (
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-2">
            <h1 className="text-2xl font-normal tracking-tight">¿A dónde te lo mandamos?</h1>
            <p className="text-muted-foreground">
              Solo puede ir a una cuenta o tarjeta a tu nombre: <strong>{options.holderName}</strong>.
            </p>
          </div>
          <fieldset className="flex flex-col gap-3">
            <legend className="sr-only">Cuenta o tarjeta destino</legend>
            {options.savedCard ? (
              <ChoiceCard
                name="destination"
                value={SAVED_CARD}
                checked={destinationChoice === SAVED_CARD}
                onChange={() => setDestinationChoice(SAVED_CARD)}
                icon={CreditCard}
                title={options.savedCard.label}
                hint="La que ya autorizaste para tu ahorro programado."
              />
            ) : null}
            <ChoiceCard
              name="destination"
              value={NEW_CLABE}
              checked={destinationChoice === NEW_CLABE}
              onChange={() => setDestinationChoice(NEW_CLABE)}
              icon={Landmark}
              title="Una cuenta CLABE a mi nombre"
              hint="Transferencia a tu banco."
            />
          </fieldset>
          {destinationChoice === NEW_CLABE ? (
            <div className="flex flex-col gap-2">
              <Label htmlFor="withdrawClabe">CLABE de 18 números</Label>
              <Input
                id="withdrawClabe"
                inputMode="numeric"
                autoComplete="off"
                maxLength={22}
                placeholder="002 010 077777777771"
                value={clabe}
                onChange={(event) => setClabe(event.target.value)}
                aria-invalid={Boolean(clabeError)}
                aria-describedby="withdrawClabe-hint withdrawClabe-error"
              />
              <p id="withdrawClabe-hint" className="text-sm text-muted-foreground">
                Demo: puedes usar la del ejemplo, 002010077777777771.
              </p>
              <FieldError id="withdrawClabe-error" message={clabeError ?? undefined} />
            </div>
          ) : null}
          <div className="flex flex-col gap-2">
            <Button onClick={() => chooseDestination(flow.pocket, flow.amount)} disabled={isWorking}>
              Ver cuánto recibo
            </Button>
            <Button variant="ghost" onClick={() => setFlow({ step: "amount", pocket: flow.pocket })}>
              Cambiar el monto
            </Button>
          </div>
        </div>
      ) : null}

      {flow.step === "review" ? (
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-2">
            <h1 className="text-2xl font-normal tracking-tight">Revisa antes de confirmar</h1>
            <p className="text-muted-foreground">
              De {POCKET_LABEL[flow.pocket].toLowerCase()} a {flow.destination.label}
            </p>
          </div>
          <MoneyBreakdown
            rows={[
              { label: "Sacas", value: formatMoney(flow.quote.source) },
              { label: "Tipo de cambio aplicado", value: formatRate(flow.quote.appliedRate) },
              { label: "Tipo de cambio de referencia (FIX de Banxico)", value: formatRate(flow.quote.referenceRate) },
              { label: "Margen cambiario", value: formatMoney(flow.quote.margin) },
              {
                label: flow.pocket === POCKET.LONG_TERM ? "Recibirías hoy" : "Recibes",
                value: formatMoney(flow.quote.target),
                emphasis: true,
              },
            ]}
          />
          {flow.pocket === POCKET.LONG_TERM ? (
            <div className={cn(panelVariants({ tone: "highlight" }), "flex flex-col gap-3")}>
              <p className="font-medium">Es tu ahorro para el retiro</p>
              <p className="text-sm">
                Es ahorro voluntario sin beneficio fiscal: puedes sacarlo antes de los 65 sin penalización. Para
                protegerte de decisiones impulsivas, el retiro se procesa {options.waitingDays} días después de que lo
                pides. Hasta entonces tu dinero sigue invertido y los pesos se calculan al tipo de cambio de ese día. No
                es un plan de pensiones con penalización.
              </p>
              <label className={cn(panelVariants({ interactive: true }), "flex items-start gap-3 text-sm")}>
                <input
                  type="checkbox"
                  className="mt-0.5 size-5 shrink-0 accent-primary"
                  checked={longTermConfirmed}
                  onChange={(event) => setLongTermConfirmed(event.target.checked)}
                />
                <span>Entiendo que es mi ahorro para el retiro y aun así quiero sacarlo.</span>
              </label>
            </div>
          ) : null}
          <p className="text-xs text-muted-foreground">Demo: los tipos de cambio son cifras de ejemplo.</p>
          <div className="flex flex-col gap-2">
            <Button
              onClick={() => void startVerification(flow)}
              disabled={isWorking || (flow.pocket === POCKET.LONG_TERM && !longTermConfirmed)}
            >
              Verificar que soy yo
            </Button>
            <Button
              variant="ghost"
              onClick={() => setFlow({ step: "destination", pocket: flow.pocket, amount: flow.amount })}
            >
              Cambiar el destino
            </Button>
          </div>
        </div>
      ) : null}

      {flow.step === "verify" ? (
        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-2">
            <h1 className="text-2xl font-normal tracking-tight">Confirma que eres tú</h1>
            <p className="text-muted-foreground">
              Te mandamos un código por SMS al {maskPhone(flow.challenge.phone)}. Además, graba una selfie corta.
            </p>
          </div>
          {flow.challenge.demoCode ? (
            <p className={cn(panelVariants({ tone: "subtle" }), "text-sm")}>
              Modo demo: el SMS no se envía. Tu código es{" "}
              <strong className="font-mono text-base">{flow.challenge.demoCode}</strong>
            </p>
          ) : null}
          <div className="flex flex-col gap-2">
            <Label htmlFor="withdrawCode">Código de 6 números</Label>
            <Input
              id="withdrawCode"
              inputMode="numeric"
              autoComplete="one-time-code"
              maxLength={6}
              value={code}
              onChange={(event) => setCode(event.target.value)}
            />
          </div>
          <SelfieButton captured={selfieCaptured} onCaptured={() => setSelfieCaptured(true)} />
          <div className="flex flex-col gap-2">
            <Button onClick={() => void confirm(flow)} disabled={isWorking}>
              {isWorking ? "Confirmando…" : `Sacar ${formatMoney(flow.amount)}`}
            </Button>
            <Button variant="ghost" onClick={() => void startVerification({ ...flow, step: "review" })}>
              Mandarme otro código
            </Button>
          </div>
          <p className="text-sm text-muted-foreground">
            Alcancía nunca te pedirá este código por WhatsApp ni por teléfono, y por WhatsApp nunca se saca dinero.
          </p>
        </div>
      ) : null}

      {flow.step === "done" ? (
        <WithdrawalDone
          receipt={flow.receipt}
          pending={options.pending}
          onAdvanced={() => void reload()}
          onRestart={restart}
        />
      ) : null}

      {error ? (
        <p role="alert" className="text-sm text-destructive">
          {error}
        </p>
      ) : null}
    </div>
  );
}

function WithdrawalDone({
  receipt,
  pending,
  onAdvanced,
  onRestart,
}: {
  readonly receipt: WithdrawalReceipt;
  readonly pending: WithdrawalOptions["pending"];
  readonly onAdvanced: () => void;
  readonly onRestart: () => void;
}) {
  const { withdrawal, quote } = receipt;
  const isWaiting = pending.some((item) => item.id === withdrawal.id);
  const wasPending = withdrawal.status === WITHDRAWAL_STATUS.PENDING;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2" role="status">
        <p className="text-4xl" aria-hidden>
          ✓
        </p>
        <h1 className="text-2xl font-normal tracking-tight">
          {!wasPending
            ? "Listo, tu dinero va en camino"
            : isWaiting
              ? "Recibimos tu solicitud"
              : "Tu retiro ya se procesó"}
        </h1>
        <p className="text-muted-foreground">
          {!wasPending
            ? `${formatDateTime(withdrawal.requestedAt)} · ${withdrawal.destination.label}`
            : isWaiting
              ? `Tu dinero sigue invertido hasta que se procesa: ${formatDateTime(withdrawal.availableAt)}`
              : `${formatDateTime(withdrawal.availableAt)} · ${withdrawal.destination.label}`}
        </p>
      </div>
      <MoneyBreakdown
        rows={[
          {
            label: `Sacaste de ${POCKET_LABEL[withdrawal.pocket].toLowerCase()}`,
            value: formatMoney(withdrawal.amount),
          },
          { label: "Tipo de cambio aplicado", value: formatRate(quote.appliedRate) },
          {
            label: wasPending ? "Recibes (al tipo de cambio del día)" : "Recibes",
            value: formatMoney(quote.target),
            emphasis: true,
          },
        ]}
      />
      {receipt.emergencyBelowGoal ? (
        <div className={cn(panelVariants({ tone: "highlight" }), "flex flex-col gap-2 text-sm")}>
          <p className="font-medium">Te recomendamos reponer tu bolsa de emergencias</p>
          <p>
            Quedó bajo su meta de {formatMoney(DEFAULT_EMERGENCY_GOAL)}. Tus siguientes aportaciones vuelven a
            repartirse 30 % a emergencias y 70 % a largo plazo hasta recuperarla.
          </p>
        </div>
      ) : null}
      {isWaiting ? <PendingWithdrawals withdrawals={pending} onAdvanced={onAdvanced} /> : null}
      <div className="flex flex-col gap-2">
        <Link href="/cartera" className={buttonVariants()}>
          Ver mi cartera
        </Link>
        <Button variant="ghost" onClick={onRestart}>
          Sacar más dinero
        </Button>
      </div>
    </div>
  );
}
