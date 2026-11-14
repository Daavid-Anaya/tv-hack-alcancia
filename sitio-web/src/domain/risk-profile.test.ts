import { describe, expect, it } from "vitest";
import {
  IncompleteRiskProfileError,
  RISK_QUESTIONNAIRE,
  scoreRiskProfile,
  type RiskAnswers,
} from "./risk-profile";
import { RISK_LEVEL } from "./strategy";

/** Answers each question with the option worth the given points. */
function answersWorth(points: number[]): RiskAnswers {
  return Object.fromEntries(
    RISK_QUESTIONNAIRE.map((question, index) => {
      const option = question.options.find((candidate) => candidate.points === points[index]);
      if (!option) throw new Error(`No option worth ${points[index]} in ${question.id}`);
      return [question.id, option.id];
    }),
  );
}

describe("S5 risk questionnaire", () => {
  it("has the five agreed questions, each with options worth 1, 2 and 3 points", () => {
    expect(RISK_QUESTIONNAIRE.map((question) => question.prompt)).toEqual([
      "¿Para cuándo vas a necesitar este dinero?",
      "Si tu ahorro bajara 20 % en un mes, ¿qué harías?",
      "¿Qué te importa más?",
      "¿Tus ingresos son…?",
      "¿Ya ahorraste o invertiste antes?",
    ]);
    for (const question of RISK_QUESTIONNAIRE) {
      expect(question.options.map((option) => option.points)).toEqual([1, 2, 3]);
    }
  });

  it("keeps the agreed option labels", () => {
    expect(RISK_QUESTIONNAIRE.map((question) => question.options.map((option) => option.label))).toEqual([
      ["Menos de 3 años", "De 3 a 10 años", "Más de 10 años"],
      ["Lo saco todo", "Espero", "Aporto más"],
      ["No perder", "Un poco de cada cosa", "Que crezca lo más posible"],
      ["Irregulares", "Más o menos fijos", "Fijos"],
      ["Nunca", "En tandas o en el banco", "En inversiones"],
    ]);
  });

  it.each([
    { points: [1, 1, 1, 1, 1], score: 5, level: RISK_LEVEL.LOW },
    { points: [2, 2, 2, 1, 1], score: 8, level: RISK_LEVEL.LOW },
    { points: [2, 2, 2, 2, 1], score: 9, level: RISK_LEVEL.MODERATE },
    { points: [3, 3, 2, 2, 2], score: 12, level: RISK_LEVEL.MODERATE },
    { points: [3, 3, 3, 2, 2], score: 13, level: RISK_LEVEL.HIGH },
    { points: [3, 3, 3, 3, 3], score: 15, level: RISK_LEVEL.HIGH },
  ])("scores $score points as $level", ({ points, score, level }) => {
    expect(scoreRiskProfile(answersWorth(points))).toEqual({ score, level });
  });

  it("refuses to score until every question is answered", () => {
    const answers: Record<string, string> = { ...answersWorth([1, 1, 1, 1, 1]) };
    delete answers[RISK_QUESTIONNAIRE[4].id];

    expect(() => scoreRiskProfile(answers)).toThrow(IncompleteRiskProfileError);
  });

  it("refuses answers that are not one of the question's options", () => {
    const answers = { ...answersWorth([1, 1, 1, 1, 1]), [RISK_QUESTIONNAIRE[0].id]: "unknown" };

    expect(() => scoreRiskProfile(answers)).toThrow(IncompleteRiskProfileError);
  });
});
