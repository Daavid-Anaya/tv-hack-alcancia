"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm, useWatch } from "react-hook-form";
import { z } from "zod";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { panelVariants } from "@/components/panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { usd } from "@/domain/money";
import {
  OWN_WALLET_DESTINATION,
  SAVING_DESTINATION,
  SAVING_FREQUENCY,
  type FamilyWalletRef,
  type SavingDestination,
  type ScheduledSavingProposal,
} from "@/domain/scheduled-saving";
import { formatMoney, parseAmountToCents } from "@/lib/format";
import { FREQUENCY_LABEL, savingDestinationLabel } from "@/lib/labels";
import { cn } from "@/lib/utils";

const FREQUENCIES = [SAVING_FREQUENCY.WEEKLY, SAVING_FREQUENCY.BIWEEKLY, SAVING_FREQUENCY.MONTHLY] as const;

/** The radio value of the own wallet; a family wallet uses her phone. */
const OWN_WALLET_VALUE = "own";

function destinationValue(destination: SavingDestination): string {
  return destination.kind === SAVING_DESTINATION.FAMILY_WALLET ? destination.receiverPhone : OWN_WALLET_VALUE;
}

function destinationFor(value: string, familyWallets: readonly FamilyWalletRef[]): SavingDestination {
  const family = familyWallets.find((wallet) => wallet.receiverPhone === value);
  return family ? { kind: SAVING_DESTINATION.FAMILY_WALLET, ...family } : OWN_WALLET_DESTINATION;
}

function schema(asksForCard: boolean) {
  return z
    .object({
      amount: z.string(),
      frequency: z.enum(FREQUENCIES),
      cardLast4: z.string(),
      destination: z.string(),
      authorized: z.boolean(),
    })
    .superRefine((values, context) => {
      const cents = parseAmountToCents(values.amount);
      if (cents === null || cents <= 0) {
        context.addIssue({ code: "custom", path: ["amount"], message: "Escribe un monto en dólares, por ejemplo 25." });
      }
      if (asksForCard && !/^\d{4}$/.test(values.cardLast4)) {
        context.addIssue({
          code: "custom",
          path: ["cardLast4"],
          message: "Escribe los últimos 4 números de tu tarjeta.",
        });
      }
      if (!values.authorized) {
        context.addIssue({
          code: "custom",
          path: ["authorized"],
          message: "Sin tu autorización no podemos hacer el cargo.",
        });
      }
    });
}

type SavingFormValues = z.infer<ReturnType<typeof schema>>;

export interface SavingFormResult {
  readonly proposal: ScheduledSavingProposal;
  /** Only when the form asks for the card (activation). */
  readonly chargeAccount: string | null;
  readonly expressConsent: boolean;
  /** F10 step 4: his own wallet or a family wallet that accepted him. */
  readonly destination: SavingDestination;
}

/**
 * F9 steps 1 to 3 and 6: a proposal already filled in, the card in the holder's name and the express
 * authorization (RF-10, RN-01). Changing an active saving reuses it without asking for the card again.
 */
