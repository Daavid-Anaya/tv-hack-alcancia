import { openAccount, type Account } from "@/domain/account";
import type { VerifiedIdentity } from "@/domain/identity";
import { createRecipient, type PayoutMethod } from "@/domain/recipient";
import { scoreRiskProfile, type RiskAnswers } from "@/domain/risk-profile";
import {
  activateScheduledSaving,
  type ScheduledSaving,
  type ScheduledSavingProposal,
} from "@/domain/scheduled-saving";
import type { AccountRepository } from "./ports/account-repository";
import {
  KYC_STATUS,
  type KycPort,
  type KycRejectionReason,
  type KycRequest,
  type KycStatus,
} from "./ports/kyc-port";
import type { OtpChallenge, OtpPort } from "./ports/otp-port";
import type { Clock, IdGenerator } from "./ports/system-ports";

export interface RegistrationDeps {
  readonly otp: OtpPort;
  readonly kyc: KycPort;
  readonly accounts: AccountRepository;
  readonly clock: Clock;
  readonly ids: IdGenerator;
}

export interface IdentityVerification {
  readonly status: KycStatus;
  readonly reason: KycRejectionReason | null;
  readonly identity: VerifiedIdentity | null;
}

export interface ScheduledSavingChoice {
  readonly proposal: ScheduledSavingProposal;
  readonly expressConsent: boolean;
  readonly chargeAccount: string;
}

export interface RecipientInput {
  readonly name: string;
  readonly phone: string;
  readonly payoutMethod: PayoutMethod;
}

export interface CompleteRegistrationInput {
  readonly phone: string;
  readonly identity: VerifiedIdentity | null;
  readonly riskAnswers: RiskAnswers;
  /** Null when the user unchecks the proposed scheduled saving. */
  readonly scheduledSaving: ScheduledSavingChoice | null;
  readonly recipient: RecipientInput | null;
}

export class RegistrationError extends Error {
  constructor(cause: unknown) {
    super(cause instanceof Error ? cause.message : "Registration failed", { cause });
    this.name = "RegistrationError";
  }
}

/** F1 step 2: send the SMS code. */
export function requestPhoneCode(deps: RegistrationDeps, phone: string): Promise<OtpChallenge> {
  return deps.otp.send(phone);
}

export function confirmPhoneCode(deps: RegistrationDeps, phone: string, code: string): Promise<boolean> {
  return deps.otp.verify(phone, code);
}

/** F1 step 3 (RF-01, RF-02): the partner validates the document and selfie. */
export async function verifyIdentity(deps: RegistrationDeps, request: KycRequest): Promise<IdentityVerification> {
  const result = await deps.kyc.verify(request);
  if (result.status !== KYC_STATUS.APPROVED) {
    return { status: result.status, reason: result.reason, identity: null };
  }
  return {
    status: result.status,
    reason: null,
    identity: {
      documentType: request.documentType,
      holderName: request.fullName.trim(),
      verifiedAt: deps.clock.now().toISOString(),
    },
  };
}

function buildScheduledSaving(choice: ScheduledSavingChoice | null, authorizedAt: string): ScheduledSaving | null {
  if (!choice) return null;
  return activateScheduledSaving(choice.proposal, {
    expressConsent: choice.expressConsent,
    chargeAccount: choice.chargeAccount,
    authorizedAt,
  });
}

/** F1 steps 4–7: score the profile, authorize the saving, add the recipient and open the account. */
export async function completeRegistration(
  deps: RegistrationDeps,
  input: CompleteRegistrationInput,
): Promise<Account> {
  let account: Account;
  try {
    const now = deps.clock.now().toISOString();
    const recipients = input.recipient ? [createRecipient({ id: deps.ids.next(), ...input.recipient })] : [];

    account = openAccount({
      id: deps.ids.next(),
      phone: input.phone,
      identity: input.identity,
      riskProfile: scoreRiskProfile(input.riskAnswers),
      scheduledSaving: buildScheduledSaving(input.scheduledSaving, now),
      recipients,
      createdAt: now,
    });
  } catch (error) {
    throw new RegistrationError(error);
  }

  await deps.accounts.save(account);
  return account;
}
