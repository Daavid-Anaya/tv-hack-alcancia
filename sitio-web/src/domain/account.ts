import type { VerifiedIdentity } from "./identity";
import { MOVEMENT_KIND, appendEntries, createEntry, pocketBalance, type LedgerEntry } from "./ledger";
import type { Money } from "./money";
import { DEFAULT_EMERGENCY_GOAL, POCKET, allocateContribution, type Pocket, type PocketAllocation } from "./pocket";
import type { Recipient } from "./recipient";
import type { Remittance } from "./remittance";
import type { RiskProfile } from "./risk-profile";
import type { ScheduledSaving } from "./scheduled-saving";
import { strategyForRiskLevel, type StrategyId } from "./strategy";
import type { StrategyChange } from "./strategy-change";
import type { Withdrawal } from "./withdrawal";

export interface Account {
  readonly id: string;
  readonly phone: string;
  readonly identity: VerifiedIdentity;
  readonly riskProfile: RiskProfile;
  /** RN-11: strategy assigned by the risk profile, or the one the holder chose instead (F7). */
  readonly strategyId: StrategyId;
  /** F7: every strategy change, with its express decision (RNF-07). */
  readonly strategyChanges: readonly StrategyChange[];
  readonly scheduledSaving: ScheduledSaving | null;
  readonly recipients: readonly Recipient[];
  readonly ledger: readonly LedgerEntry[];
  /** Transfers sent to family members (F2). */
  readonly remittances: readonly Remittance[];
  /** F8: emergency withdrawals done and long-term ones waiting (RN-16). */
  readonly withdrawals: readonly Withdrawal[];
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
    strategyChanges: [],
    scheduledSaving: input.scheduledSaving,
    recipients: input.recipients,
    ledger: [],
    remittances: [],
    withdrawals: [],
    createdAt: input.createdAt,
  };
}

/** RN-03 / RN-04: how a contribution would be split, without recording it. */
export function previewContribution(account: Account, amount: Money, chosenPocket?: Pocket): PocketAllocation {
  return allocateContribution({
    amount,
    emergencyBalance: pocketBalance(account.ledger, POCKET.EMERGENCY),
    emergencyGoal: DEFAULT_EMERGENCY_GOAL,
    chosenPocket,
  });
}

export interface RecordContributionInput {
  readonly amount: Money;
  readonly chosenPocket?: Pocket;
  readonly nextId: () => string;
  /** ISO-8601 timestamp. */
  readonly occurredAt: string;
}

/** Adds a dollar contribution to the wallet, split between pockets. Shared by F2 (own wallet) and F5. */
export function recordContribution(account: Account, input: RecordContributionInput): Account {
  const allocation = previewContribution(account, input.amount, input.chosenPocket);
  const parts: readonly [Pocket, Money][] = [
    [POCKET.EMERGENCY, allocation.emergency],
    [POCKET.LONG_TERM, allocation.longTerm],
  ];
  const entries = parts
    .filter(([, amount]) => amount.cents > 0)
    .map(([pocket, amount]) =>
      createEntry({
        id: input.nextId(),
        pocket,
        kind: MOVEMENT_KIND.CONTRIBUTION,
        amount,
        occurredAt: input.occurredAt,
      }),
    );

  return { ...account, ledger: appendEntries(account.ledger, entries) };
}
