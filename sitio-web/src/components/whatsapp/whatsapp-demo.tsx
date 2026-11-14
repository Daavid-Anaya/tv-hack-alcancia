"use client";

import Link from "next/link";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { buttonVariants } from "@/components/ui/button";
import {
  CHAT_EVENT,
  cashOutAtStore,
  openConversation,
  payWithReference,
  reportNotMe,
  sendReply,
  type ChatEvent,
  type ReceiverState,
} from "@/application/whatsapp";
import type { Money } from "@/domain/money";
import { STORE_CREDENTIAL } from "@/domain/receiver";
import { getDemoServices } from "@/infrastructure/demo-container";
import { ChatMessage } from "./chat-message";
import { ReferencePayment } from "./reference-payment";
import { SCAMMER_STORE, ScamSimulation } from "./scam-simulation";
import { DEMO_STORE, StoreTerminal } from "./store-terminal";

const QUICK_REPLIES = ["1", "2", "3", "4", "5"];

type PaymentReferenceEvent = Extract<ChatEvent, { readonly type: typeof CHAT_EVENT.PAYMENT_REFERENCE }>;

/** F6: the latest code or CLABE she asked for, which the payment simulation uses. */
function latestPaymentReference(conversation: readonly ChatEvent[]): PaymentReferenceEvent | null {
  for (let i = conversation.length - 1; i >= 0; i--) {
    const event = conversation[i];
    if (event.type === CHAT_EVENT.PAYMENT_REFERENCE) return event;
  }
  return null;
}

type LoadState = { readonly status: "loading" } | { readonly status: "ready"; readonly state: ReceiverState | null };

