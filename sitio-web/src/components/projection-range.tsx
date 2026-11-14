"use client";

import { useState } from "react";
import { FieldError } from "@/components/field-error";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { Money } from "@/domain/money";
import { InvalidProjectionError, PROJECTION_ASSUMPTIONS, projectRetirement, projectionPath } from "@/domain/projection";
import { ProjectionChart } from "@/components/projection-chart";
import { formatMoney } from "@/lib/format";
import { panelVariants } from "@/components/panel";
import { cn } from "@/lib/utils";

interface ProjectionRangeProps {
  /** Long-term balance that keeps invested. */
  readonly longTermBalance: Money;
  readonly annualContribution: Money;
  /** Age already filled in, so the range shows at once (public calculator). */
  readonly initialAge?: number;
}

/** RF-08 / RN-14: range at 65 with its assumptions next to it, net of the fund fee. */
export function ProjectionRange({ longTermBalance, annualContribution, initialAge }: ProjectionRangeProps) {
  const [age, setAge] = useState(initialAge === undefined ? "" : String(initialAge));
  const parsedAge = /^\d{1,3}$/.test(age) ? Number(age) : null;

  let projection = null;
  let path = null;
  let ageError: string | undefined;
  if (parsedAge !== null) {
    try {
      const input = { currentBalance: longTermBalance, annualContribution, currentAge: parsedAge };
      projection = projectRetirement(input);
      path = projectionPath(input);
    } catch (error) {
      if (!(error instanceof InvalidProjectionError)) throw error;
      ageError = `Escribe una edad entre 18 y ${PROJECTION_ASSUMPTIONS.retirementAge - 1} años.`;
    }
  }

  return (
    <section className={cn(panelVariants(), "flex flex-col gap-4")} aria-labelledby="projection-title">
      <h2 id="projection-title" className="text-lg font-medium">
        ¿Cuánto podrías tener a los {PROJECTION_ASSUMPTIONS.retirementAge}?
      </h2>

      <div className="flex flex-col gap-2">
        <Label htmlFor="age">¿Cuántos años tienes?</Label>
        <Input
          id="age"
          inputMode="numeric"
          maxLength={2}
          value={age}
          onChange={(event) => setAge(event.target.value)}
          aria-invalid={Boolean(ageError)}
          aria-describedby="age-error"
          className="w-24"
        />
        <FieldError id="age-error" message={ageError} />
      </div>

      {projection ? (
        <p className="text-2xl font-medium tabular-nums" aria-live="polite">
          Entre {formatMoney(projection.low)} y {formatMoney(projection.high)}
          <span className="block text-sm font-normal text-muted-foreground">en {projection.years} años</span>
        </p>
      ) : null}
      {path ? <ProjectionChart path={path} /> : null}

      <div className="rounded-lg bg-muted/60 p-3 text-sm text-muted-foreground md:p-4">
        <p className="font-medium text-foreground">Supuestos de ejemplo, no son una promesa:</p>
        <ul className="mt-1 list-disc pl-5">
          <li>
            Rendimiento anual de {PROJECTION_ASSUMPTIONS.lowGrossAnnualReturnPercent} % a{" "}
            {PROJECTION_ASSUMPTIONS.highGrossAnnualReturnPercent} % antes de comisión.
          </li>
          <li>Ya descontada la comisión del fondo de {PROJECTION_ASSUMPTIONS.fundAnnualFeePercent} % anual.</li>
          <li>
            Tu ahorro programado sigue igual hasta los {PROJECTION_ASSUMPTIONS.retirementAge} y va al largo plazo.
          </li>
          <li>La bolsa de emergencias no se invierte, por eso no cuenta aquí.</li>
          <li>No son resultados del backtest; los rendimientos pueden ser menores, incluso negativos.</li>
        </ul>
      </div>
    </section>
  );
}
