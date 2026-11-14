import { recordContribution, type Account } from "./account";
import { meetsMinimumContribution } from "./contribution";
import type { Contributor } from "./contributor";
import type { DepositQuote } from "./deposit";
import type { ExchangeQuote } from "./exchange";
import { CURRENCY, addMoney, assertCurrency, mxn, subtractMoney, type Money } from "./money";
import type { Remittance } from "./remittance";
import type { ChargeAuthorization } from "./scheduled-saving";

/** A family member in Mexico who receives transfers on her Spin card (F3) and may open her own wallet (F4). */
export interface Receiver {
  readonly phone: string;
  readonly name: string;
  /** Pesos available on her card. */
  readonly cardBalance: Money;
  readonly cardBlocked: boolean;
  readonly receivedRemittanceIds: readonly string[];
  readonly cashOuts: readonly CashOut[];
  /** Her own wallet; RN-05: only she owns it. */
  readonly wallet: Account | null;
  /** RN-01: lets Alcancía take from her card only the amounts she asks to save. */
  readonly savingAuthorization: ChargeAuthorization | null;
  /** RF-24: family members she invited or accepted to deposit into her wallet (RN-05). */
  readonly contributors: readonly Contributor[];
}

export interface CashOut {
  readonly id: string;
  readonly amount: Money;
  readonly place: string;
  /** ISO-8601 timestamp. */
  readonly at: string;
}

export const RECEIVER_ERROR = {
  INVALID_AMOUNT: "invalid_amount",
  INSUFFICIENT_BALANCE: "insufficient_balance",
  CARD_BLOCKED: "card_blocked",
  NO_WALLET: "no_wallet",
  MISSING_AUTHORIZATION: "missing_authorization",
  BELOW_MINIMUM: "below_minimum",
  /** F6: a payment with her code or CLABE below the minimum is not accepted. */
  DEPOSIT_BELOW_MINIMUM: "deposit_below_minimum",
  /** RN-20: the store asked for her card and PIN, or her code with her INE. */
  MISSING_STORE_CREDENTIALS: "missing_store_credentials",
} as const;

export type ReceiverErrorReason = (typeof RECEIVER_ERROR)[keyof typeof RECEIVER_ERROR];

export class ReceiverOperationError extends Error {
  constructor(readonly reason: ReceiverErrorReason) {
    super(`Receiver operation rejected: ${reason}`);
    this.name = "ReceiverOperationError";
  }
}

export function createReceiver(input: { readonly phone: string; readonly name: string }): Receiver {
  return {
    phone: input.phone,
    name: input.name,
    cardBalance: mxn(0),
    cardBlocked: false,
    receivedRemittanceIds: [],
    cashOuts: [],
    wallet: null,
    savingAuthorization: null,
    contributors: [],
  };
}

/** The pesos of a transfer land on her card; receiving the same transfer twice changes nothing. */
export function receiveRemittance(receiver: Receiver, remittance: Remittance): Receiver {
  if (receiver.receivedRemittanceIds.includes(remittance.id)) {
    return receiver;
  }
  return {
    ...receiver,
    cardBalance: addMoney(receiver.cardBalance, remittance.quote.exchange.target),
    receivedRemittanceIds: [...receiver.receivedRemittanceIds, remittance.id],
  };
}

function takeFromCard(receiver: Receiver, amount: Money): Money {
  assertCurrency(amount, CURRENCY.MXN);
  if (receiver.cardBlocked) {
    throw new ReceiverOperationError(RECEIVER_ERROR.CARD_BLOCKED);
  }
  if (amount.cents <= 0) {
    throw new ReceiverOperationError(RECEIVER_ERROR.INVALID_AMOUNT);
  }
  if (amount.cents > receiver.cardBalance.cents) {
    throw new ReceiverOperationError(RECEIVER_ERROR.INSUFFICIENT_BALANCE);
  }
  return subtractMoney(receiver.cardBalance, amount);
}

