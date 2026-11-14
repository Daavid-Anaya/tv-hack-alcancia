"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { MoneyAmount } from "@/components/money-amount";
import { ProjectionRange } from "@/components/projection-range";
import { buttonVariants } from "@/components/ui/button";
import { getWalletOverview, type DualBalance, type WalletOverview } from "@/application/wallet";
import { settleWithdrawals } from "@/application/withdraw";
import { PendingWithdrawals } from "@/components/withdraw/pending-withdrawals";
import { WITHDRAWAL_STATUS } from "@/domain/withdrawal";
import { MOVEMENT_KIND, type Movement } from "@/domain/ledger";
import { subtractMoney } from "@/domain/money";
import { DEFAULT_EMERGENCY_GOAL, EMERGENCY_SHARE_PERCENT, POCKET, needsReplenishment } from "@/domain/pocket";
import { FUND_ANNUAL_FEE_PERCENT } from "@/domain/projection";
import { getDemoServices } from "@/infrastructure/demo-container";
import { formatDateTime, formatMoney, formatPercent, formatRate } from "@/lib/format";
import { POCKET_LABEL, RISK_LEVEL_LABEL } from "@/lib/labels";
import { panelVariants } from "@/components/panel";
import { cn } from "@/lib/utils";
import { ArrowDownLeft, ArrowUpRight, Banknote, PiggyBank, Send, type LucideIcon } from "lucide-react";
import { IconBadge } from "@/components/icon-badge";
import { HypotheticalResultsNote, SampleDataBadge } from "@/components/strategy/hypothetical-results-note";
import { POCKET_ICON } from "@/lib/icons";

/** Who keeps the money, as the PRD describes it (IE-04); the partner is not named yet. */
const CUSTODIAN = "Operadora o distribuidora de fondos autorizada por la CNBV";

type LoadState =
  { readonly status: "loading" } | { readonly status: "ready"; readonly overview: WalletOverview | null };

function Balance({
  label,
  icon: Icon,
  balance,
  large = false,
}: {
  readonly label: string;
  readonly balance: DualBalance;
  readonly large?: boolean;
  readonly icon?: LucideIcon;
}) {
  return (
    <div>
      <p className="flex items-center gap-1.5 text-sm text-muted-foreground">
        {Icon ? <Icon className="size-4" aria-hidden strokeWidth={1.75} /> : null}
        {label}
      </p>
      <p className={large ? "text-4xl tracking-tight md:text-5xl" : "text-2xl tracking-tight"}>
        <MoneyAmount amount={balance.usd} />
      </p>
      <p className="text-sm text-muted-foreground">≈ {formatMoney(balance.mxn)}</p>
    </div>
  );
}

/** Only the pockets the movement touched; a withdrawal always comes from a single pocket. */
function pocketBreakdown(movement: Movement): string {
  const parts = [
    { label: POCKET_LABEL[POCKET.EMERGENCY], amount: movement.emergency },
    { label: POCKET_LABEL[POCKET.LONG_TERM], amount: movement.longTerm },
  ].filter((part) => part.amount.cents > 0);
  if (movement.kind === MOVEMENT_KIND.WITHDRAWAL && parts.length === 1) {
    return `De ${parts[0].label.toLowerCase()}`;
  }
  return parts.map((part) => `${part.label} ${formatMoney(part.amount)}`).join(" · ");
}

