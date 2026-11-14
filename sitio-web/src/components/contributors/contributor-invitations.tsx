"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { CheckCircle2, HeartHandshake } from "lucide-react";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { panelVariants } from "@/components/panel";
import { Button, buttonVariants } from "@/components/ui/button";
import { declareAsContributor, loadFamilyInvitations, type FamilyInvitation } from "@/application/contributors";
import type { Account } from "@/domain/account";
import { CONTRIBUTOR_STATUS, RELATIONSHIP, type Relationship } from "@/domain/contributor";
import { getDemoServices } from "@/infrastructure/demo-container";
import { RELATIONSHIP_LABEL } from "@/lib/labels";
import { cn } from "@/lib/utils";

type LoadState =
  | { readonly status: "loading" }
  | {
      readonly status: "ready";
      readonly account: Account | null;
      readonly invitations: readonly FamilyInvitation[];
    };

const RELATIONSHIPS = Object.values(RELATIONSHIP);

async function loadState(): Promise<LoadState> {
  const [account, invitations] = await Promise.all([
    getDemoServices().accounts.load(),
    loadFamilyInvitations(getDemoServices()),
  ]);
  return { status: "ready", account, invitations };
}

function PendingInvitation({
  invitation,
  holderName,
  onDeclared,
}: {
  readonly invitation: FamilyInvitation;
  readonly holderName: string;
  readonly onDeclared: () => Promise<void>;
}) {
  const [relationship, setRelationship] = useState<Relationship | null>(null);
  const [showError, setShowError] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const firstName = invitation.receiverName.split(" ")[0];

  const accept = async () => {
    if (!relationship) {
      setShowError(true);
      return;
    }
    setIsSaving(true);
    try {
      await declareAsContributor(getDemoServices(), invitation.receiverPhone, relationship);
      await onDeclared();
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="flex flex-col gap-5">
      <p className="flex items-center gap-2 text-sm">
        <CheckCircle2 className="size-4 shrink-0 text-positive" aria-hidden />
        Tu identidad ya está verificada: {holderName}.
      </p>
      <fieldset className="flex flex-col gap-3">
        <legend className="mb-2 text-sm font-medium">¿Qué relación tienes con {firstName}?</legend>
        {RELATIONSHIPS.map((option) => (
          <ChoiceCard
            key={option}
            name={`relationship-${invitation.receiverPhone}`}
            value={option}
            checked={relationship === option}
            onChange={() => {
              setRelationship(option);
              setShowError(false);
            }}
            title={RELATIONSHIP_LABEL[option]}
          />
        ))}
        <FieldError message={showError ? `Elige qué relación tienes con ${firstName}.` : undefined} />
      </fieldset>
      <p className="text-sm text-muted-foreground">
        Como aportante solo podrás depositar. El dinero será de {firstName}: no podrás retirarlo ni ver su saldo.
      </p>
      <Button onClick={() => void accept()} disabled={isSaving}>
        {isSaving ? "Enviando…" : "Aceptar la invitación"}
      </Button>
    </div>
  );
}

/** F10 steps 2 and 4: Juan accepts the invitation, then deposits into his mother's wallet. */
export function ContributorInvitations() {
  const [load, setLoad] = useState<LoadState>({ status: "loading" });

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
    return <p className="text-muted-foreground">Cargando tus invitaciones…</p>;
  }
  if (!load.account) {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-normal tracking-tight">Primero abre tu cuenta</h1>
        <Link href="/registro" className={buttonVariants()}>
          Empezar a ahorrar
        </Link>
      </div>
    );
  }

  const { account, invitations } = load;
  const reload = async () => setLoad(await loadState());

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">Aportar a la cartera de un familiar</h1>
        <p className="text-muted-foreground">
          Tu familiar te invita desde su WhatsApp. Tú aceptas, dices qué relación tienen y ella lo confirma con un
          código.
        </p>
      </div>

      {invitations.length === 0 ? (
        <p className={cn(panelVariants({ tone: "subtle" }), "text-sm")}>
          Todavía no tienes invitaciones. Cuando tu familiar escriba INVITAR en su WhatsApp de Alcancía, aparecerá aquí.
        </p>
      ) : null}

      {invitations.map((invitation) => {
        const firstName = invitation.receiverName.split(" ")[0];
        return (
          <section
            key={invitation.receiverPhone}
            className={cn(panelVariants(), "flex flex-col gap-4")}
            aria-labelledby={`invitation-${invitation.receiverPhone}`}
          >
            <h2 id={`invitation-${invitation.receiverPhone}`} className="flex items-center gap-2 text-lg font-medium">
              <HeartHandshake className="size-5 shrink-0 text-primary" aria-hidden />
              {invitation.status === CONTRIBUTOR_STATUS.ACCEPTED
                ? `Eres aportante de ${invitation.receiverName}`
                : `${invitation.receiverName} te invitó a aportar a su cartera`}
            </h2>

            {invitation.status === CONTRIBUTOR_STATUS.INVITED ? (
              <PendingInvitation invitation={invitation} holderName={account.identity.holderName} onDeclared={reload} />
            ) : null}

            {invitation.status === CONTRIBUTOR_STATUS.DECLARED ? (
              <div className="flex flex-col gap-3" role="status">
                <p className="text-sm">
                  Listo. Le enviamos a {firstName} un código por SMS; cuando lo escriba en su WhatsApp quedarás
                  registrado como aportante.
                </p>
                <Link href="/whatsapp" className={buttonVariants({ variant: "secondary" })}>
                  Ver el WhatsApp de {firstName} (demo)
                </Link>
              </div>
            ) : null}

            {invitation.status === CONTRIBUTOR_STATUS.ACCEPTED ? (
              <div className="flex flex-col gap-3">
                <p className="text-sm text-muted-foreground">
                  Puedes elegir su cartera como destino de un envío. Solo puedes depositar; el dinero es de {firstName}.
                </p>
                <Link href="/enviar" className={buttonVariants()}>
                  Depositar en su cartera
                </Link>
              </div>
            ) : null}
          </section>
        );
      })}
    </div>
  );
}
