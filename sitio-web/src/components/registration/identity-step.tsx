"use client";

import { useEffect, useRef, useState } from "react";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { KycRejectionReason, KycRequest } from "@/application/ports/kyc-port";
import { ACCEPTED_IDENTITY_DOCUMENTS, IDENTITY_DOCUMENT, type IdentityDocument } from "@/domain/identity";
import { IDENTITY_DOCUMENT_LABEL, KYC_REJECTION_MESSAGE } from "@/lib/labels";

const SELFIE_SECONDS = 3;

interface IdentityStepProps {
  /** Resolves to the rejection reason, or null when the identity was approved. */
  readonly onSubmit: (request: KycRequest) => Promise<KycRejectionReason | null>;
  readonly rejectNextCheck: boolean;
  readonly onRejectNextCheckChange: (value: boolean) => void;
  /** F4 accepts only the INE (RF-20 CA2); F1 accepts every Mexican document (RF-01). */
  readonly documents?: readonly IdentityDocument[];
  readonly initialName?: string;
  readonly subtitle?: string;
}

/** F1 step 3 (RF-01, RF-02): Mexican document plus a 3-second selfie, validated by the partner. */
export function IdentityStep({
  onSubmit,
  rejectNextCheck,
  onRejectNextCheckChange,
  documents = ACCEPTED_IDENTITY_DOCUMENTS,
  initialName = "",
  subtitle = "Usa una identificación mexicana. No te pedimos documentos de EE.UU.",
}: IdentityStepProps) {
  const [documentType, setDocumentType] = useState<IdentityDocument>(documents[0] ?? IDENTITY_DOCUMENT.INE);
  const [fullName, setFullName] = useState(initialName);
  const [showNameError, setShowNameError] = useState(false);
  const [documentCaptured, setDocumentCaptured] = useState(false);
  const [selfieCountdown, setSelfieCountdown] = useState<number | null>(null);
  const [selfieCaptured, setSelfieCaptured] = useState(false);
  const [isVerifying, setIsVerifying] = useState(false);
  const [rejection, setRejection] = useState<KycRejectionReason | null>(null);
  const [askedForHelp, setAskedForHelp] = useState(false);
  const timer = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(
    () => () => {
      if (timer.current) clearInterval(timer.current);
    },
    [],
  );

  const recordSelfie = () => {
    let remaining = SELFIE_SECONDS;
    setSelfieCaptured(false);
    setSelfieCountdown(remaining);
    timer.current = setInterval(() => {
      remaining -= 1;
      if (remaining > 0) {
        setSelfieCountdown(remaining);
        return;
      }
      if (timer.current) clearInterval(timer.current);
      timer.current = null;
      setSelfieCountdown(null);
      setSelfieCaptured(true);
    }, 1_000);
  };

  const retry = () => {
    setRejection(null);
    setDocumentCaptured(false);
    setSelfieCaptured(false);
  };

  const verify = async () => {
    if (!fullName.trim()) {
      setShowNameError(true);
      return;
    }
    setIsVerifying(true);
    const reason = await onSubmit({
      documentType,
      fullName,
      documentImage: documentCaptured ? `${documentType}-demo.jpg` : "",
      selfie: selfieCaptured ? "selfie-demo.jpg" : "",
    });
    setIsVerifying(false);
    setRejection(reason);
  };

  if (rejection) {
    return (
      <div className="flex flex-col gap-6">
        <div className="flex flex-col gap-2">
          <h1 className="text-2xl font-normal tracking-tight">No pudimos verificarte</h1>
          <p role="alert" className="text-muted-foreground">
            {KYC_REJECTION_MESSAGE[rejection]}
          </p>
          <p className="text-sm text-muted-foreground">
            Mientras no termines la verificación no podrás enviar ni ahorrar.
          </p>
        </div>
        <div className="flex flex-col gap-2">
          <Button onClick={retry}>Intentar de nuevo</Button>
          <Button variant="outline" onClick={() => setAskedForHelp(true)}>
            Hablar con una persona
          </Button>
        </div>
        {askedForHelp ? (
          <p role="status" className="rounded-lg bg-muted p-3 text-sm">
            Listo. Una persona de Alcancía te escribirá por nuestro WhatsApp oficial en unos minutos.
          </p>
        ) : null}
      </div>
    );
  }

  const isRecording = selfieCountdown !== null;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">Verifica tu identidad</h1>
        <p className="text-muted-foreground">{subtitle}</p>
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="fullName">Nombre completo, como aparece en tu identificación</Label>
        <Input
          id="fullName"
          autoComplete="name"
          value={fullName}
          onChange={(event) => {
            setFullName(event.target.value);
            setShowNameError(false);
          }}
          aria-invalid={showNameError}
          aria-describedby="fullName-error"
        />
        <FieldError id="fullName-error" message={showNameError ? "Escribe tu nombre completo." : undefined} />
      </div>

      <fieldset className="flex flex-col gap-3">
        <legend className="mb-2 text-sm font-medium">¿Qué identificación vas a usar?</legend>
        {documents.map((document) => (
          <ChoiceCard
            key={document}
            name="documentType"
            value={document}
            checked={documentType === document}
            onChange={() => {
              setDocumentType(document);
              setDocumentCaptured(false);
            }}
            title={IDENTITY_DOCUMENT_LABEL[document]}
          />
        ))}
      </fieldset>

      <div className="flex flex-col gap-3">
        <Button variant={documentCaptured ? "secondary" : "outline"} onClick={() => setDocumentCaptured(true)}>
          {documentCaptured
            ? `Foto de ${IDENTITY_DOCUMENT_LABEL[documentType]} lista ✓`
            : `Tomar foto de tu ${IDENTITY_DOCUMENT_LABEL[documentType]}`}
        </Button>
        <Button variant={selfieCaptured ? "secondary" : "outline"} onClick={recordSelfie} disabled={isRecording}>
          {isRecording
            ? `Grabando selfie… ${selfieCountdown}`
            : selfieCaptured
              ? "Selfie lista ✓"
              : `Grabar selfie de ${SELFIE_SECONDS} segundos`}
        </Button>
      </div>

      <label className="flex min-h-11 items-center gap-3 rounded-lg border border-dashed border-border p-3 text-sm text-muted-foreground">
        <input
          type="checkbox"
          className="size-5 accent-primary"
          checked={rejectNextCheck}
          onChange={(event) => onRejectNextCheckChange(event.target.checked)}
        />
        Modo demo: simular que la identificación no se puede leer
      </label>

      <Button onClick={() => void verify()} disabled={!documentCaptured || !selfieCaptured || isVerifying}>
        {isVerifying ? "Verificando…" : "Verificar mi identidad"}
      </Button>
    </div>
  );
}
