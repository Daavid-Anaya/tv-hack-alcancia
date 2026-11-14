import { CURRENCY, assertCurrency, usd, type Money } from "./money";

export const POCKET = {
  EMERGENCY: "emergency",
  LONG_TERM: "long_term",
} as const;

export type Pocket = (typeof POCKET)[keyof typeof POCKET];

/** RN-03: share of each contribution that goes to emergencies until the goal is reached. */
export const EMERGENCY_SHARE_PERCENT = 30;

/** RN-03 / CF-02: default emergency goal, $1,000 USD. */
export const DEFAULT_EMERGENCY_GOAL = usd(100_000);

export interface PocketAllocation {
  readonly emergency: Money;
  readonly longTerm: Money;
}

export interface ContributionAllocationInput {
  readonly amount: Money;
  readonly emergencyBalance: Money;
  readonly emergencyGoal: Money;
  /** RN-04: when the user picks a pocket, the whole contribution goes there. */
  readonly chosenPocket?: Pocket;
}

export function allocateContribution(input: ContributionAllocationInput): PocketAllocation {
  const { amount, emergencyBalance, emergencyGoal, chosenPocket } = input;
  assertCurrency(amount, CURRENCY.USD);
  assertCurrency(emergencyBalance, CURRENCY.USD);
  assertCurrency(emergencyGoal, CURRENCY.USD);

  if (chosenPocket === POCKET.EMERGENCY) {
    return { emergency: amount, longTerm: usd(0) };
  }
  if (chosenPocket === POCKET.LONG_TERM) {
    return { emergency: usd(0), longTerm: amount };
  }

  const missingForGoal = Math.max(emergencyGoal.cents - emergencyBalance.cents, 0);
  const share = Math.floor((amount.cents * EMERGENCY_SHARE_PERCENT) / 100);
  const emergencyCents = Math.min(share, missingForGoal);

  return {
    emergency: usd(emergencyCents),
    longTerm: usd(amount.cents - emergencyCents),
  };
}

/** RN-03: recommend replenishing while the emergency pocket is below its goal. */
export function needsReplenishment(emergencyBalance: Money, emergencyGoal: Money): boolean {
  assertCurrency(emergencyBalance, CURRENCY.USD);
  assertCurrency(emergencyGoal, CURRENCY.USD);
  return emergencyBalance.cents < emergencyGoal.cents;
}
