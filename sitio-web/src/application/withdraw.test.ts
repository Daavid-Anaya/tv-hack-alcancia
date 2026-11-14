import { describe, expect, it } from "vitest";
import { openAccount, recordContribution, type Account } from "@/domain/account";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { pocketBalance } from "@/domain/ledger";
import { mxn, usd } from "@/domain/money";
import { cardPayoutAccount } from "@/domain/payout-account";
import { POCKET } from "@/domain/pocket";
import { SAVING_DESTINATION, SAVING_FREQUENCY, SCHEDULED_SAVING_STATUS } from "@/domain/scheduled-saving";
import { RISK_LEVEL } from "@/domain/strategy";
import { WITHDRAWAL_STATUS } from "@/domain/withdrawal";
import type { AccountRepository } from "./ports/account-repository";
import { NoAccountError } from "./send-money";
import {
  WITHDRAWAL_CHECK,
  WithdrawalVerificationError,
  confirmWithdrawal,
  loadWithdrawalOptions,
  quoteWithdrawal,
  sendWithdrawalCode,
  settleWithdrawals,
  type WithdrawDeps,
} from "./withdraw";

const opened = "2026-11-01T12:00:00.000Z";

/** Juan with $300 in emergencies, $700 in long term and a card authorized for scheduled saving. */
function juan(): Account {
  let n = 0;
  const account = openAccount({
    id: "a1",
    phone: "+13125550199",
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Juan Pérez", verifiedAt: opened },
    riskProfile: { score: 10, level: RISK_LEVEL.MODERATE },
    scheduledSaving: {
      amount: usd(2_500),
      frequency: SAVING_FREQUENCY.BIWEEKLY,
      chargeAccount: "Tarjeta terminación 4242",
      authorizedAt: opened,
      status: SCHEDULED_SAVING_STATUS.ACTIVE,
      destination: { kind: SAVING_DESTINATION.OWN_WALLET },
      nextChargeAt: "2026-11-15T12:00:00.000Z",
      charges: [],
    },
    recipients: [],
    createdAt: opened,
  });
  return recordContribution(account, { amount: usd(100_000), nextId: () => `c${n++}`, occurredAt: opened });
}

function setup(initial: Account | null = juan()) {
  let stored = initial;
  let now = new Date("2026-11-13T12:00:00.000Z");
  const accounts: AccountRepository = {
    load: async () => stored,
    save: async (account) => {
      stored = account;
    },
    clear: async () => {
      stored = null;
    },
  };
  let next = 0;
  let sentTo: string | null = null;
  const deps: WithdrawDeps = {
    accounts,
    pricing: {
      current: async () => ({ sendFee: usd(299), appliedRate: 17.95, referenceRate: 18.2 }),
      contributionRates: async () => ({ appliedRate: 18.45, referenceRate: 18.2 }),
    },
    otp: {
      send: async (phone) => {
        sentTo = phone;
        return { phone, demoCode: "123456" };
      },
      verify: async (phone, code) => phone === sentTo && code === "123456",
    },
    clock: { now: () => now },
    ids: { next: () => `id${next++}` },
  };
  return {
    deps,
    stored: () => stored,
    advanceTo: (iso: string) => {
      now = new Date(iso);
    },
  };
}

const card = cardPayoutAccount("Tarjeta terminación 4242", "Juan Pérez");
const verified = { code: "123456", selfie: "selfie-demo.jpg", longTermConfirmed: false };

describe("loadWithdrawalOptions (F8 steps 1 and 3)", () => {
  it("offers both pockets, the card already in his name and nothing waiting", async () => {
    const { deps } = setup();

    expect(await loadWithdrawalOptions(deps)).toEqual({
      holderName: "Juan Pérez",
      available: { [POCKET.EMERGENCY]: usd(30_000), [POCKET.LONG_TERM]: usd(70_000) },
      savedCard: card,
      pending: [],
      waitingDays: 10,
    });
  });

  it("has no saved card when he never authorized one", async () => {
    const { deps } = setup({ ...juan(), scheduledSaving: null });
    expect((await loadWithdrawalOptions(deps)).savedCard).toBeNull();
  });

  it("needs an account", async () => {
    const { deps } = setup(null);
    await expect(loadWithdrawalOptions(deps)).rejects.toThrow(NoAccountError);
  });
});

