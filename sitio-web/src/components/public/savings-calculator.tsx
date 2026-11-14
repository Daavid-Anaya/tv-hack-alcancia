"use client";

import { useEffect, useState } from "react";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { panelVariants } from "@/components/panel";
import { ProjectionRange } from "@/components/projection-range";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { CALCULATOR_ERROR, CalculatorError, estimateSaving, type SavingEstimate } from "@/application/calculator";
import { CURRENCY, money, usd, type Currency } from "@/domain/money";
import { SAVING_FREQUENCY, type SavingFrequency } from "@/domain/scheduled-saving";
import { getDemoServices } from "@/infrastructure/demo-container";
import { formatMoney, parseAmountToCents } from "@/lib/format";
import { FREQUENCY_LABEL } from "@/lib/labels";
import { cn } from "@/lib/utils";

const FREQUENCIES = [SAVING_FREQUENCY.WEEKLY, SAVING_FREQUENCY.BIWEEKLY, SAVING_FREQUENCY.MONTHLY] as const;

const CURRENCY_OPTIONS = [
  { value: CURRENCY.MXN, title: "Pesos", hint: "Desde $50 pesos" },
  { value: CURRENCY.USD, title: "Dólares", hint: "Si ganas en dólares" },
] as const;

const ERROR_MESSAGE: Record<CalculatorError["reason"], string> = {
  [CALCULATOR_ERROR.INVALID_AMOUNT]: "Escribe cuánto ahorrarías, por ejemplo 500.",
  [CALCULATOR_ERROR.BELOW_MINIMUM]: "El mínimo para aportar es $50 pesos.",
};

type Result = { readonly estimate: SavingEstimate } | { readonly error: string } | null;

/** RF-22 CA2: a regular saving turned into the range at 65, with its assumptions in view (RN-14). */
export function SavingsCalculator() {
  const [amount, setAmount] = useState("500");
  const [currency, setCurrency] = useState<Currency>(CURRENCY.MXN);
  const [frequency, setFrequency] = useState<SavingFrequency>(SAVING_FREQUENCY.BIWEEKLY);
  const [result, setResult] = useState<Result>(null);
  /** The range keeps the last valid estimate while the amount is being fixed, instead of dropping to zero. */
  const [lastEstimate, setLastEstimate] = useState<SavingEstimate | null>(null);

  useEffect(() => {
    let active = true;
    const cents = parseAmountToCents(amount);
    const settle = (next: Result) => {
      if (active) setResult(next);
    };
    if (cents === null) {
      settle({ error: ERROR_MESSAGE[CALCULATOR_ERROR.INVALID_AMOUNT] });
    } else {
      estimateSaving(getDemoServices(), { amount: money(cents, currency), frequency }).then(
        (estimate) => {
          settle({ estimate });
          if (active) setLastEstimate(estimate);
        },
        (error: unknown) => {
          if (!(error instanceof CalculatorError)) throw error;
          settle({ error: ERROR_MESSAGE[error.reason] });
        },
      );
    }
    return () => {
      active = false;
    };
  }, [amount, currency, frequency]);

  const estimate = result && "estimate" in result ? result.estimate : null;
  const error = result && "error" in result ? result.error : undefined;

  return (
    <div className="grid gap-4 md:gap-6 lg:grid-cols-2 lg:items-start">
      <section className={cn(panelVariants(), "flex flex-col gap-5")} aria-labelledby="calculator-title">
        <div className="flex flex-col gap-1">
          <h2 id="calculator-title" className="text-lg font-medium">
            Calcula tu ahorro
          </h2>
          <p className="text-sm text-muted-foreground">Tu ahorro vive en dólares, aunque aportes en pesos.</p>
        </div>

        <fieldset className="grid grid-cols-2 gap-3">
          <legend className="mb-2 text-sm font-medium">¿En qué moneda ahorrarías?</legend>
          {CURRENCY_OPTIONS.map((option) => (
            <ChoiceCard
              key={option.value}
              name="calculatorCurrency"
              value={option.value}
              title={option.title}
              hint={option.hint}
              checked={currency === option.value}
              onChange={() => setCurrency(option.value)}
            />
          ))}
        </fieldset>

        <div className="flex flex-col gap-2">
          <Label htmlFor="calculatorAmount">
            ¿Cuánto cada vez? ({currency === CURRENCY.MXN ? "pesos" : "dólares"})
          </Label>
          <Input
            id="calculatorAmount"
            inputMode="decimal"
            value={amount}
            onChange={(event) => setAmount(event.target.value)}
            aria-invalid={Boolean(error)}
            aria-describedby="calculatorAmount-error"
          />
          <FieldError id="calculatorAmount-error" message={error} />
        </div>

        <fieldset className="flex flex-col gap-3">
          <legend className="mb-2 text-sm font-medium">¿Cada cuándo?</legend>
          <div className="grid gap-3 sm:grid-cols-3">
            {FREQUENCIES.map((option) => (
              <ChoiceCard
                key={option}
                name="calculatorFrequency"
                value={option}
                title={FREQUENCY_LABEL[option]}
                checked={frequency === option}
                onChange={() => setFrequency(option)}
              />
            ))}
          </div>
        </fieldset>

        {estimate ? (
          <div className="rounded-lg bg-muted/60 p-3 text-sm md:p-4" aria-live="polite">
            <p>
              Son <strong>{formatMoney(estimate.perCharge)}</strong> {FREQUENCY_LABEL[frequency].toLowerCase()}:{" "}
              <strong>{formatMoney(estimate.annualContribution)}</strong> al año.
            </p>
            {estimate.quote ? (
              <p className="mt-1 text-muted-foreground">
                Al tipo de cambio de ejemplo de {estimate.quote.appliedRate.toFixed(2)} pesos por dólar (referencia FIX{" "}
                {estimate.quote.referenceRate.toFixed(2)}). Al aportar te mostramos el tipo de cambio del momento.
              </p>
            ) : null}
          </div>
        ) : null}
      </section>

      {lastEstimate ? (
        <ProjectionRange
          longTermBalance={usd(0)}
          annualContribution={lastEstimate.annualContribution}
          initialAge={32}
        />
      ) : null}
    </div>
  );
}
