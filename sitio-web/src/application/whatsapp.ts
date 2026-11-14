import { openAccount, previewContribution } from "@/domain/account";
import {
  CONTRIBUTOR_ERROR,
  CONTRIBUTOR_STATUS,
  ContributorError,
  acceptContributor,
  declineContributor,
  findContributor,
  inviteContributor,
  type Relationship,
} from "@/domain/contributor";
import {
  BelowMinimumContributionError,
  PAYMENT_METHOD,
  quoteDeposit,
  type DepositQuote,
  type PaymentMethod,
} from "@/domain/deposit";
import { quoteMxnToUsd, type ExchangeQuote } from "@/domain/exchange";
import type { VerifiedIdentity } from "@/domain/identity";
import { pocketBalance, totalBalance } from "@/domain/ledger";
import { mxn, type Money } from "@/domain/money";
import { POCKET, type PocketAllocation } from "@/domain/pocket";
import {
  ReceiverOperationError,
  blockCard,
  cashOut,
  createReceiver,
  depositToWallet,
  openReceiverWallet,
  receiveRemittance,
  saveFromCard,
  type Receiver,
  RECEIVER_ERROR,
  type ReceiverErrorReason,
  type StoreCredential,
} from "@/domain/receiver";
import type { PayoutMethod, Recipient } from "@/domain/recipient";
import { scoreRiskProfile, type RiskAnswers } from "@/domain/risk-profile";
import { STRATEGIES, type RiskLevel, type StrategyId } from "@/domain/strategy";
import { DECISION_CHANNEL, changeStrategy, profileStrategyId, type StrategyChange } from "@/domain/strategy-change";
import type { StrategySummary } from "@/domain/strategy-results";
import type { AccountRepository } from "./ports/account-repository";
import type { OtpPort } from "./ports/otp-port";
import type { PaymentGatewayPort } from "./ports/payment-gateway-port";
import type { PricingPort } from "./ports/pricing-port";
import type { StrategyResultsPort } from "./ports/strategy-results-port";
import type { Clock, IdGenerator } from "./ports/system-ports";

/** Path of the secure link on the official domain (RF-20 CA1). */
export const WALLET_LINK_PATH = "/abrir-cartera";

/** Example support agent who answers option "4" in the demo. */
const DEMO_AGENT = "Lucía";

/** The Spin card she authorizes for savings (F4 step 6). */
const SAVING_CARD = "Tarjeta Spin";

/** AGENT: a person of Alcancía who answers in the same verified chat (F11 step 3). */
export const CHAT_SENDER = { BOT: "bot", USER: "user", AGENT: "agent" } as const;

export type ChatSender = (typeof CHAT_SENDER)[keyof typeof CHAT_SENDER];

export const CHAT_EVENT = {
  TRANSFER_NOTICE: "transfer_notice",
  MENU: "menu",
  TEXT: "text",
  CASH_OUT: "cash_out",
  REJECTED: "rejected",
  CARD_BLOCKED: "card_blocked",
  WALLET_LINK: "wallet_link",
  WALLET_OPENED: "wallet_opened",
  ASK_SAVE_AMOUNT: "ask_save_amount",
  SAVED: "saved",
  BALANCE: "balance",
  NO_WALLET: "no_wallet",
  STRATEGY_INFO: "strategy_info",
  STRATEGY_OPTIONS: "strategy_options",
  STRATEGY_CONFIRM_OUTSIDE: "strategy_confirm_outside",
  STRATEGY_CODE_SENT: "strategy_code_sent",
  STRATEGY_CODE_INVALID: "strategy_code_invalid",
  STRATEGY_CHANGED: "strategy_changed",
  STRATEGY_CHANGE_CANCELLED: "strategy_change_cancelled",
  STRATEGY_SAME: "strategy_same",
  CONTRIBUTOR_INVITED: "contributor_invited",
  CONTRIBUTOR_ALREADY: "contributor_already",
  CONTRIBUTOR_NO_CANDIDATE: "contributor_no_candidate",
  CONTRIBUTOR_CONFIRM: "contributor_confirm",
  CONTRIBUTOR_CODE_INVALID: "contributor_code_invalid",
  CONTRIBUTOR_ACCEPTED: "contributor_accepted",
  CONTRIBUTOR_DECLINED: "contributor_declined",
  CONTRIBUTOR_DEPOSIT: "contributor_deposit",
  HUMAN_REQUESTED: "human_requested",
  AGENT_JOINED: "agent_joined",
  CASH_OUT_BLOCKED: "cash_out_blocked",
  /** F6 step 2: asks how she wants to pay. */
  PAYMENT_DETAILS: "payment_details",
  PAYMENT_REFERENCE: "payment_reference",
  CONTRIBUTION_RECEIVED: "contribution_received",
  NOT_UNDERSTOOD: "not_understood",
} as const;

