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
