"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { IdentityStep } from "@/components/registration/identity-step";
import { ProfileStep } from "@/components/registration/profile-step";
import { Button, buttonVariants } from "@/components/ui/button";
import { KYC_STATUS, type KycRequest } from "@/application/ports/kyc-port";
import { verifyIdentity } from "@/application/registration";
import { openConversation, openWalletFromLink, type ReceiverState } from "@/application/whatsapp";
import { IDENTITY_DOCUMENT, type VerifiedIdentity } from "@/domain/identity";
import { FUND_ANNUAL_FEE_PERCENT } from "@/domain/projection";
import type { RiskAnswers } from "@/domain/risk-profile";
import { getStrategy } from "@/domain/strategy";
import { getDemoServices } from "@/infrastructure/demo-container";
import { panelVariants } from "@/components/panel";
import { cn } from "@/lib/utils";

const ONLY_INE = [IDENTITY_DOCUMENT.INE];

type Step = "identity" | "contract" | "profile" | "authorization" | "done";

type LoadState = { readonly status: "loading" } | { readonly status: "ready"; readonly state: ReceiverState | null };

/** F4 (RF-20): the secure link Doña Mary opens from WhatsApp. */
export function WalletOpeningFlow() {
  const [load, setLoad] = useState<LoadState>({ status: "loading" });
  const [step, setStep] = useState<Step>("identity");
  const [identity, setIdentity] = useState<VerifiedIdentity | null>(null);
  const [riskAnswers, setRiskAnswers] = useState<RiskAnswers>({});
  const [contractAccepted, setContractAccepted] = useState(false);
  const [authorized, setAuthorized] = useState(false);
  const [rejectNextCheck, setRejectNextCheck] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    void openConversation(getDemoServices()).then((state) => {
      if (active) setLoad({ status: "ready", state });
    });
    return () => {
      active = false;
    };
  }, []);

  if (load.status === "loading") {
    return <p className="text-muted-foreground">Abriendo el link seguro…</p>;
  }

  const { state } = load;
  if (!state) {
    return <p className="text-muted-foreground">Este link ya no es válido. Pide uno nuevo por WhatsApp.</p>;
  }

  const { receiver } = state;
  if (receiver.wallet && step !== "done") {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-normal tracking-tight">Tu cartera ya está abierta</h1>
        <Link href="/whatsapp" className={buttonVariants()}>
          Regresar a WhatsApp
        </Link>
      </div>
    );
  }

  const checkIdentity = async (request: KycRequest) => {
    const result = await verifyIdentity(getDemoServices(), request);
    setRejectNextCheck(getDemoServices().settings.rejectNextIdentityCheck);
    if (result.status === KYC_STATUS.APPROVED && result.identity) {
      setIdentity(result.identity);
      setStep("contract");
      return null;
    }
    return result.reason;
  };

  const finish = async () => {
    if (!identity) return;
    setError(null);
    try {
      const next = await openWalletFromLink(getDemoServices(), receiver.phone, {
        identity,
        riskAnswers,
        authorizationConsent: authorized,
      });
      setLoad({ status: "ready", state: next });
      setStep("done");
    } catch {
      setError("No pudimos abrir tu cartera. Responde 4 en WhatsApp para hablar con una persona.");
    }
  };

  return (
    <div className="flex flex-col gap-6">
      <p className="rounded-lg bg-muted p-3 text-sm">🔒 Estás en el sitio oficial de Alcancía.</p>

      {step === "identity" ? (
        <IdentityStep
          documents={ONLY_INE}
          initialName={receiver.name}
          subtitle="Solo necesitas tu INE y una selfie de 3 segundos."
          onSubmit={checkIdentity}
          rejectNextCheck={rejectNextCheck}
          onRejectNextCheckChange={(value) => {
            getDemoServices().settings.rejectNextIdentityCheck = value;
            setRejectNextCheck(value);
          }}
        />
      ) : null}

      {step === "contract" ? (
        <div className="flex flex-col gap-6">
          <h1 className="text-2xl font-normal tracking-tight">Antes de abrir tu cartera</h1>
          <section className="flex flex-col gap-2">
            <h2 className="font-medium">¿Qué es?</h2>
            <p className="text-muted-foreground">
              Un ahorro a tu nombre, en dólares, que se invierte en un fondo a través de un socio regulado. Solo tú
              puedes sacar tu dinero.
            </p>
          </section>
          <section className="flex flex-col gap-2">
            <h2 className="font-medium">¿Cuánto cuesta?</h2>
            <p className="text-muted-foreground">
              Una comisión de {FUND_ANNUAL_FEE_PERCENT} % al año sobre tu saldo: si tienes $1,000.00 USD, son $5.30 USD
              al año. Guardar no tiene costo.
            </p>
          </section>
          <section className="flex flex-col gap-2">
            <h2 className="font-medium">¿Qué riesgos tiene?</h2>
            <p className="text-muted-foreground">
              Lo invertido puede subir o bajar, y puedes tener pérdidas. Como está en dólares, si el peso cambia, su
              valor en pesos también cambia. Tu bolsa de emergencias no se invierte y la puedes sacar sin castigo.
            </p>
          </section>
          <label className={cn(panelVariants({ interactive: true }), "flex items-start gap-3 text-sm")}>
            <input
              type="checkbox"
              className="mt-0.5 size-5 shrink-0 accent-primary"
              checked={contractAccepted}
              onChange={(event) => setContractAccepted(event.target.checked)}
            />
            Leí qué es, cuánto cuesta y sus riesgos, y acepto el contrato.
          </label>
          <Button disabled={!contractAccepted} onClick={() => setStep("profile")}>
            Continuar
          </Button>
        </div>
      ) : null}

      {step === "profile" ? (
        <ProfileStep
          onComplete={(answers) => {
            setRiskAnswers(answers);
            setStep("authorization");
          }}
        />
      ) : null}

      {step === "authorization" ? (
        <div className="flex flex-col gap-6">
          <h1 className="text-2xl font-normal tracking-tight">Guarda desde tu tarjeta</h1>
          <p className="text-muted-foreground">
            Cada vez que respondas “1 · Guardar” en WhatsApp, moveremos de tu tarjeta Spin a tu cartera solo lo que tú
            pidas. No hay cargos automáticos.
          </p>
          <label className={cn(panelVariants({ interactive: true }), "flex items-start gap-3 text-sm")}>
            <input
              type="checkbox"
              className="mt-0.5 size-5 shrink-0 accent-primary"
              checked={authorized}
              onChange={(event) => setAuthorized(event.target.checked)}
            />
            Autorizo a Alcancía a tomar de mi tarjeta Spin, que está a mi nombre, solo los montos que yo pida guardar.
          </label>
          <Button disabled={!authorized} onClick={() => void finish()}>
            Abrir mi cartera
          </Button>
        </div>
      ) : null}

      {step === "done" && receiver.wallet ? (
        <div className="flex flex-col gap-4" role="status">
          <h1 className="text-2xl font-normal tracking-tight">¡Tu cartera está abierta!</h1>
          <p className="text-muted-foreground">
            Tu estrategia es {getStrategy(receiver.wallet.strategyId).name}. Te lo confirmamos por WhatsApp.
          </p>
          <Link href="/whatsapp" className={buttonVariants()}>
            Regresar a WhatsApp
          </Link>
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