interface EventBase {
  readonly id: string;
  /** ISO-8601 timestamp. */
  readonly at: string;
  readonly from: ChatSender;
}

/** Chat messages are stored as facts; the interface turns them into words. */
export type ChatEvent = EventBase &
  (
    | {
        readonly type: typeof CHAT_EVENT.TRANSFER_NOTICE;
        /** Null when the sender's account was saved before the name existed. */
        readonly senderName: string | null;
        readonly amount: Money;
        readonly payoutMethod: PayoutMethod;
      }
    | { readonly type: typeof CHAT_EVENT.MENU }
    | { readonly type: typeof CHAT_EVENT.TEXT; readonly text: string }
    | { readonly type: typeof CHAT_EVENT.CASH_OUT; readonly amount: Money; readonly place: string }
    | { readonly type: typeof CHAT_EVENT.REJECTED; readonly reason: ReceiverErrorReason }
    | { readonly type: typeof CHAT_EVENT.CARD_BLOCKED }
    | { readonly type: typeof CHAT_EVENT.WALLET_LINK; readonly path: string }
    | { readonly type: typeof CHAT_EVENT.WALLET_OPENED; readonly strategyId: StrategyId }
    | { readonly type: typeof CHAT_EVENT.ASK_SAVE_AMOUNT; readonly available: Money }
    | { readonly type: typeof CHAT_EVENT.SAVED; readonly quote: ExchangeQuote; readonly allocation: PocketAllocation }
    | {
        readonly type: typeof CHAT_EVENT.BALANCE;
        readonly total: Money;
        readonly emergency: Money;
        readonly longTerm: Money;
        /** Total at the reference rate (RF-14). */
        readonly inPesos: Money;
      }
    | { readonly type: typeof CHAT_EVENT.NO_WALLET }
    | { readonly type: typeof CHAT_EVENT.STRATEGY_INFO; readonly strategyId: StrategyId | null }
    /** F7 steps 1-2 (RN-10, RF-15, RN-13): her strategy, her profile and the three options with their results. */
    | {
        readonly type: typeof CHAT_EVENT.STRATEGY_OPTIONS;
        readonly currentId: StrategyId;
        readonly riskLevel: RiskLevel;
        readonly profileStrategyId: StrategyId;
        readonly options: readonly { readonly strategyId: StrategyId; readonly results: StrategySummary }[];
      }
    /** F7 step 4 (RN-11): she must answer "si" to choose outside her profile on her own decision. */
    | {
        readonly type: typeof CHAT_EVENT.STRATEGY_CONFIRM_OUTSIDE;
        readonly to: StrategyId;
        readonly profileStrategyId: StrategyId;
      }
    /** F7 step 5 (RN-18): the code goes by SMS; the demo shows it because nothing is really sent. */
    | { readonly type: typeof CHAT_EVENT.STRATEGY_CODE_SENT; readonly to: StrategyId; readonly demoCode: string | null }
    | { readonly type: typeof CHAT_EVENT.STRATEGY_CODE_INVALID }
    | { readonly type: typeof CHAT_EVENT.STRATEGY_CHANGED; readonly change: StrategyChange }
    | { readonly type: typeof CHAT_EVENT.STRATEGY_CHANGE_CANCELLED }
    | { readonly type: typeof CHAT_EVENT.STRATEGY_SAME; readonly strategyId: StrategyId }
    /** F10 step 1 (RF-24): the invitation went to the family member who sends her money. */
    | { readonly type: typeof CHAT_EVENT.CONTRIBUTOR_INVITED; readonly name: string }
    | { readonly type: typeof CHAT_EVENT.CONTRIBUTOR_ALREADY; readonly name: string }
    | { readonly type: typeof CHAT_EVENT.CONTRIBUTOR_NO_CANDIDATE }
    /** F10 step 3 (RN-18): he declared the relationship; she confirms with the code sent by SMS. */
    | {
        readonly type: typeof CHAT_EVENT.CONTRIBUTOR_CONFIRM;
        readonly phone: string;
        readonly name: string;
        readonly relationship: Relationship;
        readonly demoCode: string | null;
      }
    | { readonly type: typeof CHAT_EVENT.CONTRIBUTOR_CODE_INVALID }
    | { readonly type: typeof CHAT_EVENT.CONTRIBUTOR_ACCEPTED; readonly name: string }
    | { readonly type: typeof CHAT_EVENT.CONTRIBUTOR_DECLINED; readonly name: string }
    /** F10 step 4: a contributor deposited; the money is hers (RN-05). */
    | {
        readonly type: typeof CHAT_EVENT.CONTRIBUTOR_DEPOSIT;
        readonly name: string;
        readonly amount: Money;
        readonly allocation: PocketAllocation;
        readonly total: Money;
      }
    | { readonly type: typeof CHAT_EVENT.HUMAN_REQUESTED }
    | { readonly type: typeof CHAT_EVENT.AGENT_JOINED; readonly agentName: string }
    /** F11 step 4 (RN-20): someone tried to cash out without her card and PIN; nothing was paid. */
    | { readonly type: typeof CHAT_EVENT.CASH_OUT_BLOCKED; readonly amount: Money; readonly place: string }
    | { readonly type: typeof CHAT_EVENT.PAYMENT_DETAILS }
    | {
        readonly type: typeof CHAT_EVENT.PAYMENT_REFERENCE;
        readonly method: PaymentMethod;
        /** OXXO code or personal CLABE. */
        readonly reference: string;
        /** RN-09: charged by the store or bank, not by Alcancía. */
        readonly thirdPartyFee: Money;
      }
    | {
        readonly type: typeof CHAT_EVENT.CONTRIBUTION_RECEIVED;
        readonly quote: DepositQuote;
        readonly allocation: PocketAllocation;
        /** Her new wallet balance (RF-21). */
        readonly total: Money;
      }
    | { readonly type: typeof CHAT_EVENT.NOT_UNDERSTOOD }
  );

