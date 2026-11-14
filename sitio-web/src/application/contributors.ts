import { previewContribution, type Account } from "@/domain/account";
import {
  CONTRIBUTOR_ERROR,
  ContributorError,
  declareRelationship,
  depositFromContributor,
  findContributor,
  type ContributorStatus,
  type Relationship,
} from "@/domain/contributor";
import { totalBalance } from "@/domain/ledger";
import type { Money } from "@/domain/money";
import { NoAccountError } from "./send-money";
import {
  CHAT_EVENT,
  PENDING_QUESTION,
  UnknownReceiverError,
  botReply,
  type ChatWriterDeps,
  type ReceiverState,
  type WhatsAppDeps,
} from "./whatsapp";

/** RF-24: what the contributor sees of a family wallet: who invited him and the status, never her balance. */
export interface FamilyInvitation {
  readonly receiverPhone: string;
  readonly receiverName: string;
  readonly status: ContributorStatus;
}

async function requireAccount(deps: WhatsAppDeps): Promise<Account> {
  const account = await deps.accounts.load();
  if (!account) throw new NoAccountError();
  return account;
}

async function requireReceiver(deps: WhatsAppDeps, phone: string): Promise<ReceiverState> {
  const state = await deps.receivers.load(phone);
  if (!state) throw new UnknownReceiverError(phone);
  return state;
}

/** F10 step 2: the invitations the signed-in user received from the family members he sends money to. */
export async function loadFamilyInvitations(
  deps: Pick<WhatsAppDeps, "accounts" | "receivers">,
): Promise<FamilyInvitation[]> {
  const account = await deps.accounts.load();
  if (!account) return [];
  const invitations: FamilyInvitation[] = [];
  for (const recipient of account.recipients) {
    const state = await deps.receivers.load(recipient.phone);
    const contributor = state ? findContributor(state.receiver, account.phone) : null;
    if (state && contributor) {
      invitations.push({
        receiverPhone: state.receiver.phone,
        receiverName: state.receiver.name,
        status: contributor.status,
      });
    }
  }
  return invitations;
}

/** F10 steps 2–3: he declares the relationship; she gets the SMS code to confirm in her verified WhatsApp. */
export async function declareAsContributor(
  deps: WhatsAppDeps,
  receiverPhone: string,
  relationship: Relationship,
): Promise<ReceiverState> {
  const account = await requireAccount(deps);
  const state = await requireReceiver(deps, receiverPhone);
  const receiver = declareRelationship(state.receiver, {
    phone: account.phone,
    relationship,
    identityVerified: Boolean(account.identity.verifiedAt),
    at: deps.clock.now().toISOString(),
  });
  const challenge = await deps.otp.send(receiverPhone);
  const next = botReply(
    deps,
    { ...state, receiver, pending: PENDING_QUESTION.CONTRIBUTOR_CODE },
    {
      type: CHAT_EVENT.CONTRIBUTOR_CONFIRM,
      phone: account.phone,
      name: account.identity.holderName || "Tu familiar",
      relationship,
      demoCode: challenge.demoCode,
    },
  );
  await deps.receivers.save(next);
  return next;
}

/**
 * F10 step 4 (RF-07, RN-05): dollars from his card into her wallet, with no fee (RN-22).
 * She is told in WhatsApp; he only learns that it was deposited.
 */
export async function depositToFamilyWallet(deps: WhatsAppDeps, receiverPhone: string, amount: Money): Promise<void> {
  const account = await requireAccount(deps);
  const state = await requireReceiver(deps, receiverPhone);
  await deps.receivers.save(deliverContributorDeposit(deps, state, account, amount));
}

/**
 * RN-05: lands one deposit of the contributor in her wallet, split like any contribution (RN-03),
 * and tells her in her verified WhatsApp. Shared by a send and a scheduled saving (F10 step 4).
 */
export function deliverContributorDeposit(
  deps: ChatWriterDeps,
  state: ReceiverState,
  contributor: Pick<Account, "phone" | "identity">,
  amount: Money,
): ReceiverState {
  if (!state.receiver.wallet) throw new ContributorError(CONTRIBUTOR_ERROR.NO_WALLET);
  const allocation = previewContribution(state.receiver.wallet, amount);
  const receiver = depositFromContributor(state.receiver, {
    contributorPhone: contributor.phone,
    amount,
    nextId: () => deps.ids.next(),
    at: deps.clock.now().toISOString(),
  });
  return botReply(
    deps,
    { ...state, receiver },
    {
      type: CHAT_EVENT.CONTRIBUTOR_DEPOSIT,
      name: contributor.identity.holderName || "Tu familiar",
      amount,
      allocation,
      total: totalBalance(receiver.wallet?.ledger ?? []),
    },
  );
}