/** F3 + F4: Doña Mary's phone with the official Alcancía WhatsApp. */
export function WhatsAppDemo() {
  const [load, setLoad] = useState<LoadState>({ status: "loading" });
  const [draft, setDraft] = useState("");
  const endRef = useRef<HTMLLIElement>(null);

  useEffect(() => {
    let active = true;
    void openConversation(getDemoServices()).then((state) => {
      if (active) setLoad({ status: "ready", state });
    });
    return () => {
      active = false;
    };
  }, []);

  const conversationLength = load.status === "ready" ? (load.state?.conversation.length ?? 0) : 0;
  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [conversationLength]);

  if (load.status === "loading") {
    return <p className="text-muted-foreground">Abriendo WhatsApp…</p>;
  }

  const { state } = load;
  if (!state) {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-normal tracking-tight">Todavía no hay mensajes</h1>
        <p className="text-muted-foreground">
          Primero Juan tiene que registrarse, agregar a su familiar y enviarle dinero.
        </p>
        <Link href="/enviar" className={buttonVariants()}>
          Enviar dinero
        </Link>
      </div>
    );
  }

  const { receiver } = state;
  const update = async (action: Promise<ReceiverState>) => {
    setLoad({ status: "ready", state: await action });
  };
  const reply = (text: string) => {
    if (!text.trim()) return;
    setDraft("");
    void update(sendReply(getDemoServices(), receiver.phone, text));
  };
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    reply(draft);
  };
  const cashOut = (amount: Money) =>
    update(
      cashOutAtStore(getDemoServices(), receiver.phone, {
        amount,
        place: DEMO_STORE,
        credential: STORE_CREDENTIAL.CARD_AND_PIN,
      }),
    );
  const scammerCashOut = (amount: Money) =>
    update(
      cashOutAtStore(getDemoServices(), receiver.phone, {
        amount,
        place: SCAMMER_STORE,
        credential: STORE_CREDENTIAL.CODE_ONLY,
      }),
    );
  const notMe = () => void update(reportNotMe(getDemoServices(), receiver.phone));
  const paymentReference = latestPaymentReference(state.conversation);
  const transferNotice = state.conversation.find((event) => event.type === CHAT_EVENT.TRANSFER_NOTICE);
  const senderName = transferNotice?.type === CHAT_EVENT.TRANSFER_NOTICE ? transferNotice.senderName : null;
  const payWith = (reference: PaymentReferenceEvent) => (amount: Money) =>
    update(payWithReference(getDemoServices(), receiver.phone, { method: reference.method, amount }));

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-1">
        <p className="text-sm text-muted-foreground">Así lo ve en su celular</p>
        <h1 className="text-2xl font-normal tracking-tight md:text-3xl">WhatsApp de {receiver.name}</h1>
      </div>

      <div className="mx-auto grid w-full max-w-md gap-6 md:max-w-2xl lg:max-w-none lg:grid-cols-[minmax(0,26rem)_minmax(0,1fr)] lg:items-start lg:gap-10">
        <section
          className="flex flex-col overflow-hidden rounded-3xl border-4 border-zinc-800 bg-[#efeae2] dark:bg-zinc-900"
          aria-label={`Conversación de WhatsApp de ${receiver.name}`}
        >
          <header className="flex items-center gap-3 bg-emerald-700 px-4 py-3 text-white">
            <span className="flex size-9 items-center justify-center rounded-full bg-white/20 font-medium" aria-hidden>
              A
            </span>
            <span className="flex flex-col">
              <span className="font-medium">Alcancía ✓</span>
              <span className="text-xs opacity-80">Cuenta oficial verificada</span>
            </span>
          </header>

          <ol className="flex h-[28rem] flex-col lg:h-[34rem] gap-2 overflow-y-auto p-3" aria-live="polite">
            {state.conversation.map((event) => (
              <ChatMessage
                key={event.id}
                event={event}
                receiverName={receiver.name}
                cardBlocked={receiver.cardBlocked}
                onReportNotMe={notMe}
              />
            ))}
            <li ref={endRef} aria-hidden />
          </ol>

          <div className="flex gap-2 overflow-x-auto bg-white/60 px-3 py-2 dark:bg-zinc-800/60">
            {QUICK_REPLIES.map((option) => (
              <button
                key={option}
                type="button"
                onClick={() => reply(option)}
                className="min-h-11 min-w-11 rounded-full border border-emerald-700/40 bg-white px-3 text-sm font-medium text-emerald-800 dark:bg-zinc-900 dark:text-emerald-200"
                aria-label={`Responder ${option}`}
              >
                {option}
              </button>
            ))}
          </div>

          <form onSubmit={submit} className="flex gap-2 bg-white p-2 dark:bg-zinc-800">
            <label htmlFor="whatsappDraft" className="sr-only">
              Escribe un mensaje
            </label>
            <input
              id="whatsappDraft"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              placeholder="Escribe un mensaje"
              autoComplete="off"
              className="h-11 min-w-0 flex-1 rounded-full bg-zinc-100 px-4 text-base outline-none focus-visible:ring-3 focus-visible:ring-emerald-600/50 dark:bg-zinc-900"
            />
            <button type="submit" className="h-11 rounded-full bg-emerald-700 px-4 text-sm font-medium text-white">
              Enviar
            </button>
          </form>
        </section>

        <div className="flex flex-col gap-6 lg:sticky lg:top-6">
          {paymentReference ? (
            <ReferencePayment
              key={paymentReference.id}
              receiverName={receiver.name}
              method={paymentReference.method}
              reference={paymentReference.reference}
              onPay={payWith(paymentReference)}
            />
          ) : null}
          <ScamSimulation
            receiverName={receiver.name}
            senderName={senderName}
            onAskForHelp={() => reply("4")}
            onScammerCashOut={scammerCashOut}
          />
          <StoreTerminal
            receiverName={receiver.name}
            cardBalance={receiver.cardBalance}
            cardBlocked={receiver.cardBlocked}
            onCashOut={cashOut}
          />
          <Link href="/cuenta" className={buttonVariants({ variant: "ghost" })}>
            Volver a la cuenta de Juan
          </Link>
        </div>
      </div>
    </div>
  );
}