type DistributiveOmit<T, K extends PropertyKey> = T extends unknown ? Omit<T, K> : never;

type ChatEventPayload = DistributiveOmit<ChatEvent, keyof EventBase>;

export const PENDING_QUESTION = {
  SAVE_AMOUNT: "save_amount",
  PAYMENT_METHOD: "payment_method",
  STRATEGY_CHOICE: "strategy_choice",
  STRATEGY_CONFIRMATION: "strategy_confirmation",
  STRATEGY_CODE: "strategy_code",
  CONTRIBUTOR_CODE: "contributor_code",
} as const;

export type PendingQuestion = (typeof PENDING_QUESTION)[keyof typeof PENDING_QUESTION];

export interface ReceiverState {
  readonly receiver: Receiver;
  readonly conversation: readonly ChatEvent[];
  /** What the bot asked and is waiting for. */
  readonly pending: PendingQuestion | null;
}

export interface ReceiverRepository {
  load(phone: string): Promise<ReceiverState | null>;
  save(state: ReceiverState): Promise<void>;
  clear(): Promise<void>;
}

export interface WhatsAppDeps {
  readonly accounts: AccountRepository;
  readonly receivers: ReceiverRepository;
  readonly pricing: PricingPort;
  readonly payments: PaymentGatewayPort;
  readonly otp: OtpPort;
  readonly strategyResults: StrategyResultsPort;
  readonly clock: Clock;
  readonly ids: IdGenerator;
}

export class UnknownReceiverError extends Error {
  constructor(phone: string) {
    super(`No conversation with ${phone}`);
    this.name = "UnknownReceiverError";
  }
}

/** Writing to her chat only needs the time and new ids. */
export type ChatWriterDeps = Pick<WhatsAppDeps, "clock" | "ids">;

function append(
  deps: ChatWriterDeps,
  state: ReceiverState,
  from: ChatSender,
  ...payloads: ChatEventPayload[]
): ReceiverState {
  const at = deps.clock.now().toISOString();
  const events = payloads.map((payload) => ({ ...payload, id: deps.ids.next(), at, from }) as ChatEvent);
  return { ...state, conversation: [...state.conversation, ...events] };
}

