import Link from "next/link";
import type { ReactNode } from "react";
import { CHAT_EVENT, CHAT_SENDER, type ChatEvent } from "@/application/whatsapp";
import { PAYMENT_METHOD } from "@/domain/deposit";
import { RECEIVER_ERROR, type ReceiverErrorReason } from "@/domain/receiver";
import { getStrategy } from "@/domain/strategy";
import { formatDateTime, formatMoney, formatRate, groupDigits } from "@/lib/format";
import { PAYOUT_REQUIREMENT } from "@/lib/labels";

const REJECTION_TEXT: Record<ReceiverErrorReason, string> = {
  [RECEIVER_ERROR.INVALID_AMOUNT]: "Escribe un monto mayor a cero.",
  [RECEIVER_ERROR.INSUFFICIENT_BALANCE]: "No tienes saldo suficiente en tu tarjeta para ese monto.",
  [RECEIVER_ERROR.CARD_BLOCKED]: "Tu tarjeta está bloqueada por seguridad. Responde 4 para hablar con una persona.",
  [RECEIVER_ERROR.NO_WALLET]: "Primero abre tu cartera: responde 1.",
  [RECEIVER_ERROR.MISSING_AUTHORIZATION]: "Falta tu autorización para guardar desde tu tarjeta.",
  [RECEIVER_ERROR.BELOW_MINIMUM]: "El mínimo para guardar es $50.00 MXN. Responde 1 para intentarlo de nuevo.",
  [RECEIVER_ERROR.MISSING_STORE_CREDENTIALS]: "Para cobrar se necesita tu tarjeta y tu NIP, o tu código con tu INE.",
  [RECEIVER_ERROR.DEPOSIT_BELOW_MINIMUM]:
    "No se recibió el pago: el mínimo para aportar es $50.00 MXN. Puedes usar los mismos datos.",
};

const MENU_OPTIONS = [
  "1 · Guardar",
  "2 · Ver mi ahorro",
  "3 · Cambiar estrategia (con código)",
  "4 · Hablar con una persona",
  "5 · Pedir datos para aportar",
];

interface ChatMessageProps {
  readonly event: ChatEvent;
  readonly receiverName: string;
  readonly cardBlocked: boolean;
  readonly onReportNotMe: () => void;
}

function NotMeButton({ blocked, onClick }: { readonly blocked: boolean; readonly onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={blocked}
      className="mt-2 min-h-11 w-full rounded-lg border border-current/20 px-3 text-sm font-medium text-sky-700 disabled:opacity-50 dark:text-sky-300"
    >
      {blocked ? "Tarjeta bloqueada" : "¿No fuiste tú?"}
    </button>
  );
}

/** RN-19: every message about money reminds her what Alcancía never asks for. */
function NipReminder() {
  return (
    <p className="mt-2 text-sm">🔒 Alcancía nunca te pedirá tu NIP, tu contraseña ni que deposites a otra persona.</p>
  );
}

