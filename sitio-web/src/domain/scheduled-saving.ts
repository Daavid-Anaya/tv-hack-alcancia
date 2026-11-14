import { money, usd, type Money } from "./money";

export const SAVING_FREQUENCY = {
  WEEKLY: "weekly",
  BIWEEKLY: "biweekly",
  MONTHLY: "monthly",
} as const;

export type SavingFrequency = (typeof SAVING_FREQUENCY)[keyof typeof SAVING_FREQUENCY];

export const SCHEDULED_SAVING_STATUS = {
  ACTIVE: "active",
  PAUSED: "paused",
  CANCELLED: "cancelled",
} as const;

export type ScheduledSavingStatus = (typeof SCHEDULED_SAVING_STATUS)[keyof typeof SCHEDULED_SAVING_STATUS];

export interface ScheduledSavingProposal {
  readonly amount: Money;
  readonly frequency: SavingFrequency;
}

export interface ChargeAuthorization {
  /** RN-01: the user explicitly authorized the recurring charge. */
  readonly expressConsent: boolean;
  /** Card or account in the user's name that will be charged. */
  readonly chargeAccount: string;
  /** ISO-8601 timestamp, kept as the record of the authorization (RNF-07). */
  readonly authorizedAt: string;
}

export interface ScheduledSaving {
  readonly amount: Money;
  readonly frequency: SavingFrequency;
  readonly chargeAccount: string;
  readonly authorizedAt: string;
  readonly status: ScheduledSavingStatus;
}

/** CF-01 is undefined in the SRS; demo assumption: $25 USD every two weeks. */
export const DEFAULT_SCHEDULED_SAVING_PROPOSAL: ScheduledSavingProposal = {
  amount: usd(2_500),
  frequency: SAVING_FREQUENCY.BIWEEKLY,
};

export class MissingChargeAuthorizationError extends Error {
  constructor(reason: string) {
    super(`Scheduled saving cannot be activated: ${reason}`);
    this.name = "MissingChargeAuthorizationError";
  }
}

/** RF-10 / RN-01: nothing is ever charged without express authorization. */
export function activateScheduledSaving(
  proposal: ScheduledSavingProposal,
  authorization: ChargeAuthorization,
): ScheduledSaving {
  if (!authorization.expressConsent) {
    throw new MissingChargeAuthorizationError("express consent is required");
  }
  const chargeAccount = authorization.chargeAccount.trim();
  if (chargeAccount.length === 0) {
    throw new MissingChargeAuthorizationError("a charge account is required");
  }
  if (proposal.amount.cents <= 0) {
    throw new MissingChargeAuthorizationError("the amount must be positive");
  }

  return {
    amount: proposal.amount,
    frequency: proposal.frequency,
    chargeAccount,
    authorizedAt: authorization.authorizedAt,
    status: SCHEDULED_SAVING_STATUS.ACTIVE,
  };
}

const CHARGES_PER_YEAR: Record<SavingFrequency, number> = {
  [SAVING_FREQUENCY.WEEKLY]: 52,
  [SAVING_FREQUENCY.BIWEEKLY]: 26,
  [SAVING_FREQUENCY.MONTHLY]: 12,
};

/** Dollars a scheduled saving adds in one year, used by the projection (RF-08). */
export function annualSavingAmount(saving: Pick<ScheduledSaving, "amount" | "frequency">): Money {
  return money(saving.amount.cents * CHARGES_PER_YEAR[saving.frequency], saving.amount.currency);
}
