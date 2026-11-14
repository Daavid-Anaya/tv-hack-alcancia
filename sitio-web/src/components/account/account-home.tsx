"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { MoneyAmount } from "@/components/money-amount";
import { Button, buttonVariants } from "@/components/ui/button";
import { loadFamilyInvitations, type FamilyInvitation } from "@/application/contributors";
import type { Account } from "@/domain/account";
import { CONTRIBUTOR_STATUS, type ContributorStatus } from "@/domain/contributor";
import { pocketBalance, totalBalance } from "@/domain/ledger";
import { POCKET } from "@/domain/pocket";
import { SAVING_DESTINATION, SCHEDULED_SAVING_STATUS, upcomingCharge } from "@/domain/scheduled-saving";
import { getStrategy } from "@/domain/strategy";
import { getDemoServices, resetDemo, settleDueOperations } from "@/infrastructure/demo-container";
import { formatDateTime, formatMoney, maskPhone } from "@/lib/format";
import { FREQUENCY_LABEL, PAYOUT_METHOD_LABEL, RISK_LEVEL_LABEL } from "@/lib/labels";
import { panelVariants } from "@/components/panel";
import { cn } from "@/lib/utils";
import { BellRing, HeartHandshake, PiggyBank, Send } from "lucide-react";
import { PocketSplit } from "@/components/pocket-split";

type LoadState =
  | { readonly status: "loading" }
  | {
      readonly status: "ready";
      readonly account: Account | null;
      readonly invitations: readonly FamilyInvitation[];
    };

/** F10: what each invitation status asks of him, and where to go. */
const INVITATION_TEXT: Record<ContributorStatus, { readonly title: (name: string) => string; readonly link: string }> =
  {
    [CONTRIBUTOR_STATUS.INVITED]: {
      title: (name) => `${name} te invitó a aportar a su cartera`,
      link: "Ver la invitación",
    },
    [CONTRIBUTOR_STATUS.DECLARED]: {
      title: (name) => `Esperando que ${name} confirme con su código`,
      link: "Ver el estado",
    },
    [CONTRIBUTOR_STATUS.ACCEPTED]: {
      title: (name) => `Eres aportante de la cartera de ${name}`,
      link: "Ver cómo aportar",
    },
  };

