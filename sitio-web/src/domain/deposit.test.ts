import { describe, expect, it } from "vitest";
import { BelowMinimumContributionError, PAYMENT_METHOD, quoteDeposit } from "./deposit";
import { mxn, usd } from "./money";

const rates = { appliedRate: 18.45, referenceRate: 18.2 };

describe("deposit quote (RF-11, RN-08, RN-09, RN-22)", () => {
  it("adds the store fee on top and converts only the amount saved", () => {
    const quote = quoteDeposit({ amount: mxn(18_450), method: PAYMENT_METHOD.OXXO_CASH, thirdPartyFee: mxn(1_200), ...rates });

    expect(quote.method).toBe(PAYMENT_METHOD.OXXO_CASH);
    expect(quote.amount).toEqual(mxn(18_450));
    expect(quote.thirdPartyFee).toEqual(mxn(1_200));
    expect(quote.totalToPay).toEqual(mxn(19_650));
    expect(quote.exchange.target).toEqual(usd(1_000));
    expect(quote.exchange.margin).toEqual(mxn(250));
  });

  it("transfers and cards without third-party fees pay exactly the amount", () => {
    const quote = quoteDeposit({ amount: mxn(5_000), method: PAYMENT_METHOD.TRANSFER, thirdPartyFee: mxn(0), ...rates });

    expect(quote.totalToPay).toEqual(mxn(5_000));
  });

  it("RN-02: rejects less than $50 pesos", () => {
    expect(() =>
      quoteDeposit({ amount: mxn(4_999), method: PAYMENT_METHOD.DEBIT_CARD, thirdPartyFee: mxn(0), ...rates }),
    ).toThrow(BelowMinimumContributionError);
  });

  it("accepts exactly $50 pesos", () => {
    const quote = quoteDeposit({ amount: mxn(5_000), method: PAYMENT_METHOD.OXXO_CASH, thirdPartyFee: mxn(1_200), ...rates });

    expect(quote.exchange.target).toEqual(usd(271));
  });
});
