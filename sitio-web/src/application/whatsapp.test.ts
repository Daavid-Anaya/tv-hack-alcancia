import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "@/domain/account";
import { quoteUsdToMxn } from "@/domain/exchange";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { mxn, usd } from "@/domain/money";
import { RECEIVER_ERROR } from "@/domain/receiver";
import { PAYOUT_METHOD } from "@/domain/recipient";
import { REMITTANCE_STATUS } from "@/domain/remittance";
import { RISK_QUESTIONNAIRE } from "@/domain/risk-profile";
import { RISK_LEVEL, STRATEGY_ID } from "@/domain/strategy";
import type { AccountRepository } from "./ports/account-repository";
import {
  CHAT_EVENT,
  CHAT_SENDER,
  cashOutAtStore,
  openConversation,
  openWalletFromLink,
  reportNotMe,
  sendReply,
  type ReceiverRepository,
  type ReceiverState,
  type WhatsAppDeps,
} from "./whatsapp";

const at = "2026-11-13T12:00:00.000Z";
const MARY_PHONE = "+522221234567";

function juan(): Account {
  const account = openAccount({
    id: "a1",
    phone: "+12135550199",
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
        quote: { sent: usd(20_000), fee: usd(299), totalCharged: usd(20_299), exchange: quoteUsdToMxn(usd(20_000), 17.95, 18.2) },
        status: REMITTANCE_STATUS.AVAILABLE,
        sentAt: at,
      },
    ],
  };
}

function setup(account: Account | null = juan()) {
  let receivers = new Map<string, ReceiverState>();
  const accounts: AccountRepository = {
    load: async () => account,
    save: async () => undefined,
    clear: async () => undefined,
  };
  const receiverRepository: ReceiverRepository = {
    load: async (phone) => receivers.get(phone) ?? null,
    save: async (state) => void receivers.set(state.receiver.phone, state),
    clear: async () => {
      receivers = new Map();
    },
  };
  let next = 0;
  const deps: WhatsAppDeps = {
    accounts,
    receivers: receiverRepository,
    pricing: {
      current: async () => ({ sendFee: usd(299), appliedRate: 17.95, referenceRate: 18.2 }),
      contributionRates: async () => ({ appliedRate: 18.45, referenceRate: 18.2 }),
    },
    clock: { now: () => new Date(at) },
    ids: { next: () => `id-${++next}` },
  };
  return deps;
}

const lastEvent = (state: ReceiverState) => state.conversation[state.conversation.length - 1];

const lowRiskAnswers = Object.fromEntries(RISK_QUESTIONNAIRE.map((question) => [question.id, question.options[0].id]));

describe("F3: Doña Mary receives and cashes out", () => {
  it("RF-18: notifies who sent how much, then shows the menu, only once per transfer", async () => {
    const deps = setup();

    const state = await openConversation(deps);
    const again = await openConversation(deps);

    expect(state?.receiver.cardBalance).toEqual(mxn(359_000));
    expect(state?.conversation.map((event) => event.type)).toEqual([CHAT_EVENT.TRANSFER_NOTICE, CHAT_EVENT.MENU]);
    expect(state?.conversation[0]).toMatchObject({
      from: CHAT_SENDER.BOT,
      senderName: "Juan Pérez",
      amount: mxn(359_000),
      at,
    });
    expect(again?.conversation).toHaveLength(2);
  });

  it("has nobody to show without an account or recipients", async () => {
    expect(await openConversation(setup(null))).toBeNull();
    expect(await openConversation(setup({ ...juan(), recipients: [], remittances: [] }))).toBeNull();
  });

  it("RF-21: confirms the cash-out with place and time; a rejected one changes nothing", async () => {
    const deps = setup();
    await openConversation(deps);

    const state = await cashOutAtStore(deps, MARY_PHONE, { amount: mxn(100_000), place: "OXXO Centro, Puebla" });
    expect(state.receiver.cardBalance).toEqual(mxn(259_000));
    expect(lastEvent(state)).toMatchObject({ type: CHAT_EVENT.CASH_OUT, amount: mxn(100_000), place: "OXXO Centro, Puebla", at });

    const rejected = await cashOutAtStore(deps, MARY_PHONE, { amount: mxn(900_000), place: "OXXO Centro, Puebla" });
    expect(rejected.receiver.cardBalance).toEqual(mxn(259_000));
    expect(lastEvent(rejected)).toMatchObject({ type: CHAT_EVENT.REJECTED, reason: RECEIVER_ERROR.INSUFFICIENT_BALANCE });
  });

  it("RF-21 CA2: “¿No fuiste tú?” blocks the card at once", async () => {
    const deps = setup();
    await openConversation(deps);

    const blocked = await reportNotMe(deps, MARY_PHONE);
    const attempt = await cashOutAtStore(deps, MARY_PHONE, { amount: mxn(100), place: "OXXO" });

    expect(blocked.receiver.cardBlocked).toBe(true);
    expect(lastEvent(blocked).type).toBe(CHAT_EVENT.CARD_BLOCKED);
    expect(lastEvent(attempt)).toMatchObject({ type: CHAT_EVENT.REJECTED, reason: RECEIVER_ERROR.CARD_BLOCKED });
  });
});

