import { describe, expect, it } from "vitest";
import { usd } from "./money";
import {
  DEFAULT_SCHEDULED_SAVING_PROPOSAL,
  MissingChargeAuthorizationError,
  SAVING_FREQUENCY,
  SAVING_DESTINATION,
  SCHEDULED_SAVING_STATUS,
  activateScheduledSaving,
  annualSavingAmount,
} from "./scheduled-saving";

const at = "2026-11-13T12:00:00.000Z";
const card = "Tarjeta de débito terminación 4242";

describe("RF-10 / RN-01 scheduled saving", () => {
  it("proposes $25 USD every two weeks by default (CF-01 assumption)", () => {
    expect(DEFAULT_SCHEDULED_SAVING_PROPOSAL).toEqual({
      amount: usd(2_500),
      frequency: SAVING_FREQUENCY.BIWEEKLY,
    });
  });

  it("activates only with the user's express authorization and keeps its record", () => {
    expect(
      activateScheduledSaving(DEFAULT_SCHEDULED_SAVING_PROPOSAL, {
        expressConsent: true,
        chargeAccount: card,
        authorizedAt: at,
      }),
    ).toEqual({
      amount: usd(2_500),
      frequency: SAVING_FREQUENCY.BIWEEKLY,
      chargeAccount: card,
      authorizedAt: at,
      status: SCHEDULED_SAVING_STATUS.ACTIVE,
      destination: { kind: SAVING_DESTINATION.OWN_WALLET },
      nextChargeAt: "2026-11-27T12:00:00.000Z",
      charges: [],
    });
  });

  it("never activates without express consent or a charge account", () => {
    expect(() =>
      activateScheduledSaving(DEFAULT_SCHEDULED_SAVING_PROPOSAL, {
        expressConsent: false,
        chargeAccount: card,
        authorizedAt: at,
      }),
    ).toThrow(MissingChargeAuthorizationError);

    expect(() =>
      activateScheduledSaving(DEFAULT_SCHEDULED_SAVING_PROPOSAL, {
        expressConsent: true,
        chargeAccount: "   ",
        authorizedAt: at,
      }),
    ).toThrow(MissingChargeAuthorizationError);
  });

  it("rejects amounts that are not positive", () => {
    expect(() =>
      activateScheduledSaving(
        { amount: usd(0), frequency: SAVING_FREQUENCY.WEEKLY },
        { expressConsent: true, chargeAccount: card, authorizedAt: at },
      ),
    ).toThrow(MissingChargeAuthorizationError);
  });
});

describe("yearly amount of a scheduled saving", () => {
  it("multiplies the amount by the charges per year", () => {
    expect(annualSavingAmount({ amount: usd(2_500), frequency: SAVING_FREQUENCY.WEEKLY })).toEqual(usd(130_000));
    expect(annualSavingAmount({ amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY })).toEqual(usd(65_000));
    expect(annualSavingAmount({ amount: usd(2_500), frequency: SAVING_FREQUENCY.MONTHLY })).toEqual(usd(30_000));
  });
});
