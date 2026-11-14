import { RISK_LEVEL, type RiskLevel } from "./strategy";

export interface RiskOption {
  readonly id: string;
  readonly label: string;
  readonly points: number;
}

export interface RiskQuestion {
  readonly id: string;
  readonly prompt: string;
  readonly options: readonly RiskOption[];
}

/** Question id → chosen option id. */
export type RiskAnswers = Readonly<Record<string, string>>;

export interface RiskProfile {
  readonly score: number;
  readonly level: RiskLevel;
}

export class IncompleteRiskProfileError extends Error {
  constructor(questionId: string) {
    super(`Question "${questionId}" has no valid answer`);
    this.name = "IncompleteRiskProfileError";
  }
}

/** S5: questionnaire agreed with the team (RF-04). */
export const RISK_QUESTIONNAIRE: readonly RiskQuestion[] = [
  {
    id: "horizon",
    prompt: "¿Para cuándo vas a necesitar este dinero?",
    options: [
      { id: "short", label: "Menos de 3 años", points: 1 },
      { id: "medium", label: "De 3 a 10 años", points: 2 },
      { id: "long", label: "Más de 10 años", points: 3 },
    ],
  },
  {
    id: "drawdown",
    prompt: "Si tu ahorro bajara 20 % en un mes, ¿qué harías?",
    options: [
      { id: "withdraw", label: "Lo saco todo", points: 1 },
      { id: "wait", label: "Espero", points: 2 },
      { id: "add", label: "Aporto más", points: 3 },
    ],
  },
  {
    id: "priority",
    prompt: "¿Qué te importa más?",
    options: [
      { id: "preserve", label: "No perder", points: 1 },
      { id: "balance", label: "Un poco de cada cosa", points: 2 },
      { id: "grow", label: "Que crezca lo más posible", points: 3 },
    ],
  },
  {
    id: "income",
    prompt: "¿Tus ingresos son…?",
    options: [
      { id: "irregular", label: "Irregulares", points: 1 },
      { id: "mostly-fixed", label: "Más o menos fijos", points: 2 },
      { id: "fixed", label: "Fijos", points: 3 },
    ],
  },
  {
    id: "experience",
    prompt: "¿Ya ahorraste o invertiste antes?",
    options: [
      { id: "never", label: "Nunca", points: 1 },
      { id: "basic", label: "En tandas o en el banco", points: 2 },
      { id: "investments", label: "En inversiones", points: 3 },
    ],
  },
];

/** S5 thresholds: 5–8 low, 9–12 moderate, 13–15 high. */
const MODERATE_MIN_SCORE = 9;
const HIGH_MIN_SCORE = 13;

function levelForScore(score: number): RiskLevel {
  if (score >= HIGH_MIN_SCORE) return RISK_LEVEL.HIGH;
  if (score >= MODERATE_MIN_SCORE) return RISK_LEVEL.MODERATE;
  return RISK_LEVEL.LOW;
}

export function scoreRiskProfile(answers: RiskAnswers): RiskProfile {
  const score = RISK_QUESTIONNAIRE.reduce((total, question) => {
    const option = question.options.find((candidate) => candidate.id === answers[question.id]);
    if (!option) {
      throw new IncompleteRiskProfileError(question.id);
    }
    return total + option.points;
  }, 0);

  return { score, level: levelForScore(score) };
}
