import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "@/domain/account";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { pocketBalance } from "@/domain/ledger";
import { usd } from "@/domain/money";
import { POCKET } from "@/domain/pocket";
import {
  InvalidScheduledSavingChangeError,
  MissingChargeAuthorizationError,
  SAVING_FREQUENCY,
  SCHEDULED_SAVING_STATUS,
  activateScheduledSaving,
} from "@/domain/scheduled-saving";
import { RISK_LEVEL } from "@/domain/strategy";
import type { AccountRepository } from "./ports/account-repository";
import {
  activateSaving,
  cancelSaving,
  changeSaving,
  loadSavingPlan,
  pauseSaving,
  processScheduledCharges,
  resumeSaving,
  type ScheduledSavingDeps,
} from "./scheduled-saving";
import { NoAccountError } from "./send-money";

const opened = "2026-11-14T12:00:00.000Z";

function rosa(withSaving = true): Account {
  return openAccount({
    id: "a1",
    phone: "+523312345678",
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Rosa Hernández", verifiedAt: opened },
    riskProfile: { score: 10, level: RISK_LEVEL.MODERATE },
    scheduledSaving: withSaving
      ? activateScheduledSaving(
          { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY },
          { expressConsent: true, chargeAccount: "Tarjeta terminación 4242", authorizedAt: opened },
        )
      : null,
    recipients: [],
    createdAt: opened,
  });
}

function setup(initial: Account | null = rosa()) {
  let stored = initial;
  let now = new Date(opened);
  let n = 0;
  const accounts: AccountRepository = {
    load: async () => stored,
    save: async (account) => {
      stored = account;
    },
    clear: async () => {
      stored = null;
    },
  };
  const deps: ScheduledSavingDeps = {
    accounts,
    clock: { now: () => now },
    ids: { next: () => `id${n++}` },
  };
  return {
    deps,
    stored: () => stored,
    advanceTo: (iso: string) => {
      now = new Date(iso);
    },
  };
}

describe("loadSavingPlan (F9 steps 1 and 4)", () => {
  it("shows the saving, its next charge and whether the notice went out", async () => {
    const { deps, advanceTo } = setup();
    const plan = await loadSavingPlan(deps);

    expect(plan.holderName).toBe("Rosa Hernández");
    expect(plan.saving?.status).toBe(SCHEDULED_SAVING_STATUS.ACTIVE);
    expect(plan.upcoming).toEqual({ amount: usd(2_500), date: "2026-11-28T12:00:00.000Z", noticeSent: false });
    expect(plan.proposal).toEqual({ amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY });

    advanceTo("2026-11-26T13:00:00.000Z");
    expect((await loadSavingPlan(deps)).upcoming?.noticeSent).toBe(true);
  });

  it("needs an account", async () => {
    await expect(loadSavingPlan(setup(null).deps)).rejects.toThrow(NoAccountError);
  });
});

describe("processScheduledCharges (F9 step 5)", () => {
  it("charges what is due, splits it and saves the account once", async () => {
    const { deps, stored, advanceTo } = setup();
    advanceTo("2026-11-28T12:00:00.000Z");

    const charges = await processScheduledCharges(deps);

    expect(charges).toEqual([
      {
        id: "id0",
        amount: usd(2_500),
        chargedAt: "2026-11-28T12:00:00.000Z",
        emergency: usd(750),
        longTerm: usd(1_750),
      },
    ]);
    expect(pocketBalance(stored()!.ledger, POCKET.LONG_TERM)).toEqual(usd(1_750));
    expect(await processScheduledCharges(deps)).toEqual([]);
  });

  it("does nothing without an account", async () => {
    expect(await processScheduledCharges(setup(null).deps)).toEqual([]);
  });
});

describe("managing the saving with one tap (F9 step 6)", () => {
  it("pauses, so the due date passes without a charge, and resumes", async () => {
    const { deps, stored, advanceTo } = setup();
    await pauseSaving(deps);
    advanceTo("2026-11-29T12:00:00.000Z");

    const paused = await loadSavingPlan(deps);
    expect(paused.saving?.status).toBe(SCHEDULED_SAVING_STATUS.PAUSED);
    expect(paused.upcoming).toBeNull();
    expect(stored()!.ledger).toEqual([]);

    await resumeSaving(deps);
    expect((await loadSavingPlan(deps)).upcoming?.date).toBe("2026-12-12T12:00:00.000Z");
  });

  it("changes amount and frequency with a new authorization", async () => {
    const { deps, advanceTo } = setup();
    advanceTo("2026-11-20T09:00:00.000Z");

    await changeSaving(deps, { amount: usd(5_000), frequency: SAVING_FREQUENCY.MONTHLY }, true);
    expect((await loadSavingPlan(deps)).saving).toMatchObject({
      amount: usd(5_000),
      frequency: SAVING_FREQUENCY.MONTHLY,
      authorizedAt: "2026-11-20T09:00:00.000Z",
    });
    await expect(changeSaving(deps, { amount: usd(1_000), frequency: SAVING_FREQUENCY.WEEKLY }, false)).rejects.toThrow(
      InvalidScheduledSavingChangeError,
    );
  });

  it("cancels, and a new one can be activated keeping the past charges", async () => {
    const { deps, advanceTo } = setup();
    advanceTo("2026-11-28T12:00:00.000Z");
    await processScheduledCharges(deps);
    await cancelSaving(deps);
    expect((await loadSavingPlan(deps)).saving?.status).toBe(SCHEDULED_SAVING_STATUS.CANCELLED);

    await activateSaving(deps, {
      proposal: { amount: usd(3_000), frequency: SAVING_FREQUENCY.WEEKLY },
      chargeAccount: "Tarjeta terminación 5555",
      expressConsent: true,
    });
    const plan = await loadSavingPlan(deps);
    expect(plan.saving).toMatchObject({
      status: SCHEDULED_SAVING_STATUS.ACTIVE,
      amount: usd(3_000),
      chargeAccount: "Tarjeta terminación 5555",
      nextChargeAt: "2026-12-05T12:00:00.000Z",
    });
    expect(plan.saving?.charges).toHaveLength(1);
  });

  it("activates for someone who skipped it at registration, only with express consent", async () => {
    const { deps } = setup(rosa(false));
    expect((await loadSavingPlan(deps)).saving).toBeNull();

    await expect(
      activateSaving(deps, {
        proposal: { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY },
        chargeAccount: "Tarjeta terminación 4242",
        expressConsent: false,
      }),
    ).rejects.toThrow(MissingChargeAuthorizationError);
  });
});
