"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { FieldError } from "@/components/field-error";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { COUNTRY_CODE, normalizePhone } from "@/domain/phone";

const phoneSchema = z.object({
  countryCode: z.enum([COUNTRY_CODE.US, COUNTRY_CODE.MX]),
  nationalNumber: z
    .string()
    .refine((value) => value.replace(/\D/g, "").length === 10, { error: "Escribe tu número de 10 dígitos." }),
});

type PhoneForm = z.infer<typeof phoneSchema>;

interface PhoneStepProps {
  readonly onSubmit: (phone: string) => Promise<void>;
}

/** F1 step 2: the phone number receives an SMS code. */
export function PhoneStep({ onSubmit }: PhoneStepProps) {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<PhoneForm>({
    resolver: zodResolver(phoneSchema),
    defaultValues: { countryCode: COUNTRY_CODE.US, nationalNumber: "" },
  });

  const submit = handleSubmit((values) => onSubmit(normalizePhone(values.countryCode, values.nationalNumber)));

  return (
    <form onSubmit={submit} className="flex flex-col gap-6" noValidate>
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">¿Cuál es tu celular?</h1>
        <p className="text-muted-foreground">Te mandamos un código por SMS para confirmar que es tuyo.</p>
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="nationalNumber">Número de celular</Label>
        <div className="flex gap-2">
          <select
            aria-label="Lada del país"
            className="h-11 rounded-lg border border-input bg-transparent px-3 text-base"
            {...register("countryCode")}
          >
            <option value={COUNTRY_CODE.US}>+1 EE.UU.</option>
            <option value={COUNTRY_CODE.MX}>+52 México</option>
          </select>
          <Input
            id="nationalNumber"
            type="tel"
            inputMode="numeric"
            autoComplete="tel-national"
            placeholder="213 555 0199"
            aria-invalid={Boolean(errors.nationalNumber)}
            aria-describedby="nationalNumber-error"
            {...register("nationalNumber")}
          />
        </div>
        <FieldError id="nationalNumber-error" message={errors.nationalNumber?.message} />
      </div>

      <Button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Enviando código…" : "Enviarme el código"}
      </Button>
    </form>
  );
}
