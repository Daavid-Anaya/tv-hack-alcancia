import { describe, expect, it } from "vitest";
import { openAccount } from "./account";
import { IDENTITY_DOCUMENT } from "./identity";
import { mxn, usd } from "./money";
import { PAYOUT_METHOD } from "./recipient";
import {
  InvalidRemittanceError,
  REMITTANCE_STATUS,
  UnknownRecipientError,
  quoteRemittance,
  sendToRecipient,
} from "./remittance";
import { RISK_LEVEL } from "./strategy";

const at = "2026-11-13T12:00:00.000Z";

const pricing = { sendFee: usd(299), appliedRate: 17.95, referenceRate: 18.2 };

const mary = { id: "r1", name: "María López", phone: "+522221234567", payoutMethod: PAYOUT_METHOD.SPIN_OXXO };

const account = openAccount({
  id: "a1",
  phone: "+12135550199",
  identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "Juan Pérez", verifiedAt: at },
  riskProfile: { score: 6, level: RISK_LEVEL.LOW },
  scheduledSaving: null,
  recipients: [mary],
  createdAt: at,
});

describe("remittance quote (RF-05, RN-08, RN-21)", () => {
  it("adds the fee on top and converts the amount sent at the applied rate", () => {
    const quote = quoteRemittance(usd(20_000), pricing);

    expect(quote.sent).toEqual(usd(20_000));
    expect(quote.fee).toEqual(usd(299));
    expect(quote.totalCharged).toEqual(usd(20_299));
    expect(quote.exchange.target).toEqual(mxn(359_000));
    expect(quote.exchange.margin).toEqual(mxn(5_000));
    expect(quote.exchange.appliedRate).toBe(17.95);
    expect(quote.exchange.referenceRate).toBe(18.2);
  });

  it("rejects zero or peso amounts", () => {
    expect(() => quoteRemittance(usd(0), pricing)).toThrow(InvalidRemittanceError);
    expect(() => quoteRemittance(mxn(10_000), pricing)).toThrow();
  });
});

describe("send to a family member (RF-06, RF-07)", () => {
  it("records one transfer to one recipient, available to cash out", () => {
    const quote = quoteRemittance(usd(20_000), pricing);

    const updated = sendToRecipient(account, {
      id: "t1",
      recipientId: "r1",
      payoutMethod: PAYOUT_METHOD.FINABIEN,
      quote,
      sentAt: at,
    });

    expect(updated.remittances).toEqual([
      {
        id: "t1",
        recipientId: "r1",
        recipientName: "María López",
        payoutMethod: PAYOUT_METHOD.FINABIEN,
        quote,
        status: REMITTANCE_STATUS.AVAILABLE,
        sentAt: at,
      },
    ]);
    expect(updated.ledger).toEqual([]);
    expect(account.remittances).toEqual([]);
  });

  it("only sends to a recipient of the account", () => {
    const quote = quoteRemittance(usd(20_000), pricing);

    expect(() =>
      sendToRecipient(account, { id: "t1", recipientId: "nobody", payoutMethod: PAYOUT_METHOD.SPIN_OXXO, quote, sentAt: at }),
    ).toThrow(UnknownRecipientError);
  });
});
