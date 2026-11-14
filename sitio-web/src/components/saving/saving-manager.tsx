"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { BellRing, CalendarClock } from "lucide-react";
import { panelVariants } from "@/components/panel";
import { Button, buttonVariants } from "@/components/ui/button";
import {
  activateSaving,
  cancelSaving,
  changeSaving,
  loadSavingPlan,
  pauseSaving,
  resumeSaving,
  type SavingPlan,
} from "@/application/scheduled-saving";
import { NoAccountError } from "@/application/send-money";
import {
  NOTICE_DAYS_BEFORE_CHARGE,
  SAVING_DESTINATION,
  SCHEDULED_SAVING_STATUS,
  type ScheduledCharge,
  type ScheduledSavingStatus,
} from "@/domain/scheduled-saving";
import { advanceToNextCharge, getDemoServices } from "@/infrastructure/demo-container";
import { formatDateTime, formatMoney } from "@/lib/format";
import { FREQUENCY_LABEL } from "@/lib/labels";
import { cn } from "@/lib/utils";
import { SavingForm, type SavingFormResult } from "./saving-form";

type LoadState =
  | { readonly status: "loading" }
  | { readonly status: "no-account" }
  | { readonly status: "ready"; readonly plan: SavingPlan };

const STATUS_LABEL: Record<ScheduledSavingStatus, string> = {
  [SCHEDULED_SAVING_STATUS.ACTIVE]: "Activo",
  [SCHEDULED_SAVING_STATUS.PAUSED]: "En pausa",
  [SCHEDULED_SAVING_STATUS.CANCELLED]: "Cancelado",
};

const dateFormat = new Intl.DateTimeFormat("es-MX", { weekday: "long", day: "numeric", month: "long" });

function formatChargeDate(iso: string): string {
  return dateFormat.format(new Date(iso));
}

async function loadState(): Promise<LoadState> {
  try {
    return { status: "ready", plan: await loadSavingPlan(getDemoServices()) };
  } catch (cause) {
    if (cause instanceof NoAccountError) return { status: "no-account" };
    throw cause;
  }
}

/** Where one charge went: split in his pockets, or deposited in a family wallet he cannot see (F10 step 4). */
function chargeDestination(charge: ScheduledCharge): string {
  if (charge.familyWallet) return `Depositado en la cartera de ${charge.familyWallet.receiverName}`;
  if (!charge.emergency || !charge.longTerm) return "";
  return `Emergencias ${formatMoney(charge.emergency)} · Largo plazo ${formatMoney(charge.longTerm)}`;
}

function ChargeConfirmation({ charge }: { readonly charge: ScheduledCharge }) {
  return (
    <div className={cn(panelVariants({ tone: "highlight" }), "flex flex-col gap-1 text-sm")} role="status">
      <p className="font-medium">
        Listo: cargamos {formatMoney(charge.amount)} · {formatDateTime(charge.chargedAt)}
      </p>
      <p className="text-muted-foreground">
        {charge.familyWallet
          ? `Lo depositamos en la cartera de ${charge.familyWallet.receiverName}. Le avisamos por WhatsApp.`
          : charge.emergency && charge.longTerm
            ? `${formatMoney(charge.emergency)} fueron a emergencias y ${formatMoney(charge.longTerm)} a largo plazo.`
            : null}
      </p>
    </div>
  );
}

