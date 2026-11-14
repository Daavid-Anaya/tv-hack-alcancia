import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "./account";
import { IDENTITY_DOCUMENT } from "./identity";
import { pocketBalance } from "./ledger";
import { usd } from "./money";
import { POCKET } from "./pocket";
import {
  InvalidScheduledSavingChangeError,
  NOTICE_DAYS_BEFORE_CHARGE,
  SAVING_DESTINATION,
  SAVING_FREQUENCY,
  SCHEDULED_SAVING_STATUS,
  activateScheduledSaving,
  cancelScheduledSaving,
  changeScheduledSaving,
  nextChargeDate,
  pauseScheduledSaving,
  resumeScheduledSaving,
  settleScheduledCharges,
  upcomingCharge,
} from "./scheduled-saving";
import { RISK_LEVEL } from "./strategy";

const authorizedAt = "2026-11-14T12:00:00.000Z";

function juan(): Account {
  return openAccount({
    id: "a1",
    phone: "+13125550199",
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Juan Pérez", verifiedAt: authorizedAt },
    riskProfile: { score: 10, level: RISK_LEVEL.MODERATE },
    scheduledSaving: activateScheduledSaving(
      { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY },
      { expressConsent: true, chargeAccount: "Tarjeta terminación 4242", authorizedAt },
    ),
    recipients: [],
    createdAt: authorizedAt,
  });
}

function ids() {
  let n = 0;
  return () => `id${n++}`;
}

describe("nextChargeDate", () => {
  it("adds a week, two weeks or a month, keeping the end of short months", () => {
    expect(nextChargeDate("2026-11-14T12:00:00.000Z", SAVING_FREQUENCY.WEEKLY)).toBe("2026-11-21T12:00:00.000Z");
    expect(nextChargeDate("2026-11-14T12:00:00.000Z", SAVING_FREQUENCY.BIWEEKLY)).toBe("2026-11-28T12:00:00.000Z");
    expect(nextChargeDate("2026-11-14T12:00:00.000Z", SAVING_FREQUENCY.MONTHLY)).toBe("2026-12-14T12:00:00.000Z");
    expect(nextChargeDate("2027-01-31T12:00:00.000Z", SAVING_FREQUENCY.MONTHLY)).toBe("2027-02-28T12:00:00.000Z");
  });
});

describe("upcomingCharge (F9 step 4)", () => {
  it("tells amount and date, and the notice goes out two days before", () => {
    const saving = juan().scheduledSaving!;
    expect(NOTICE_DAYS_BEFORE_CHARGE).toBe(2);
    expect(upcomingCharge(saving, new Date("2026-11-25T12:00:00.000Z"))).toEqual({
      amount: usd(2_500),
      date: "2026-11-28T12:00:00.000Z",
      noticeSent: false,
    });
    expect(upcomingCharge(saving, new Date("2026-11-26T12:00:00.000Z"))?.noticeSent).toBe(true);
  });

  it("has nothing coming while paused or cancelled", () => {
    const paused = pauseScheduledSaving(juan().scheduledSaving!);
    expect(upcomingCharge(paused, new Date(authorizedAt))).toBeNull();
    expect(upcomingCharge(cancelScheduledSaving(paused), new Date(authorizedAt))).toBeNull();
  });
});

describe("settleScheduledCharges (F9 step 5)", () => {
  it("charges every due date and splits each charge between the pockets (RN-03)", () => {
    const charged = settleScheduledCharges(juan(), new Date("2026-12-12T12:00:00.000Z"), ids());

    expect(charged.scheduledSaving?.charges).toEqual([
      {
        id: "id0",
        amount: usd(2_500),
        chargedAt: "2026-11-28T12:00:00.000Z",
        emergency: usd(750),
        longTerm: usd(1_750),
        familyWallet: null,
      },
      {
        id: "id3",
        amount: usd(2_500),
        chargedAt: "2026-12-12T12:00:00.000Z",
        emergency: usd(750),
        longTerm: usd(1_750),
        familyWallet: null,
      },
    ]);
    expect(charged.scheduledSaving?.nextChargeAt).toBe("2026-12-26T12:00:00.000Z");
    expect(pocketBalance(charged.ledger, POCKET.EMERGENCY)).toEqual(usd(1_500));
    expect(pocketBalance(charged.ledger, POCKET.LONG_TERM)).toEqual(usd(3_500));
  });

  it("changes nothing before the next charge", () => {
    const account = juan();
    expect(settleScheduledCharges(account, new Date("2026-11-27T12:00:00.000Z"), ids())).toBe(account);
  });

  it("skips the dates that pass while paused, without charging", () => {
    const account = juan();
    const paused = { ...account, scheduledSaving: pauseScheduledSaving(account.scheduledSaving!) };
    const later = settleScheduledCharges(paused, new Date("2026-12-12T12:00:00.000Z"), ids());

    expect(later.ledger).toEqual([]);
    expect(later.scheduledSaving?.nextChargeAt).toBe("2026-12-26T12:00:00.000Z");
  });
});

