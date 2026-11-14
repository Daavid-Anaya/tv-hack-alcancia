"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { RecipientInput } from "@/application/registration";
import { COUNTRY_CODE, normalizePhone } from "@/domain/phone";
import { PAYOUT_METHOD } from "@/domain/recipient";
import { PAYOUT_METHOD_HINT, PAYOUT_METHOD_LABEL } from "@/lib/labels";
import { PAYOUT_METHOD_ICON } from "@/lib/icons";

const recipientSchema = z.object({
  name: z.string().trim().min(1, { error: "Escribe su nombre." }),
  nationalNumber: z
    .string()
    .refine((value) => value.replace(/\D/g, "").length === 10, { error: "Escribe su celular de 10 dígitos." }),
  payoutMethod: z.enum([PAYOUT_METHOD.SPIN_OXXO, PAYOUT_METHOD.FINABIEN, PAYOUT_METHOD.BANK_DEPOSIT], {
    error: "Elige cómo va a cobrar.",
  }),
});

type RecipientForm = z.infer<typeof recipientSchema>;

const PAYOUT_METHODS = [PAYOUT_METHOD.SPIN_OXXO, PAYOUT_METHOD.FINABIEN, PAYOUT_METHOD.BANK_DEPOSIT];

interface RecipientStepProps {
  /** Receives null when the user decides to add the recipient later. */
  readonly onSubmit: (recipient: RecipientInput | null) => Promise<void>;
  /** Copy defaults to the registration step (F1); the send flow reuses the form (F2). */
  readonly submitLabel?: string;
  readonly pendingLabel?: string;
  readonly skipLabel?: string;
}

/** F1 step 6 (RF-03, RF-06): the family member in Mexico who will receive the money. */
export function RecipientStep({
  onSubmit,
  submitLabel = "Guardar y terminar",
  pendingLabel = "Abriendo tu cuenta…",
  skipLabel = "Lo agrego después",
}: RecipientStepProps) {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RecipientForm>({
    resolver: zodResolver(recipientSchema),
    defaultValues: { name: "", nationalNumber: "", payoutMethod: PAYOUT_METHOD.SPIN_OXXO },
  });

  const submit = handleSubmit((values) =>
    onSubmit({
      name: values.name,
      phone: normalizePhone(COUNTRY_CODE.MX, values.nationalNumber),
      payoutMethod: values.payoutMethod,
    }),
  );

  return (
    <form onSubmit={submit} className="flex flex-col gap-6" noValidate>
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">¿A quién le mandas dinero?</h1>
        <p className="text-muted-foreground">Agrega a tu familiar en México. Le avisaremos por WhatsApp cada envío.</p>
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="name">Nombre completo</Label>
        <Input
          id="name"
          autoComplete="off"
          placeholder="María López"
          aria-invalid={Boolean(errors.name)}
          aria-describedby="name-error"
          {...register("name")}
        />
        <FieldError id="name-error" message={errors.name?.message} />
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="recipientPhone">Su celular en México (+52)</Label>
        <Input
          id="recipientPhone"
          type="tel"
          inputMode="numeric"
          placeholder="222 123 4567"
          aria-invalid={Boolean(errors.nationalNumber)}
          aria-describedby="recipientPhone-error"
          {...register("nationalNumber")}
        />
        <FieldError id="recipientPhone-error" message={errors.nationalNumber?.message} />
      </div>

      <fieldset className="flex flex-col gap-3">
        <legend className="mb-2 text-sm font-medium">¿Cómo va a cobrar?</legend>
        {PAYOUT_METHODS.map((method) => (
          <ChoiceCard
            key={method}
            value={method}
            title={PAYOUT_METHOD_LABEL[method]}
            hint={PAYOUT_METHOD_HINT[method]}
            icon={PAYOUT_METHOD_ICON[method]}
            {...register("payoutMethod")}
          />
        ))}
        <FieldError message={errors.payoutMethod?.message} />
      </fieldset>

      <div className="flex flex-col gap-2">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? pendingLabel : submitLabel}
        </Button>
        <Button type="button" variant="ghost" disabled={isSubmitting} onClick={() => void onSubmit(null)}>
          {skipLabel}
        </Button>
      </div>
    </form>
  );
}
