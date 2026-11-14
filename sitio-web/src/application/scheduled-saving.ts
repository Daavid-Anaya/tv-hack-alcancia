import type { Account } from "@/domain/account";
import { CONTRIBUTOR_ERROR, CONTRIBUTOR_STATUS, ContributorError, acceptsDepositsFrom } from "@/domain/contributor";
import {
  DEFAULT_SCHEDULED_SAVING_PROPOSAL,
  SAVING_DESTINATION,
  activateScheduledSaving,
  cancelScheduledSaving,
  changeScheduledSaving,
  pauseScheduledSaving,
  resumeScheduledSaving,
  settleScheduledCharges,
  upcomingCharge,
  type FamilyWalletRef,
  type SavingDestination,
  type ScheduledCharge,
  type ScheduledSaving,
  type ScheduledSavingProposal,
  type UpcomingCharge,
} from "@/domain/scheduled-saving";
import { deliverContributorDeposit, loadFamilyInvitations } from "./contributors";
import type { AccountRepository } from "./ports/account-repository";
import type { Clock, IdGenerator } from "./ports/system-ports";
import { NoAccountError } from "./send-money";
import type { ReceiverRepository, ReceiverState } from "./whatsapp";

export interface ScheduledSavingDeps {
  readonly accounts: AccountRepository;
  /** F10 step 4: the family wallets a saving may deposit into. */
  readonly receivers: ReceiverRepository;
  readonly clock: Clock;
  readonly ids: IdGenerator;
}

export class NoScheduledSavingError extends Error {
  constructor() {
    super("There is no scheduled saving to manage");
    this.name = "NoScheduledSavingError";
  }
}

/** The family wallet the saving deposits into, when it does (F10 step 4). */
async function familyState(deps: ScheduledSavingDeps, destination: SavingDestination | undefined) {
  if (destination?.kind !== SAVING_DESTINATION.FAMILY_WALLET) return null;
  return deps.receivers.load(destination.receiverPhone);
}

/**
 * Charges whatever is due on the clock and saves the account; returns the new charges (F9 step 5).
 * Charges for a family wallet land in hers, only while she accepts him (F10 step 4, RN-05).
 */
async function settledAccount(
  deps: ScheduledSavingDeps,
): Promise<{ account: Account | null; charges: ScheduledCharge[] }> {
  const account = await deps.accounts.load();
  if (!account) return { account: null, charges: [] };
  const family = await familyState(deps, account.scheduledSaving?.destination);
  const settled = settleScheduledCharges(account, deps.clock.now(), () => deps.ids.next(), {
    canDeliverToFamily: family ? acceptsDepositsFrom(family.receiver, account.phone) : false,
  });
  if (settled === account) return { account, charges: [] };
  const before = account.scheduledSaving?.charges.length ?? 0;
  const charges = [...(settled.scheduledSaving?.charges.slice(before) ?? [])];
  await deps.accounts.save(settled);
  const delivered = charges.reduce<ReceiverState | null>(
    (state, charge) =>
      state && charge.familyWallet ? deliverContributorDeposit(deps, state, settled, charge.amount) : state,
    family,
  );
  if (delivered && delivered !== family) await deps.receivers.save(delivered);
  return { account: settled, charges };
}

export async function processScheduledCharges(deps: ScheduledSavingDeps): Promise<ScheduledCharge[]> {
  return (await settledAccount(deps)).charges;
}

async function requireAccount(deps: ScheduledSavingDeps): Promise<Account> {
  const { account } = await settledAccount(deps);
  if (!account) throw new NoAccountError();
  return account;
}

export interface SavingPlan {
  /** RN-17 / F9 step 2: the card or account is always in this name. */
  readonly holderName: string;
  readonly saving: ScheduledSaving | null;
  readonly upcoming: UpcomingCharge | null;
  /** F9 step 1: the proposal shown checked when there is no active saving. */
  readonly proposal: ScheduledSavingProposal;
  /** F10 step 4: the family wallets that accepted him, other destinations for the saving. */
  readonly familyWallets: FamilyWalletRef[];
}