const bot = (deps: ChatWriterDeps, state: ReceiverState, ...payloads: ChatEventPayload[]) =>
  append(deps, state, CHAT_SENDER.BOT, ...payloads);

/** Lets other use cases, such as a contributor's deposit, write to her verified chat. */
export const botReply = bot;

async function requireState(deps: WhatsAppDeps, phone: string): Promise<ReceiverState> {
  const state = await deps.receivers.load(phone);
  if (!state) {
    throw new UnknownReceiverError(phone);
  }
  return state;
}

/** The demo shows the family member of the latest transfer, or the first one registered. */
function pickRecipient(recipients: readonly Recipient[], latestRecipientId: string | undefined): Recipient | null {
  return recipients.find((recipient) => recipient.id === latestRecipientId) ?? recipients[0] ?? null;
}

/** F3 step 1 (RF-18): delivers the notices of the transfers she has not seen yet. */
export async function openConversation(deps: WhatsAppDeps): Promise<ReceiverState | null> {
  const sender = await deps.accounts.load();
  if (!sender) return null;

  const latest = sender.remittances[sender.remittances.length - 1];
  const recipient = pickRecipient(sender.recipients, latest?.recipientId);
  if (!recipient) return null;

  let state: ReceiverState = (await deps.receivers.load(recipient.phone)) ?? {
    receiver: createReceiver({ phone: recipient.phone, name: recipient.name }),
    conversation: [],
    pending: null,
  };

  const unseen = sender.remittances.filter(
    (remittance) =>
      remittance.recipientId === recipient.id && !state.receiver.receivedRemittanceIds.includes(remittance.id),
  );
  for (const remittance of unseen) {
    state = bot(
      deps,
      { ...state, receiver: receiveRemittance(state.receiver, remittance) },
      {
        type: CHAT_EVENT.TRANSFER_NOTICE,
        senderName: sender.identity.holderName || null,
        amount: remittance.quote.exchange.target,
        payoutMethod: remittance.payoutMethod,
      },
    );
  }
  if (unseen.length > 0) {
    state = bot(deps, state, { type: CHAT_EVENT.MENU });
  }

  await deps.receivers.save(state);
  return state;
}

function rejection(error: unknown): ChatEventPayload {
  if (error instanceof ReceiverOperationError) {
    return { type: CHAT_EVENT.REJECTED, reason: error.reason };
  }
  throw error;
}

/** Parses "100", "1,845" or "250.50" pesos. */
function parsePesos(text: string): Money | null {
  const normalized = text.replace(/[$,\s]|mxn|pesos/gi, "");
  if (!/^\d+(\.\d{1,2})?$/.test(normalized)) return null;
  const [whole, fraction = ""] = normalized.split(".");
  return mxn(Number(whole) * 100 + Number(fraction.padEnd(2, "0")));
}

async function answerSaveAmount(deps: WhatsAppDeps, state: ReceiverState, text: string): Promise<ReceiverState> {
  const answered = { ...state, pending: null };
  const amount = parsePesos(text);
  if (!amount) {
    return bot(deps, answered, { type: CHAT_EVENT.NOT_UNDERSTOOD });
  }
  const rates = await deps.pricing.contributionRates();
  try {
    const quote = quoteMxnToUsd(amount, rates.appliedRate, rates.referenceRate);
    const before = state.receiver.wallet?.ledger.length ?? 0;
    const receiver = saveFromCard(state.receiver, {
      quote,
      nextId: () => deps.ids.next(),
      at: deps.clock.now().toISOString(),
    });
    const entries = receiver.wallet?.ledger.slice(before) ?? [];
    const allocation = {
      emergency: pocketBalance(entries, POCKET.EMERGENCY),
      longTerm: pocketBalance(entries, POCKET.LONG_TERM),
    };
    return bot(deps, { ...answered, receiver }, { type: CHAT_EVENT.SAVED, quote, allocation });
  } catch (error) {
    return bot(deps, answered, rejection(error));
  }
}

