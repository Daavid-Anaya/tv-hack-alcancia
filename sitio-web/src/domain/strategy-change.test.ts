import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "./account";
import { IDENTITY_DOCUMENT } from "./identity";
import { RISK_LEVEL, STRATEGY_ID } from "./strategy";
import {
  DECISION_CHANNEL,
  InvalidStrategyChangeError,
  STRATEGY_CHANGE_PROBLEM,
  changeStrategy,
  profileStrategyId,
} from "./strategy-change";

const at = "2026-11-14T15:30:00.000Z";

/** Rosa, moderate profile: TAVAN is her strategy. */
function rosa(): Account {
  return openAccount({
    id: "a1",
    phone: "+523312345678",
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Rosa Hernández", verifiedAt: at },
    riskProfile: { score: 10, level: RISK_LEVEL.MODERATE },
    scheduledSaving: null,
    recipients: [],
    createdAt: at,
  });
}

const input = { id: "c1", channel: DECISION_CHANNEL.WEB, now: new Date(at), outsideProfileConfirmed: false };

describe("changeStrategy (F7, RN-11, RNF-07)", () => {
  it("starts with the strategy of the profile and no recorded changes", () => {
    expect(rosa().strategyId).toBe(STRATEGY_ID.TAVAN);
    expect(profileStrategyId(rosa())).toBe(STRATEGY_ID.TAVAN);
    expect(rosa().strategyChanges).toEqual([]);
  });

  it("asks for the express decision when the new strategy is not the profile's", () => {
    expect(() => changeStrategy(rosa(), { ...input, to: STRATEGY_ID.KIVUN })).toThrow(
      expect.objectContaining({ problem: STRATEGY_CHANGE_PROBLEM.MISSING_CONFIRMATION }),
    );
  });

  it("records the express decision with date, time and channel", () => {
    const changed = changeStrategy(rosa(), { ...input, to: STRATEGY_ID.KIVUN, outsideProfileConfirmed: true });

    expect(changed.strategyId).toBe(STRATEGY_ID.KIVUN);
    expect(changed.strategyChanges).toEqual([
      {
        id: "c1",
        from: STRATEGY_ID.TAVAN,
        to: STRATEGY_ID.KIVUN,
        profileStrategyId: STRATEGY_ID.TAVAN,
        outsideProfile: true,
        channel: DECISION_CHANNEL.WEB,
        decidedAt: at,
      },
    ]);
  });

  it("goes back to the profile's strategy without the extra confirmation", () => {
    const away = changeStrategy(rosa(), { ...input, to: STRATEGY_ID.KHATAR, outsideProfileConfirmed: true });
    const back = changeStrategy(away, { ...input, id: "c2", to: STRATEGY_ID.TAVAN });

    expect(back.strategyId).toBe(STRATEGY_ID.TAVAN);
    expect(back.strategyChanges[1]).toMatchObject({
      from: STRATEGY_ID.KHATAR,
      to: STRATEGY_ID.TAVAN,
      outsideProfile: false,
    });
  });

  it("refuses the strategy it already has", () => {
    expect(() => changeStrategy(rosa(), { ...input, to: STRATEGY_ID.TAVAN })).toThrow(InvalidStrategyChangeError);
  });
});
