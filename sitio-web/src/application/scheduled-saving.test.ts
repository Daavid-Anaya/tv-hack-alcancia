import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "@/domain/account";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { pocketBalance } from "@/domain/ledger";
import { usd } from "@/domain/money";
import { POCKET } from "@/domain/pocket";
import { PAYOUT_METHOD } from "@/domain/recipient";
import {
  InvalidScheduledSavingChangeError,
  MissingChargeAuthorizationError,
  SAVING_FREQUENCY,
  SCHEDULED_SAVING_STATUS,
  activateScheduledSaving,
} from "@/domain/scheduled-saving";
import { RISK_LEVEL } from "@/domain/strategy";
import {
  CONTRIBUTOR_ERROR,
  ContributorError,
  RELATIONSHIP,
  acceptContributor,
  declareRelationship,
  declineContributor,
  inviteContributor,
} from "@/domain/contributor";
import { createReceiver, openReceiverWallet, type Receiver } from "@/domain/receiver";
import { SAVING_DESTINATION } from "@/domain/scheduled-saving";
import type { AccountRepository } from "./ports/account-repository";
import { CHAT_EVENT, type ReceiverRepository, type ReceiverState } from "./whatsapp";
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
    recipients: [{ id: "r1", name: "María López", phone: "+522221234567", payoutMethod: PAYOUT_METHOD.SPIN_OXXO }],
    createdAt: opened,
  });
}

const MARY_PHONE = "+522221234567";

/** Doña Mary with her wallet; she accepted Rosa as contributor unless `accepted` is false. */
function mary(accepted = true): ReceiverState {
  const wallet = openAccount({
    id: "w1",
    phone: MARY_PHONE,
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "María López", verifiedAt: opened },
    riskProfile: { score: 6, level: RISK_LEVEL.LOW },
    scheduledSaving: null,
    recipients: [],
    createdAt: opened,
  });
  const withWallet = openReceiverWallet(createReceiver({ phone: MARY_PHONE, name: "María López" }), {
    wallet,
    authorization: { expressConsent: true, chargeAccount: "Tarjeta Spin", authorizedAt: opened },
  });
  const invited = inviteContributor(withWallet, { phone: "+523312345678", name: "Rosa Hernández", at: opened });
  const declared = declareRelationship(invited, {
    phone: "+523312345678",
    relationship: RELATIONSHIP.CHILD,
    identityVerified: true,
    at: opened,
  });
  const receiver: Receiver = accepted ? acceptContributor(declared, "+523312345678", opened) : declared;
  return { receiver, conversation: [], pending: null };
}

const toMary = { kind: SAVING_DESTINATION.FAMILY_WALLET, receiverPhone: MARY_PHONE, receiverName: "María López" };

function setup(initial: Account | null = rosa(), family: ReceiverState | null = null) {
  let stored = initial;
  const receivers = new Map<string, ReceiverState>(family ? [[family.receiver.phone, family]] : []);
  const receiverRepository: ReceiverRepository = {
    load: async (phone) => receivers.get(phone) ?? null,
    save: async (state) => void receivers.set(state.receiver.phone, state),
    clear: async () => receivers.clear(),
  };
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
    receivers: receiverRepository,
    clock: { now: () => now },
    ids: { next: () => `id${n++}` },
  };
  return {
    deps,
    stored: () => stored,
    family: () => receivers.get(MARY_PHONE)!,
    setFamily: (state: ReceiverState) => void receivers.set(state.receiver.phone, state),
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
        familyWallet: null,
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

describe("a scheduled saving for a family wallet (F10 step 4, RN-05)", () => {
  it("offers only the family wallets that accepted her as contributor", async () => {
    expect((await loadSavingPlan(setup(rosa(), mary()).deps)).familyWallets).toEqual([
      { receiverPhone: MARY_PHONE, receiverName: "María López" },
    ]);
    expect((await loadSavingPlan(setup(rosa(), mary(false)).deps)).familyWallets).toEqual([]);
  });

  it("lands each charge in her wallet split 30/70 and tells her in WhatsApp, without touching the own wallet", async () => {
    const { deps, stored, family, advanceTo } = setup(rosa(false), mary());
    await activateSaving(deps, {
      proposal: { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY },
      chargeAccount: "Tarjeta terminación 4242",
      expressConsent: true,
      destination: toMary,
    });
    advanceTo("2026-11-28T12:00:00.000Z");

    const charges = await processScheduledCharges(deps);

    expect(charges).toEqual([
      {
        id: "id0",
        amount: usd(2_500),
        chargedAt: "2026-11-28T12:00:00.000Z",
        emergency: null,
        longTerm: null,
        familyWallet: { receiverPhone: MARY_PHONE, receiverName: "María López" },
      },
    ]);
    expect(stored()!.ledger).toEqual([]);
    expect(pocketBalance(family().receiver.wallet!.ledger, POCKET.EMERGENCY)).toEqual(usd(750));
    expect(pocketBalance(family().receiver.wallet!.ledger, POCKET.LONG_TERM)).toEqual(usd(1_750));
    expect(family().conversation.map((event) => event.type)).toEqual([CHAT_EVENT.CONTRIBUTOR_DEPOSIT]);
    expect(family().conversation[0]).toMatchObject({ name: "Rosa Hernández", amount: usd(2_500), total: usd(2_500) });
    expect(await processScheduledCharges(deps)).toEqual([]);
  });

  it("refuses a family wallet that has not accepted her", async () => {
    const { deps } = setup(rosa(false), mary(false));
    await expect(
      activateSaving(deps, {
        proposal: { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY },
        chargeAccount: "Tarjeta terminación 4242",
        expressConsent: true,
        destination: toMary,
      }),
    ).rejects.toMatchObject({ reason: CONTRIBUTOR_ERROR.NOT_ACCEPTED });
    await expect(
      changeSaving(
        setup(rosa(), mary(false)).deps,
        { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY },
        true,
        toMary,
      ),
    ).rejects.toThrow(ContributorError);
  });

  it("charges nothing once she stops accepting her, and the date moves on", async () => {
    const { deps, stored, family, setFamily, advanceTo } = setup(rosa(), mary());
    await changeSaving(deps, { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY }, true, toMary);
    setFamily({ ...family(), receiver: declineContributor(family().receiver, "+523312345678") });
    advanceTo("2026-11-28T12:00:00.000Z");

    expect(await processScheduledCharges(deps)).toEqual([]);
    expect(stored()!.scheduledSaving?.nextChargeAt).toBe("2026-12-12T12:00:00.000Z");
    expect(family().receiver.wallet!.ledger).toEqual([]);
  });
});
