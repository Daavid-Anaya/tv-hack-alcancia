import type { Account } from "@/domain/account";
import { movementHistory, pocketBalance, totalBalance, type Movement } from "@/domain/ledger";
import { mxn, usd, type Money } from "@/domain/money";
import { POCKET } from "@/domain/pocket";
import { annualFundFee } from "@/domain/projection";
import { SCHEDULED_SAVING_STATUS, annualSavingAmount } from "@/domain/scheduled-saving";
import { getStrategy, type Strategy } from "@/domain/strategy";
import type { StrategySummary } from "@/domain/strategy-results";
import type { AccountRepository } from "./ports/account-repository";
import type { PricingPort } from "./ports/pricing-port";
import type { StrategyResultsPort } from "./ports/strategy-results-port";

export interface WalletDeps {
  readonly accounts: AccountRepository;
  readonly pricing: PricingPort;
  readonly strategyResults: StrategyResultsPort;
}

/** A balance in dollars with its peso equivalent (RF-14 CA1). */
export interface DualBalance {
  readonly usd: Money;
  readonly mxn: Money;
}

export interface WalletOverview {
  readonly account: Account;
  readonly total: DualBalance;
  readonly emergency: DualBalance;
  readonly longTerm: DualBalance;
  /** FIX used for the peso equivalents. */
  readonly referenceRate: number;
  readonly annualFee: Money;
  readonly strategy: Strategy;
  /** Hypothetical backtest results of the strategy (RF-16, RN-13). */
  readonly performance: StrategySummary;
  readonly movements: readonly Movement[];
  readonly projectionInput: { readonly longTermBalance: Money; readonly annualContribution: Money };
}

function dual(amount: Money, referenceRate: number): DualBalance {
  return { usd: amount, mxn: mxn(Math.round(amount.cents * referenceRate)) };
}

/** "Mi cartera": balances, cost, strategy, hypothetical performance and history (RF-14, RF-16). */
export async function getWalletOverview(deps: WalletDeps): Promise<WalletOverview | null> {
  const account = await deps.accounts.load();
  if (!account) return null;

  const { referenceRate } = await deps.pricing.contributionRates();
  const total = totalBalance(account.ledger);
  const longTerm = pocketBalance(account.ledger, POCKET.LONG_TERM);
  const saving = account.scheduledSaving;

  return {
    account,
    total: dual(total, referenceRate),
    emergency: dual(pocketBalance(account.ledger, POCKET.EMERGENCY), referenceRate),
    longTerm: dual(longTerm, referenceRate),
    referenceRate,
    annualFee: annualFundFee(total),
    strategy: getStrategy(account.strategyId),
    performance: deps.strategyResults.summary(account.strategyId),
    movements: movementHistory(account.ledger),
    projectionInput: {
      longTermBalance: longTerm,
      annualContribution:
        saving && saving.status === SCHEDULED_SAVING_STATUS.ACTIVE ? annualSavingAmount(saving) : usd(0),
    },
  };
}