export function SavingForm({
  initial,
  existingCard,
  familyWallets = [],
  initialDestination = OWN_WALLET_DESTINATION,
  submitLabel,
  onSubmit,
  onCancel,
  isWorking = false,
}: {
  readonly initial: ScheduledSavingProposal;
  /** The card already authorized; when present the form does not ask for one. */
  readonly existingCard: string | null;
  /** F10 step 4: family wallets that accepted him; when there are none the form does not ask. */
  readonly familyWallets?: readonly FamilyWalletRef[];
  readonly initialDestination?: SavingDestination;
  readonly submitLabel: string;
  readonly onSubmit: (result: SavingFormResult) => void;
  readonly onCancel?: () => void;
  readonly isWorking?: boolean;
}) {
  const asksForCard = existingCard === null;
  const {
    register,
    handleSubmit,
    control,
    formState: { errors },
  } = useForm<SavingFormValues>({
    resolver: zodResolver(schema(asksForCard)),
    defaultValues: {
      amount: String(initial.amount.cents / 100),
      frequency: initial.frequency,
      cardLast4: "",
      destination: destinationValue(initialDestination),
      authorized: false,
    },
  });

  const [amount, frequency, cardLast4, destinationChoice] = useWatch({
    control,
    name: ["amount", "frequency", "cardLast4", "destination"],
  });
  const destination = destinationFor(destinationChoice, familyWallets);
  const cents = parseAmountToCents(amount);
  const amountLabel = cents ? formatMoney(usd(cents)) : "el monto elegido";
  const cardLabel = existingCard
    ? existingCard.toLowerCase()
    : /^\d{4}$/.test(cardLast4)
      ? `tarjeta terminación ${cardLast4}`
      : "tarjeta que indiques";

  const submit = handleSubmit((values) =>
    onSubmit({
      proposal: { amount: usd(parseAmountToCents(values.amount) ?? 0), frequency: values.frequency },
      chargeAccount: asksForCard ? `Tarjeta terminación ${values.cardLast4}` : null,
      expressConsent: values.authorized,
      destination: destinationFor(values.destination, familyWallets),
    }),
  );

  return (
    <form onSubmit={submit} className="flex flex-col gap-6" noValidate>
      <div className="flex flex-col gap-2">
        <Label htmlFor="savingAmount">¿Cuánto en dólares?</Label>
        <Input
          id="savingAmount"
          inputMode="decimal"
          aria-invalid={Boolean(errors.amount)}
          aria-describedby="savingAmount-error"
          {...register("amount")}
        />
        <FieldError id="savingAmount-error" message={errors.amount?.message} />
      </div>

      <fieldset className="flex flex-col gap-3">
        <legend className="mb-2 text-sm font-medium">¿Cada cuándo?</legend>
        {FREQUENCIES.map((option) => (
          <ChoiceCard key={option} value={option} title={FREQUENCY_LABEL[option]} {...register("frequency")} />
        ))}
      </fieldset>

      {familyWallets.length > 0 ? (
        <fieldset className="flex flex-col gap-3">
          <legend className="mb-2 text-sm font-medium">¿A qué cartera va?</legend>
          <ChoiceCard
            value={OWN_WALLET_VALUE}
            title="Mi cartera"
            hint="Suma a tu propio ahorro para el retiro."
            {...register("destination")}
          />
          {familyWallets.map((wallet) => (
            <ChoiceCard
              key={wallet.receiverPhone}
              value={wallet.receiverPhone}
              title={savingDestinationLabel({ kind: SAVING_DESTINATION.FAMILY_WALLET, ...wallet })}
              hint="Solo depositas: el dinero queda en su cartera y no ves su saldo."
              {...register("destination")}
            />
          ))}
        </fieldset>
      ) : null}

      {asksForCard ? (
        <div className="flex flex-col gap-2">
          <Label htmlFor="savingCard">Últimos 4 números de tu tarjeta de débito</Label>
          <Input
            id="savingCard"
            inputMode="numeric"
            maxLength={4}
            placeholder="4242"
            aria-invalid={Boolean(errors.cardLast4)}
            aria-describedby="savingCard-error"
            {...register("cardLast4")}
          />
          <FieldError id="savingCard-error" message={errors.cardLast4?.message} />
        </div>
      ) : null}

      <div className="flex flex-col gap-2">
        <label className={cn(panelVariants({ interactive: true }), "flex items-start gap-3 text-sm")}>
          <input
            type="checkbox"
            className="mt-0.5 size-5 shrink-0 accent-primary"
            aria-invalid={Boolean(errors.authorized)}
            aria-describedby="savingAuthorized-error"
            {...register("authorized")}
          />
          <span>
            Autorizo a Alcancía a cargar <strong>{amountLabel}</strong> {FREQUENCY_LABEL[frequency].toLowerCase()} a mi{" "}
            {cardLabel}, que está a mi nombre
            {destination.kind === SAVING_DESTINATION.FAMILY_WALLET
              ? `, para depositarlo en la cartera de ${destination.receiverName}`
              : ""}
            . Me avisarán antes de cada cargo y puedo pausarlo o cancelarlo cuando quiera.
          </span>
        </label>
        <FieldError id="savingAuthorized-error" message={errors.authorized?.message} />
      </div>

      <div className="flex flex-col gap-2">
        <Button type="submit" disabled={isWorking}>
          {submitLabel}
        </Button>
        {onCancel ? (
          <Button type="button" variant="ghost" onClick={onCancel}>
            Dejarlo como está
          </Button>
        ) : null}
      </div>
    </form>
  );
}
