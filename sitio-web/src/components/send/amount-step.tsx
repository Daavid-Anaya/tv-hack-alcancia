"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { FieldError } from "@/components/field-error";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { usd, type Money } from "@/domain/money";
import { parseAmountToCents } from "@/lib/format";

const amountSchema = z.object({
  amount: z.string().refine((value) => (parseAmountToCents(value) ?? 0) > 0, {
    error: "Escribe un monto en dólares, por ejemplo 200.",
  }),
});

type AmountForm = z.infer<typeof amountSchema>;

interface AmountStepProps {
  readonly initialAmount: Money | null;
  readonly onSubmit: (amount: Money) => Promise<void>;
}

/** F2 step 1 (RF-05 CA1): the amount is typed in dollars. */
export function AmountStep({ initialAmount, onSubmit }: AmountStepProps) {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<AmountForm>({
    resolver: zodResolver(amountSchema),
    defaultValues: { amount: initialAmount ? String(initialAmount.cents / 100) : "" },
  });

  const submit = handleSubmit(({ amount }) => onSubmit(usd(parseAmountToCents(amount) ?? 0)));

  return (
    <form onSubmit={submit} className="flex flex-col gap-6" noValidate>
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">¿Cuánto quieres enviar?</h1>
        <p className="text-muted-foreground">Escribe el monto en dólares. Antes de confirmar verás todos los costos.</p>
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="amount">Monto en dólares (USD)</Label>
        <div className="flex items-center gap-2">
          <span className="text-2xl font-medium" aria-hidden>
            $
          </span>
          <Input
            id="amount"
            inputMode="decimal"
            placeholder="200"
            className="h-14 text-2xl"
            aria-invalid={Boolean(errors.amount)}
            aria-describedby="amount-error"
            {...register("amount")}
          />
        </div>
        <FieldError id="amount-error" message={errors.amount?.message} />
      </div>

      <Button type="submit" disabled={isSubmitting}>
        Continuar
      </Button>
    </form>
  );
}