describe("RF-19: WhatsApp menu", () => {
  it("logs her reply and answers options 2 to 5 without moving money out (RN-17)", async () => {
    const deps = setup();
    await openConversation(deps);

    const balance = await sendReply(deps, MARY_PHONE, "2");
    expect(balance.conversation.slice(-2)).toMatchObject([
      { from: CHAT_SENDER.USER, type: CHAT_EVENT.TEXT, text: "2" },
      { from: CHAT_SENDER.BOT, type: CHAT_EVENT.NO_WALLET },
    ]);
    expect(lastEvent(await sendReply(deps, MARY_PHONE, "3")).type).toBe(CHAT_EVENT.STRATEGY_INFO);
    expect(lastEvent(await sendReply(deps, MARY_PHONE, "4")).type).toBe(CHAT_EVENT.HUMAN_REQUESTED);
    expect(lastEvent(await sendReply(deps, MARY_PHONE, "5")).type).toBe(CHAT_EVENT.PAYMENT_DETAILS);

    const withdraw = await sendReply(deps, MARY_PHONE, "quiero retirar");
    expect(withdraw.conversation.slice(-2).map((event) => event.type)).toEqual([CHAT_EVENT.NOT_UNDERSTOOD, CHAT_EVENT.MENU]);
    expect(withdraw.receiver.cardBalance).toEqual(mxn(359_000));
  });
});

describe("F4: opening her wallet and saving", () => {
  it("“1” without a wallet sends the secure link (RF-19 CA3, RF-20)", async () => {
    const deps = setup();
    await openConversation(deps);

    const state = await sendReply(deps, MARY_PHONE, "1");

    expect(lastEvent(state)).toMatchObject({ type: CHAT_EVENT.WALLET_LINK, path: "/abrir-cartera" });
  });

  it("opens the wallet from the link and confirms it in WhatsApp (RF-20 CA6)", async () => {
    const deps = setup();
    await openConversation(deps);

    const state = await openWalletFromLink(deps, MARY_PHONE, {
      identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "María López", verifiedAt: at },
      riskAnswers: lowRiskAnswers,
      authorizationConsent: true,
    });

    expect(state.receiver.wallet?.strategyId).toBe(STRATEGY_ID.KHATAR);
    expect(state.receiver.savingAuthorization).toEqual({ expressConsent: true, chargeAccount: "Tarjeta Spin", authorizedAt: at });
    expect(state.conversation.slice(-2)).toMatchObject([
      { type: CHAT_EVENT.WALLET_OPENED, strategyId: STRATEGY_ID.KHATAR },
      { type: CHAT_EVENT.MENU },
    ]);
  });

  it("“1” then an amount in pesos moves it from her card to her wallet", async () => {
    const deps = setup();
    await openConversation(deps);
    await openWalletFromLink(deps, MARY_PHONE, {
      identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "María López", verifiedAt: at },
      riskAnswers: lowRiskAnswers,
      authorizationConsent: true,
    });

    const asked = await sendReply(deps, MARY_PHONE, "1");
    expect(lastEvent(asked)).toMatchObject({ type: CHAT_EVENT.ASK_SAVE_AMOUNT, available: mxn(359_000) });

    const saved = await sendReply(deps, MARY_PHONE, "1,845");
    expect(saved.receiver.cardBalance).toEqual(mxn(174_500));
    expect(lastEvent(saved)).toMatchObject({
      type: CHAT_EVENT.SAVED,
      allocation: { emergency: usd(3_000), longTerm: usd(7_000) },
    });

    const balance = await sendReply(deps, MARY_PHONE, "2");
    expect(lastEvent(balance)).toMatchObject({ type: CHAT_EVENT.BALANCE, total: usd(10_000), inPesos: mxn(182_000) });
  });

  it("rejects a saving below $50 MXN and asks again", async () => {
    const deps = setup();
    await openConversation(deps);
    await openWalletFromLink(deps, MARY_PHONE, {
      identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "María López", verifiedAt: at },
      riskAnswers: lowRiskAnswers,
      authorizationConsent: true,
    });
    await sendReply(deps, MARY_PHONE, "1");

    const state = await sendReply(deps, MARY_PHONE, "20");

    expect(lastEvent(state)).toMatchObject({ type: CHAT_EVENT.REJECTED, reason: RECEIVER_ERROR.BELOW_MINIMUM });
    expect(state.pending).toBeNull();
    expect(state.receiver.cardBalance).toEqual(mxn(359_000));
  });
});
