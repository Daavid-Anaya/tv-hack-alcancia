import { describe, expect, it } from "vitest";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { usd } from "@/domain/money";
import { PAYOUT_METHOD } from "@/domain/recipient";
import { RISK_QUESTIONNAIRE } from "@/domain/risk-profile";
import { SAVING_FREQUENCY, SCHEDULED_SAVING_STATUS } from "@/domain/scheduled-saving";
import { STRATEGY_ID } from "@/domain/strategy";
import type { Account } from "@/domain/account";
import type { AccountRepository } from "./ports/account-repository";
import { KYC_REJECTION_REASON, KYC_STATUS, type KycPort, type KycRequest } from "./ports/kyc-port";
import type { OtpPort } from "./ports/otp-port";
import {
  RegistrationError,
  completeRegistration,
  confirmPhoneCode,
  requestPhoneCode,
  verifyIdentity,
  type RegistrationDeps,
} from "./registration";

const NOW = new Date("2026-11-13T12:00:00.000Z");
const PHONE = "+12135550199";

function createDeps(options: { kycApproves?: boolean } = {}) {
  const codes = new Map<string, string>();
  const saved: Account[] = [];
  let nextId = 0;

  const otp: OtpPort = {
    send: async (phone) => {
      codes.set(phone, "123456");
      return { phone, demoCode: "123456" };
    },
    verify: async (phone, code) => codes.get(phone) === code,
  };
  const kyc: KycPort = {
    verify: async () =>
      options.kycApproves === false
        ? { status: KYC_STATUS.REJECTED, reason: KYC_REJECTION_REASON.UNREADABLE_DOCUMENT }
        : { status: KYC_STATUS.APPROVED, reason: null },
  };
  const accounts: AccountRepository = {
    load: async () => saved.at(-1) ?? null,
    save: async (account) => {
      saved.push(account);
    },
    clear: async () => {
      saved.length = 0;
    },
  };
  const deps: RegistrationDeps = {
    otp,
    kyc,
    accounts,
    clock: { now: () => NOW },
    ids: { next: () => `id-${++nextId}` },
  };
  return { deps, saved };
}

const moderateAnswers = Object.fromEntries(
  RISK_QUESTIONNAIRE.map((question) => [question.id, question.options[1].id]),
);

const documentPhotos: KycRequest = {
  documentType: IDENTITY_DOCUMENT.INE,
  fullName: "  Juan Pérez ",
  documentImage: "ine.jpg",
  selfie: "selfie.jpg",
};

describe("F1 registration use cases", () => {
  it("sends an SMS code and confirms only the right one", async () => {
    const { deps } = createDeps();

    const challenge = await requestPhoneCode(deps, PHONE);
    expect(challenge.demoCode).toBe("123456");
    expect(await confirmPhoneCode(deps, PHONE, "000000")).toBe(false);
    expect(await confirmPhoneCode(deps, PHONE, "123456")).toBe(true);
  });

  it("returns a verified identity when the partner approves", async () => {
    const { deps } = createDeps();

    expect(await verifyIdentity(deps, documentPhotos)).toEqual({
      status: KYC_STATUS.APPROVED,
      reason: null,
      identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Juan Pérez", verifiedAt: NOW.toISOString() },
    });
  });

  it("returns the rejection reason so the user can retry or ask for a person", async () => {
    const { deps } = createDeps({ kycApproves: false });

    expect(await verifyIdentity(deps, documentPhotos)).toEqual({
      status: KYC_STATUS.REJECTED,
      reason: KYC_REJECTION_REASON.UNREADABLE_DOCUMENT,
      identity: null,
    });
  });

  it("opens and saves the account with its strategy, authorized saving and recipient", async () => {
    const { deps, saved } = createDeps();

    const account = await completeRegistration(deps, {
      phone: PHONE,
      identity: { documentType: IDENTITY_DOCUMENT.CONSULAR_ID, holderName: "Juan Pérez", verifiedAt: NOW.toISOString() },
      riskAnswers: moderateAnswers,
      scheduledSaving: {
        proposal: { amount: usd(2_500), frequency: SAVING_FREQUENCY.BIWEEKLY },
        expressConsent: true,
        chargeAccount: "Tarjeta de débito terminación 4242",
      },
      recipient: { name: "María López", phone: "+522221234567", payoutMethod: PAYOUT_METHOD.SPIN_OXXO },
    });

    expect(account.strategyId).toBe(STRATEGY_ID.TAVAN);
    expect(account.riskProfile).toEqual({ score: 10, level: "moderate" });
    expect(account.scheduledSaving?.status).toBe(SCHEDULED_SAVING_STATUS.ACTIVE);
    expect(account.scheduledSaving?.authorizedAt).toBe(NOW.toISOString());
    expect(account.recipients).toEqual([
      { id: "id-1", name: "María López", phone: "+522221234567", payoutMethod: PAYOUT_METHOD.SPIN_OXXO },
    ]);
    expect(saved).toEqual([account]);
  });

  it("opens the account without scheduled saving when the user unchecks it", async () => {
    const { deps } = createDeps();

    const account = await completeRegistration(deps, {
      phone: PHONE,
      identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Juan Pérez", verifiedAt: NOW.toISOString() },
      riskAnswers: moderateAnswers,
      scheduledSaving: null,
      recipient: null,
    });

    expect(account.scheduledSaving).toBeNull();
    expect(account.recipients).toEqual([]);
  });

  it("does not save anything when identity is missing", async () => {
    const { deps, saved } = createDeps();

    await expect(
      completeRegistration(deps, {
        phone: PHONE,
        identity: null,
        riskAnswers: moderateAnswers,
        scheduledSaving: null,
        recipient: null,
      }),
    ).rejects.toThrow(RegistrationError);
    expect(saved).toEqual([]);
  });
});