describe("quoteWithdrawal (RN-06, RN-08)", () => {
  it("shows the pesos at the applied rate with the margin against FIX", async () => {
    const { deps } = setup();
    expect(await quoteWithdrawal(deps, usd(10_000))).toEqual({
      source: usd(10_000),
      target: mxn(179_500),
      appliedRate: 17.95,
      referenceRate: 18.2,
      margin: mxn(2_500),
    });
  });
});

describe("confirmWithdrawal (F8 step 4: strong verification)", () => {
  it("sends the code to his own phone", async () => {
    const { deps } = setup();
    expect(await sendWithdrawalCode(deps)).toEqual({ phone: "+13125550199", demoCode: "123456" });
  });

  it("takes emergency money out now and recommends replenishing below the goal (RN-15, RN-03)", async () => {
    const { deps, stored } = setup();
    await sendWithdrawalCode(deps);

    const receipt = await confirmWithdrawal(deps, {
      pocket: POCKET.EMERGENCY,
      amount: usd(10_000),
      destination: card,
      ...verified,
    });

    expect(receipt.withdrawal.status).toBe(WITHDRAWAL_STATUS.COMPLETED);
    expect(receipt.quote.target).toEqual(mxn(179_500));
    expect(receipt.emergencyBelowGoal).toBe(true);
    expect(pocketBalance(stored()!.ledger, POCKET.EMERGENCY)).toEqual(usd(20_000));
  });

  it("refuses a wrong code and changes nothing", async () => {
    const { deps, stored } = setup();
    const before = stored();
    await sendWithdrawalCode(deps);

    await expect(
      confirmWithdrawal(deps, {
        pocket: POCKET.EMERGENCY,
        amount: usd(10_000),
        destination: card,
        ...verified,
        code: "000000",
      }),
    ).rejects.toMatchObject({ check: WITHDRAWAL_CHECK.CODE });
    expect(stored()).toBe(before);
  });

  it("refuses without the selfie", async () => {
    const { deps } = setup();
    await sendWithdrawalCode(deps);

    await expect(
      confirmWithdrawal(deps, {
        pocket: POCKET.EMERGENCY,
        amount: usd(10_000),
        destination: card,
        ...verified,
        selfie: "",
      }),
    ).rejects.toThrow(WithdrawalVerificationError);
  });

  it("asks the additional confirmation for long term, then waits 10 days (RN-16)", async () => {
    const { deps, stored } = setup();
    await sendWithdrawalCode(deps);

    await expect(
      confirmWithdrawal(deps, { pocket: POCKET.LONG_TERM, amount: usd(50_000), destination: card, ...verified }),
    ).rejects.toMatchObject({ check: WITHDRAWAL_CHECK.LONG_TERM_CONFIRMATION });

    await sendWithdrawalCode(deps);
    const receipt = await confirmWithdrawal(deps, {
      pocket: POCKET.LONG_TERM,
      amount: usd(50_000),
      destination: card,
      ...verified,
      longTermConfirmed: true,
    });

    expect(receipt.withdrawal).toMatchObject({
      status: WITHDRAWAL_STATUS.PENDING,
      availableAt: "2026-11-23T12:00:00.000Z",
    });
    expect(receipt.emergencyBelowGoal).toBe(false);
    expect(pocketBalance(stored()!.ledger, POCKET.LONG_TERM)).toEqual(usd(70_000));
    expect((await loadWithdrawalOptions(deps)).available[POCKET.LONG_TERM]).toEqual(usd(20_000));
  });
});

describe("settleWithdrawals", () => {
  it("processes long-term withdrawals once the wait is over, and only then", async () => {
    const { deps, stored, advanceTo } = setup();
    await sendWithdrawalCode(deps);
    await confirmWithdrawal(deps, {
      pocket: POCKET.LONG_TERM,
      amount: usd(50_000),
      destination: card,
      ...verified,
      longTermConfirmed: true,
    });

    await settleWithdrawals(deps);
    expect(stored()!.withdrawals[0].status).toBe(WITHDRAWAL_STATUS.PENDING);

    advanceTo("2026-11-23T12:00:00.000Z");
    await settleWithdrawals(deps);
    expect(stored()!.withdrawals[0].status).toBe(WITHDRAWAL_STATUS.COMPLETED);
    expect(pocketBalance(stored()!.ledger, POCKET.LONG_TERM)).toEqual(usd(20_000));
    expect((await loadWithdrawalOptions(deps)).pending).toEqual([]);
  });
});
