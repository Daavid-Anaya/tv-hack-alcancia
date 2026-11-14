import { describe, expect, it } from "vitest";
import { openAccount, recordContribution, type Account } from "@/domain/account";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { MOVEMENT_KIND } from "@/domain/ledger";
import { mxn, usd } from "@/domain/money";
import { SAVING_DESTINATION, SAVING_FREQUENCY, SCHEDULED_SAVING_STATUS } from "@/domain/scheduled-saving";
import { RISK_LEVEL, STRATEGY_ID } from "@/domain/strategy";
import type { StrategySummary } from "@/domain/strategy-results";
import type { AccountRepository } from "./ports/account-repository";
import { getWalletOverview, type WalletDeps } from "./wallet";

const at = "2026-11-13T12:00:00.000Z";

function account(): Account {
  let n = 0;
  return recordContribution(
    {
      ...openAccount({
        id: "a1",
        phone: "+523312345678",
        identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Rosa Hernández", verifiedAt: at },
        riskProfile: { score: 10, level: RISK_LEVEL.MODERATE },
        scheduledSaving: {
          amount: usd(2_500),
          frequency: SAVING_FREQUENCY.BIWEEKLY,
          chargeAccount: "Tarjeta terminación 4242",
          authorizedAt: at,
          status: SCHEDULED_SAVING_STATUS.ACTIVE,
          destination: { kind: SAVING_DESTINATION.OWN_WALLET },
          nextChargeAt: "2026-11-27T12:00:00.000Z",
          charges: [],
        },
        recipients: [],
        createdAt: at,
      }),
    },
    { amount: usd(100_000), nextId: () => `e${++n}`, occurredAt: at },
  );
}

const tavanResults = {
  reportId: "tavan",
  name: "Golden Flow",
  cagr: 0.0769,
  maxDrawdown: -0.7832,
  trials: 152,
} as StrategySummary;

function deps(stored: Account | null): WalletDeps {
  const accounts: AccountRepository = {
    load: async () => stored,
    save: async () => undefined,
    clear: async () => undefined,
  };
  return {
    accounts,
    pricing: {
      current: async () => ({ sendFee: usd(299), appliedRate: 17.95, referenceRate: 18.2 }),
      contributionRates: async () => ({ appliedRate: 18.45, referenceRate: 18.2 }),
    },
    strategyResults: { summary: (id) => (id === STRATEGY_ID.TAVAN ? tavanResults : ({} as StrategySummary)) },
  };
}

describe("My wallet (RF-14, RF-16)", () => {
  it("shows every balance in dollars and pesos at the reference rate", async () => {
    const overview = await getWalletOverview(deps(account()));

    expect(overview?.total).toEqual({ usd: usd(100_000), mxn: mxn(1_820_000) });
    expect(overview?.emergency).toEqual({ usd: usd(30_000), mxn: mxn(546_000) });
    expect(overview?.longTerm).toEqual({ usd: usd(70_000), mxn: mxn(1_274_000) });
    expect(overview?.referenceRate).toBe(18.2);
  });

  it("shows the annual fee in money, the strategy and the history", async () => {
    const overview = await getWalletOverview(deps(account()));

    expect(overview?.annualFee).toEqual(usd(530));
    expect(overview?.strategy.id).toBe(STRATEGY_ID.TAVAN);
    expect(overview?.performance).toBe(tavanResults);
    expect(overview?.movements).toEqual([
      {
        id: "e1",
        kind: MOVEMENT_KIND.CONTRIBUTION,
        occurredAt: at,
        total: usd(100_000),
        emergency: usd(30_000),
        longTerm: usd(70_000),
      },
    ]);
  });

  it("feeds the projection with the long-term balance and the yearly scheduled saving", async () => {
    const overview = await getWalletOverview(deps(account()));

    expect(overview?.projectionInput).toEqual({ longTermBalance: usd(70_000), annualContribution: usd(65_000) });
  });

  it("leaves out of his projection a scheduled saving that goes to a family wallet (F10 step 4)", async () => {
    const own = account();
    const toMary = {
      ...own,
      scheduledSaving: {
        ...own.scheduledSaving!,
        destination: {
          kind: SAVING_DESTINATION.FAMILY_WALLET,
          receiverPhone: "+522221234567",
          receiverName: "María López",
        },
      },
    };

    expect((await getWalletOverview(deps(toMary)))?.projectionInput.annualContribution).toEqual(usd(0));
  });

  it("returns null without an account", async () => {
    expect(await getWalletOverview(deps(null))).toBeNull();
  });
});
