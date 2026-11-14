import { describe, expect, it } from "vitest";
import { AccountOpeningError, openAccount, type OpenAccountInput } from "./account";
import { IDENTITY_DOCUMENT } from "./identity";
import { RISK_LEVEL, STRATEGY_ID } from "./strategy";

const at = "2026-11-13T12:00:00.000Z";

const input: OpenAccountInput = {
  id: "a1",
  phone: "+12135550199",
  identity: { documentType: IDENTITY_DOCUMENT.CONSULAR_ID, verifiedAt: at },
  riskProfile: { score: 10, level: RISK_LEVEL.MODERATE },
  scheduledSaving: null,
  recipients: [],
  createdAt: at,
};

describe("account opening", () => {
  it("assigns the strategy of the risk profile and starts with an empty ledger", () => {
    const account = openAccount(input);

    expect(account.strategyId).toBe(STRATEGY_ID.TAVAN);
    expect(account.ledger).toEqual([]);
    expect(account.phone).toBe("+12135550199");
  });

  it("RF-02: cannot open without a verified identity", () => {
    expect(() => openAccount({ ...input, identity: null })).toThrow(AccountOpeningError);
  });

  it("RN-11: cannot open without a risk profile", () => {
    expect(() => openAccount({ ...input, riskProfile: null })).toThrow(AccountOpeningError);
  });
});
