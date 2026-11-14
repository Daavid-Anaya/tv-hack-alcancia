import { describe, expect, it } from "vitest";
import { openAccount, type Account } from "@/domain/account";
import { quoteUsdToMxn } from "@/domain/exchange";
import { IDENTITY_DOCUMENT } from "@/domain/identity";
import { PAYMENT_METHOD } from "@/domain/deposit";
import { totalBalance } from "@/domain/ledger";
import { mxn, usd } from "@/domain/money";
import { RECEIVER_ERROR, STORE_CREDENTIAL } from "@/domain/receiver";
import { PAYOUT_METHOD } from "@/domain/recipient";
import { REMITTANCE_STATUS } from "@/domain/remittance";
import { RISK_QUESTIONNAIRE } from "@/domain/risk-profile";
import { DECISION_CHANNEL } from "@/domain/strategy-change";
import type { StrategySummary } from "@/domain/strategy-results";
import { RISK_LEVEL, STRATEGY_ID } from "@/domain/strategy";
import type { AccountRepository } from "./ports/account-repository";
import {
  CHAT_EVENT,
  CHAT_SENDER,
  cashOutAtStore,
  payWithReference,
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
  let issuedCode: string | null = null;
  const deps: WhatsAppDeps = {
    accounts,
    receivers: receiverRepository,
    pricing: {
      current: async () => ({ sendFee: usd(299), appliedRate: 17.95, referenceRate: 18.2 }),
      contributionRates: async () => ({ appliedRate: 18.45, referenceRate: 18.2 }),
    },
    payments: {
      fee: async (method) => mxn(method === PAYMENT_METHOD.OXXO_CASH ? 1_200 : 0),
      instructions: async (method, accountId) => ({
        method,
        reference: method === PAYMENT_METHOD.OXXO_CASH ? `93-${accountId}` : `646-${accountId}`,
      }),
    },
    otp: {
      send: async (phone) => {
        issuedCode = "123456";
        return { phone, demoCode: issuedCode };
      },
      verify: async (_phone, code) => {
        const ok = issuedCode !== null && code === issuedCode;
        if (ok) issuedCode = null;
        return ok;
      },
    },
    strategyResults: { summary: (id) => ({ ...sampleSummary, name: id }) },
    clock: { now: () => new Date(at) },
    ids: { next: () => `id-${++next}` },
  };
  return deps;
}

