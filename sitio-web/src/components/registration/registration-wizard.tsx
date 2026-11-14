"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { KYC_STATUS, type KycRequest } from "@/application/ports/kyc-port";
import {
  completeRegistration,
  confirmPhoneCode,
  requestPhoneCode,
  verifyIdentity,
  type RecipientInput,
  type ScheduledSavingChoice,
} from "@/application/registration";
import type { VerifiedIdentity } from "@/domain/identity";
import type { RiskAnswers } from "@/domain/risk-profile";
import { getDemoServices } from "@/infrastructure/demo-container";
import { CodeStep } from "./code-step";
import { IdentityStep } from "./identity-step";
import { PhoneStep } from "./phone-step";
import { ProfileStep } from "./profile-step";
import { RecipientStep } from "./recipient-step";
import { SavingStep } from "./saving-step";

const STEP = {
  PHONE: "phone",
  CODE: "code",
  IDENTITY: "identity",
  PROFILE: "profile",
  SAVING: "saving",
  RECIPIENT: "recipient",
} as const;

type Step = (typeof STEP)[keyof typeof STEP];

const STEP_ORDER: readonly Step[] = [STEP.PHONE, STEP.CODE, STEP.IDENTITY, STEP.PROFILE, STEP.SAVING, STEP.RECIPIENT];

/** F1: Juan's registration on the website. */
export function RegistrationWizard() {
  const router = useRouter();
  const [step, setStep] = useState<Step>(STEP.PHONE);
  const [phone, setPhone] = useState("");
  const [demoCode, setDemoCode] = useState<string | null>(null);
  const [identity, setIdentity] = useState<VerifiedIdentity | null>(null);
  const [riskAnswers, setRiskAnswers] = useState<RiskAnswers>({});
  const [scheduledSaving, setScheduledSaving] = useState<ScheduledSavingChoice | null>(null);
  const [rejectNextCheck, setRejectNextCheck] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sendCode = async (targetPhone: string) => {
    const challenge = await requestPhoneCode(getDemoServices(), targetPhone);
    setPhone(targetPhone);
    setDemoCode(challenge.demoCode);
    setStep(STEP.CODE);
  };

  const confirmCode = async (code: string) => {
    const isValid = await confirmPhoneCode(getDemoServices(), phone, code);
    if (isValid) setStep(STEP.IDENTITY);
    return isValid;
  };

  const updateRejectNextCheck = (value: boolean) => {
    getDemoServices().settings.rejectNextIdentityCheck = value;
    setRejectNextCheck(value);
  };

  const checkIdentity = async (request: KycRequest) => {
    const result = await verifyIdentity(getDemoServices(), request);
    setRejectNextCheck(getDemoServices().settings.rejectNextIdentityCheck);
    if (result.status === KYC_STATUS.APPROVED && result.identity) {
      setIdentity(result.identity);
      setStep(STEP.PROFILE);
      return null;
    }
    return result.reason;
  };

  const finish = async (recipient: RecipientInput | null) => {
    setError(null);
    try {
      await completeRegistration(getDemoServices(), { phone, identity, riskAnswers, scheduledSaving, recipient });
      router.push("/cuenta");
    } catch {
      setError("No pudimos abrir tu cuenta. Revisa tus datos o habla con una persona.");
    }
  };

  const stepNumber = STEP_ORDER.indexOf(step) + 1;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <p className="text-sm text-muted-foreground">
          Paso {stepNumber} de {STEP_ORDER.length}
        </p>
        <div
          className="h-2 overflow-hidden rounded-full bg-muted"
          role="progressbar"
          aria-valuemin={1}
          aria-valuemax={STEP_ORDER.length}
          aria-valuenow={stepNumber}
          aria-label="Avance del registro"
        >
          <div className="h-full rounded-full bg-primary transition-all" style={{ width: `${(stepNumber / STEP_ORDER.length) * 100}%` }} />
        </div>
      </div>

      {step === STEP.PHONE ? <PhoneStep onSubmit={sendCode} /> : null}
      {step === STEP.CODE ? (
        <CodeStep
          phone={phone}
          demoCode={demoCode}
          onSubmit={confirmCode}
          onResend={() => sendCode(phone)}
          onChangePhone={() => setStep(STEP.PHONE)}
        />
      ) : null}
      {step === STEP.IDENTITY ? (
        <IdentityStep
          onSubmit={checkIdentity}
          rejectNextCheck={rejectNextCheck}
          onRejectNextCheckChange={updateRejectNextCheck}
        />
      ) : null}
      {step === STEP.PROFILE ? (
        <ProfileStep
          onComplete={(answers) => {
            setRiskAnswers(answers);
            setStep(STEP.SAVING);
          }}
        />
      ) : null}
      {step === STEP.SAVING ? (
        <SavingStep
          onComplete={(choice) => {
            setScheduledSaving(choice);
            setStep(STEP.RECIPIENT);
          }}
        />
      ) : null}
      {step === STEP.RECIPIENT ? <RecipientStep onSubmit={finish} /> : null}

      {error ? (
        <p role="alert" className="text-sm text-destructive">
          {error}
        </p>
      ) : null}
    </div>
  );
}