async function answerMenuOption(deps: WhatsAppDeps, state: ReceiverState, option: string): Promise<ReceiverState> {
  const { wallet } = state.receiver;
  switch (option) {
    case "1":
      if (!wallet) {
        return bot(deps, state, { type: CHAT_EVENT.WALLET_LINK, path: WALLET_LINK_PATH });
      }
      return bot(
        deps,
        { ...state, pending: PENDING_QUESTION.SAVE_AMOUNT },
        { type: CHAT_EVENT.ASK_SAVE_AMOUNT, available: state.receiver.cardBalance },
      );
    case "2": {
      if (!wallet) {
        return bot(deps, state, { type: CHAT_EVENT.NO_WALLET });
      }
      const total = totalBalance(wallet.ledger);
      const { referenceRate } = await deps.pricing.contributionRates();
      return bot(deps, state, {
        type: CHAT_EVENT.BALANCE,
        total,
        emergency: pocketBalance(wallet.ledger, POCKET.EMERGENCY),
        longTerm: pocketBalance(wallet.ledger, POCKET.LONG_TERM),
        inPesos: mxn(Math.round(total.cents * referenceRate)),
      });
    }
    case "3":
      if (!wallet) {
        return bot(deps, state, { type: CHAT_EVENT.STRATEGY_INFO, strategyId: null });
      }
      return bot(
        deps,
        { ...state, pending: PENDING_QUESTION.STRATEGY_CHOICE },
        {
          type: CHAT_EVENT.STRATEGY_OPTIONS,
          currentId: wallet.strategyId,
          riskLevel: wallet.riskProfile.level,
          profileStrategyId: profileStrategyId(wallet),
          options: STRATEGIES.map((strategy) => ({
            strategyId: strategy.id,
            results: deps.strategyResults.summary(strategy.id),
          })),
        },
      );
    case "4":
      return append(deps, bot(deps, state, { type: CHAT_EVENT.HUMAN_REQUESTED }), CHAT_SENDER.AGENT, {
        type: CHAT_EVENT.AGENT_JOINED,
        agentName: DEMO_AGENT,
      });
    case "5":
      if (!wallet) {
        return bot(deps, state, { type: CHAT_EVENT.NO_WALLET });
      }
      return bot(deps, { ...state, pending: PENDING_QUESTION.PAYMENT_METHOD }, { type: CHAT_EVENT.PAYMENT_DETAILS });
    default:
      // RN-17: nothing else is offered, withdrawals included.
      return bot(deps, state, { type: CHAT_EVENT.NOT_UNDERSTOOD }, { type: CHAT_EVENT.MENU });
  }
}

/** F6 step 2: "1" or "efectivo/OXXO" for cash, "2" or "transferencia" for a bank transfer. */
function parsePaymentMethod(text: string): PaymentMethod | null {
  if (/^1$|oxxo|efectivo/i.test(text)) return PAYMENT_METHOD.OXXO_CASH;
  if (/^2$|transfer|banco|clabe/i.test(text)) return PAYMENT_METHOD.TRANSFER;
  return null;
}

/** F6 step 3: her OXXO code or personal CLABE, with the third-party fee (RN-09). */
async function answerPaymentMethod(
  deps: WhatsAppDeps,
  state: ReceiverState,
  method: PaymentMethod,
): Promise<ReceiverState> {
  const { wallet } = state.receiver;
  if (!wallet) {
    return bot(deps, state, { type: CHAT_EVENT.NO_WALLET });
  }
  const [instructions, thirdPartyFee] = await Promise.all([
    deps.payments.instructions(method, wallet.id),
    deps.payments.fee(method),
  ]);
  return bot(deps, state, {
    type: CHAT_EVENT.PAYMENT_REFERENCE,
    method,
    reference: instructions.reference ?? "",
    thirdPartyFee,
  });
}

/** F7 step 3: "1" to "3" in the order shown, or the strategy's name. */
function parseStrategy(text: string): StrategyId | null {
  const byNumber = /^[1-9]$/.test(text) ? STRATEGIES[Number(text) - 1] : undefined;
  const byName = STRATEGIES.find((strategy) => strategy.name.toLowerCase() === text.toLowerCase());
  return (byNumber ?? byName)?.id ?? null;
}

/** RN-11: only an explicit yes counts as her own decision. */
const isExpressYes = (text: string) => /^s[i\u00ed]$/i.test(text);