const sampleSummary: StrategySummary = {
  reportId: "golden-flow-example",
  isSample: true,
  name: "Golden Flow",
  experiment: "Experimento 1",
  oneLine: "",
  status: "",
  trials: 12,
  disclaimer: "Resultados hipotéticos.",
  windowStart: "2000-01-03",
  windowEnd: "2026-08-14",
  years: 26.6,
  pricingLabel: "",
  cagr: 0.0769,
  maxDrawdown: -0.7832,
};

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

    const state = await cashOutAtStore(deps, MARY_PHONE, {
      amount: mxn(100_000),
      place: "OXXO Centro, Puebla",
      credential: STORE_CREDENTIAL.CARD_AND_PIN,
    });
    expect(state.receiver.cardBalance).toEqual(mxn(259_000));
    expect(lastEvent(state)).toMatchObject({
      type: CHAT_EVENT.CASH_OUT,
      amount: mxn(100_000),
      place: "OXXO Centro, Puebla",
      at,
    });

    const rejected = await cashOutAtStore(deps, MARY_PHONE, {
      amount: mxn(900_000),
      place: "OXXO Centro, Puebla",
      credential: STORE_CREDENTIAL.CARD_AND_PIN,
    });
    expect(rejected.receiver.cardBalance).toEqual(mxn(259_000));
    expect(lastEvent(rejected)).toMatchObject({
      type: CHAT_EVENT.REJECTED,
      reason: RECEIVER_ERROR.INSUFFICIENT_BALANCE,
    });
  });

  it("RF-21 CA2: “¿No fuiste tú?” blocks the card at once", async () => {
    const deps = setup();
    await openConversation(deps);

    const blocked = await reportNotMe(deps, MARY_PHONE);
    const attempt = await cashOutAtStore(deps, MARY_PHONE, {
      amount: mxn(100),
      place: "OXXO",
      credential: STORE_CREDENTIAL.CARD_AND_PIN,
    });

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
    expect(lastEvent(await sendReply(deps, MARY_PHONE, "4")).type).toBe(CHAT_EVENT.AGENT_JOINED);
    expect(lastEvent(await sendReply(deps, MARY_PHONE, "5")).type).toBe(CHAT_EVENT.NO_WALLET);

    const withdraw = await sendReply(deps, MARY_PHONE, "quiero retirar");
    expect(withdraw.conversation.slice(-2).map((event) => event.type)).toEqual([
      CHAT_EVENT.NOT_UNDERSTOOD,
      CHAT_EVENT.MENU,
    ]);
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
    expect(state.receiver.savingAuthorization).toEqual({
      expressConsent: true,
      chargeAccount: "Tarjeta Spin",
      authorizedAt: at,
    });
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

describe("F6: contributing with the details asked in WhatsApp", () => {
  async function withWallet() {
    const deps = setup();
    await openConversation(deps);
    await openWalletFromLink(deps, MARY_PHONE, {
      identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "María López", verifiedAt: at },
      riskAnswers: lowRiskAnswers,
      authorizationConsent: true,
    });
    return deps;
  }

  it("“5” asks how to pay, then gives the OXXO code with the store fee (RF-12, RN-09)", async () => {
    const deps = await withWallet();

    const asked = await sendReply(deps, MARY_PHONE, "5");
    expect(lastEvent(asked).type).toBe(CHAT_EVENT.PAYMENT_DETAILS);
    expect(asked.pending).toBe("payment_method");

    const details = await sendReply(deps, MARY_PHONE, "1");
    const walletId = details.receiver.wallet!.id;
    expect(lastEvent(details)).toMatchObject({
      type: CHAT_EVENT.PAYMENT_REFERENCE,
      method: PAYMENT_METHOD.OXXO_CASH,
      reference: `93-${walletId}`,
      thirdPartyFee: mxn(1_200),
    });
    expect(details.pending).toBeNull();
  });

  it("gives her personal CLABE with no fee for a transfer", async () => {
    const deps = await withWallet();
    await sendReply(deps, MARY_PHONE, "5");

    const details = await sendReply(deps, MARY_PHONE, "transferencia");

    expect(lastEvent(details)).toMatchObject({
      type: CHAT_EVENT.PAYMENT_REFERENCE,
      method: PAYMENT_METHOD.TRANSFER,
      reference: `646-${details.receiver.wallet!.id}`,
      thirdPartyFee: mxn(0),
    });
  });

  it("another reply leaves the question and answers as the menu", async () => {
    const deps = await withWallet();
    await sendReply(deps, MARY_PHONE, "5");

    const state = await sendReply(deps, MARY_PHONE, "4");

    expect(lastEvent(state).type).toBe(CHAT_EVENT.AGENT_JOINED);
    expect(state.pending).toBeNull();
  });

  it("once paid, confirms with the split and her new balance (RF-21); her card is not touched", async () => {
    const deps = await withWallet();

    const paid = await payWithReference(deps, MARY_PHONE, { method: PAYMENT_METHOD.OXXO_CASH, amount: mxn(50_000) });

    const confirmation = lastEvent(paid);
    expect(confirmation).toMatchObject({
      type: CHAT_EVENT.CONTRIBUTION_RECEIVED,
      quote: { amount: mxn(50_000), thirdPartyFee: mxn(1_200), totalToPay: mxn(51_200) },
    });
    if (confirmation.type !== CHAT_EVENT.CONTRIBUTION_RECEIVED) throw new Error("unexpected event");
    const landed = confirmation.quote.exchange.target;
    expect(landed.cents).toBeGreaterThan(0);
    expect(confirmation.allocation.emergency.cents + confirmation.allocation.longTerm.cents).toBe(landed.cents);
    expect(confirmation.total).toEqual(totalBalance(paid.receiver.wallet!.ledger));
    expect(confirmation.total).toEqual(landed);
    expect(paid.receiver.cardBalance).toEqual(mxn(359_000));
  });

  it("rejects a payment below $50 MXN without touching the wallet", async () => {
    const deps = await withWallet();

    const state = await payWithReference(deps, MARY_PHONE, { method: PAYMENT_METHOD.TRANSFER, amount: mxn(2_000) });

    expect(lastEvent(state)).toMatchObject({ type: CHAT_EVENT.REJECTED, reason: RECEIVER_ERROR.DEPOSIT_BELOW_MINIMUM });
    expect(state.receiver.wallet!.ledger).toEqual([]);
  });
});

describe("F11: a fraud attempt", () => {
  it("“4” brings a person of Alcancía into the verified chat", async () => {
    const deps = setup();
    await openConversation(deps);

    const state = await sendReply(deps, MARY_PHONE, "4");

    expect(state.conversation.slice(-2)).toMatchObject([
      { from: CHAT_SENDER.BOT, type: CHAT_EVENT.HUMAN_REQUESTED },
      { from: CHAT_SENDER.AGENT, type: CHAT_EVENT.AGENT_JOINED, agentName: "Lucía" },
    ]);
  });

  it("RN-20: with only her code, nobody cashes out; she is told and her card keeps the money", async () => {
    const deps = setup();
    await openConversation(deps);

    const state = await cashOutAtStore(deps, MARY_PHONE, {
      amount: mxn(300_000),
      place: "OXXO Reforma, CDMX",
      credential: STORE_CREDENTIAL.CODE_ONLY,
    });

    expect(state.receiver.cardBalance).toEqual(mxn(359_000));
    expect(state.receiver.cashOuts).toEqual([]);
    expect(lastEvent(state)).toMatchObject({
      type: CHAT_EVENT.CASH_OUT_BLOCKED,
      amount: mxn(300_000),
      place: "OXXO Reforma, CDMX",
    });
  });

  it("RN-20: her code with her INE is enough to cash out", async () => {
    const deps = setup();
    await openConversation(deps);

    const state = await cashOutAtStore(deps, MARY_PHONE, {
      amount: mxn(50_000),
      place: "OXXO Centro, Puebla",
      credential: STORE_CREDENTIAL.CODE_AND_INE,
    });

    expect(state.receiver.cardBalance).toEqual(mxn(309_000));
    expect(lastEvent(state).type).toBe(CHAT_EVENT.CASH_OUT);
  });
});

describe("F7 by WhatsApp: option 3 changes her strategy", () => {
  async function withWallet() {
    const deps = setup();
    await openConversation(deps);
    await openWalletFromLink(deps, MARY_PHONE, {
      identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "María López", verifiedAt: at },
      riskAnswers: lowRiskAnswers,
      authorizationConsent: true,
    });
    return deps;
  }

  it("shows her strategy, her profile and the three options with their hypothetical results (RN-10, RF-15, RN-13)", async () => {
    const deps = await withWallet();

    const state = await sendReply(deps, MARY_PHONE, "3");

    expect(lastEvent(state)).toMatchObject({
      type: CHAT_EVENT.STRATEGY_OPTIONS,
      currentId: STRATEGY_ID.KHATAR,
      riskLevel: RISK_LEVEL.LOW,
      profileStrategyId: STRATEGY_ID.KHATAR,
    });
    const options = lastEvent(state);
    if (options.type !== CHAT_EVENT.STRATEGY_OPTIONS) throw new Error("unexpected event");
    expect(options.options.map((option) => option.strategyId)).toEqual([
      STRATEGY_ID.KHATAR,
      STRATEGY_ID.TAVAN,
      STRATEGY_ID.KIVUN,
    ]);
    expect(options.options[0].results).toMatchObject({ cagr: 0.0769, maxDrawdown: -0.7832, trials: 12 });
    expect(state.pending).toBe("strategy_choice");
  });

  it("outside her profile asks for an express “sí”, then the SMS code, and records the decision by WhatsApp (RN-11, RN-18, RNF-07)", async () => {
    const deps = await withWallet();
    await sendReply(deps, MARY_PHONE, "3");

    const asked = await sendReply(deps, MARY_PHONE, "kivun");
    expect(lastEvent(asked)).toMatchObject({
      type: CHAT_EVENT.STRATEGY_CONFIRM_OUTSIDE,
      to: STRATEGY_ID.KIVUN,
      profileStrategyId: STRATEGY_ID.KHATAR,
    });

    const codeSent = await sendReply(deps, MARY_PHONE, "Sí");
    expect(lastEvent(codeSent)).toMatchObject({
      type: CHAT_EVENT.STRATEGY_CODE_SENT,
      to: STRATEGY_ID.KIVUN,
      demoCode: "123456",
    });

    const wrong = await sendReply(deps, MARY_PHONE, "000000");
    expect(lastEvent(wrong).type).toBe(CHAT_EVENT.STRATEGY_CODE_INVALID);
    expect(wrong.receiver.wallet?.strategyId).toBe(STRATEGY_ID.KHATAR);

    const changed = await sendReply(deps, MARY_PHONE, "123456");
    expect(changed.receiver.wallet?.strategyId).toBe(STRATEGY_ID.KIVUN);
    expect(changed.receiver.wallet?.strategyChanges).toEqual([
      {
        id: expect.any(String),
        from: STRATEGY_ID.KHATAR,
        to: STRATEGY_ID.KIVUN,
        profileStrategyId: STRATEGY_ID.KHATAR,
        outsideProfile: true,
        channel: DECISION_CHANNEL.WHATSAPP,
        decidedAt: at,
      },
    ]);
    expect(lastEvent(changed)).toMatchObject({ type: CHAT_EVENT.STRATEGY_CHANGED, change: { to: STRATEGY_ID.KIVUN } });
    expect(changed.pending).toBeNull();
  });

  it("back to her profile's strategy needs only the code", async () => {
    const deps = await withWallet();
    await sendReply(deps, MARY_PHONE, "3");
    await sendReply(deps, MARY_PHONE, "3");
    await sendReply(deps, MARY_PHONE, "sí");
    await sendReply(deps, MARY_PHONE, "123456");
    await sendReply(deps, MARY_PHONE, "3");

    const codeSent = await sendReply(deps, MARY_PHONE, "1");
    expect(lastEvent(codeSent)).toMatchObject({ type: CHAT_EVENT.STRATEGY_CODE_SENT, to: STRATEGY_ID.KHATAR });

    const changed = await sendReply(deps, MARY_PHONE, "123456");
    expect(changed.receiver.wallet?.strategyId).toBe(STRATEGY_ID.KHATAR);
    expect(changed.receiver.wallet?.strategyChanges.at(-1)).toMatchObject({ outsideProfile: false });
  });

  it("anything but “sí” cancels; choosing her current strategy changes nothing", async () => {
    const deps = await withWallet();
    await sendReply(deps, MARY_PHONE, "3");
    await sendReply(deps, MARY_PHONE, "2");

    const cancelled = await sendReply(deps, MARY_PHONE, "no");
    expect(lastEvent(cancelled).type).toBe(CHAT_EVENT.STRATEGY_CHANGE_CANCELLED);
    expect(cancelled.pending).toBeNull();

    await sendReply(deps, MARY_PHONE, "3");
    const same = await sendReply(deps, MARY_PHONE, "khatar");
    expect(lastEvent(same)).toMatchObject({ type: CHAT_EVENT.STRATEGY_SAME, strategyId: STRATEGY_ID.KHATAR });
    expect(same.receiver.wallet?.strategyChanges).toEqual([]);
  });

  it("without a wallet there is no strategy to change", async () => {
    const deps = setup();
    await openConversation(deps);

    expect(lastEvent(await sendReply(deps, MARY_PHONE, "3"))).toMatchObject({
      type: CHAT_EVENT.STRATEGY_INFO,
      strategyId: null,
    });
  });
});
