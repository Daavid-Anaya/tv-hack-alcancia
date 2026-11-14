"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm, useWatch } from "react-hook-form";
import { z } from "zod";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { ScheduledSavingChoice } from "@/application/registration";
import { usd } from "@/domain/money";
import { DEFAULT_SCHEDULED_SAVING_PROPOSAL, SAVING_FREQUENCY } from "@/domain/scheduled-saving";
import { formatMoney, parseAmountToCents } from "@/lib/format";
import { FREQUENCY_LABEL } from "@/lib/labels";
import { panelVariants } from "@/components/panel";
import { cn } from "@/lib/utils";

const savingSchema = z
  .object({
    enabled: z.boolean(),
    amount: z.string(),
    frequency: z.enum([SAVING_FREQUENCY.WEEKLY, SAVING_FREQUENCY.BIWEEKLY, SAVING_FREQUENCY.MONTHLY]),
    cardLast4: z.string(),
    authorized: z.boolean(),
  })
  .superRefine((values, context) => {
    if (!values.enabled) return;
    const cents = parseAmountToCents(values.amount);
    if (cents === null || cents <= 0) {
      context.addIssue({ code: "custom", path: ["amount"], message: "Escribe un monto en dólares, por ejemplo 25." });
    }
    if (!/^\d{4}$/.test(values.cardLast4)) {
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
        message: "Para activarlo necesitamos tu autorización. Si no lo quieres, desmárcalo arriba.",
      });
    }
  });

type SavingForm = z.infer<typeof savingSchema>;

const FREQUENCIES = [SAVING_FREQUENCY.WEEKLY, SAVING_FREQUENCY.BIWEEKLY, SAVING_FREQUENCY.MONTHLY];

interface SavingStepProps {
  /** Receives null when the user unchecks the proposal. */
  readonly onComplete: (choice: ScheduledSavingChoice | null) => void;
}

/** F1 step 5 (RF-10, RN-01): proposal comes checked, but nothing is charged without express authorization. */
export function SavingStep({ onComplete }: SavingStepProps) {
  const {
    register,
    handleSubmit,
    control,
    formState: { errors },
  } = useForm<SavingForm>({
    resolver: zodResolver(savingSchema),
    defaultValues: {
      enabled: true,
      amount: String(DEFAULT_SCHEDULED_SAVING_PROPOSAL.amount.cents / 100),
      frequency: DEFAULT_SCHEDULED_SAVING_PROPOSAL.frequency,
      cardLast4: "",
      authorized: false,
    },
  });

  const [enabled, amount, frequency, cardLast4] = useWatch({
    control,
    name: ["enabled", "amount", "frequency", "cardLast4"],
  });
  const cents = parseAmountToCents(amount);
  const amountLabel = cents ? formatMoney(usd(cents)) : "el monto elegido";
  const cardLabel = /^\d{4}$/.test(cardLast4) ? `terminación ${cardLast4}` : "que indiques";

  const submit = handleSubmit((values) => {
    if (!values.enabled) {
      onComplete(null);
      return;
    }
    onComplete({
      proposal: { amount: usd(parseAmountToCents(values.amount) ?? 0), frequency: values.frequency },
      expressConsent: values.authorized,
      chargeAccount: `Tarjeta terminación ${values.cardLast4}`,
    });
  });

  return (
    <form onSubmit={submit} className="flex flex-col gap-6" noValidate>
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">Ahorra sin pensarlo</h1>
        <p className="text-muted-foreground">
          Te proponemos un ahorro automático. No se cobra nada hasta que tú lo autorices.
        </p>
      </div>

      <label
        className={cn(panelVariants({ tone: "highlight" }), "flex min-h-11 items-center gap-3 text-base font-medium")}
      >
        <input type="checkbox" className="size-5 accent-primary" {...register("enabled")} />
        Sí, quiero ahorrar automáticamente
      </label>

      {enabled ? (
        <>
          <div className="flex flex-col gap-2">
            <Label htmlFor="amount">¿Cuánto en dólares?</Label>
            <Input
              id="amount"
              inputMode="decimal"
              aria-invalid={Boolean(errors.amount)}
              aria-describedby="amount-error"
              {...register("amount")}
            />
            <FieldError id="amount-error" message={errors.amount?.message} />
          </div>

          <fieldset className="flex flex-col gap-3">
            <legend className="mb-2 text-sm font-medium">¿Cada cuándo?</legend>
            {FREQUENCIES.map((option) => (
              <ChoiceCard key={option} value={option} title={FREQUENCY_LABEL[option]} {...register("frequency")} />
            ))}
          </fieldset>

          <div className="flex flex-col gap-2">
            <Label htmlFor="cardLast4">Últimos 4 números de tu tarjeta de débito</Label>
            <Input
              id="cardLast4"
              inputMode="numeric"
              maxLength={4}
              placeholder="4242"
              aria-invalid={Boolean(errors.cardLast4)}
              aria-describedby="cardLast4-error"
              {...register("cardLast4")}
            />
            <FieldError id="cardLast4-error" message={errors.cardLast4?.message} />
          </div>

          <div className="flex flex-col gap-2">
            <label className={cn(panelVariants({ interactive: true }), "flex items-start gap-3 text-sm")}>
              <input
                type="checkbox"
                className="mt-0.5 size-5 shrink-0 accent-primary"
                aria-invalid={Boolean(errors.authorized)}
                aria-describedby="authorized-error"
                {...register("authorized")}
              />
              <span>
                Autorizo a Alcancía a cargar <strong>{amountLabel}</strong> {FREQUENCY_LABEL[frequency].toLowerCase()} a
                mi tarjeta {cardLabel}, que está a mi nombre. Me avisarán antes de cada cargo y puedo pausarlo o
                cancelarlo cuando quiera.
              </span>
            </label>
            <FieldError id="authorized-error" message={errors.authorized?.message} />
          </div>
        </>
      ) : (
        <p className="text-sm text-muted-foreground">Sin problema. Puedes activarlo después desde tu cuenta.</p>
      )}

      <Button type="submit">Continuar</Button>
    </form>
  );
}
