import { describe, expect, it } from "vitest";
import { openAccount } from "./account";
import {
  CONTRIBUTOR_ERROR,
  CONTRIBUTOR_STATUS,
  ContributorError,
  RELATIONSHIP,
  acceptContributor,
  declareRelationship,
  declineContributor,
  depositFromContributor,
  findContributor,
  inviteContributor,
} from "./contributor";
import { IDENTITY_DOCUMENT } from "./identity";
import { pocketBalance } from "./ledger";
import { mxn, usd } from "./money";
import { POCKET } from "./pocket";
import { createReceiver, openReceiverWallet, type Receiver } from "./receiver";
import { RISK_LEVEL } from "./strategy";

const at = "2026-11-14T12:00:00.000Z";
const JUAN = "+12135550199";

function maryWithWallet(): Receiver {
  const wallet = openAccount({
    id: "w1",
    phone: "+522221234567",
    identity: { documentType: IDENTITY_DOCUMENT.INE, holderName: "María López", verifiedAt: at },
    riskProfile: { score: 6, level: RISK_LEVEL.LOW },
    scheduledSaving: null,
    recipients: [],
    createdAt: at,
  });
  return openReceiverWallet(createReceiver({ phone: "+522221234567", name: "María López" }), {
    wallet,
    authorization: { expressConsent: true, chargeAccount: "Tarjeta Spin", authorizedAt: at },
  });
}

function expectReason(action: () => unknown, reason: string) {
  try {
    action();
  } catch (error) {
    expect(error).toBeInstanceOf(ContributorError);
    expect((error as ContributorError).reason).toBe(reason);
    return;
  }
  throw new Error(`Expected ${reason}`);
}

const invite = (receiver: Receiver) => inviteContributor(receiver, { phone: JUAN, name: "Juan Pérez", at });
const declare = (receiver: Receiver, identityVerified = true) =>
  declareRelationship(receiver, { phone: JUAN, relationship: RELATIONSHIP.CHILD, identityVerified, at });

describe("registering a contributor (F10, RF-24, RN-05)", () => {
  it("goes from invited to declared to accepted", () => {
    const invited = invite(maryWithWallet());
    expect(findContributor(invited, JUAN)).toEqual({
      phone: JUAN,
      name: "Juan Pérez",
      status: CONTRIBUTOR_STATUS.INVITED,
      relationship: null,
      invitedAt: at,
      declaredAt: null,
      acceptedAt: null,
    });

    const declared = declare(invited);
    expect(findContributor(declared, JUAN)).toMatchObject({
      status: CONTRIBUTOR_STATUS.DECLARED,
      relationship: RELATIONSHIP.CHILD,
      declaredAt: at,
    });

    const accepted = acceptContributor(declared, JUAN, at);
    expect(findContributor(accepted, JUAN)).toMatchObject({ status: CONTRIBUTOR_STATUS.ACCEPTED, acceptedAt: at });
  });

  it("needs her wallet to invite, and does not invite again someone already accepted", () => {
    expectReason(
      () => invite(createReceiver({ phone: "+522221234567", name: "María López" })),
      CONTRIBUTOR_ERROR.NO_WALLET,
    );
    const accepted = acceptContributor(declare(invite(maryWithWallet())), JUAN, at);
    expectReason(() => invite(accepted), CONTRIBUTOR_ERROR.ALREADY_ACCEPTED);
  });

  it("only an invited person with verified identity declares; only a declared one is accepted", () => {
    expectReason(() => declare(maryWithWallet()), CONTRIBUTOR_ERROR.NOT_INVITED);
    expectReason(() => declare(invite(maryWithWallet()), false), CONTRIBUTOR_ERROR.IDENTITY_NOT_VERIFIED);
    expectReason(() => acceptContributor(invite(maryWithWallet()), JUAN, at), CONTRIBUTOR_ERROR.NOT_DECLARED);
  });

  it("can be declined, and invited again", () => {
    const declined = declineContributor(declare(invite(maryWithWallet())), JUAN);
    expect(findContributor(declined, JUAN)).toBeNull();
    expect(findContributor(invite(declined), JUAN)?.status).toBe(CONTRIBUTOR_STATUS.INVITED);
  });
});

describe("depositing as a contributor (F10 step 4, RN-05)", () => {
  let n = 0;
  const nextId = () => `e${n++}`;

  it("lands in her wallet split 30/70 and leaves her card alone", () => {
    const mary = acceptContributor(declare(invite(maryWithWallet())), JUAN, at);

    const after = depositFromContributor(mary, { contributorPhone: JUAN, amount: usd(10_000), nextId, at });

    expect(pocketBalance(after.wallet!.ledger, POCKET.EMERGENCY)).toEqual(usd(3_000));
    expect(pocketBalance(after.wallet!.ledger, POCKET.LONG_TERM)).toEqual(usd(7_000));
    expect(after.cardBalance).toEqual(mary.cardBalance);
  });

  it("is refused before she accepts, and for nothing", () => {
    const declared = declare(invite(maryWithWallet()));
    expectReason(
      () => depositFromContributor(declared, { contributorPhone: JUAN, amount: usd(10_000), nextId, at }),
      CONTRIBUTOR_ERROR.NOT_ACCEPTED,
    );
    const accepted = acceptContributor(declared, JUAN, at);
    expectReason(
      () => depositFromContributor(accepted, { contributorPhone: JUAN, amount: usd(0), nextId, at }),
      CONTRIBUTOR_ERROR.INVALID_AMOUNT,
    );
    expect(() => depositFromContributor(accepted, { contributorPhone: JUAN, amount: mxn(100), nextId, at })).toThrow();
  });
});