/** What is shown at the store counter to cash out. */
export const STORE_CREDENTIAL = {
  CARD_AND_PIN: "card_and_pin",
  CODE_AND_INE: "code_and_ine",
  /** F11: what a scammer could get by deceiving her; never enough. */
  CODE_ONLY: "code_only",
} as const;

export type StoreCredential = (typeof STORE_CREDENTIAL)[keyof typeof STORE_CREDENTIAL];

/** RN-20: her card and PIN, or her code with her INE. */
export function acceptsStoreCredential(credential: StoreCredential): boolean {
  return credential === STORE_CREDENTIAL.CARD_AND_PIN || credential === STORE_CREDENTIAL.CODE_AND_INE;
}

/** F3 steps 2–3: cash at the store, only with the holder's credentials (RN-20). */
export function cashOut(receiver: Receiver, cash: CashOut, credential: StoreCredential): Receiver {
  if (!acceptsStoreCredential(credential)) {
    throw new ReceiverOperationError(RECEIVER_ERROR.MISSING_STORE_CREDENTIALS);
  }
  const cardBalance = takeFromCard(receiver, cash.amount);
  return { ...receiver, cardBalance, cashOuts: [...receiver.cashOuts, cash] };
}

/** RF-21 CA2: "¿No fuiste tú?" blocks at once. */
export function blockCard(receiver: Receiver): Receiver {
  return { ...receiver, cardBlocked: true };
}

export interface OpenReceiverWalletInput {
  readonly wallet: Account;
  readonly authorization: ChargeAuthorization;
}

/** F4 steps 3–7: verified identity, risk profile and the card authorization. */
export function openReceiverWallet(receiver: Receiver, input: OpenReceiverWalletInput): Receiver {
  if (!input.authorization.expressConsent) {
    throw new ReceiverOperationError(RECEIVER_ERROR.MISSING_AUTHORIZATION);
  }
  return { ...receiver, wallet: input.wallet, savingAuthorization: input.authorization };
}

export interface SaveFromCardInput {
  /** Conversion of the pesos she asked to save (RN-06, RN-08). */
  readonly quote: ExchangeQuote;
  readonly nextId: () => string;
  /** ISO-8601 timestamp. */
  readonly at: string;
}

/** "1 · Guardar": pesos from her own card into her own wallet (RN-05), never from a third party. */
export function saveFromCard(receiver: Receiver, input: SaveFromCardInput): Receiver {
  if (!receiver.wallet) {
    throw new ReceiverOperationError(RECEIVER_ERROR.NO_WALLET);
  }
  if (!receiver.savingAuthorization?.expressConsent) {
    throw new ReceiverOperationError(RECEIVER_ERROR.MISSING_AUTHORIZATION);
  }
  if (!meetsMinimumContribution(input.quote.source)) {
    throw new ReceiverOperationError(RECEIVER_ERROR.BELOW_MINIMUM);
  }
  const cardBalance = takeFromCard(receiver, input.quote.source);
  const wallet = recordContribution(receiver.wallet, {
    amount: input.quote.target,
    nextId: input.nextId,
    occurredAt: input.at,
  });
  return { ...receiver, cardBalance, wallet };
}

export interface DepositToWalletInput {
  /** What she paid at the store or from her bank, with its conversion (RN-06, RN-09). */
  readonly quote: DepositQuote;
  readonly nextId: () => string;
  /** ISO-8601 timestamp. */
  readonly at: string;
}

/** F6 step 4: a payment with her OXXO code or CLABE lands in her own wallet; her card is not touched. */
export function depositToWallet(receiver: Receiver, input: DepositToWalletInput): Receiver {
  if (!receiver.wallet) {
    throw new ReceiverOperationError(RECEIVER_ERROR.NO_WALLET);
  }
  const wallet = recordContribution(receiver.wallet, {
    amount: input.quote.exchange.target,
    nextId: input.nextId,
    occurredAt: input.at,
  });
  return { ...receiver, wallet };
}
