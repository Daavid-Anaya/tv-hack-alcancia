"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { FieldError } from "@/components/field-error";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { maskPhone } from "@/lib/format";

const codeSchema = z.object({
  code: z.string().regex(/^\d{6}$/, { error: "El código tiene 6 números." }),
});

type CodeForm = z.infer<typeof codeSchema>;

interface CodeStepProps {
  readonly phone: string;
  readonly demoCode: string | null;
  /** Resolves to false when the code is wrong. */
  readonly onSubmit: (code: string) => Promise<boolean>;
  readonly onResend: () => Promise<void>;
  readonly onChangePhone: () => void;
}

/** F1 step 2: confirm the SMS code. */
export function CodeStep({ phone, demoCode, onSubmit, onResend, onChangePhone }: CodeStepProps) {
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<CodeForm>({ resolver: zodResolver(codeSchema), defaultValues: { code: "" } });

  const submit = handleSubmit(async ({ code }) => {
    const isValid = await onSubmit(code);
    if (!isValid) {
      setError("code", { message: "Ese código no es correcto. Revisa el SMS e inténtalo otra vez." });
    }
  });

  return (
    <form onSubmit={submit} className="flex flex-col gap-6" noValidate>
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">Escribe el código</h1>
        <p className="text-muted-foreground">Lo mandamos por SMS al {maskPhone(phone)}.</p>
      </div>

      {demoCode ? (
        <p className="rounded-lg border border-dashed border-primary/50 bg-primary/5 p-3 text-sm">
          Modo demo: el SMS no se envía. Tu código es <strong className="font-mono text-base">{demoCode}</strong>
        </p>
      ) : null}

      <div className="flex flex-col gap-2">
        <Label htmlFor="code">Código de 6 números</Label>
        <Input
          id="code"
          inputMode="numeric"
          autoComplete="one-time-code"
          maxLength={6}
          className="font-mono tracking-widest"
          aria-invalid={Boolean(errors.code)}
          aria-describedby="code-error"
          {...register("code")}
        />
        <FieldError id="code-error" message={errors.code?.message} />
      </div>

      <div className="flex flex-col gap-2">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Revisando…" : "Confirmar"}
        </Button>
        <Button type="button" variant="ghost" onClick={() => void onResend()}>
          Mandar otro código
        </Button>
        <Button type="button" variant="link" onClick={onChangePhone}>
          Cambiar número
        </Button>
      </div>
    </form>
  );
}
