import { describe, expect, it } from "vitest";
import { openAccount, recordContribution, type Account } from "./account";
import { IDENTITY_DOCUMENT } from "./identity";
import { MOVEMENT_KIND, movementHistory, pocketBalance } from "./ledger";
import { mxn, usd } from "./money";
import { cardPayoutAccount } from "./payout-account";
import { POCKET } from "./pocket";
import { RISK_LEVEL } from "./strategy";
import {
  InvalidWithdrawalError,
  LONG_TERM_WAITING_DAYS,
  WITHDRAWAL_STATUS,
  availableToWithdraw,
  requestWithdrawal,
  settleDueWithdrawals,
} from "./withdrawal";

const opened = "2026-11-01T12:00:00.000Z";
const now = new Date("2026-11-13T12:00:00.000Z");

/** Rosa with $300 in emergencies and $700 in long term. */
function rosa(): Account {
  let n = 0;
  const account = openAccount({
    id: "a1",
    phone: "+523312345678",
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Rosa Hernández", verifiedAt: opened },
    riskProfile: { score: 6, level: RISK_LEVEL.LOW },
    scheduledSaving: null,
    recipients: [],
    createdAt: opened,
  });
  return recordContribution(account, { amount: usd(100_000), nextId: () => `c${n++}`, occurredAt: opened });
}

const toRosa = cardPayoutAccount("Tarjeta terminación 4242", "Rosa Hernández");

function ids() {
  let n = 0;
  return () => `w${n++}`;
}

describe("requestWithdrawal from the emergency pocket (RN-15)", () => {
  it("takes the money out right away, without penalty", () => {
    const account = requestWithdrawal(rosa(), {
      pocket: POCKET.EMERGENCY,
      amount: usd(20_000),
      destination: toRosa,
      nextId: ids(),
      now,
    });

    expect(pocketBalance(account.ledger, POCKET.EMERGENCY)).toEqual(usd(10_000));
    expect(pocketBalance(account.ledger, POCKET.LONG_TERM)).toEqual(usd(70_000));
    expect(account.withdrawals).toEqual([
      {
        id: "w0",
        pocket: POCKET.EMERGENCY,
        amount: usd(20_000),
        destination: toRosa,
        requestedAt: now.toISOString(),
        availableAt: now.toISOString(),
        status: WITHDRAWAL_STATUS.COMPLETED,
      },
    ]);
    expect(movementHistory(account.ledger)[0]).toMatchObject({ kind: MOVEMENT_KIND.WITHDRAWAL, total: usd(20_000) });
  });

  it("lets the next contribution split 30/70 again once the pocket is below its goal (RN-03)", () => {
    let account = requestWithdrawal(rosa(), {
      pocket: POCKET.EMERGENCY,
      amount: usd(30_000),
      destination: toRosa,
      nextId: ids(),
      now,
    });
    account = recordContribution(account, { amount: usd(10_000), nextId: ids(), occurredAt: now.toISOString() });

    expect(pocketBalance(account.ledger, POCKET.EMERGENCY)).toEqual(usd(3_000));
  });
});

describe("requestWithdrawal from the long-term pocket (RN-16)", () => {
  it("waits 10 days: nothing leaves yet and the amount is reserved", () => {
    const account = requestWithdrawal(rosa(), {
      pocket: POCKET.LONG_TERM,
      amount: usd(50_000),
      destination: toRosa,
      nextId: ids(),
      now,
    });

    expect(LONG_TERM_WAITING_DAYS).toBe(10);
    expect(account.withdrawals[0]).toMatchObject({
      status: WITHDRAWAL_STATUS.PENDING,
      availableAt: "2026-11-23T12:00:00.000Z",
    });
    expect(pocketBalance(account.ledger, POCKET.LONG_TERM)).toEqual(usd(70_000));
    expect(availableToWithdraw(account, POCKET.LONG_TERM)).toEqual(usd(20_000));
  });

  it("is processed once the waiting period is over, dated on that day", () => {
    const requested = requestWithdrawal(rosa(), {
      pocket: POCKET.LONG_TERM,
      amount: usd(50_000),
      destination: toRosa,
      nextId: ids(),
      now,
    });

    const early = settleDueWithdrawals(requested, new Date("2026-11-23T11:59:59.000Z"), ids());
    expect(early).toBe(requested);

    const settled = settleDueWithdrawals(requested, new Date("2026-11-30T09:00:00.000Z"), () => "e1");
    expect(settled.withdrawals[0].status).toBe(WITHDRAWAL_STATUS.COMPLETED);
    expect(pocketBalance(settled.ledger, POCKET.LONG_TERM)).toEqual(usd(20_000));
    expect(settled.ledger.at(-1)).toMatchObject({ id: "e1", occurredAt: "2026-11-23T12:00:00.000Z" });
  });
});

describe("requestWithdrawal guards", () => {
  const base = { destination: toRosa, nextId: ids(), now };

  it("refuses more than what is available in the pocket", () => {
    expect(() => requestWithdrawal(rosa(), { ...base, pocket: POCKET.EMERGENCY, amount: usd(30_001) })).toThrow(
      InvalidWithdrawalError,
    );
  });

  it("refuses zero, negative or peso amounts", () => {
    expect(() => requestWithdrawal(rosa(), { ...base, pocket: POCKET.EMERGENCY, amount: usd(0) })).toThrow(
      InvalidWithdrawalError,
    );
    expect(() => requestWithdrawal(rosa(), { ...base, pocket: POCKET.EMERGENCY, amount: mxn(1_000) })).toThrow();
  });

  it("refuses a destination in somebody else's name (RN-17)", () => {
    const toJuan = cardPayoutAccount("Tarjeta terminación 1111", "Juan Pérez");
    expect(() =>
      requestWithdrawal(rosa(), { ...base, pocket: POCKET.EMERGENCY, amount: usd(1_000), destination: toJuan }),
    ).toThrow(InvalidWithdrawalError);
  });

  it("counts a pending withdrawal so the same dollars cannot leave twice", () => {
    const pending = requestWithdrawal(rosa(), { ...base, pocket: POCKET.LONG_TERM, amount: usd(50_000) });
    expect(() => requestWithdrawal(pending, { ...base, pocket: POCKET.LONG_TERM, amount: usd(20_001) })).toThrow(
      InvalidWithdrawalError,
    );
  });
});
