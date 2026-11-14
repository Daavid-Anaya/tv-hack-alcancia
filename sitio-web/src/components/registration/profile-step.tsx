"use client";

import { useState, type FormEvent } from "react";
import { ChoiceCard } from "@/components/choice-card";
import { FieldError } from "@/components/field-error";
import { Button } from "@/components/ui/button";
import { RISK_QUESTIONNAIRE, scoreRiskProfile, type RiskAnswers, type RiskProfile } from "@/domain/risk-profile";
import { strategyForRiskLevel } from "@/domain/strategy";
import { RISK_LEVEL_LABEL } from "@/lib/labels";
import { panelVariants } from "@/components/panel";

interface ProfileStepProps {
  readonly onComplete: (answers: RiskAnswers) => void;
}

/** F1 step 4 (RF-04, RN-11): questionnaire, assigned strategy and FX risk explanation (RN-07). */
export function ProfileStep({ onComplete }: ProfileStepProps) {
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [showErrors, setShowErrors] = useState(false);
  const [profile, setProfile] = useState<RiskProfile | null>(null);

  const unanswered = RISK_QUESTIONNAIRE.filter((question) => !answers[question.id]).map((question) => question.id);

  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (unanswered.length > 0) {
      setShowErrors(true);
      return;
    }
    setProfile(scoreRiskProfile(answers));
  };

  if (profile) {
    const strategy = strategyForRiskLevel(profile.level);
    return (
      <div className="flex flex-col gap-6">
        <div className="flex flex-col gap-2">
          <p className="text-sm text-muted-foreground">Tu perfil de riesgo es</p>
          <h1 className="text-2xl font-normal tracking-tight">{RISK_LEVEL_LABEL[profile.level]}</h1>
        </div>

        <div className={panelVariants({ tone: "highlight" })}>
          <p className="text-sm text-muted-foreground">Tu estrategia</p>
          <p className="text-xl font-medium">{strategy.name}</p>
          <p className="text-muted-foreground">{strategy.subtitle}</p>
        </div>

        <div className="flex flex-col gap-2 text-sm text-muted-foreground">
          <p>
            Tu ahorro vive en dólares. Si el peso sube o baja, el valor en pesos de tu ahorro también cambia: ese riesgo
            es tuyo. Siempre verás tu saldo en dólares y en pesos.
          </p>
          <p>Si después prefieres otra estrategia, puedes cambiarla por decisión propia.</p>
        </div>

        <div className="flex flex-col gap-2">
          <Button onClick={() => onComplete(answers)}>Continuar</Button>
          <Button variant="ghost" onClick={() => setProfile(null)}>
            Cambiar mis respuestas
          </Button>
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-8" noValidate>
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-normal tracking-tight">Conozcamos cómo ahorras</h1>
        <p className="text-muted-foreground">Son 5 preguntas. Con ellas elegimos la estrategia que va contigo.</p>
      </div>

      {RISK_QUESTIONNAIRE.map((question, index) => {
        const hasError = showErrors && unanswered.includes(question.id);
        return (
          <fieldset key={question.id} className="flex flex-col gap-3" aria-invalid={hasError}>
            <legend className="mb-2 text-base font-medium">
              {index + 1}. {question.prompt}
            </legend>
            {question.options.map((option) => (
              <ChoiceCard
                key={option.id}
                name={question.id}
                value={option.id}
                checked={answers[question.id] === option.id}
                onChange={() => setAnswers((current) => ({ ...current, [question.id]: option.id }))}
                title={option.label}
              />
            ))}
            <FieldError message={hasError ? "Elige una opción." : undefined} />
          </fieldset>
        );
      })}

      <Button type="submit">Ver mi estrategia</Button>
    </form>
  );
}
