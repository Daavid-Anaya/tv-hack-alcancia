import type { Account } from "@/domain/account";
import {
  DEFAULT_SCHEDULED_SAVING_PROPOSAL,
  activateScheduledSaving,
  cancelScheduledSaving,
  changeScheduledSaving,
  pauseScheduledSaving,
  resumeScheduledSaving,
  settleScheduledCharges,
  upcomingCharge,
  type ScheduledCharge,
  type ScheduledSaving,
  type ScheduledSavingProposal,
  type UpcomingCharge,
} from "@/domain/scheduled-saving";
import type { AccountRepository } from "./ports/account-repository";
import type { Clock, IdGenerator } from "./ports/system-ports";
import { NoAccountError } from "./send-money";

export interface ScheduledSavingDeps {
  readonly accounts: AccountRepository;
  readonly clock: Clock;
  readonly ids: IdGenerator;
}

export class NoScheduledSavingError extends Error {
  constructor() {
    super("There is no scheduled saving to manage");
    this.name = "NoScheduledSavingError";
  }
}

/** Charges whatever is due on the clock and saves the account; returns the new charges (F9 step 5). */
async function settledAccount(
  deps: ScheduledSavingDeps,
): Promise<{ account: Account | null; charges: ScheduledCharge[] }> {
  const account = await deps.accounts.load();
  if (!account) return { account: null, charges: [] };
  const settled = settleScheduledCharges(account, deps.clock.now(), () => deps.ids.next());
  if (settled === account) return { account, charges: [] };
  await deps.accounts.save(settled);
  const before = account.scheduledSaving?.charges.length ?? 0;
  return { account: settled, charges: [...(settled.scheduledSaving?.charges.slice(before) ?? [])] };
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
  };
}

async function updateSaving(
  deps: ScheduledSavingDeps,
  update: (saving: ScheduledSaving) => ScheduledSaving,
): Promise<ScheduledSaving> {
  const account = await requireAccount(deps);
  if (!account.scheduledSaving) throw new NoScheduledSavingError();
  const saving = update(account.scheduledSaving);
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

/** F9 step 6 (RN-01): a new amount or frequency needs express authorization again. */
export function changeSaving(
  deps: ScheduledSavingDeps,
  proposal: ScheduledSavingProposal,
  expressConsent: boolean,
): Promise<ScheduledSaving> {
  return updateSaving(deps, (saving) =>
    changeScheduledSaving(saving, proposal, { expressConsent, authorizedAt: deps.clock.now().toISOString() }),
  );
}

export interface ActivateSavingInput {
  readonly proposal: ScheduledSavingProposal;
  /** F9 step 2: card or account in the holder's name. */
  readonly chargeAccount: string;
  readonly expressConsent: boolean;
}

/** F9 steps 1 to 3 outside registration; past charges stay in the history. */
export async function activateSaving(deps: ScheduledSavingDeps, input: ActivateSavingInput): Promise<ScheduledSaving> {
  const account = await requireAccount(deps);
  const activated = activateScheduledSaving(input.proposal, {
    expressConsent: input.expressConsent,
    chargeAccount: input.chargeAccount,
    authorizedAt: deps.clock.now().toISOString(),
  });
  const saving = { ...activated, charges: account.scheduledSaving?.charges ?? [] };
  await deps.accounts.save({ ...account, scheduledSaving: saving });
  return saving;
}
