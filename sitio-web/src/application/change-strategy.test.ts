import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "@/domain/account";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { RISK_LEVEL, STRATEGY_ID, type StrategyId } from "@/domain/strategy";
import { DECISION_CHANNEL } from "@/domain/strategy-change";
import type { StrategySummary } from "@/domain/strategy-results";
import type { AccountRepository } from "./ports/account-repository";
import { NoAccountError } from "./send-money";
import {
  STRATEGY_CHANGE_CHECK,
  confirmStrategyChange,
  loadStrategyChoices,
  sendStrategyChangeCode,
  type ChangeStrategyDeps,
} from "./change-strategy";

const at = "2026-11-14T15:30:00.000Z";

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

const results = (id: StrategyId) => ({ reportId: `report-${id}`, cagr: 0.07, maxDrawdown: -0.78 }) as StrategySummary;

function setup(initial: Account | null = rosa()) {
  let stored = initial;
  let sentTo: string | null = null;
  const accounts: AccountRepository = {
    load: async () => stored,
    save: async (account) => {
      stored = account;
    },
    clear: async () => {
      stored = null;
    },
  };
  const deps: ChangeStrategyDeps = {
    accounts,
    otp: {
      send: async (phone) => {
        sentTo = phone;
        return { phone, demoCode: "123456" };
      },
      verify: async (phone, code) => phone === sentTo && code === "123456",
    },
    clock: { now: () => new Date(at) },
    ids: { next: () => "change-1" },
    strategyResults: { summary: results },
  };
  return { deps, stored: () => stored };
}

describe("loadStrategyChoices (F7 steps 1 and 2)", () => {
  it("shows the current strategy, the profile's and the three to compare with their results", async () => {
    const { deps } = setup();
    const choices = await loadStrategyChoices(deps);

    expect(choices.currentId).toBe(STRATEGY_ID.TAVAN);
    expect(choices.profile).toEqual({ level: RISK_LEVEL.MODERATE, strategyId: STRATEGY_ID.TAVAN });
    expect(choices.options.map((option) => [option.strategy.id, option.results.reportId])).toEqual([
      [STRATEGY_ID.KHATAR, "report-khatar"],
      [STRATEGY_ID.TAVAN, "report-tavan"],
      [STRATEGY_ID.KIVUN, "report-kivun"],
    ]);
    expect(choices.history).toEqual([]);
  });

  it("needs an account", async () => {
    await expect(loadStrategyChoices(setup(null).deps)).rejects.toThrow(NoAccountError);
  });
});

describe("confirmStrategyChange (F7 steps 4 to 6)", () => {
  it("sends the code to the holder's phone", async () => {
    expect(await sendStrategyChangeCode(setup().deps)).toEqual({ phone: "+523312345678", demoCode: "123456" });
  });

  it("changes outside the profile with the express decision and the code, recorded for the web", async () => {
    const { deps, stored } = setup();
    await sendStrategyChangeCode(deps);

    const change = await confirmStrategyChange(deps, {
      to: STRATEGY_ID.KIVUN,
      outsideProfileConfirmed: true,
      code: " 123456 ",
    });

    expect(change).toEqual({
      id: "change-1",
      from: STRATEGY_ID.TAVAN,
      to: STRATEGY_ID.KIVUN,
      profileStrategyId: STRATEGY_ID.TAVAN,
      outsideProfile: true,
      channel: DECISION_CHANNEL.WEB,
      decidedAt: at,
    });
    expect(stored()?.strategyId).toBe(STRATEGY_ID.KIVUN);
    expect((await loadStrategyChoices(deps)).history).toEqual([change]);
  });

  it("asks for the express decision before checking the code, so the code is not spent", async () => {
    const { deps, stored } = setup();
    const before = stored();
    await sendStrategyChangeCode(deps);

    await expect(
      confirmStrategyChange(deps, { to: STRATEGY_ID.KIVUN, outsideProfileConfirmed: false, code: "123456" }),
    ).rejects.toMatchObject({ check: STRATEGY_CHANGE_CHECK.PROFILE_CONFIRMATION });
    expect(stored()).toBe(before);
  });

  it("refuses a wrong code and changes nothing", async () => {
    const { deps, stored } = setup();
    const before = stored();
    await sendStrategyChangeCode(deps);

    await expect(
      confirmStrategyChange(deps, { to: STRATEGY_ID.KIVUN, outsideProfileConfirmed: true, code: "000000" }),
    ).rejects.toMatchObject({ check: STRATEGY_CHANGE_CHECK.CODE });
    expect(stored()).toBe(before);
  });

  it("refuses the strategy already in place", async () => {
    const { deps } = setup();
    await sendStrategyChangeCode(deps);

    await expect(
      confirmStrategyChange(deps, { to: STRATEGY_ID.TAVAN, outsideProfileConfirmed: false, code: "123456" }),
    ).rejects.toMatchObject({ check: STRATEGY_CHANGE_CHECK.SAME_STRATEGY });
  });
});
