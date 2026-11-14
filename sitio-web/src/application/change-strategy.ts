import type { Account } from "@/domain/account";
import { STRATEGIES, type RiskLevel, type Strategy, type StrategyId } from "@/domain/strategy";
import {
  DECISION_CHANNEL,
  InvalidStrategyChangeError,
  STRATEGY_CHANGE_PROBLEM,
  changeStrategy,
  profileStrategyId,
  type StrategyChange,
} from "@/domain/strategy-change";
import type { StrategySummary } from "@/domain/strategy-results";
import type { AccountRepository } from "./ports/account-repository";
import type { OtpChallenge, OtpPort } from "./ports/otp-port";
import type { StrategyResultsPort } from "./ports/strategy-results-port";
import type { Clock, IdGenerator } from "./ports/system-ports";
import { NoAccountError } from "./send-money";

export interface ChangeStrategyDeps {
  readonly accounts: AccountRepository;
  readonly otp: OtpPort;
  readonly clock: Clock;
  readonly ids: IdGenerator;
  readonly strategyResults: StrategyResultsPort;
}

export const STRATEGY_CHANGE_CHECK = {
  SAME_STRATEGY: "same_strategy",
  PROFILE_CONFIRMATION: "profile_confirmation",
  CODE: "code",
} as const;

export type StrategyChangeCheck = (typeof STRATEGY_CHANGE_CHECK)[keyof typeof STRATEGY_CHANGE_CHECK];

export class StrategyChangeVerificationError extends Error {
  constructor(readonly check: StrategyChangeCheck) {
    super(`Strategy change not confirmed: ${check}`);
    this.name = "StrategyChangeVerificationError";
  }
}

export interface StrategyOption {
  readonly strategy: Strategy;
  readonly results: StrategySummary;
}

export interface StrategyChoices {
  readonly currentId: StrategyId;
  /** RN-10 / RN-11: the holder's risk profile and the strategy it assigns. */
  readonly profile: { readonly level: RiskLevel; readonly strategyId: StrategyId };
  readonly options: readonly StrategyOption[];
  readonly history: readonly StrategyChange[];
}

async function requireAccount(deps: ChangeStrategyDeps): Promise<Account> {
  const account = await deps.accounts.load();
  if (!account) throw new NoAccountError();
  return account;
}

/** F7 steps 1 and 2: current strategy and profile, and the three strategies with their hypothetical results. */
export async function loadStrategyChoices(deps: ChangeStrategyDeps): Promise<StrategyChoices> {
  const account = await requireAccount(deps);
  return {
    currentId: account.strategyId,
    profile: { level: account.riskProfile.level, strategyId: profileStrategyId(account) },
    options: STRATEGIES.map((strategy) => ({ strategy, results: deps.strategyResults.summary(strategy.id) })),
    history: account.strategyChanges,
  };
}

/** F7 step 5 (RN-18): the one-time code goes to the holder's own phone. */
export async function sendStrategyChangeCode(deps: ChangeStrategyDeps): Promise<OtpChallenge> {
  const account = await requireAccount(deps);
  return deps.otp.send(account.phone);
}

export interface ConfirmStrategyChangeInput {
  readonly to: StrategyId;
  readonly outsideProfileConfirmed: boolean;
  readonly code: string;
}

/** F7 steps 4 to 6 on the web. Local checks come first so a missing confirmation does not spend the code. */
export async function confirmStrategyChange(
  deps: ChangeStrategyDeps,
  input: ConfirmStrategyChangeInput,
): Promise<StrategyChange> {
  const account = await requireAccount(deps);
  const change = () =>
    changeStrategy(account, {
      id: deps.ids.next(),
      to: input.to,
      outsideProfileConfirmed: input.outsideProfileConfirmed,
      channel: DECISION_CHANNEL.WEB,
      now: deps.clock.now(),
    });

  let updated: Account;
  try {
    updated = change();
  } catch (error) {
    if (!(error instanceof InvalidStrategyChangeError)) throw error;
    throw new StrategyChangeVerificationError(
      error.problem === STRATEGY_CHANGE_PROBLEM.SAME_STRATEGY
        ? STRATEGY_CHANGE_CHECK.SAME_STRATEGY
        : STRATEGY_CHANGE_CHECK.PROFILE_CONFIRMATION,
    );
  }
  if (!(await deps.otp.verify(account.phone, input.code.trim()))) {
    throw new StrategyChangeVerificationError(STRATEGY_CHANGE_CHECK.CODE);
  }
  await deps.accounts.save(updated);
  return updated.strategyChanges[updated.strategyChanges.length - 1];
}
