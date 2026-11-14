import { describe, expect, it } from "vitest";
import { mxn, usd } from "@/domain/money";
import { SAVING_FREQUENCY } from "@/domain/scheduled-saving";
import { CALCULATOR_ERROR, CalculatorError, estimateSaving, type CalculatorDeps } from "./calculator";

const deps: CalculatorDeps = {
  pricing: {
    current: async () => ({ sendFee: usd(299), appliedRate: 17.95, referenceRate: 18.2 }),
    contributionRates: async () => ({ appliedRate: 18.45, referenceRate: 18.2 }),
  },
};

async function expectReason(promise: Promise<unknown>, reason: string) {
  await expect(promise).rejects.toBeInstanceOf(CalculatorError);
  await expect(promise).rejects.toMatchObject({ reason });
}

describe("estimateSaving (RF-22 calculator)", () => {
  it("adds up a saving in dollars over a year, with no conversion", async () => {
    expect(await estimateSaving(deps, { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY })).toEqual({
      perCharge: usd(2_500),
      annualContribution: usd(65_000),
      quote: null,
    });
  });

  it("converts a saving in pesos at the contribution rate and shows the conversion (RN-06, RN-08)", async () => {
    const estimate = await estimateSaving(deps, { amount: mxn(50_000), frequency: SAVING_FREQUENCY.WEEKLY });

    expect(estimate.perCharge).toEqual(usd(2_710));
    expect(estimate.annualContribution).toEqual(usd(140_920));
    expect(estimate.quote).toMatchObject({ source: mxn(50_000), target: usd(2_710), appliedRate: 18.45 });
  });

  it("holds pesos to the $50 minimum (RN-02) and refuses amounts that are not positive", async () => {
    await expectReason(
      estimateSaving(deps, { amount: mxn(4_999), frequency: SAVING_FREQUENCY.MONTHLY }),
      CALCULATOR_ERROR.BELOW_MINIMUM,
    );
    expect((await estimateSaving(deps, { amount: mxn(5_000), frequency: SAVING_FREQUENCY.MONTHLY })).perCharge).toEqual(
      usd(271),
    );
    await expectReason(
      estimateSaving(deps, { amount: usd(0), frequency: SAVING_FREQUENCY.MONTHLY }),
      CALCULATOR_ERROR.INVALID_AMOUNT,
    );
  });
});
