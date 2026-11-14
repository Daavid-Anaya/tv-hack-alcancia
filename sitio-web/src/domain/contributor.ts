import { recordContribution } from "./account";
import { CURRENCY, assertCurrency, type Money } from "./money";
import type { Receiver } from "./receiver";

/** RF-24: invited by the holder, declared by the family member, accepted by the holder with a code. */
export const CONTRIBUTOR_STATUS = {
  INVITED: "invited",
  DECLARED: "declared",
  ACCEPTED: "accepted",
} as const;

export type ContributorStatus = (typeof CONTRIBUTOR_STATUS)[keyof typeof CONTRIBUTOR_STATUS];

/** F10 step 2: how the contributor is related to the holder (RN-05). */
export const RELATIONSHIP = {
  CHILD: "child",
  GRANDCHILD: "grandchild",
  SIBLING: "sibling",
  SPOUSE: "spouse",
  OTHER_FAMILY: "other_family",
} as const;

export type Relationship = (typeof RELATIONSHIP)[keyof typeof RELATIONSHIP];

/** A family member who may deposit into the holder's wallet and never withdraw (RN-05). */
export interface Contributor {
  readonly phone: string;
  readonly name: string;
  readonly status: ContributorStatus;
  readonly relationship: Relationship | null;
  /** ISO-8601 timestamps. */
  readonly invitedAt: string;
  readonly declaredAt: string | null;
  readonly acceptedAt: string | null;
}

export const CONTRIBUTOR_ERROR = {
  NO_WALLET: "no_wallet",
  ALREADY_ACCEPTED: "already_accepted",
  NOT_INVITED: "not_invited",
  IDENTITY_NOT_VERIFIED: "identity_not_verified",
  NOT_DECLARED: "not_declared",
  NOT_ACCEPTED: "not_accepted",
  INVALID_AMOUNT: "invalid_amount",
} as const;

export type ContributorErrorReason = (typeof CONTRIBUTOR_ERROR)[keyof typeof CONTRIBUTOR_ERROR];

export class ContributorError extends Error {
  constructor(readonly reason: ContributorErrorReason) {
    super(`Contributor operation rejected: ${reason}`);
    this.name = "ContributorError";
  }
}

export function findContributor(receiver: Receiver, phone: string): Contributor | null {
  return receiver.contributors.find((contributor) => contributor.phone === phone) ?? null;
}

function requireContributor(
  receiver: Receiver,
  phone: string,
  status: ContributorStatus,
  reason: ContributorErrorReason,
) {
  const contributor = findContributor(receiver, phone);
  if (!contributor || contributor.status !== status) throw new ContributorError(reason);
  return contributor;
}

function replaceContributor(receiver: Receiver, updated: Contributor): Receiver {
  const others = receiver.contributors.filter((contributor) => contributor.phone !== updated.phone);
  return { ...receiver, contributors: [...others, updated] };
}

export interface InviteContributorInput {
  readonly phone: string;
  readonly name: string;
  readonly at: string;
}

/** F10 step 1: only a holder with a wallet invites; inviting again restarts a pending invitation. */
export function inviteContributor(receiver: Receiver, input: InviteContributorInput): Receiver {
  if (!receiver.wallet) throw new ContributorError(CONTRIBUTOR_ERROR.NO_WALLET);
  if (findContributor(receiver, input.phone)?.status === CONTRIBUTOR_STATUS.ACCEPTED) {
    throw new ContributorError(CONTRIBUTOR_ERROR.ALREADY_ACCEPTED);
  }
  return replaceContributor(receiver, {
    phone: input.phone,
    name: input.name,
    status: CONTRIBUTOR_STATUS.INVITED,
    relationship: null,
    invitedAt: input.at,
    declaredAt: null,
    acceptedAt: null,
  });
}

export interface DeclareRelationshipInput {
  readonly phone: string;
  readonly relationship: Relationship;
  /** RN-05: the contributor's identity must be verified before declaring. */
  readonly identityVerified: boolean;
  readonly at: string;
}

/** F10 step 2. */
export function declareRelationship(receiver: Receiver, input: DeclareRelationshipInput): Receiver {
  const contributor = requireContributor(
    receiver,
    input.phone,
    CONTRIBUTOR_STATUS.INVITED,
    CONTRIBUTOR_ERROR.NOT_INVITED,
  );
  if (!input.identityVerified) throw new ContributorError(CONTRIBUTOR_ERROR.IDENTITY_NOT_VERIFIED);
  return replaceContributor(receiver, {
    ...contributor,
    status: CONTRIBUTOR_STATUS.DECLARED,
    relationship: input.relationship,
    declaredAt: input.at,
  });
}

/** F10 step 3: the holder accepts once the one-time code was verified (RN-18). */
export function acceptContributor(receiver: Receiver, phone: string, at: string): Receiver {
  const contributor = requireContributor(receiver, phone, CONTRIBUTOR_STATUS.DECLARED, CONTRIBUTOR_ERROR.NOT_DECLARED);
  return replaceContributor(receiver, { ...contributor, status: CONTRIBUTOR_STATUS.ACCEPTED, acceptedAt: at });
}

/** The holder turns down a declared contributor; they can be invited again later. */
export function declineContributor(receiver: Receiver, phone: string): Receiver {
  return { ...receiver, contributors: receiver.contributors.filter((contributor) => contributor.phone !== phone) };
}

export interface ContributorDepositInput {
  readonly contributorPhone: string;
  /** Dollars from the contributor's own card; the money becomes the holder's (RN-05). */
  readonly amount: Money;
  readonly nextId: () => string;
  /** ISO-8601 timestamp. */
  readonly at: string;
}

/** RN-05: she has a wallet and accepted him, so he may deposit into it. */
export function acceptsDepositsFrom(receiver: Receiver, phone: string): boolean {
  return Boolean(receiver.wallet) && findContributor(receiver, phone)?.status === CONTRIBUTOR_STATUS.ACCEPTED;
}

/** F10 step 4 (RN-05): an accepted contributor can only deposit; it lands split like any contribution (RN-03). */
export function depositFromContributor(receiver: Receiver, input: ContributorDepositInput): Receiver {
  requireContributor(receiver, input.contributorPhone, CONTRIBUTOR_STATUS.ACCEPTED, CONTRIBUTOR_ERROR.NOT_ACCEPTED);
  if (!receiver.wallet) throw new ContributorError(CONTRIBUTOR_ERROR.NO_WALLET);
  assertCurrency(input.amount, CURRENCY.USD);
  if (input.amount.cents <= 0) throw new ContributorError(CONTRIBUTOR_ERROR.INVALID_AMOUNT);
  const wallet = recordContribution(receiver.wallet, {
    amount: input.amount,
    nextId: input.nextId,
    occurredAt: input.at,
  });
  return { ...receiver, wallet };
}