describe("managing the scheduled saving (F9 step 6)", () => {
  const saving = () => juan().scheduledSaving!;

  it("pauses and resumes with one tap", () => {
    const paused = pauseScheduledSaving(saving());
    expect(paused.status).toBe(SCHEDULED_SAVING_STATUS.PAUSED);
    expect(resumeScheduledSaving(paused).status).toBe(SCHEDULED_SAVING_STATUS.ACTIVE);
  });

  it("changes amount and frequency only with a new express authorization, keeping the next date", () => {
    const changeAt = "2026-11-20T09:00:00.000Z";
    const changed = changeScheduledSaving(
      saving(),
      { amount: usd(5_000), frequency: SAVING_FREQUENCY.MONTHLY },
      { expressConsent: true, authorizedAt: changeAt },
    );
    expect(changed).toMatchObject({
      amount: usd(5_000),
      frequency: SAVING_FREQUENCY.MONTHLY,
      authorizedAt: changeAt,
      nextChargeAt: "2026-11-28T12:00:00.000Z",
    });

    expect(() =>
      changeScheduledSaving(
        saving(),
        { amount: usd(5_000), frequency: SAVING_FREQUENCY.MONTHLY },
        { expressConsent: false, authorizedAt: changeAt },
      ),
    ).toThrow(InvalidScheduledSavingChangeError);
    expect(() =>
      changeScheduledSaving(
        saving(),
        { amount: usd(0), frequency: SAVING_FREQUENCY.MONTHLY },
        { expressConsent: true, authorizedAt: changeAt },
      ),
    ).toThrow(InvalidScheduledSavingChangeError);
  });

  it("cancels for good: a cancelled saving cannot be paused, resumed or changed", () => {
    const cancelled = cancelScheduledSaving(saving());
    expect(cancelled.status).toBe(SCHEDULED_SAVING_STATUS.CANCELLED);
    expect(() => resumeScheduledSaving(cancelled)).toThrow(InvalidScheduledSavingChangeError);
    expect(() => pauseScheduledSaving(cancelled)).toThrow(InvalidScheduledSavingChangeError);
  });
});

describe("a scheduled saving for a family wallet (F10 step 4, RN-05)", () => {
  const mary = { kind: SAVING_DESTINATION.FAMILY_WALLET, receiverPhone: "+522221234567", receiverName: "María López" };

  function toMary(): Account {
    const account = juan();
    return { ...account, scheduledSaving: { ...account.scheduledSaving!, destination: mary } };
  }

  it("charges without touching his own wallet and without knowing her split", () => {
    const charged = settleScheduledCharges(toMary(), new Date("2026-11-28T12:00:00.000Z"), ids(), {
      canDeliverToFamily: true,
    });

    expect(charged.scheduledSaving?.charges).toEqual([
      {
        id: "id0",
        amount: usd(2_500),
        chargedAt: "2026-11-28T12:00:00.000Z",
        emergency: null,
        longTerm: null,
        familyWallet: { receiverPhone: "+522221234567", receiverName: "María López" },
      },
    ]);
    expect(charged.ledger).toEqual([]);
  });

  it("lets the dates pass without charging while he cannot deposit there", () => {
    const charged = settleScheduledCharges(toMary(), new Date("2026-11-28T12:00:00.000Z"), ids());

    expect(charged.scheduledSaving?.charges).toEqual([]);
    expect(charged.scheduledSaving?.nextChargeAt).toBe("2026-12-12T12:00:00.000Z");
  });

  it("changing the destination needs the express authorization again and keeps the date", () => {
    const saving = juan().scheduledSaving!;
    const changed = changeScheduledSaving(
      saving,
      { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY },
      { expressConsent: true, authorizedAt: "2026-11-20T09:00:00.000Z" },
      mary,
    );

    expect(changed).toMatchObject({ destination: mary, nextChargeAt: saving.nextChargeAt });
    expect(() =>
      changeScheduledSaving(
        saving,
        { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY },
        { expressConsent: false, authorizedAt: "2026-11-20T09:00:00.000Z" },
        mary,
      ),
    ).toThrow(InvalidScheduledSavingChangeError);
    expect(
      changeScheduledSaving(
        saving,
        { amount: usd(5_000), frequency: SAVING_FREQUENCY.MONTHLY },
        {
          expressConsent: true,
          authorizedAt: "2026-11-20T09:00:00.000Z",
        },
      ).destination,
    ).toEqual({ kind: SAVING_DESTINATION.OWN_WALLET });
  });
});
