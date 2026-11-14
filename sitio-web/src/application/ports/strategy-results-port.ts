import type { StrategyId } from "@/domain/strategy";
import type { StrategySummary } from "@/domain/strategy-results";

/** Hypothetical results of each strategy, as published by the backtest engine (RN-13). */
export interface StrategyResultsPort {
  summary(id: StrategyId): StrategySummary;
}