/** F1 step 7: the account home the user lands on after registering. */
export function AccountHome() {
  const router = useRouter();
  const [state, setState] = useState<LoadState>({ status: "loading" });

  useEffect(() => {
    let active = true;
    // F9 and RN-16: whatever the clock made due is processed before showing the account.
    void settleDueOperations()
      .then(() => Promise.all([getDemoServices().accounts.load(), loadFamilyInvitations(getDemoServices())]))
      .then(([account, invitations]) => {
        if (active) setState({ status: "ready", account, invitations });
      });
    return () => {
      active = false;
    };
  }, []);

  const restart = async () => {
    await resetDemo();
    router.push("/");
  };

  if (state.status === "loading") {
    return <p className="text-muted-foreground">Cargando tu cuenta…</p>;
  }

  const { account } = state;
  if (!account) {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-normal tracking-tight">Todavía no tienes cuenta</h1>
        <p className="text-muted-foreground">Regístrate en unos minutos con tu celular y tu identificación mexicana.</p>
        <Link href="/registro" className={buttonVariants()}>
          Empezar a ahorrar
        </Link>
      </div>
    );
  }

  const strategy = getStrategy(account.strategyId);
  const saving = account.scheduledSaving;
  const upcoming = saving ? upcomingCharge(saving, getDemoServices().clock.now()) : null;

  return (
    <div className="flex flex-col gap-6 lg:gap-8">
      <div className="flex flex-col gap-1">
        <p className="text-sm text-muted-foreground">Tu cuenta · {maskPhone(account.phone)}</p>
        <h1 className="text-2xl font-normal tracking-tight">
          {account.identity.holderName
            ? `¡Hola, ${account.identity.holderName.split(" ")[0]}!`
            : "¡Bienvenido a Alcancía!"}
        </h1>
      </div>

      <div className="grid gap-6 md:grid-cols-2 md:items-start lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-8">
        <div className="flex flex-col gap-6">
          <section className={panelVariants({ tone: "hero", size: "lg" })} aria-labelledby="balance-title">
            <p id="balance-title" className="text-sm text-muted-foreground">
              Saldo total
            </p>
            <p className="text-4xl font-normal tracking-tight lg:text-5xl">
              <MoneyAmount amount={totalBalance(account.ledger)} />
            </p>
            <div className="mt-5">
              <PocketSplit
                emergency={pocketBalance(account.ledger, POCKET.EMERGENCY)}
                longTerm={pocketBalance(account.ledger, POCKET.LONG_TERM)}
              />
            </div>
            <Link
              href="/cartera"
              className="mt-2 inline-flex min-h-11 items-center text-sm font-medium text-primary underline-offset-4 hover:underline"
            >
              Ver mi cartera
            </Link>
          </section>

          <div className="grid grid-cols-2 gap-2">
            <Link href="/enviar" className={buttonVariants({ size: "lg" })}>
              <Send aria-hidden />
              Enviar dinero
            </Link>
            <Link href="/aportar" className={buttonVariants({ size: "lg", variant: "outline" })}>
              <PiggyBank aria-hidden />
              Ahorrar para mí
            </Link>
          </div>

          <section className={panelVariants()}>
            <p className="text-sm text-muted-foreground">
              Tu estrategia · perfil {RISK_LEVEL_LABEL[account.riskProfile.level].toLowerCase()}
            </p>
            <p className="text-lg font-medium">
              {strategy.name} <span className="font-normal text-muted-foreground">· {strategy.subtitle}</span>
            </p>
          </section>

          <section className={panelVariants({ tone: "subtle" })}>
            <p className="text-sm text-muted-foreground">Ahorro programado</p>
            {saving && saving.status !== SCHEDULED_SAVING_STATUS.CANCELLED ? (
              <p className="text-base">
                <strong>{formatMoney(saving.amount)}</strong> {FREQUENCY_LABEL[saving.frequency].toLowerCase()} ·{" "}
                {saving.chargeAccount}
                {saving.destination.kind === SAVING_DESTINATION.FAMILY_WALLET
                  ? ` · para la cartera de ${saving.destination.receiverName}`
                  : ""}
                {saving.status === SCHEDULED_SAVING_STATUS.PAUSED ? " · en pausa" : ""}
              </p>
            ) : (
              <p className="text-base">No activado</p>
            )}
            {upcoming ? (
              <p
                className={cn(
                  "mt-1 text-sm",
                  upcoming.noticeSent ? "flex items-start gap-1.5" : "text-muted-foreground",
                )}
              >
                {upcoming.noticeSent ? <BellRing className="mt-0.5 size-4 shrink-0 text-primary" aria-hidden /> : null}
                <span>
                  {upcoming.noticeSent ? "Aviso: " : "Próximo cargo: "}
                  {formatMoney(upcoming.amount)} el {formatDateTime(upcoming.date)}
                </span>
              </p>
            ) : null}
            <Link
              href="/ahorro-programado"
              className="mt-2 inline-block text-sm font-medium text-primary underline-offset-4 hover:underline"
            >
              {saving && saving.status !== SCHEDULED_SAVING_STATUS.CANCELLED
                ? "Pausar, cambiar o cancelar"
                : "Activar mi ahorro programado"}
            </Link>
          </section>
        </div>

        <div className="flex flex-col gap-6">
          <section className={panelVariants({ tone: "subtle" })}>
            <p className="text-sm text-muted-foreground">A quién le mandas</p>
            {account.recipients.length > 0 ? (
              <ul className="mt-1 flex flex-col gap-1">
                {account.recipients.map((recipient) => (
                  <li key={recipient.id} className="text-base">
                    <strong>{recipient.name}</strong> · {PAYOUT_METHOD_LABEL[recipient.payoutMethod]}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-base">Aún no agregas a nadie</p>
            )}
          </section>

          {state.invitations.map((invitation) => {
            const text = INVITATION_TEXT[invitation.status];
            return (
              <section
                key={invitation.receiverPhone}
                className={panelVariants({
                  tone: invitation.status === CONTRIBUTOR_STATUS.INVITED ? "highlight" : "subtle",
                })}
              >
                <p className="flex items-start gap-2 text-base">
                  <HeartHandshake className="mt-1 size-4 shrink-0 text-primary" aria-hidden />
                  {text.title(invitation.receiverName)}
                </p>
                <Link
                  href="/aportante"
                  className="mt-2 inline-block text-sm font-medium text-primary underline-offset-4 hover:underline"
                >
                  {text.link}
                </Link>
              </section>
            );
          })}

          <section className={panelVariants()}>
            <p className="text-sm text-muted-foreground">Envíos</p>
            {account.remittances.length > 0 ? (
              <ul className="mt-1 flex flex-col gap-2">
                {[...account.remittances].reverse().map((remittance) => (
                  <li key={remittance.id} className="flex items-baseline justify-between gap-3 text-base">
                    <span>
                      <strong>{remittance.recipientName}</strong>
                      <span className="block text-sm text-muted-foreground">
                        {new Date(remittance.sentAt).toLocaleDateString("es-MX", { day: "numeric", month: "short" })} ·{" "}
                        {PAYOUT_METHOD_LABEL[remittance.payoutMethod]}
                      </span>
                    </span>
                    <span className="text-right">
                      {formatMoney(remittance.quote.exchange.target)}
                      <span className="block text-sm text-muted-foreground">{formatMoney(remittance.quote.sent)}</span>
                    </span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-base">Todavía no envías dinero</p>
            )}
            {account.remittances.length > 0 ? (
              <Link href="/whatsapp" className={buttonVariants({ variant: "outline", className: "mt-3 w-full" })}>
                Ver lo que le llega por WhatsApp
              </Link>
            ) : null}
          </section>
        </div>
      </div>

      <Button variant="ghost" className="md:self-center" onClick={() => void restart()}>
        Reiniciar demo
      </Button>
    </div>
  );
}