/** The strategy she is changing to, as the bot last asked about it. */
function strategyInProgress(state: ReceiverState): StrategyId | null {
  for (let i = state.conversation.length - 1; i >= 0; i--) {
    const event = state.conversation[i];
    if (event.type === CHAT_EVENT.STRATEGY_CONFIRM_OUTSIDE || event.type === CHAT_EVENT.STRATEGY_CODE_SENT) {
      return event.to;
    }
  }
  return null;
}

async function sendStrategyCode(deps: WhatsAppDeps, state: ReceiverState, to: StrategyId): Promise<ReceiverState> {
  const challenge = await deps.otp.send(state.receiver.phone);
  return bot(
    deps,
    { ...state, pending: PENDING_QUESTION.STRATEGY_CODE },
    { type: CHAT_EVENT.STRATEGY_CODE_SENT, to, demoCode: challenge.demoCode },
  );
}

/**
 * F7 by WhatsApp (RN-11, RN-18, RNF-07): choose, confirm outside the profile with "si", then the SMS code.
 * Returns null when her reply is not part of a strategy change, so it is answered as the menu.
 */
async function answerStrategyStep(
  deps: WhatsAppDeps,
  state: ReceiverState,
  text: string,
): Promise<ReceiverState | null> {
  const { wallet } = state.receiver;
  const answered = { ...state, pending: null };
  if (!wallet) return null;

  if (state.pending === PENDING_QUESTION.STRATEGY_CHOICE) {
    const to = parseStrategy(text);
    if (!to) return null;
    if (to === wallet.strategyId) {
      return bot(deps, answered, { type: CHAT_EVENT.STRATEGY_SAME, strategyId: to });
    }
    const profileStrategy = profileStrategyId(wallet);
    if (to !== profileStrategy) {
      return bot(
        deps,
        { ...state, pending: PENDING_QUESTION.STRATEGY_CONFIRMATION },
        { type: CHAT_EVENT.STRATEGY_CONFIRM_OUTSIDE, to, profileStrategyId: profileStrategy },
      );
    }
    return sendStrategyCode(deps, answered, to);
  }

  const to = strategyInProgress(state);
  if (state.pending === PENDING_QUESTION.STRATEGY_CONFIRMATION) {
    if (!to || !isExpressYes(text)) {
      return bot(deps, answered, { type: CHAT_EVENT.STRATEGY_CHANGE_CANCELLED });
    }
    return sendStrategyCode(deps, answered, to);
  }

  if (state.pending === PENDING_QUESTION.STRATEGY_CODE) {
    if (!to || text === "0") {
      return bot(deps, answered, { type: CHAT_EVENT.STRATEGY_CHANGE_CANCELLED });
    }
    if (!(await deps.otp.verify(state.receiver.phone, text))) {
      return bot(deps, state, { type: CHAT_EVENT.STRATEGY_CODE_INVALID });
    }
    // Outside her profile the express "si" was required before the code was sent.
    const updated = changeStrategy(wallet, {
      id: deps.ids.next(),
      to,
      outsideProfileConfirmed: true,
      channel: DECISION_CHANNEL.WHATSAPP,
      now: deps.clock.now(),
    });
    const change = updated.strategyChanges[updated.strategyChanges.length - 1];
    return bot(
      deps,
      { ...answered, receiver: { ...state.receiver, wallet: updated } },
      { type: CHAT_EVENT.STRATEGY_CHANGED, change },
    );
  }
  return null;
}

/** F10 step 1 (RF-24): "INVITAR" invites the family member who sends her money. */
async function answerInvite(deps: WhatsAppDeps, state: ReceiverState): Promise<ReceiverState> {
  if (!state.receiver.wallet) {
    return bot(deps, state, { type: CHAT_EVENT.NO_WALLET });
  }
  const sender = await deps.accounts.load();
  const isHerSender = sender?.recipients.some((recipient) => recipient.phone === state.receiver.phone) ?? false;
  if (!sender || !isHerSender) {
    return bot(deps, state, { type: CHAT_EVENT.CONTRIBUTOR_NO_CANDIDATE });
  }
  const name = sender.identity.holderName || "Tu familiar";
  try {
    const receiver = inviteContributor(state.receiver, {
      phone: sender.phone,
      name,
      at: deps.clock.now().toISOString(),
    });
    return bot(deps, { ...state, receiver }, { type: CHAT_EVENT.CONTRIBUTOR_INVITED, name });
  } catch (error) {
    if (error instanceof ContributorError && error.reason === CONTRIBUTOR_ERROR.ALREADY_ACCEPTED) {
      return bot(deps, state, { type: CHAT_EVENT.CONTRIBUTOR_ALREADY, name });
    }
    throw error;
  }
}

