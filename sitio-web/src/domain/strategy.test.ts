import { describe, expect, it } from "vitest";
import { RISK_LEVEL, STRATEGY_ID, getStrategy, strategyForRiskLevel } from "./strategy";

describe("RN-10 / RN-11 strategies", () => {
  it("assigns one strategy per risk level", () => {
    expect(strategyForRiskLevel(RISK_LEVEL.LOW).id).toBe(STRATEGY_ID.KHATAR);
    expect(strategyForRiskLevel(RISK_LEVEL.MODERATE).id).toBe(STRATEGY_ID.TAVAN);
    expect(strategyForRiskLevel(RISK_LEVEL.HIGH).id).toBe(STRATEGY_ID.KIVUN);
  });

  it("names each strategy as in the PRD", () => {
    expect(getStrategy(STRATEGY_ID.KHATAR)).toMatchObject({ name: "KHATAR", subtitle: "Riesgo Alternativo" });
    expect(getStrategy(STRATEGY_ID.TAVAN)).toMatchObject({ name: "TAVAN", subtitle: "Quality Momentum" });
    expect(getStrategy(STRATEGY_ID.KIVUN)).toMatchObject({ name: "KIVUN", subtitle: "Trend Factor" });
  });
});
