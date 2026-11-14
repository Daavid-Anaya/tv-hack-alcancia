import { describe, expect, it } from "vitest";
import {
  InvalidLedgerEntryError,
  MOVEMENT_KIND,
  appendEntries,
  createEntry,
  movementHistory,
  pocketBalance,
  totalBalance,
  type LedgerEntry,
} from "./ledger";
import { CurrencyMismatchError, mxn, usd } from "./money";
import { POCKET } from "./pocket";

const at = "2026-11-13T12:00:00.000Z";

const contribution = (id: string, pocket: LedgerEntry["pocket"], cents: number): LedgerEntry =>
  createEntry({ id, pocket, kind: MOVEMENT_KIND.CONTRIBUTION, amount: usd(cents), occurredAt: at });

describe("append-only ledger", () => {
  it("computes each pocket balance from its movements", () => {
    const ledger: LedgerEntry[] = [
      contribution("1", POCKET.EMERGENCY, 3_000),
      contribution("2", POCKET.LONG_TERM, 7_000),
      contribution("3", POCKET.EMERGENCY, 1_500),
      createEntry({
        id: "4",
        pocket: POCKET.EMERGENCY,
        kind: MOVEMENT_KIND.WITHDRAWAL,
        amount: usd(2_000),
        occurredAt: at,
      }),
    ];

    expect(pocketBalance(ledger, POCKET.EMERGENCY)).toEqual(usd(2_500));
    expect(pocketBalance(ledger, POCKET.LONG_TERM)).toEqual(usd(7_000));
    expect(totalBalance(ledger)).toEqual(usd(9_500));
  });

  it("starts at zero dollars", () => {
    expect(pocketBalance([], POCKET.EMERGENCY)).toEqual(usd(0));
    expect(totalBalance([])).toEqual(usd(0));
  });

  it("appends without mutating the previous ledger", () => {
    const before: readonly LedgerEntry[] = Object.freeze([contribution("1", POCKET.EMERGENCY, 3_000)]);
    const after = appendEntries(before, [contribution("2", POCKET.LONG_TERM, 7_000)]);

    expect(before).toHaveLength(1);
    expect(after.map((entry) => entry.id)).toEqual(["1", "2"]);
  });

  it("only accepts positive dollar amounts", () => {
    const base = { id: "x", pocket: POCKET.EMERGENCY, kind: MOVEMENT_KIND.CONTRIBUTION, occurredAt: at };

    expect(() => createEntry({ ...base, amount: usd(0) })).toThrow(InvalidLedgerEntryError);
    expect(() => createEntry({ ...base, amount: usd(-100) })).toThrow(InvalidLedgerEntryError);
    expect(() => createEntry({ ...base, amount: mxn(100) })).toThrow(CurrencyMismatchError);
  });
});

describe("movement history (RF-14 CA4)", () => {
  it("groups the entries of one operation and lists the newest first", () => {
    const ledger = [
      createEntry({ id: "e1", pocket: POCKET.EMERGENCY, kind: MOVEMENT_KIND.CONTRIBUTION, amount: usd(300), occurredAt: "2026-11-01T10:00:00.000Z" }),
      createEntry({ id: "e2", pocket: POCKET.LONG_TERM, kind: MOVEMENT_KIND.CONTRIBUTION, amount: usd(700), occurredAt: "2026-11-01T10:00:00.000Z" }),
      createEntry({ id: "e3", pocket: POCKET.LONG_TERM, kind: MOVEMENT_KIND.CONTRIBUTION, amount: usd(5_000), occurredAt: "2026-11-05T10:00:00.000Z" }),
    ];

    expect(movementHistory(ledger)).toEqual([
      { id: "e3", kind: MOVEMENT_KIND.CONTRIBUTION, occurredAt: "2026-11-05T10:00:00.000Z", total: usd(5_000), emergency: usd(0), longTerm: usd(5_000) },
      { id: "e1", kind: MOVEMENT_KIND.CONTRIBUTION, occurredAt: "2026-11-01T10:00:00.000Z", total: usd(1_000), emergency: usd(300), longTerm: usd(700) },
    ]);
  });

  it("is empty without movements", () => {
    expect(movementHistory([])).toEqual([]);
  });
});