/** The contributor she is being asked to confirm, as the bot last asked. */
function contributorInConfirmation(state: ReceiverState): string | null {
  for (let i = state.conversation.length - 1; i >= 0; i--) {
    const event = state.conversation[i];
    if (event.type === CHAT_EVENT.CONTRIBUTOR_CONFIRM) return event.phone;
  }
  return null;
}

/** F10 step 3 (RN-18): her code accepts the contributor; "0" turns him down. */
async function answerContributorCode(
  deps: WhatsAppDeps,
  state: ReceiverState,
  text: string,
): Promise<ReceiverState | null> {
  if (state.pending !== PENDING_QUESTION.CONTRIBUTOR_CODE) return null;
  const phone = contributorInConfirmation(state);
  const contributor = phone ? findContributor(state.receiver, phone) : null;
  const answered = { ...state, pending: null };
  if (!contributor || contributor.status !== CONTRIBUTOR_STATUS.DECLARED) return null;

  if (text === "0") {
    const receiver = declineContributor(state.receiver, contributor.phone);
    return bot(deps, { ...answered, receiver }, { type: CHAT_EVENT.CONTRIBUTOR_DECLINED, name: contributor.name });
  }
  if (!(await deps.otp.verify(state.receiver.phone, text))) {
    return bot(deps, state, { type: CHAT_EVENT.CONTRIBUTOR_CODE_INVALID });
  }
  const receiver = acceptContributor(state.receiver, contributor.phone, deps.clock.now().toISOString());
  return bot(deps, { ...answered, receiver }, { type: CHAT_EVENT.CONTRIBUTOR_ACCEPTED, name: contributor.name });
}

/** RF-19: her reply, a menu option or the amount the bot asked for. */
export async function sendReply(deps: WhatsAppDeps, phone: string, text: string): Promise<ReceiverState> {
  const trimmed = text.trim();
  const state = append(deps, await requireState(deps, phone), CHAT_SENDER.USER, {
    type: CHAT_EVENT.TEXT,
    text: trimmed,
  });

  const isMenuOption = /^[1-5]$/.test(trimmed);
  const isOpenWallet = /abrir mi cartera/i.test(trimmed);
  let next: ReceiverState;
  const paymentMethod = state.pending === PENDING_QUESTION.PAYMENT_METHOD ? parsePaymentMethod(trimmed) : null;
  const strategyStep = await answerStrategyStep(deps, state, trimmed);
  const contributorStep = await answerContributorCode(deps, state, trimmed);
  if (/^invitar$/i.test(trimmed)) {
    next = await answerInvite(deps, { ...state, pending: null });
  } else if (contributorStep) {
    next = contributorStep;
  } else if (strategyStep) {
    next = strategyStep;
  } else if (state.pending === PENDING_QUESTION.SAVE_AMOUNT && !isMenuOption) {
    next = await answerSaveAmount(deps, state, trimmed);
  } else if (paymentMethod) {
    next = await answerPaymentMethod(deps, { ...state, pending: null }, paymentMethod);
  } else if (isOpenWallet) {
    next = await answerMenuOption(deps, { ...state, pending: null }, "1");
  } else {
    next = await answerMenuOption(deps, { ...state, pending: null }, trimmed);
  }

  await deps.receivers.save(next);
  return next;
}

export interface StoreCashOutInput {
  readonly amount: Money;
  readonly place: string;
  /** What was shown at the counter (RN-20). */
  readonly credential: StoreCredential;
}

