import { previewContribution, recordContribution, type Account } from "./account";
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

/** Where the recurring charges go: the holder's own wallet, or a family wallet he contributes to (F10, RN-05). */
export const SAVING_DESTINATION = {
  OWN_WALLET: "own_wallet",
  FAMILY_WALLET: "family_wallet",
} as const;

export interface FamilyWalletRef {
  readonly receiverPhone: string;
  readonly receiverName: string;
}

export type SavingDestination =
  | { readonly kind: typeof SAVING_DESTINATION.OWN_WALLET }
  | ({ readonly kind: typeof SAVING_DESTINATION.FAMILY_WALLET } & FamilyWalletRef);

export const OWN_WALLET_DESTINATION: SavingDestination = { kind: SAVING_DESTINATION.OWN_WALLET };

/** F9 step 5: one recurring charge and how it was split between the pockets (RN-03). */
export interface ScheduledCharge {
  readonly id: string;
  readonly amount: Money;
  /** ISO-8601 timestamp. */
  readonly chargedAt: string;
  /** Null when it went to a family wallet: the contributor never sees her split (RF-24). */
  readonly emergency: Money | null;
  readonly longTerm: Money | null;
  /** The family wallet that received it, or null for the own wallet (F10 step 4). */
  readonly familyWallet: FamilyWalletRef | null;
}

