import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "@/domain/account";
import { PAYMENT_METHOD, type PaymentMethod } from "@/domain/deposit";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { pocketBalance } from "@/domain/ledger";
import { mxn, usd } from "@/domain/money";
import { POCKET } from "@/domain/pocket";
import { RISK_LEVEL } from "@/domain/strategy";
import { confirmContributionPaid, quoteContribution, requestPaymentInstructions, type ContributeDeps } from "./contribute";
import type { AccountRepository } from "./ports/account-repository";
import { NoAccountError } from "./send-money";

const at = "2026-11-13T12:00:00.000Z";

function rosa(): Account {
  return openAccount({
    id: "a1",
    phone: "+523312345678",
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Rosa Hernández", verifiedAt: at },
    riskProfile: { score: 6, level: RISK_LEVEL.LOW },
    scheduledSaving: null,
    recipients: [],
    createdAt: at,
  });
}

function setup(initial: Account | null = rosa()) {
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
  const deps: ContributeDeps = {
    accounts,
    pricing: {
      current: async () => ({ sendFee: usd(299), appliedRate: 17.95, referenceRate: 18.2 }),
      contributionRates: async () => ({ appliedRate: 18.45, referenceRate: 18.2 }),
    },
    payments: {
      fee: async (method: PaymentMethod) => (method === PAYMENT_METHOD.OXXO_CASH ? mxn(1_200) : mxn(0)),
      instructions: async (method, accountId) => ({ method, reference: `${method}-${accountId}` }),
    },
    clock: { now: () => new Date(at) },
    ids: { next: () => `id-${++next}` },
  };
  return { deps, stored: () => stored };
}

describe("F5: Rosa saves from Mexico", () => {
  it("quotes with the store fee and the contribution rate", async () => {
    const { deps } = setup();

    const quote = await quoteContribution(deps, mxn(18_450), PAYMENT_METHOD.OXXO_CASH);

    expect(quote.totalToPay).toEqual(mxn(19_650));
    expect(quote.exchange.target).toEqual(usd(1_000));
  });

  it("gives her own payment reference (F5 step 6)", async () => {
    const { deps } = setup();
    const quote = await quoteContribution(deps, mxn(5_000), PAYMENT_METHOD.TRANSFER);

    expect(await requestPaymentInstructions(deps, quote)).toEqual({ method: PAYMENT_METHOD.TRANSFER, reference: "transfer-a1" });
  });

  it("RF-13: the chosen pocket gets everything once the payment arrives", async () => {
    const { deps, stored } = setup();
    const quote = await quoteContribution(deps, mxn(18_450), PAYMENT_METHOD.OXXO_CASH);

    const allocation = await confirmContributionPaid(deps, { quote, chosenPocket: POCKET.LONG_TERM });

    expect(allocation).toEqual({ emergency: usd(0), longTerm: usd(1_000) });
    expect(pocketBalance(stored()?.ledger ?? [], POCKET.LONG_TERM)).toEqual(usd(1_000));
    expect(stored()?.ledger[0]?.occurredAt).toBe(at);
  });

  it("RF-13 CA2: without a choice it splits 30/70", async () => {
    const { deps } = setup();
    const quote = await quoteContribution(deps, mxn(18_450), PAYMENT_METHOD.DEBIT_CARD);

    expect(await confirmContributionPaid(deps, { quote, chosenPocket: null })).toEqual({
      emergency: usd(300),
      longTerm: usd(700),
    });
  });

  it("needs an account", async () => {
    const { deps } = setup(null);
    const quote = await quoteContribution(deps, mxn(5_000), PAYMENT_METHOD.DEBIT_CARD);

    await expect(confirmContributionPaid(deps, { quote, chosenPocket: null })).rejects.toThrow(NoAccountError);
  });
});