/** F3 steps 2–4: the store terminal debits her card and WhatsApp confirms it (RF-21). */
export async function cashOutAtStore(
  deps: WhatsAppDeps,
  phone: string,
  input: StoreCashOutInput,
): Promise<ReceiverState> {
  const state = await requireState(deps, phone);
  let next: ReceiverState;
  try {
    const receiver = cashOut(
      state.receiver,
      { id: deps.ids.next(), amount: input.amount, place: input.place, at: deps.clock.now().toISOString() },
      input.credential,
    );
    next = bot(deps, { ...state, receiver }, { type: CHAT_EVENT.CASH_OUT, amount: input.amount, place: input.place });
  } catch (error) {
    const blocked =
      error instanceof ReceiverOperationError && error.reason === RECEIVER_ERROR.MISSING_STORE_CREDENTIALS;
    next = bot(
      deps,
      state,
      blocked ? { type: CHAT_EVENT.CASH_OUT_BLOCKED, amount: input.amount, place: input.place } : rejection(error),
    );
  }
  await deps.receivers.save(next);
  return next;
}

/** RF-21 CA2: "¿No fuiste tú?" blocks her card at once. */
export async function reportNotMe(deps: WhatsAppDeps, phone: string): Promise<ReceiverState> {
  const state = await requireState(deps, phone);
  const next = bot(deps, { ...state, receiver: blockCard(state.receiver) }, { type: CHAT_EVENT.CARD_BLOCKED });
  await deps.receivers.save(next);
  return next;
}

export interface ReferencePaymentInput {
  readonly method: PaymentMethod;
  /** Pesos she pays at the store or transfers, before the third-party fee. */
  readonly amount: Money;
}

/** F6 step 4 (RF-21): the store or bank reports her payment; WhatsApp confirms it with her new balance. */
export async function payWithReference(
  deps: WhatsAppDeps,
  phone: string,
  input: ReferencePaymentInput,
): Promise<ReceiverState> {
  const state = await requireState(deps, phone);
  let next: ReceiverState;
  try {
    const [rates, thirdPartyFee] = await Promise.all([
      deps.pricing.contributionRates(),
      deps.payments.fee(input.method),
    ]);
    const quote = quoteDeposit({ amount: input.amount, method: input.method, thirdPartyFee, ...rates });
    const { wallet } = state.receiver;
    if (!wallet) throw new ReceiverOperationError(RECEIVER_ERROR.NO_WALLET);
    const allocation = previewContribution(wallet, quote.exchange.target);
    const receiver = depositToWallet(state.receiver, {
      quote,
      nextId: () => deps.ids.next(),
      at: deps.clock.now().toISOString(),
    });
    next = bot(
      deps,
      { ...state, receiver },
      {
        type: CHAT_EVENT.CONTRIBUTION_RECEIVED,
        quote,
        allocation,
        total: totalBalance(receiver.wallet?.ledger ?? []),
      },
    );
  } catch (error) {
    const reason = error instanceof BelowMinimumContributionError ? RECEIVER_ERROR.DEPOSIT_BELOW_MINIMUM : null;
    next = bot(deps, state, reason ? { type: CHAT_EVENT.REJECTED, reason } : rejection(error));
  }
  await deps.receivers.save(next);
  return next;
}

export interface WalletOpeningInput {
  readonly identity: VerifiedIdentity;
  readonly riskAnswers: RiskAnswers;
  /** RN-01: express authorization to take from her card only what she asks to save. */
  readonly authorizationConsent: boolean;
}

export async function loadReceiver(deps: WhatsAppDeps, phone: string): Promise<ReceiverState | null> {
  return deps.receivers.load(phone);
}

/** F4 steps 3–7 (RF-20): opened from the secure link, confirmed back in WhatsApp. */
export async function openWalletFromLink(
  deps: WhatsAppDeps,
  phone: string,
  input: WalletOpeningInput,
): Promise<ReceiverState> {
  const state = await requireState(deps, phone);
  const now = deps.clock.now().toISOString();
  const wallet = openAccount({
    id: deps.ids.next(),
    phone,
    identity: input.identity,
    riskProfile: scoreRiskProfile(input.riskAnswers),
    scheduledSaving: null,
    recipients: [],
    createdAt: now,
  });
  const receiver = openReceiverWallet(state.receiver, {
    wallet,
    authorization: { expressConsent: input.authorizationConsent, chargeAccount: SAVING_CARD, authorizedAt: now },
  });
  const next = bot(
    deps,
    { ...state, receiver },
    { type: CHAT_EVENT.WALLET_OPENED, strategyId: wallet.strategyId },
    {
      type: CHAT_EVENT.MENU,
    },
  );
  await deps.receivers.save(next);
  return next;
}