export interface ScheduledSaving {
  readonly amount: Money;
  readonly frequency: SavingFrequency;
  readonly chargeAccount: string;
  /** ISO-8601 timestamp of the latest express authorization (RN-01, RNF-07). */
  readonly authorizedAt: string;
  readonly status: ScheduledSavingStatus;
  readonly destination: SavingDestination;
  /** ISO-8601 timestamp of the next scheduled charge; it keeps moving while paused. */
  readonly nextChargeAt: string;
  readonly charges: readonly ScheduledCharge[];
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
  destination: SavingDestination = OWN_WALLET_DESTINATION,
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
    destination,
    nextChargeAt: nextChargeDate(authorization.authorizedAt, proposal.frequency),
    charges: [],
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

/** RF-08: what the saving adds to the holder's own projection; charges for a family wallet are hers (F10). */
export function ownAnnualSaving(saving: ScheduledSaving | null): Money {
  if (
    !saving ||
    saving.status !== SCHEDULED_SAVING_STATUS.ACTIVE ||
    saving.destination.kind !== SAVING_DESTINATION.OWN_WALLET
  ) {
    return usd(0);
  }
  return annualSavingAmount(saving);
}

const DAY_MS = 86_400_000;
const FREQUENCY_DAYS: Partial<Record<SavingFrequency, number>> = {
  [SAVING_FREQUENCY.WEEKLY]: 7,
  [SAVING_FREQUENCY.BIWEEKLY]: 14,
};

/** The charge after `fromIso`: a week, two weeks or a calendar month later (the 31st becomes the month's last day). */
export function nextChargeDate(fromIso: string, frequency: SavingFrequency): string {
  const from = new Date(fromIso);
  const days = FREQUENCY_DAYS[frequency];
  if (days !== undefined) return new Date(from.getTime() + days * DAY_MS).toISOString();
  const next = new Date(from);
  next.setUTCDate(1);
  next.setUTCMonth(next.getUTCMonth() + 1);
  const lastDay = new Date(Date.UTC(next.getUTCFullYear(), next.getUTCMonth() + 1, 0)).getUTCDate();
  next.setUTCDate(Math.min(from.getUTCDate(), lastDay));
  return next.toISOString();
}

/** Demo assumption: the PRD asks for a notice before each charge without saying how long before. */
export const NOTICE_DAYS_BEFORE_CHARGE = 2;

export interface UpcomingCharge {
  readonly amount: Money;
  readonly date: string;
  /** F9 step 4: the notice with amount and date already went out, and the holder can still pause. */
  readonly noticeSent: boolean;
}

export function upcomingCharge(saving: ScheduledSaving, now: Date): UpcomingCharge | null {
  if (saving.status !== SCHEDULED_SAVING_STATUS.ACTIVE) return null;
  const noticeAt = new Date(saving.nextChargeAt).getTime() - NOTICE_DAYS_BEFORE_CHARGE * DAY_MS;
  return { amount: saving.amount, date: saving.nextChargeAt, noticeSent: now.getTime() >= noticeAt };
}

/** Guards against a runaway loop if the clock jumps years ahead. */
const MAX_CHARGES_PER_SETTLEMENT = 520;

export interface SettleOptions {
  /** F10: whether the family wallet still accepts him as a contributor; if not, the dates pass uncharged. */
  readonly canDeliverToFamily?: boolean;
}

/**
 * F9 step 5: charges every date that is due, each split between the pockets (RN-03).
 * While paused the dates pass without a charge; a cancelled saving never charges.
 * A charge for a family wallet leaves his own wallet untouched; the caller delivers it (F10 step 4).
 */
export function settleScheduledCharges(
  account: Account,
  now: Date,
  nextId: () => string,
  options: SettleOptions = {},
): Account {
  let current = account;
  for (let i = 0; i < MAX_CHARGES_PER_SETTLEMENT; i++) {
    const saving = current.scheduledSaving;
    if (!saving || saving.status === SCHEDULED_SAVING_STATUS.CANCELLED) return current;
    if (new Date(saving.nextChargeAt).getTime() > now.getTime()) return current;

    const nextChargeAt = nextChargeDate(saving.nextChargeAt, saving.frequency);
    const toFamily = saving.destination.kind === SAVING_DESTINATION.FAMILY_WALLET ? saving.destination : null;
    if (saving.status === SCHEDULED_SAVING_STATUS.PAUSED || (toFamily && !options.canDeliverToFamily)) {
      current = { ...current, scheduledSaving: { ...saving, nextChargeAt } };
      continue;
    }
    if (toFamily) {
      const charge: ScheduledCharge = {
        id: nextId(),
        amount: saving.amount,
        chargedAt: saving.nextChargeAt,
        emergency: null,
        longTerm: null,
        familyWallet: { receiverPhone: toFamily.receiverPhone, receiverName: toFamily.receiverName },
      };
      current = { ...current, scheduledSaving: { ...saving, nextChargeAt, charges: [...saving.charges, charge] } };
      continue;
    }
    const id = nextId();
    const allocation = previewContribution(current, saving.amount);
    const charged = recordContribution(current, { amount: saving.amount, nextId, occurredAt: saving.nextChargeAt });
    const charge: ScheduledCharge = {
      id,
      amount: saving.amount,
      chargedAt: saving.nextChargeAt,
      emergency: allocation.emergency,
      longTerm: allocation.longTerm,
      familyWallet: null,
    };
    current = { ...charged, scheduledSaving: { ...saving, nextChargeAt, charges: [...saving.charges, charge] } };
  }
  return current;
}

export class InvalidScheduledSavingChangeError extends Error {
  constructor(reason: string) {
    super(`Scheduled saving cannot be changed: ${reason}`);
    this.name = "InvalidScheduledSavingChangeError";
  }
}

function requireNotCancelled(saving: ScheduledSaving): void {
  if (saving.status === SCHEDULED_SAVING_STATUS.CANCELLED) {
    throw new InvalidScheduledSavingChangeError("it is cancelled; activate a new one instead");
  }
}

/** F9 steps 4 and 6: pause with one tap; nothing is charged until it is resumed. */
export function pauseScheduledSaving(saving: ScheduledSaving): ScheduledSaving {
  requireNotCancelled(saving);
  return { ...saving, status: SCHEDULED_SAVING_STATUS.PAUSED };
}

export function resumeScheduledSaving(saving: ScheduledSaving): ScheduledSaving {
  requireNotCancelled(saving);
  return { ...saving, status: SCHEDULED_SAVING_STATUS.ACTIVE };
}

export function cancelScheduledSaving(saving: ScheduledSaving): ScheduledSaving {
  return { ...saving, status: SCHEDULED_SAVING_STATUS.CANCELLED };
}

/**
 * F9 step 6 (RN-01): a new amount, frequency or destination is a new recurring charge,
 * so it needs express authorization again.
 */
export function changeScheduledSaving(
  saving: ScheduledSaving,
  proposal: ScheduledSavingProposal,
  authorization: Pick<ChargeAuthorization, "expressConsent" | "authorizedAt">,
  destination: SavingDestination = saving.destination,
): ScheduledSaving {
  requireNotCancelled(saving);
  if (!authorization.expressConsent) throw new InvalidScheduledSavingChangeError("express consent is required");
  if (proposal.amount.cents <= 0) throw new InvalidScheduledSavingChangeError("the amount must be positive");
  return {
    ...saving,
    amount: proposal.amount,
    frequency: proposal.frequency,
    destination,
    authorizedAt: authorization.authorizedAt,
  };
}
