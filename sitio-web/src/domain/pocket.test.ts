import { describe, expect, it } from "vitest";
import { CurrencyMismatchError, mxn, usd } from "./money";
import {
  DEFAULT_EMERGENCY_GOAL,
  POCKET,
  allocateContribution,
  needsReplenishment,
} from "./pocket";

const goal = DEFAULT_EMERGENCY_GOAL;

describe("RN-03 contribution split", () => {
  it("uses $1,000 USD as the default emergency goal", () => {
    expect(DEFAULT_EMERGENCY_GOAL).toEqual(usd(100_000));
  });

  it("splits 30/70 while the emergency pocket is empty", () => {
    expect(
      allocateContribution({ amount: usd(10_000), emergencyBalance: usd(0), emergencyGoal: goal }),
    ).toEqual({ emergency: usd(3_000), longTerm: usd(7_000) });
  });

  it("sends everything to long term once the emergency goal is reached", () => {
    expect(
      allocateContribution({ amount: usd(10_000), emergencyBalance: usd(100_000), emergencyGoal: goal }),
    ).toEqual({ emergency: usd(0), longTerm: usd(10_000) });
  });

  it("only completes the goal and invests the excess in long term", () => {
    expect(
      allocateContribution({ amount: usd(10_000), emergencyBalance: usd(98_000), emergencyGoal: goal }),
    ).toEqual({ emergency: usd(2_000), longTerm: usd(8_000) });
  });

  it("resumes the 30/70 split after a withdrawal leaves the pocket below the goal", () => {
    expect(
      allocateContribution({ amount: usd(10_000), emergencyBalance: usd(70_000), emergencyGoal: goal }),
    ).toEqual({ emergency: usd(3_000), longTerm: usd(7_000) });
  });

  it("never loses a cent when the 30 % is not exact", () => {
    const allocation = allocateContribution({
      amount: usd(1_001),
      emergencyBalance: usd(0),
      emergencyGoal: goal,
    });

    expect(allocation.emergency.cents + allocation.longTerm.cents).toBe(1_001);
  });

  it("rejects contributions that are not in dollars", () => {
    expect(() =>
      allocateContribution({ amount: mxn(10_000), emergencyBalance: usd(0), emergencyGoal: goal }),
    ).toThrow(CurrencyMismatchError);
  });
});

describe("RN-04 chosen pocket", () => {
  it("sends the whole contribution to the chosen pocket, even below the goal", () => {
    expect(
      allocateContribution({
        amount: usd(10_000),
        emergencyBalance: usd(0),
        emergencyGoal: goal,
        chosenPocket: POCKET.LONG_TERM,
      }),
    ).toEqual({ emergency: usd(0), longTerm: usd(10_000) });

    expect(
      allocateContribution({
        amount: usd(10_000),
        emergencyBalance: usd(100_000),
        emergencyGoal: goal,
        chosenPocket: POCKET.EMERGENCY,
      }),
    ).toEqual({ emergency: usd(10_000), longTerm: usd(0) });
  });
});

describe("RN-03 replenishment recommendation", () => {
  it("recommends replenishing only while the emergency pocket is below its goal", () => {
    expect(needsReplenishment(usd(70_000), goal)).toBe(true);
    expect(needsReplenishment(usd(100_000), goal)).toBe(false);
    expect(needsReplenishment(usd(120_000), goal)).toBe(false);
  });
});
