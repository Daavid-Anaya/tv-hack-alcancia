"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { buttonVariants } from "@/components/ui/button";
import type { RecipientInput } from "@/application/registration";
import { addRecipient, confirmSendToOwnWallet, confirmSendToRecipient, quoteSend } from "@/application/send-money";
import type { Account } from "@/domain/account";
import type { Money } from "@/domain/money";
import type { PayoutMethod, Recipient } from "@/domain/recipient";
import type { RemittanceQuote } from "@/domain/remittance";
import { getDemoServices } from "@/infrastructure/demo-container";
import { AmountStep } from "./amount-step";
import { DestinationStep, type DestinationChoice } from "./destination-step";
import { OwnWalletStep } from "./own-wallet-step";
import { RecipientQuoteStep } from "./recipient-quote-step";
import { SendDone, type SendResult } from "./send-done";

type FlowState =
  | { readonly step: "amount" }
  | { readonly step: "destination"; readonly amount: Money; readonly quote: RemittanceQuote }
  | {
      readonly step: "recipient";
      readonly amount: Money;
      readonly quote: RemittanceQuote;
      readonly recipient: Recipient;
    }
  | { readonly step: "own_wallet"; readonly amount: Money; readonly quote: RemittanceQuote }
  | { readonly step: "done"; readonly result: SendResult };

type AccountState = { readonly status: "loading" } | { readonly status: "ready"; readonly account: Account | null };

/** F2: Juan sends money to his mother or to his own wallet. */
export function SendMoneyFlow() {
  const [accountState, setAccountState] = useState<AccountState>({ status: "loading" });
  const [flow, setFlow] = useState<FlowState>({ step: "amount" });
  const [lastAmount, setLastAmount] = useState<Money | null>(null);
  const [error, setError] = useState<string | null>(null);

  const reloadAccount = async () => {
    const account = await getDemoServices().accounts.load();
    setAccountState({ status: "ready", account });
    return account;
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
        <p className="text-muted-foreground">Para enviar necesitas verificar tu identidad. Toma unos minutos.</p>
        <Link href="/registro" className={buttonVariants()}>
          Empezar a ahorrar
        </Link>
      </div>
    );
  }

  const run = async (action: () => Promise<void>) => {
    setError(null);
    try {
      await action();
    } catch {
      setError("No pudimos completar la operación. Inténtalo otra vez o habla con una persona.");
    }
  };

  const submitAmount = (amount: Money) =>
    run(async () => {
      const quote = await quoteSend(getDemoServices(), amount);
      setLastAmount(amount);
      setFlow({ step: "destination", amount, quote });
    });

  const selectDestination = (amount: Money, quote: RemittanceQuote, destination: DestinationChoice) => {
    setFlow(
      destination.kind === "recipient"
        ? { step: "recipient", amount, quote, recipient: destination.recipient }
        : { step: "own_wallet", amount, quote },
    );
  };

  const saveRecipient = async (input: RecipientInput) => {
    const recipient = await addRecipient(getDemoServices(), input);
    await reloadAccount();
    return recipient;
  };

  const sendToRecipient = (recipient: Recipient, quote: RemittanceQuote, payoutMethod: PayoutMethod) =>
    run(async () => {
      const remittance = await confirmSendToRecipient(getDemoServices(), {
        recipientId: recipient.id,
        payoutMethod,
        quote,
      });
      await reloadAccount();
      setFlow({ step: "done", result: { kind: "recipient", remittance } });
    });

  const saveToOwnWallet = (amount: Money) =>
    run(async () => {
      const allocation = await confirmSendToOwnWallet(getDemoServices(), amount);
      await reloadAccount();
      setFlow({ step: "done", result: { kind: "own_wallet", amount, allocation } });
    });

  return (
    <div className="flex flex-col gap-6">
      {flow.step === "amount" ? <AmountStep initialAmount={lastAmount} onSubmit={submitAmount} /> : null}
      {flow.step === "destination" ? (
        <DestinationStep
          amount={flow.amount}
          recipients={account.recipients}
          onSelect={(destination) => selectDestination(flow.amount, flow.quote, destination)}
          onAddRecipient={saveRecipient}
          onBack={() => setFlow({ step: "amount" })}
        />
      ) : null}
      {flow.step === "recipient" ? (
        <RecipientQuoteStep
          recipient={flow.recipient}
          quote={flow.quote}
          onConfirm={(payoutMethod) => sendToRecipient(flow.recipient, flow.quote, payoutMethod)}
          onBack={() => setFlow({ step: "destination", amount: flow.amount, quote: flow.quote })}
        />
      ) : null}
      {flow.step === "own_wallet" ? (
        <OwnWalletStep
          account={account}
          amount={flow.amount}
          onConfirm={() => saveToOwnWallet(flow.amount)}
          onBack={() => setFlow({ step: "destination", amount: flow.amount, quote: flow.quote })}
        />
      ) : null}
      {flow.step === "done" ? (
        <SendDone
          result={flow.result}
          onSendAgain={() => {
            setLastAmount(null);
            setFlow({ step: "amount" });
          }}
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
