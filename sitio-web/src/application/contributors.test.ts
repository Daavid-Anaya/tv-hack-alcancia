import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "@/domain/account";
import { CONTRIBUTOR_STATUS, RELATIONSHIP } from "@/domain/contributor";
import { quoteUsdToMxn } from "@/domain/exchange";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { pocketBalance, totalBalance } from "@/domain/ledger";
import { mxn, usd } from "@/domain/money";
import { POCKET } from "@/domain/pocket";
import { PAYOUT_METHOD } from "@/domain/recipient";
import { REMITTANCE_STATUS } from "@/domain/remittance";
import { RISK_QUESTIONNAIRE } from "@/domain/risk-profile";
import { RISK_LEVEL } from "@/domain/strategy";
import { ContributorError } from "@/domain/contributor";
import { declareAsContributor, depositToFamilyWallet, loadFamilyInvitations } from "./contributors";
import type { AccountRepository } from "./ports/account-repository";
import {
  CHAT_EVENT,
  openConversation,
  openWalletFromLink,
  sendReply,
  type ReceiverRepository,
  type ReceiverState,
  type WhatsAppDeps,
} from "./whatsapp";

const at = "2026-11-14T12:00:00.000Z";
const MARY_PHONE = "+522221234567";
const JUAN_PHONE = "+12135550199";

function juan(): Account {
  const account = openAccount({
    id: "a1",
    phone: JUAN_PHONE,
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Juan Pérez", verifiedAt: at },
    riskProfile: { score: 6, level: RISK_LEVEL.LOW },
    scheduledSaving: null,
    recipients: [{ id: "r1", name: "María López", phone: MARY_PHONE, payoutMethod: PAYOUT_METHOD.SPIN_OXXO }],
    createdAt: at,
  });
  return {
    ...account,
    remittances: [
      {
        id: "t1",
        recipientId: "r1",
        recipientName: "María López",
        payoutMethod: PAYOUT_METHOD.SPIN_OXXO,
        quote: {
          sent: usd(20_000),
          fee: usd(299),
          totalCharged: usd(20_299),
          exchange: quoteUsdToMxn(usd(20_000), 17.95, 18.2),
        },
        status: REMITTANCE_STATUS.AVAILABLE,
        sentAt: at,
      },
    ],
  };
}

function setup() {
  let stored: Account | null = juan();
  const receivers = new Map<string, ReceiverState>();
  let next = 0;
  let issuedCode: string | null = null;
  const accounts: AccountRepository = {
    load: async () => stored,
    save: async (account) => {
      stored = account;
    },
    clear: async () => {
      stored = null;
    },
  };
  const receiverRepository: ReceiverRepository = {
    load: async (phone) => receivers.get(phone) ?? null,
    save: async (state) => void receivers.set(state.receiver.phone, state),
    clear: async () => receivers.clear(),
  };
  const deps: WhatsAppDeps = {
    accounts,
    receivers: receiverRepository,
    pricing: {
      current: async () => ({ sendFee: usd(299), appliedRate: 17.95, referenceRate: 18.2 }),
      contributionRates: async () => ({ appliedRate: 18.45, referenceRate: 18.2 }),
    },
    payments: { fee: async () => mxn(0), instructions: async (method) => ({ method, reference: "1" }) },
    otp: {
      send: async (phone) => {
        issuedCode = "654321";
        return { phone, demoCode: issuedCode };
      },
      verify: async (_phone, code) => {
        const ok = issuedCode !== null && code === issuedCode;
        if (ok) issuedCode = null;
        return ok;
      },
    },
    strategyResults: {
      summary: () => {
        throw new Error("not used");
      },
    },
    clock: { now: () => new Date(at) },
    ids: { next: () => `id-${++next}` },
  };
  return { deps, mary: () => receivers.get(MARY_PHONE)!, juanAccount: () => stored };
}

const lowRiskAnswers = Object.fromEntries(RISK_QUESTIONNAIRE.map((question) => [question.id, question.options[0].id]));
const lastEvent = (state: ReceiverState) => state.conversation[state.conversation.length - 1];

async function maryWithWallet() {
  const context = setup();
  await openConversation(context.deps);
  await openWalletFromLink(context.deps, MARY_PHONE, {
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "María López", verifiedAt: at },
    riskAnswers: lowRiskAnswers,
    authorizationConsent: true,
  });
  return context;
}