/** F9 "Aportar y ahorro programado": see, pause, change, cancel or activate the recurring saving. */
export function SavingManager() {
  const [load, setLoad] = useState<LoadState>({ status: "loading" });
  const [isEditing, setIsEditing] = useState(false);
  const [isWorking, setIsWorking] = useState(false);
  const [newCharge, setNewCharge] = useState<ScheduledCharge | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const reload = useCallback(async () => {
    setLoad(await loadState());
  }, []);

  useEffect(() => {
    let active = true;
    void loadState().then((next) => {
      if (active) setLoad(next);
    });
    return () => {
      active = false;
    };
  }, []);

  if (load.status === "loading") {
    return <p className="text-muted-foreground">Cargando tu ahorro programado…</p>;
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

  const { plan } = load;
  const { saving, upcoming } = plan;
  const isLive = saving !== null && saving.status !== SCHEDULED_SAVING_STATUS.CANCELLED;

  const act = async (action: () => Promise<unknown>, done: string | null = null) => {
    setIsWorking(true);
    setNewCharge(null);
    try {
      await action();
      setMessage(done);
      await reload();
    } finally {
      setIsWorking(false);
    }
  };

  const submitForm = (result: SavingFormResult) =>
    act(
      async () => {
        if (isLive && saving) {
          await changeSaving(getDemoServices(), result.proposal, result.expressConsent, result.destination);
        } else {
          await activateSaving(getDemoServices(), {
            proposal: result.proposal,
            chargeAccount: result.chargeAccount ?? "",
            expressConsent: result.expressConsent,
            destination: result.destination,
          });
        }
        setIsEditing(false);
      },
      isLive ? "Guardamos el cambio con tu nueva autorización." : "Tu ahorro programado quedó activado.",
    );

  const jumpToNextCharge = (nextChargeAt: string) =>
    act(async () => {
      const before = saving?.charges.length ?? 0;
      await advanceToNextCharge(nextChargeAt);
      const after = await loadSavingPlan(getDemoServices());
      setNewCharge(after.saving?.charges[before] ?? null);
    });

  if (!isLive || isEditing) {
    return (
      <div className="flex flex-col gap-6">
        <div className="flex flex-col gap-2">
          <h1 className="text-2xl font-normal tracking-tight">
            {isEditing ? "Cambia tu ahorro programado" : "Ahorra sin pensarlo"}
          </h1>
          <p className="text-muted-foreground">
            {isEditing
              ? "El próximo cargo mantiene su fecha. Como cambia lo que se cobra, necesitamos tu autorización de nuevo."
              : "Te proponemos un ahorro automático. No se cobra nada hasta que tú lo autorices."}
          </p>
          {saving?.status === SCHEDULED_SAVING_STATUS.CANCELLED && !isEditing ? (
            <p className="text-sm text-muted-foreground">
              Tu ahorro anterior está cancelado; puedes activar uno nuevo.
            </p>
          ) : null}
        </div>
        <SavingForm
          initial={isEditing && saving ? { amount: saving.amount, frequency: saving.frequency } : plan.proposal}
          existingCard={isEditing && saving ? saving.chargeAccount : null}
          familyWallets={plan.familyWallets}
          initialDestination={isEditing && saving ? saving.destination : undefined}
          submitLabel={isEditing ? "Guardar el cambio" : "Activar mi ahorro programado"}
          onSubmit={(result) => void submitForm(result)}
          onCancel={isEditing ? () => setIsEditing(false) : undefined}
          isWorking={isWorking}
        />
        {message ? (
          <p role="status" className="text-sm text-muted-foreground">
            {message}
          </p>
        ) : null}
        <ChargeHistory charges={saving?.charges ?? []} />
      </div>
    );
  }

  const isPaused = saving.status === SCHEDULED_SAVING_STATUS.PAUSED;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-1">
        <p className="text-sm text-muted-foreground">Aportar y ahorro programado</p>
        <h1 className="text-2xl font-normal tracking-tight">Tu ahorro programado</h1>
      </div>

      <section className={cn(panelVariants({ tone: "hero" }), "flex flex-col gap-3")} aria-labelledby="saving-title">
        <div className="flex items-start justify-between gap-3">
          <h2 id="saving-title" className="flex flex-col text-3xl font-medium tabular-nums">
            {formatMoney(saving.amount)}
            <span className="text-base font-normal text-muted-foreground">{FREQUENCY_LABEL[saving.frequency]}</span>
          </h2>
          <span
            className={cn(
              "shrink-0 rounded-full px-2.5 py-0.5 text-xs font-medium",
              isPaused ? "border border-border bg-muted text-foreground" : "bg-positive/12 text-positive",
            )}
          >
            {STATUS_LABEL[saving.status]}
          </span>
        </div>
        <p className="text-sm text-muted-foreground">
          De tu {saving.chargeAccount.toLowerCase()}, a nombre de {plan.holderName}. Lo autorizaste el{" "}
          {formatDateTime(saving.authorizedAt)}
        </p>
        {saving.destination.kind === SAVING_DESTINATION.FAMILY_WALLET ? (
          <p className="text-sm">
            Va a la <strong>cartera de {saving.destination.receiverName}</strong>. Tú solo depositas: el dinero queda en
            su cartera y no ves su saldo.
          </p>
        ) : null}
        {upcoming ? (
          <p className="flex items-center gap-2 text-sm">
            <CalendarClock className="size-4 shrink-0 text-muted-foreground" aria-hidden />
            Próximo cargo: <strong>{formatChargeDate(upcoming.date)}</strong>
          </p>
        ) : (
          <p className="text-sm">En pausa: no se cobra nada hasta que lo reanudes.</p>
        )}
      </section>

      {upcoming?.noticeSent ? (
        <div className={cn(panelVariants({ tone: "highlight" }), "flex flex-col gap-3")} role="status">
          <p className="flex items-start gap-2 text-sm">
            <BellRing className="mt-0.5 size-4 shrink-0 text-primary" aria-hidden />
            <span>
              <strong>Aviso:</strong> el {formatChargeDate(upcoming.date)} cargaremos {formatMoney(upcoming.amount)} a
              tu {saving.chargeAccount.toLowerCase()}. Si no te conviene, puedes pausarlo.
            </span>
          </p>
        </div>
      ) : upcoming ? (
        <p className="text-sm text-muted-foreground">
          Te avisaremos {NOTICE_DAYS_BEFORE_CHARGE} días antes de cada cargo, con el monto y la fecha.
        </p>
      ) : null}

      {newCharge ? <ChargeConfirmation charge={newCharge} /> : null}
      {message ? (
        <p role="status" className="text-sm text-muted-foreground">
          {message}
        </p>
      ) : null}

      <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
        {isPaused ? (
          <Button
            onClick={() => void act(() => resumeSaving(getDemoServices()), "Reanudamos tu ahorro.")}
            disabled={isWorking}
          >
            Reanudar
          </Button>
        ) : (
          <Button
            onClick={() => void act(() => pauseSaving(getDemoServices()), "Pausamos tu ahorro. No se cobra nada.")}
            disabled={isWorking}
          >
            Pausar
          </Button>
        )}
        <Button variant="secondary" onClick={() => setIsEditing(true)} disabled={isWorking}>
          Cambiar
        </Button>
        <Button
          variant="ghost"
          className="text-destructive hover:text-destructive"
          onClick={() =>
            void act(() => cancelSaving(getDemoServices()), "Cancelamos tu ahorro programado. Ya no se cobrará nada.")
          }
          disabled={isWorking}
        >
          Cancelar
        </Button>
      </div>

      {upcoming ? (
        <Button variant="outline" onClick={() => void jumpToNextCharge(upcoming.date)} disabled={isWorking}>
          Modo demo: adelantar al próximo cargo
        </Button>
      ) : null}

      <ChargeHistory charges={saving.charges} />
    </div>
  );
}

function ChargeHistory({ charges }: { readonly charges: readonly ScheduledCharge[] }) {
  if (charges.length === 0) return null;
  return (
    <section className="flex flex-col gap-2" aria-labelledby="charges-title">
      <h2 id="charges-title" className="font-medium">
        Cargos realizados
      </h2>
      <ul className="flex flex-col divide-y divide-border text-sm">
        {[...charges].reverse().map((charge) => (
          <li key={charge.id} className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-0.5 py-2">
            <span>{formatDateTime(charge.chargedAt)}</span>
            <span className="font-medium tabular-nums">{formatMoney(charge.amount)}</span>
            <span className="basis-full text-muted-foreground">{chargeDestination(charge)}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