/** "Mi cartera" (RF-14, RF-16, RF-08). */
export function WalletView() {
  const [load, setLoad] = useState<LoadState>({ status: "loading" });
  const [version, setVersion] = useState(0);

  useEffect(() => {
    let active = true;
    // RN-16: withdrawals whose wait is over leave the wallet before showing it.
    void settleWithdrawals(getDemoServices())
      .then(() => getWalletOverview(getDemoServices()))
      .then((overview) => {
        if (active) setLoad({ status: "ready", overview });
      });
    return () => {
      active = false;
    };
  }, [version]);

  if (load.status === "loading") {
    return <p className="text-muted-foreground">Cargando tu cartera…</p>;
  }
  const { overview } = load;
  if (!overview) {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-normal tracking-tight">Todavía no tienes cartera</h1>
        <Link href="/registro" className={buttonVariants()}>
          Empezar a ahorrar
        </Link>
      </div>
    );
  }

  const { account, strategy, performance } = overview;
  const belowGoal = needsReplenishment(overview.emergency.usd, DEFAULT_EMERGENCY_GOAL);
  const goalProgress = Math.min(100, Math.round((overview.emergency.usd.cents / DEFAULT_EMERGENCY_GOAL.cents) * 100));

  return (
    <div className="flex flex-col gap-6 lg:gap-8">
      <h1 className="text-2xl font-normal tracking-tight md:text-3xl">Mi cartera</h1>

      <section
        className={cn(panelVariants({ tone: "hero", size: "lg" }), "flex flex-col gap-4 lg:p-8")}
        aria-label="Saldos"
      >
        <div className="grid grid-cols-2 gap-4 md:grid-cols-[minmax(0,2fr)_minmax(0,1fr)_minmax(0,1fr)] md:items-end">
          <div className="col-span-2 md:col-span-1">
            <Balance label="Saldo total" balance={overview.total} large />
          </div>
          <Balance label="Emergencias" icon={POCKET_ICON[POCKET.EMERGENCY]} balance={overview.emergency} />
          <Balance label="Largo plazo" icon={POCKET_ICON[POCKET.LONG_TERM]} balance={overview.longTerm} />
        </div>
        <p className="text-xs text-muted-foreground">
          Pesos al tipo de cambio de referencia (FIX) de hoy: {formatRate(overview.referenceRate)}. Cifra de ejemplo en
          la demo.
        </p>
      </section>

      <div className="grid grid-cols-2 gap-2 md:flex">
        <Link href="/aportar" className={buttonVariants({ size: "lg" })}>
          <PiggyBank aria-hidden />
          Ahorrar
        </Link>
        <Link href="/enviar" className={buttonVariants({ size: "lg", variant: "outline" })}>
          <Send aria-hidden />
          Enviar dinero
        </Link>
        <Link href="/retirar" className={buttonVariants({ size: "lg", variant: "outline", className: "col-span-2" })}>
          <Banknote aria-hidden />
          Sacar dinero
        </Link>
      </div>

      <PendingWithdrawals
        withdrawals={account.withdrawals.filter((withdrawal) => withdrawal.status === WITHDRAWAL_STATUS.PENDING)}
        onAdvanced={() => setVersion((current) => current + 1)}
      />

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        <section className={cn(panelVariants(), "flex flex-col gap-2")} aria-labelledby="goal-title">
          <h2 id="goal-title" className="font-medium">
            Meta de emergencias
          </h2>
          <div
            className="h-2 overflow-hidden rounded-full bg-muted"
            role="progressbar"
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={goalProgress}
            aria-label="Avance de la meta de emergencias"
          >
            <div className="h-full rounded-full bg-primary" style={{ width: `${goalProgress}%` }} />
          </div>
          <p className="text-sm text-muted-foreground">
            {formatMoney(overview.emergency.usd)} de {formatMoney(DEFAULT_EMERGENCY_GOAL)}.{" "}
            {belowGoal
              ? `Te faltan ${formatMoney(subtractMoney(DEFAULT_EMERGENCY_GOAL, overview.emergency.usd))}: mientras tanto, el ${EMERGENCY_SHARE_PERCENT} % de cada aportación va aquí.`
              : "¡Meta completa! Ahora todo lo que aportes va a largo plazo."}
          </p>
          <p className="text-sm text-muted-foreground">Esta bolsa no se invierte y la puedes sacar sin castigo.</p>
        </section>

        <section className={cn(panelVariants({ tone: "subtle" }), "flex flex-col gap-2")} aria-labelledby="cost-title">
          <h2 id="cost-title" className="font-medium">
            Costo y custodia
          </h2>
          <p>
            Comisión del fondo: <strong>{formatMoney(overview.annualFee)} al año</strong>{" "}
            <span className="text-muted-foreground">
              ({FUND_ANNUAL_FEE_PERCENT} % de tu saldo de hoy). Alcancía no cobra por aportar.
            </span>
          </p>
          <p className="text-sm text-muted-foreground">
            Tu dinero está a tu nombre y lo custodia una {CUSTODIAN.charAt(0).toLowerCase() + CUSTODIAN.slice(1)}.
            Alcancía no guarda tu dinero.
          </p>
        </section>

        <section
          className={cn(panelVariants(), "flex flex-col gap-3 md:col-span-2 lg:col-span-1")}
          aria-labelledby="strategy-title"
        >
          <div>
            <p className="text-sm text-muted-foreground">
              Tu estrategia · perfil {RISK_LEVEL_LABEL[account.riskProfile.level].toLowerCase()}
            </p>
            <h2 id="strategy-title" className="text-lg font-medium">
              {strategy.name} <span className="font-normal text-muted-foreground">· {strategy.subtitle}</span>
            </h2>
          </div>
          <SampleDataBadge results={performance} />
          <dl className="grid grid-cols-2 gap-3 text-sm">
            <div>
              <dt className="text-muted-foreground">Ganancia anual</dt>
              <dd className="font-medium tabular-nums">{formatPercent(performance.cagr, { signed: true })}</dd>
            </div>
            <div>
              <dt className="text-muted-foreground">Peor caída</dt>
              <dd className="font-medium tabular-nums text-destructive">{formatPercent(performance.maxDrawdown)}</dd>
            </div>
          </dl>
          <HypotheticalResultsNote results={performance} />
          <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm font-medium">
            <Link href={`/estrategias/${strategy.id}`} className="text-primary underline-offset-4 hover:underline">
              Ver los resultados completos
            </Link>
            <Link href="/mi-estrategia" className="text-primary underline-offset-4 hover:underline">
              Cambiar de estrategia
            </Link>
          </div>
        </section>
      </div>

      <div className="grid gap-6 lg:grid-cols-2 lg:items-start lg:gap-8">
        <ProjectionRange
          longTermBalance={overview.projectionInput.longTermBalance}
          annualContribution={overview.projectionInput.annualContribution}
        />

        <section className={cn(panelVariants(), "flex flex-col gap-2")} aria-labelledby="history-title">
          <h2 id="history-title" className="font-medium">
            Movimientos
          </h2>
          {overview.movements.length > 0 ? (
            <ul className="flex flex-col divide-y divide-border">
              {overview.movements.map((movement) => (
                <li key={movement.id} className="flex items-center gap-3 py-3">
                  <IconBadge
                    icon={movement.kind === MOVEMENT_KIND.CONTRIBUTION ? ArrowDownLeft : ArrowUpRight}
                    tone={movement.kind === MOVEMENT_KIND.CONTRIBUTION ? "positive" : "muted"}
                  />
                  <span className="shrink-0">
                    {movement.kind === MOVEMENT_KIND.CONTRIBUTION ? "Aportación" : "Retiro"}
                    <span className="block text-sm whitespace-nowrap text-muted-foreground">
                      {formatDateTime(movement.occurredAt)}
                    </span>
                  </span>
                  <span className="min-w-0 flex-1 text-right">
                    <span className={movement.kind === MOVEMENT_KIND.CONTRIBUTION ? "text-positive" : undefined}>
                      {movement.kind === MOVEMENT_KIND.CONTRIBUTION ? "+" : "−"}
                      {formatMoney(movement.total)}
                    </span>
                    <span className="block text-xs text-muted-foreground">{pocketBreakdown(movement)}</span>
                  </span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-muted-foreground">
              Aún no hay movimientos. Tu primera aportación puede ser desde $50 pesos.
            </p>
          )}
        </section>
      </div>
    </div>
  );
}