function body({ event, receiverName, cardBlocked, onReportNotMe }: ChatMessageProps): ReactNode {
  switch (event.type) {
    case CHAT_EVENT.TRANSFER_NOTICE:
      return (
        <>
          <p>
            ¡Hola, {receiverName.split(" ")[0]}! <strong>{event.senderName ?? "Tu familiar"}</strong> te mandó{" "}
            <strong>{formatMoney(event.amount)}</strong>. Ya puedes cobrarlo.
          </p>
          <p className="mt-2">{PAYOUT_REQUIREMENT[event.payoutMethod]}</p>
          <NipReminder />
        </>
      );
    case CHAT_EVENT.MENU:
      return (
        <>
          <p>¿Qué quieres hacer? Responde con un número:</p>
          <ul className="mt-1">
            {MENU_OPTIONS.map((option) => (
              <li key={option}>{option}</li>
            ))}
          </ul>
          <p className="mt-2 text-sm opacity-80">Por WhatsApp nunca se retira dinero.</p>
          <NipReminder />
        </>
      );
    case CHAT_EVENT.TEXT:
      return <p>{event.text}</p>;
    case CHAT_EVENT.CASH_OUT:
      return (
        <>
          <p>
            Retiraste <strong>{formatMoney(event.amount)}</strong> en {event.place}.
          </p>
          <p className="mt-1 text-sm">{formatDateTime(event.at)}</p>
          <NipReminder />
          <NotMeButton blocked={cardBlocked} onClick={onReportNotMe} />
        </>
      );
    case CHAT_EVENT.CASH_OUT_BLOCKED:
      return (
        <>
          <p>
            ⚠️ Alguien intentó cobrar <strong>{formatMoney(event.amount)}</strong> en {event.place} sin tu tarjeta ni tu
            NIP. <strong>No se entregó dinero</strong> y tu saldo sigue igual.
          </p>
          <p className="mt-1 text-sm">
            Si alguien te pidió tus datos, no le respondas. Responde 4 y te atiende una persona.
          </p>
          <NipReminder />
        </>
      );
    case CHAT_EVENT.AGENT_JOINED:
      return (
        <p>
          Hola, soy {event.agentName}, del equipo de Alcancía. Cuéntame qué pasó. Si alguien te pidió tu NIP o dinero,
          no le respondas ni le deposites: nosotros nunca te lo pediremos.
        </p>
      );
    case CHAT_EVENT.REJECTED:
      return <p>{REJECTION_TEXT[event.reason]}</p>;
    case CHAT_EVENT.CARD_BLOCKED:
      return (
        <p>Bloqueamos tu tarjeta: nadie puede usarla. Una persona de Alcancía te llamará para revisar qué pasó.</p>
      );
    case CHAT_EVENT.WALLET_LINK:
      return (
        <>
          <p>Para abrir tu cartera entra a este link seguro. Solo necesitas tu INE y una selfie:</p>
          <Link href={event.path} className="mt-1 block break-all font-medium text-sky-700 underline dark:text-sky-300">
            {typeof window === "undefined" ? event.path : `${window.location.host}${event.path}`}
          </Link>
          <p className="mt-2 text-sm opacity-80">
            Solo usamos nuestro sitio oficial. Si te llega otro link, no lo abras.
          </p>
        </>
      );
    case CHAT_EVENT.WALLET_OPENED:
      return (
        <p>
          ¡Tu cartera está abierta! Tu estrategia es <strong>{getStrategy(event.strategyId).name}</strong>. Cuando
          quieras guardar algo de tu tarjeta, responde 1.
        </p>
      );
    case CHAT_EVENT.ASK_SAVE_AMOUNT:
      return (
        <p>
          ¿Cuántos pesos quieres guardar? Tienes <strong>{formatMoney(event.available)}</strong> en tu tarjeta. El
          mínimo es $50.00 MXN.
        </p>
      );
    case CHAT_EVENT.SAVED:
      return (
        <>
          <p>
            Guardaste <strong>{formatMoney(event.quote.source)}</strong>, que son{" "}
            <strong>{formatMoney(event.quote.target)}</strong> en tu cartera.
          </p>
          <p className="mt-1 text-sm">
            Tipo de cambio {formatRate(event.quote.appliedRate)} · FIX {formatRate(event.quote.referenceRate)} · Margen{" "}
            {formatMoney(event.quote.margin)}
          </p>
          <p className="mt-1 text-sm">
            Emergencias {formatMoney(event.allocation.emergency)} · Largo plazo {formatMoney(event.allocation.longTerm)}
          </p>
          <p className="mt-1 text-sm">Desde tu tarjeta Spin, por WhatsApp · {formatDateTime(event.at)}</p>
          <NipReminder />
          <NotMeButton blocked={cardBlocked} onClick={onReportNotMe} />
        </>
      );
    case CHAT_EVENT.BALANCE:
      return (
        <>
          <p>
            Tu ahorro: <strong>{formatMoney(event.total)}</strong> (unos {formatMoney(event.inPesos)}).
          </p>
          <p className="mt-1 text-sm">
            Emergencias {formatMoney(event.emergency)} · Largo plazo {formatMoney(event.longTerm)}
          </p>
        </>
      );
    case CHAT_EVENT.NO_WALLET:
      return <p>Todavía no tienes cartera. Responde 1 para abrirla.</p>;
    case CHAT_EVENT.STRATEGY_INFO:
      return event.strategyId ? (
        <p>
          Tu estrategia es <strong>{getStrategy(event.strategyId).name}</strong>. Para cambiarla te pediremos un código
          por SMS; esta opción llega pronto a la demo.
        </p>
      ) : (
        <p>Primero abre tu cartera: responde 1.</p>
      );
    case CHAT_EVENT.HUMAN_REQUESTED:
      return <p>Listo. Una persona de Alcancía te escribirá aquí en unos minutos.</p>;
    case CHAT_EVENT.PAYMENT_DETAILS:
      return (
        <>
          <p>¿Cómo quieres pagar? Responde con un número:</p>
          <ul className="mt-1">
            <li>1 · Efectivo en OXXO</li>
            <li>2 · Transferencia desde tu banco</li>
          </ul>
        </>
      );
    case CHAT_EVENT.PAYMENT_REFERENCE: {
      const isCash = event.method === PAYMENT_METHOD.OXXO_CASH;
      return (
        <>
          <p>
            {isCash ? "Tu código para pagar en caja de OXXO:" : "Tu CLABE personal para transferir desde tu banco:"}
          </p>
          <p className="mt-1 font-mono text-lg font-medium tracking-wide">{groupDigits(event.reference)}</p>
          <p className="mt-1 text-sm">
            {event.thirdPartyFee.cents > 0
              ? `La tienda cobra ${formatMoney(event.thirdPartyFee)} por recibir el pago; Alcancía no cobra nada.`
              : "Sin costo: ni tu banco ni Alcancía cobran por la transferencia."}
          </p>
          <p className="mt-1 text-sm">
            El mínimo es $50.00 MXN. {isCash ? "Sirve cada vez que quieras aportar." : "Es solo tuya y no cambia."}
          </p>
          <NipReminder />
        </>
      );
    }
    case CHAT_EVENT.CONTRIBUTION_RECEIVED:
      return (
        <>
          <p>
            Recibimos tu pago de <strong>{formatMoney(event.quote.amount)}</strong>: son{" "}
            <strong>{formatMoney(event.quote.exchange.target)}</strong> en tu cartera.
          </p>
          <p className="mt-1 text-sm">
            Emergencias {formatMoney(event.allocation.emergency)} · Largo plazo {formatMoney(event.allocation.longTerm)}
          </p>
          <p className="mt-1">
            Tu nuevo saldo: <strong>{formatMoney(event.total)}</strong>
          </p>
          <p className="mt-1 text-sm">
            {event.quote.method === PAYMENT_METHOD.OXXO_CASH ? "Efectivo en OXXO" : "Transferencia"} ·{" "}
            {formatDateTime(event.at)}
          </p>
          <NipReminder />
        </>
      );
    case CHAT_EVENT.NOT_UNDERSTOOD:
      return <p>No entendí tu mensaje.</p>;
  }
}

/** One WhatsApp bubble. */
export function ChatMessage(props: ChatMessageProps) {
  const fromUser = props.event.from === CHAT_SENDER.USER;
  const agentName = props.event.type === CHAT_EVENT.AGENT_JOINED ? props.event.agentName : null;
  return (
    <li className={fromUser ? "flex justify-end" : "flex justify-start"}>
      <div
        className={
          fromUser
            ? "max-w-[85%] rounded-2xl rounded-tr-sm bg-emerald-100 px-3 py-2 text-sm text-emerald-950 dark:bg-emerald-900 dark:text-emerald-50"
            : "max-w-[85%] rounded-2xl rounded-tl-sm bg-white px-3 py-2 text-sm text-zinc-900 shadow-sm dark:bg-zinc-800 dark:text-zinc-50"
        }
      >
        {agentName ? (
          <p className="mb-1 text-xs font-medium text-emerald-700 dark:text-emerald-300">
            {agentName} · Equipo de Alcancía
          </p>
        ) : null}
        {body(props)}
        <p className="mt-1 text-right text-[0.7rem] opacity-60">{formatDateTime(props.event.at, { timeOnly: true })}</p>
      </div>
    </li>
  );
}
