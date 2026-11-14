export const RISK_LEVEL = {
  LOW: "low",
  MODERATE: "moderate",
  HIGH: "high",
} as const;

export type RiskLevel = (typeof RISK_LEVEL)[keyof typeof RISK_LEVEL];

export const STRATEGY_ID = {
  KHATAR: "khatar",
  TAVAN: "tavan",
  KIVUN: "kivun",
} as const;

export type StrategyId = (typeof STRATEGY_ID)[keyof typeof STRATEGY_ID];

export interface Strategy {
  readonly id: StrategyId;
  readonly name: string;
  readonly subtitle: string;
  readonly riskLevel: RiskLevel;
}

/** RN-10: one strategy per risk level. Classification and figures are referential. */
export const STRATEGIES: readonly Strategy[] = [
  { id: STRATEGY_ID.KHATAR, name: "KHATAR", subtitle: "Riesgo Alternativo", riskLevel: RISK_LEVEL.LOW },
  { id: STRATEGY_ID.TAVAN, name: "TAVAN", subtitle: "Quality Momentum", riskLevel: RISK_LEVEL.MODERATE },
  { id: STRATEGY_ID.KIVUN, name: "KIVUN", subtitle: "Trend Factor", riskLevel: RISK_LEVEL.HIGH },
];

function findStrategy(predicate: (strategy: Strategy) => boolean, description: string): Strategy {
  const strategy = STRATEGIES.find(predicate);
  if (!strategy) {
    throw new Error(`No strategy for ${description}`);
  }
  return strategy;
}

export function getStrategy(id: StrategyId): Strategy {
  return findStrategy((strategy) => strategy.id === id, id);
}

/** RN-11: the strategy assigned to each risk profile. */
export function strategyForRiskLevel(level: RiskLevel): Strategy {
  return findStrategy((strategy) => strategy.riskLevel === level, level);
}

/** Figures in percent; null while the backtest engine has not published them. */
export interface HypotheticalPerformance {
  readonly annualReturnPercent: number | null;
  readonly worstDrawdownPercent: number | null;
}

/**
 * RN-10 / RN-13: hypothetical backtest results only, referential while the model is still being developed.
 * The only published figure is TAVAN's worst drawdown.
 */
export const HYPOTHETICAL_PERFORMANCE: Record<StrategyId, HypotheticalPerformance> = {
  [STRATEGY_ID.KHATAR]: { annualReturnPercent: null, worstDrawdownPercent: null },
  [STRATEGY_ID.TAVAN]: { annualReturnPercent: null, worstDrawdownPercent: -64 },
  [STRATEGY_ID.KIVUN]: { annualReturnPercent: null, worstDrawdownPercent: null },
};

/** RN-13: number of variants tested, to be confirmed by the backtest engine. */
export const BACKTEST_VARIANTS_TESTED: number | null = null;