describe("F10: registering Juan as a contributor of Doña Mary's wallet", () => {
  it("step 1: “INVITAR” in WhatsApp invites the family member who sends her money", async () => {
    const { deps } = await maryWithWallet();

    const state = await sendReply(deps, MARY_PHONE, "invitar");

    expect(lastEvent(state)).toMatchObject({ type: CHAT_EVENT.CONTRIBUTOR_INVITED, name: "Juan Pérez" });
    expect(await loadFamilyInvitations(deps)).toEqual([
      { receiverPhone: MARY_PHONE, receiverName: "María López", status: CONTRIBUTOR_STATUS.INVITED },
    ]);
  });

  it("needs her wallet before inviting", async () => {
    const { deps } = setup();
    await openConversation(deps);

    expect(lastEvent(await sendReply(deps, MARY_PHONE, "INVITAR")).type).toBe(CHAT_EVENT.NO_WALLET);
  });

  it("steps 2–3: Juan declares the relationship, Mary confirms with her code, and he becomes a contributor", async () => {
    const { deps } = await maryWithWallet();
    await sendReply(deps, MARY_PHONE, "invitar");

    const asked = await declareAsContributor(deps, MARY_PHONE, RELATIONSHIP.CHILD);
    expect(lastEvent(asked)).toMatchObject({
      type: CHAT_EVENT.CONTRIBUTOR_CONFIRM,
      name: "Juan Pérez",
      relationship: RELATIONSHIP.CHILD,
      demoCode: "654321",
    });
    expect(asked.pending).toBe("contributor_code");

    const wrong = await sendReply(deps, MARY_PHONE, "111111");
    expect(lastEvent(wrong).type).toBe(CHAT_EVENT.CONTRIBUTOR_CODE_INVALID);

    const accepted = await sendReply(deps, MARY_PHONE, "654321");
    expect(lastEvent(accepted)).toMatchObject({ type: CHAT_EVENT.CONTRIBUTOR_ACCEPTED, name: "Juan Pérez" });
    expect(accepted.receiver.contributors[0]).toMatchObject({
      phone: JUAN_PHONE,
      status: CONTRIBUTOR_STATUS.ACCEPTED,
      relationship: RELATIONSHIP.CHILD,
    });
    expect((await loadFamilyInvitations(deps))[0].status).toBe(CONTRIBUTOR_STATUS.ACCEPTED);
  });

  it("“0” turns him down", async () => {
    const { deps } = await maryWithWallet();
    await sendReply(deps, MARY_PHONE, "invitar");
    await declareAsContributor(deps, MARY_PHONE, RELATIONSHIP.CHILD);

    const declined = await sendReply(deps, MARY_PHONE, "0");

    expect(lastEvent(declined)).toMatchObject({ type: CHAT_EVENT.CONTRIBUTOR_DECLINED, name: "Juan Pérez" });
    expect(declined.receiver.contributors).toEqual([]);
    expect(await loadFamilyInvitations(deps)).toEqual([]);
  });

  it("step 4 (RN-05): once accepted he can deposit, she is told, and the money is hers", async () => {
    const { deps, mary } = await maryWithWallet();
    await expect(depositToFamilyWallet(deps, MARY_PHONE, usd(5_000))).rejects.toThrow(ContributorError);

    await sendReply(deps, MARY_PHONE, "invitar");
    await declareAsContributor(deps, MARY_PHONE, RELATIONSHIP.CHILD);
    await sendReply(deps, MARY_PHONE, "654321");

    await depositToFamilyWallet(deps, MARY_PHONE, usd(5_000));

    const wallet = mary().receiver.wallet!;
    expect(totalBalance(wallet.ledger)).toEqual(usd(5_000));
    expect(pocketBalance(wallet.ledger, POCKET.LONG_TERM)).toEqual(usd(3_500));
    expect(lastEvent(mary())).toMatchObject({
      type: CHAT_EVENT.CONTRIBUTOR_DEPOSIT,
      name: "Juan Pérez",
      amount: usd(5_000),
      allocation: { emergency: usd(1_500), longTerm: usd(3_500) },
      total: usd(5_000),
    });
  });

  it("Juan only sees invitations addressed to him, never her balance", async () => {
    const { deps } = await maryWithWallet();
    await sendReply(deps, MARY_PHONE, "invitar");

    const [invitation] = await loadFamilyInvitations(deps);

    expect(Object.keys(invitation).sort()).toEqual(["receiverName", "receiverPhone", "status"]);
  });
});
