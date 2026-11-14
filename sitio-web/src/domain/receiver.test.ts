import { describe, expect, it } from "vitest";
import { openAccount } from "./account";
import { quoteMxnToUsd, quoteUsdToMxn } from "./exchange";
import { IDENTITY_DOCUMENT } from "./identity";
import { pocketBalance } from "./ledger";
import { mxn, usd } from "./money";
import { POCKET } from "./pocket";
import {
  RECEIVER_ERROR,
  ReceiverOperationError,
  STORE_CREDENTIAL,
  blockCard,
  cashOut,
  createReceiver,
  openReceiverWallet,
  receiveRemittance,
  saveFromCard,
  type Receiver,
} from "./receiver";
import { PAYOUT_METHOD } from "./recipient";
import { REMITTANCE_STATUS, type Remittance } from "./remittance";
import { RISK_LEVEL } from "./strategy";

const at = "2026-11-13T12:00:00.000Z";

const remittance: Remittance = {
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
};

const mary = () => receiveRemittance(createReceiver({ phone: "+522221234567", name: "María López" }), remittance);

const wallet = openAccount({
  id: "w1",
  phone: "+522221234567",
  identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "María López", verifiedAt: at },
  riskProfile: { score: 6, level: RISK_LEVEL.LOW },
  scheduledSaving: null,
  recipients: [],
  createdAt: at,
});

const authorization = { expressConsent: true, chargeAccount: "Tarjeta Spin", authorizedAt: at };

function expectReason(action: () => Receiver, reason: string) {
  try {
    action();
  } catch (error) {
    expect(error).toBeInstanceOf(ReceiverOperationError);
    expect((error as ReceiverOperationError).reason).toBe(reason);
    return;
  }
  throw new Error(`Expected ${reason}`);
}

describe("receiving a transfer (F3)", () => {
  it("credits the pesos received to her card once", () => {
    const received = mary();

    expect(received.cardBalance).toEqual(mxn(359_000));
    expect(receiveRemittance(received, remittance)).toBe(received);
  });
});

describe("cash out at the store (F3, RN-20)", () => {
  it("debits the card and records where and when", () => {
    const after = cashOut(
      mary(),
      { id: "c1", amount: mxn(100_000), place: "OXXO Centro", at },
      STORE_CREDENTIAL.CARD_AND_PIN,
    );

    expect(after.cardBalance).toEqual(mxn(259_000));
    expect(after.cashOuts).toEqual([{ id: "c1", amount: mxn(100_000), place: "OXXO Centro", at }]);
  });

  it("cannot take more than the balance, nothing, or from a blocked card", () => {
    expectReason(
      () => cashOut(mary(), { id: "c1", amount: mxn(400_000), place: "OXXO", at }, STORE_CREDENTIAL.CARD_AND_PIN),
      RECEIVER_ERROR.INSUFFICIENT_BALANCE,
    );
    expectReason(
      () => cashOut(mary(), { id: "c1", amount: mxn(0), place: "OXXO", at }, STORE_CREDENTIAL.CARD_AND_PIN),
      RECEIVER_ERROR.INVALID_AMOUNT,
    );
    expectReason(
      () =>
        cashOut(blockCard(mary()), { id: "c1", amount: mxn(100), place: "OXXO", at }, STORE_CREDENTIAL.CARD_AND_PIN),
      RECEIVER_ERROR.CARD_BLOCKED,
    );
  });

  it("asks for her card and PIN, or her code with her INE; the code alone is never enough", () => {
    const cash = { id: "c1", amount: mxn(100_000), place: "OXXO", at };

    expect(cashOut(mary(), cash, STORE_CREDENTIAL.CODE_AND_INE).cardBalance).toEqual(mxn(259_000));
    expectReason(() => cashOut(mary(), cash, STORE_CREDENTIAL.CODE_ONLY), RECEIVER_ERROR.MISSING_STORE_CREDENTIALS);
  });
});

describe("saving from her card (F4, RN-01, RN-02, RN-05)", () => {
  const nextId = () => {
    let n = 0;
    return () => `e${++n}`;
  };

  it("needs a wallet first", () => {
    expectReason(
      () => saveFromCard(mary(), { quote: quoteMxnToUsd(mxn(18_450), 18.45, 18.2), nextId: nextId(), at }),
      RECEIVER_ERROR.NO_WALLET,
    );
  });

  it("opening the wallet requires her express authorization", () => {
    expectReason(
      () => openReceiverWallet(mary(), { wallet, authorization: { ...authorization, expressConsent: false } }),
      RECEIVER_ERROR.MISSING_AUTHORIZATION,
    );
  });

  it("moves pesos from her card into her own wallet, split 30/70", () => {
    const opened = openReceiverWallet(mary(), { wallet, authorization });

    const saved = saveFromCard(opened, { quote: quoteMxnToUsd(mxn(184_500), 18.45, 18.2), nextId: nextId(), at });

    expect(saved.cardBalance).toEqual(mxn(174_500));
    expect(pocketBalance(saved.wallet?.ledger ?? [], POCKET.EMERGENCY)).toEqual(usd(3_000));
    expect(pocketBalance(saved.wallet?.ledger ?? [], POCKET.LONG_TERM)).toEqual(usd(7_000));
  });

  it("applies the $50 MXN minimum and the card balance", () => {
    const opened = openReceiverWallet(mary(), { wallet, authorization });

    expectReason(
      () => saveFromCard(opened, { quote: quoteMxnToUsd(mxn(4_999), 18.45, 18.2), nextId: nextId(), at }),
      RECEIVER_ERROR.BELOW_MINIMUM,
    );
    expectReason(
      () => saveFromCard(opened, { quote: quoteMxnToUsd(mxn(500_000), 18.45, 18.2), nextId: nextId(), at }),
      RECEIVER_ERROR.INSUFFICIENT_BALANCE,
    );
  });
});
