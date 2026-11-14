import { CURRENCY, addMoney, assertCurrency, subtractMoney, usd, type Money } from "./money";
import { POCKET, type Pocket } from "./pocket";

export const MOVEMENT_KIND = {
  CONTRIBUTION: "contribution",
  WITHDRAWAL: "withdrawal",
} as const;

export type MovementKind = (typeof MOVEMENT_KIND)[keyof typeof MOVEMENT_KIND];

/** One immutable movement. Balances are always derived from entries, never stored. */
export interface LedgerEntry {
  readonly id: string;
  readonly pocket: Pocket;
  readonly kind: MovementKind;
  /** Positive amount in dollars; the kind decides its sign. */
  readonly amount: Money;
  /** ISO-8601 timestamp. */
  readonly occurredAt: string;
}

export class InvalidLedgerEntryError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "InvalidLedgerEntryError";
  }
}

export function createEntry(entry: LedgerEntry): LedgerEntry {
  assertCurrency(entry.amount, CURRENCY.USD);
  if (entry.amount.cents <= 0) {
    throw new InvalidLedgerEntryError(`Ledger amounts must be positive, received ${entry.amount.cents}`);
  }
  return entry;
}

export function appendEntries(
  ledger: readonly LedgerEntry[],
  entries: readonly LedgerEntry[],
): readonly LedgerEntry[] {
  return [...ledger, ...entries];
}

function applyEntry(balance: Money, entry: LedgerEntry): Money {
  return entry.kind === MOVEMENT_KIND.CONTRIBUTION
    ? addMoney(balance, entry.amount)
    : subtractMoney(balance, entry.amount);
}

export function pocketBalance(ledger: readonly LedgerEntry[], pocket: Pocket): Money {
  return ledger.filter((entry) => entry.pocket === pocket).reduce(applyEntry, usd(0));
}

export function totalBalance(ledger: readonly LedgerEntry[]): Money {
  return addMoney(pocketBalance(ledger, POCKET.EMERGENCY), pocketBalance(ledger, POCKET.LONG_TERM));
}

/** One operation as the user sees it, with how it was split between pockets. */
export interface Movement {
  /** Id of the first entry of the operation. */
  readonly id: string;
  readonly kind: MovementKind;
  /** ISO-8601 timestamp. */
  readonly occurredAt: string;
  readonly total: Money;
  readonly emergency: Money;
  readonly longTerm: Money;
}

/** RF-14 CA4: entries of the same operation (same time and kind) shown together, newest first. */
export function movementHistory(ledger: readonly LedgerEntry[]): readonly Movement[] {
  const movements: Movement[] = [];
  for (const entry of ledger) {
    const last = movements[movements.length - 1];
    const isSameOperation = last && last.occurredAt === entry.occurredAt && last.kind === entry.kind;
    const base = isSameOperation
      ? last
      : { id: entry.id, kind: entry.kind, occurredAt: entry.occurredAt, total: usd(0), emergency: usd(0), longTerm: usd(0) };
    const merged: Movement = {
      ...base,
      total: addMoney(base.total, entry.amount),
      emergency: entry.pocket === POCKET.EMERGENCY ? addMoney(base.emergency, entry.amount) : base.emergency,
      longTerm: entry.pocket === POCKET.LONG_TERM ? addMoney(base.longTerm, entry.amount) : base.longTerm,
    };
    if (isSameOperation) {
      movements[movements.length - 1] = merged;
    } else {
      movements.push(merged);
    }
  }
  return movements.reverse();
}
