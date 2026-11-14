import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "@/domain/account";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { MOVEMENT_KIND } from "@/domain/ledger";
import { mxn, usd } from "@/domain/money";
import { POCKET } from "@/domain/pocket";
import { PAYOUT_METHOD } from "@/domain/recipient";
import { REMITTANCE_STATUS } from "@/domain/remittance";
import { RISK_LEVEL } from "@/domain/strategy";
import type { AccountRepository } from "./ports/account-repository";
import {
  NoAccountError,
  addRecipient,
  confirmSendToOwnWallet,
  confirmSendToRecipient,
  quoteSend,
  type SendMoneyDeps,
} from "./send-money";

const at = "2026-11-13T12:00:00.000Z";

const mary = { id: "r1", name: "María López", phone: "+522221234567", payoutMethod: PAYOUT_METHOD.SPIN_OXXO };

function juan(): Account {
  return openAccount({
    id: "a1",
    phone: "+12135550199",
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Juan Pérez", verifiedAt: at },
    riskProfile: { score: 6, level: RISK_LEVEL.LOW },
    scheduledSaving: null,
    recipients: [mary],
    createdAt: at,
  });
}

function setup(initial: Account | null = juan()) {
  let stored = initial;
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
  const deps: SendMoneyDeps = {
    accounts,
    pricing: {
      current: async () => ({ sendFee: usd(299), appliedRate: 17.95, referenceRate: 18.2 }),
      contributionRates: async () => ({ appliedRate: 18.45, referenceRate: 18.2 }),
    },
    clock: { now: () => new Date(at) },
    ids: { next: () => `id-${++next}` },
  };
  return { deps, stored: () => stored };
}

describe("send money (F2)", () => {
  it("quotes with the current pricing", async () => {
    const { deps } = setup();

    const quote = await quoteSend(deps, usd(20_000));

    expect(quote.totalCharged).toEqual(usd(20_299));
    expect(quote.exchange.target).toEqual(mxn(359_000));
  });

  it("confirms a transfer to the family member and saves it", async () => {
    const { deps, stored } = setup();
    const quote = await quoteSend(deps, usd(20_000));

    const remittance = await confirmSendToRecipient(deps, {
      recipientId: "r1",
      payoutMethod: PAYOUT_METHOD.SPIN_OXXO,
      quote,
    });

    expect(remittance).toMatchObject({ id: "id-1", recipientName: "María López", status: REMITTANCE_STATUS.AVAILABLE, sentAt: at });
    expect(stored()?.remittances).toEqual([remittance]);
  });

  it("RN-22: sends to the own wallet without fees, split 30/70", async () => {
    const { deps, stored } = setup();

    const allocation = await confirmSendToOwnWallet(deps, usd(10_000));

    expect(allocation).toEqual({ emergency: usd(3_000), longTerm: usd(7_000) });
    expect(stored()?.ledger.map((entry) => [entry.pocket, entry.kind, entry.amount])).toEqual([
      [POCKET.EMERGENCY, MOVEMENT_KIND.CONTRIBUTION, usd(3_000)],
      [POCKET.LONG_TERM, MOVEMENT_KIND.CONTRIBUTION, usd(7_000)],
    ]);
    expect(stored()?.remittances).toEqual([]);
  });

  it("adds a recipient when the account has none yet", async () => {
    const { deps, stored } = setup({ ...juan(), recipients: [] });

    const recipient = await addRecipient(deps, {
      name: "  María López ",
      phone: "+522221234567",
      payoutMethod: PAYOUT_METHOD.FINABIEN,
    });

    expect(recipient).toEqual({ id: "id-1", name: "María López", phone: "+522221234567", payoutMethod: PAYOUT_METHOD.FINABIEN });
    expect(stored()?.recipients).toEqual([recipient]);
  });

  it("fails without an account", async () => {
    const { deps } = setup(null);

    await expect(confirmSendToOwnWallet(deps, usd(10_000))).rejects.toThrow(NoAccountError);
  });
});
