import type { Account } from "./account";
import { strategyForRiskLevel, type StrategyId } from "./strategy";

/** Where the holder made the decision (RNF-07). */
export const DECISION_CHANNEL = {
  WEB: "web",
  WHATSAPP: "whatsapp",
} as const;

export type DecisionChannel = (typeof DECISION_CHANNEL)[keyof typeof DECISION_CHANNEL];

/** F7 step 6: the express decision, kept with its date, time and channel (RN-11, RNF-07). */
export interface StrategyChange {
  readonly id: string;
  readonly from: StrategyId;
  readonly to: StrategyId;
  /** The strategy the risk profile assigns, recorded so the decision can be audited later. */
  readonly profileStrategyId: StrategyId;
  /** True when the holder chose a strategy other than the profile's on their own decision. */
  readonly outsideProfile: boolean;
  readonly channel: DecisionChannel;
  /** ISO-8601 timestamp. */
  readonly decidedAt: string;
}

export const STRATEGY_CHANGE_PROBLEM = {
  SAME_STRATEGY: "same_strategy",
  MISSING_CONFIRMATION: "missing_confirmation",
} as const;

export type StrategyChangeProblem = (typeof STRATEGY_CHANGE_PROBLEM)[keyof typeof STRATEGY_CHANGE_PROBLEM];

export class InvalidStrategyChangeError extends Error {
  constructor(readonly problem: StrategyChangeProblem) {
    super(`Invalid strategy change: ${problem}`);
    this.name = "InvalidStrategyChangeError";
  }
}

/** RN-11: the strategy that corresponds to the holder's risk profile. */
export function profileStrategyId(account: Account): StrategyId {
  return strategyForRiskLevel(account.riskProfile.level).id;
}

export interface ChangeStrategyInput {
  readonly id: string;
  readonly to: StrategyId;
  /** F7 step 4: the holder confirmed choosing outside the profile by their own decision. */
  readonly outsideProfileConfirmed: boolean;
  readonly channel: DecisionChannel;
  readonly now: Date;
}

/** F7 steps 3, 4 and 6: switches the strategy and records the decision. */
export function changeStrategy(account: Account, input: ChangeStrategyInput): Account {
  if (input.to === account.strategyId) {
    throw new InvalidStrategyChangeError(STRATEGY_CHANGE_PROBLEM.SAME_STRATEGY);
  }
  const profileStrategy = profileStrategyId(account);
  const outsideProfile = input.to !== profileStrategy;
  if (outsideProfile && !input.outsideProfileConfirmed) {
    throw new InvalidStrategyChangeError(STRATEGY_CHANGE_PROBLEM.MISSING_CONFIRMATION);
  }
  const change: StrategyChange = {
    id: input.id,
    from: account.strategyId,
    to: input.to,
    profileStrategyId: profileStrategy,
    outsideProfile,
    channel: input.channel,
    decidedAt: input.now.toISOString(),
  };
  return { ...account, strategyId: input.to, strategyChanges: [...account.strategyChanges, change] };
}