/** "Aportar y ahorro programado": the saving, its next charge and the notice (F9 steps 1 and 4). */
export async function loadSavingPlan(deps: ScheduledSavingDeps): Promise<SavingPlan> {
  const account = await requireAccount(deps);
  const saving = account.scheduledSaving;
  return {
    holderName: account.identity.holderName,
    saving,
    upcoming: saving ? upcomingCharge(saving, deps.clock.now()) : null,
    proposal: DEFAULT_SCHEDULED_SAVING_PROPOSAL,
    familyWallets: (await loadFamilyInvitations(deps))
      .filter((invitation) => invitation.status === CONTRIBUTOR_STATUS.ACCEPTED)
      .map(({ receiverPhone, receiverName }) => ({ receiverPhone, receiverName })),
  };
}

/** RN-05: a saving goes to a family wallet only while she accepts him; her name is taken from her wallet. */
async function allowedDestination(
  deps: ScheduledSavingDeps,
  account: Account,
  destination: SavingDestination,
): Promise<SavingDestination> {
  if (destination.kind !== SAVING_DESTINATION.FAMILY_WALLET) return destination;
  const family = await familyState(deps, destination);
  if (!family || !acceptsDepositsFrom(family.receiver, account.phone)) {
    throw new ContributorError(CONTRIBUTOR_ERROR.NOT_ACCEPTED);
  }
  return { ...destination, receiverName: family.receiver.name };
}

async function updateSaving(
  deps: ScheduledSavingDeps,
  update: (saving: ScheduledSaving, account: Account) => ScheduledSaving | Promise<ScheduledSaving>,
): Promise<ScheduledSaving> {
  const account = await requireAccount(deps);
  if (!account.scheduledSaving) throw new NoScheduledSavingError();
  const saving = await update(account.scheduledSaving, account);
  await deps.accounts.save({ ...account, scheduledSaving: saving });
  return saving;
}

/** F9 steps 4 and 6. */
export function pauseSaving(deps: ScheduledSavingDeps): Promise<ScheduledSaving> {
  return updateSaving(deps, pauseScheduledSaving);
}

export function resumeSaving(deps: ScheduledSavingDeps): Promise<ScheduledSaving> {
  return updateSaving(deps, resumeScheduledSaving);
}

export function cancelSaving(deps: ScheduledSavingDeps): Promise<ScheduledSaving> {
  return updateSaving(deps, cancelScheduledSaving);
}

/** F9 step 6 (RN-01): a new amount, frequency or destination needs express authorization again. */
export function changeSaving(
  deps: ScheduledSavingDeps,
  proposal: ScheduledSavingProposal,
  expressConsent: boolean,
  destination?: SavingDestination,
): Promise<ScheduledSaving> {
  return updateSaving(deps, async (saving, account) =>
    changeScheduledSaving(
      saving,
      proposal,
      { expressConsent, authorizedAt: deps.clock.now().toISOString() },
      await allowedDestination(deps, account, destination ?? saving.destination),
    ),
  );
}

export interface ActivateSavingInput {
  readonly proposal: ScheduledSavingProposal;
  /** F9 step 2: card or account in the holder's name. */
  readonly chargeAccount: string;
  readonly expressConsent: boolean;
  /** F10 step 4: his own wallet unless he picks a family wallet that accepted him. */
  readonly destination?: SavingDestination;
}

/** F9 steps 1 to 3 outside registration; past charges stay in the history. */
export async function activateSaving(deps: ScheduledSavingDeps, input: ActivateSavingInput): Promise<ScheduledSaving> {
  const account = await requireAccount(deps);
  const activated = activateScheduledSaving(
    input.proposal,
    {
      expressConsent: input.expressConsent,
      chargeAccount: input.chargeAccount,
      authorizedAt: deps.clock.now().toISOString(),
    },
    input.destination ? await allowedDestination(deps, account, input.destination) : undefined,
  );
  const saving = { ...activated, charges: account.scheduledSaving?.charges ?? [] };
  await deps.accounts.save({ ...account, scheduledSaving: saving });
  return saving;
}
