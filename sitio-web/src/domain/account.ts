import type { VerifiedIdentity } from "./identity";
import type { LedgerEntry } from "./ledger";
import type { Recipient } from "./recipient";
import type { RiskProfile } from "./risk-profile";
import type { ScheduledSaving } from "./scheduled-saving";
import { strategyForRiskLevel, type StrategyId } from "./strategy";

export interface Account {
  readonly id: string;
  readonly phone: string;
  readonly identity: VerifiedIdentity;
  readonly riskProfile: RiskProfile;
  /** RN-11: strategy assigned by the risk profile. */
  readonly strategyId: StrategyId;
  readonly scheduledSaving: ScheduledSaving | null;
  readonly recipients: readonly Recipient[];
  readonly ledger: readonly LedgerEntry[];
  /** ISO-8601 timestamp. */
  readonly createdAt: string;
}

export interface OpenAccountInput {
  readonly id: string;
  readonly phone: string;
  readonly identity: VerifiedIdentity | null;
  readonly riskProfile: RiskProfile | null;
  readonly scheduledSaving: ScheduledSaving | null;
  readonly recipients: readonly Recipient[];
  readonly createdAt: string;
}

export class AccountOpeningError extends Error {
  constructor(reason: string) {
    super(`Account cannot be opened: ${reason}`);
    this.name = "AccountOpeningError";
  }
}

export function openAccount(input: OpenAccountInput): Account {
  const { identity, riskProfile } = input;
  if (!identity) {
    // RF-02: no sending or saving until identity is verified.
    throw new AccountOpeningError("identity is not verified");
  }
  if (!riskProfile) {
    // RN-11: nobody invests without a risk profile.
    throw new AccountOpeningError("risk profile is missing");
  }

  return {
    id: input.id,
    phone: input.phone,
    identity,
    riskProfile,
    strategyId: strategyForRiskLevel(riskProfile.level).id,
    scheduledSaving: input.scheduledSaving,
    recipients: input.recipients,
    ledger: [],
    createdAt: input.createdAt,
  };
}
