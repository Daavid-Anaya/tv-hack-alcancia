import { describe, expect, it } from "vitest";
import { AccountOpeningError, openAccount, previewContribution, recordContribution, type OpenAccountInput } from "./account";
import { MOVEMENT_KIND } from "./ledger";
import { usd } from "./money";
import { POCKET } from "./pocket";
import { IDENTITY_DOCUMENT } from "./identity";
import { RISK_LEVEL, STRATEGY_ID } from "./strategy";

const at = "2026-11-13T12:00:00.000Z";

const input: OpenAccountInput = {
  id: "a1",
  phone: "+12135550199",
  identity: { documentType: IDENTITY_DOCUMENT.CONSULAR_ID, holderName: "Juan Pérez", verifiedAt: at },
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

  it("starts without transfers", () => {
    expect(openAccount(input).remittances).toEqual([]);
  });
});

describe("recording a contribution (RN-03, RN-04)", () => {
  const ids = () => {
    let next = 0;
    return () => `e${++next}`;
  };

  it("splits 30/70 into ledger entries", () => {
    const account = recordContribution(openAccount(input), { amount: usd(10_000), nextId: ids(), occurredAt: at });

    expect(account.ledger).toEqual([
      { id: "e1", pocket: POCKET.EMERGENCY, kind: MOVEMENT_KIND.CONTRIBUTION, amount: usd(3_000), occurredAt: at },
      { id: "e2", pocket: POCKET.LONG_TERM, kind: MOVEMENT_KIND.CONTRIBUTION, amount: usd(7_000), occurredAt: at },
    ]);
  });

  it("skips the empty pocket when the whole amount goes to one pocket", () => {
    const account = recordContribution(openAccount(input), {
      amount: usd(10_000),
      chosenPocket: POCKET.LONG_TERM,
      nextId: ids(),
      occurredAt: at,
    });

    expect(account.ledger).toEqual([
      { id: "e1", pocket: POCKET.LONG_TERM, kind: MOVEMENT_KIND.CONTRIBUTION, amount: usd(10_000), occurredAt: at },
    ]);
  });

  it("previews the split without changing the account", () => {
    const opened = openAccount(input);

    expect(previewContribution(opened, usd(10_000))).toEqual({ emergency: usd(3_000), longTerm: usd(7_000) });
    expect(opened.ledger).toEqual([]);
  });
});
