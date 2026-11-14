"use client";

import Link from "next/link";
import { useId, useState, type ReactNode } from "react";
import { ArrowLeft, CircleHelp } from "lucide-react";
import { panelVariants } from "@/components/panel";
import type { Strategy } from "@/domain/strategy";
import { STRATEGY_SERIES, headlinePricing, type StrategyReport } from "@/domain/strategy-results";
import { formatIsoDate, formatPercent, formatRatio, formatWholeDollars } from "@/lib/format";
import { RISK_LEVEL_LABEL } from "@/lib/labels";
import { cn } from "@/lib/utils";
import { HoldingsSection, AttributionBars } from "./holdings-and-attribution";
import { HypotheticalResultsNote, SampleDataBadge } from "./hypothetical-results-note";
import { PerformanceCharts } from "./performance-charts";
import { AnnualReturnsChart, MonthlyHeatmap } from "./returns-by-period";
import { seriesStyles } from "./series-style";
import { SubPeriodsTable, VerdictList } from "./strategy-evaluation";

const years = new Intl.NumberFormat("es-MX", { maximumFractionDigits: 2 });

function Section({
  id,
  title,
  description,
  children,
  className,
}: {
  readonly id: string;
  readonly title: string;
  readonly description?: ReactNode;
  readonly children: ReactNode;
  readonly className?: string;
}) {
  return (
    <section className={cn(panelVariants(), "flex min-w-0 flex-col gap-4", className)} aria-labelledby={id}>
      <div className="flex flex-col gap-1">
        <h2 id={id} className="text-lg font-medium">
          {title}
        </h2>
        {description && <p className="text-sm text-muted-foreground">{description}</p>}
      </div>
      {children}
    </section>
  );
}

/** One-sentence explanation behind a help icon, opened by tap or keyboard. */
function HelpTip({ term, children }: { readonly term: string; readonly children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const id = useId();
  return (
    <>
      <button
        type="button"
        aria-label={`¿Qué es ${term}?`}
        aria-expanded={open}
        aria-controls={id}
        onClick={() => setOpen((value) => !value)}
        className="-m-1 rounded-full p-1 text-muted-foreground hover:text-foreground focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
      >
        <CircleHelp className="size-3.5" aria-hidden />
      </button>
      <span id={id} hidden={!open} className="basis-full text-xs text-muted-foreground">
        {children}
      </span>
    </>
  );
}

function Indicator({
  label,
  help,
  value,
  detail,
  benchmark,
  tone,
}: {
  readonly label: string;
  readonly help?: ReactNode;
  readonly value: string;
  readonly detail?: string;
  readonly benchmark: string;
  readonly tone?: "loss";
}) {
  return (
    <div className={cn(panelVariants({ tone: "subtle" }), "flex flex-col gap-1 p-4")}>
      <dt className="flex flex-wrap items-center gap-1.5 text-sm text-muted-foreground">
        {label}
        {help}
      </dt>
      <dd className={cn("text-xl font-medium tabular-nums", tone === "loss" && "text-destructive")}>
        {value}
        {detail && <span className="ml-1.5 text-sm font-normal text-muted-foreground">{detail}</span>}
      </dd>
      <dd className="text-xs text-muted-foreground tabular-nums">{benchmark}</dd>
    </div>
  );
}

/**
 * The strategy's hypothetical backtest results, laid out as the engine README asks (blocks 1 to 12).
 * Every figure, name and date comes from the report; the cost assumption selector drives the curves.
 */
export function StrategyReportView({
  strategy,
  report,
}: {
  readonly strategy: Strategy;
  readonly report: StrategyReport;
}) {
  const [pricingKey, setPricingKey] = useState(report.meta.headlinePricing);
  const pricing = report.pricings.find((candidate) => candidate.key === pricingKey) ?? headlinePricing(report);
  const { meta, series, benchmark } = report;
  const styles = seriesStyles(series, benchmark);
  const own = pricing.statistics[STRATEGY_SERIES];
  const index = pricing.statistics[benchmark];
  const benchmarkLabel = series.find((entry) => entry.key === benchmark)?.label ?? benchmark;
  const versus = (value: string) => `${benchmarkLabel}: ${value}`;

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col gap-3">
        <Link
          href="/cartera"
          className="inline-flex w-fit items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground"
        >
          <ArrowLeft className="size-4" aria-hidden />
          Mi cartera
        </Link>
        <div className="flex flex-col gap-1">
          <p className="text-sm text-muted-foreground">
            Estrategia de riesgo {RISK_LEVEL_LABEL[strategy.riskLevel].toLowerCase()}
          </p>
          <h1 className="text-3xl font-medium tracking-tight">
            {strategy.name} <span className="font-normal text-muted-foreground">· {strategy.subtitle}</span>
          </h1>
        </div>
        <SampleDataBadge results={{ isSample: report.isSample, name: meta.name, experiment: meta.experiment }} />
        <p className="text-base">
          <span className="font-medium">
            {meta.name} — {meta.experiment}.
          </span>{" "}
          {meta.oneLine}
        </p>
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span className="rounded-full border border-border bg-card px-2.5 py-0.5">{meta.status}</span>
          <span className="text-muted-foreground">
            Del {formatIsoDate(meta.windowStart)} al {formatIsoDate(meta.windowEnd)} · {years.format(meta.years)} años
          </span>
        </div>
        <HypotheticalResultsNote results={meta} className="text-sm" />
        <fieldset className="flex flex-col gap-2">
          <legend className="mb-2 text-sm font-medium">Supuesto de costos</legend>
          <div className="flex flex-wrap gap-2">
            {report.pricings.map((option) => (
              <label
                key={option.key}
                className={cn(
                  "cursor-pointer rounded-full border px-3 py-1.5 text-sm transition-colors has-focus-visible:ring-3 has-focus-visible:ring-ring/50",
                  option.key === pricing.key
                    ? "border-primary bg-primary/8 font-medium text-foreground"
                    : "border-border bg-card text-muted-foreground hover:text-foreground",
                )}
              >
                <input
                  type="radio"
                  name="pricing"
                  value={option.key}
                  checked={option.key === pricing.key}
                  onChange={() => setPricingKey(option.key)}
                  className="sr-only"
                />
                {option.label}
              </label>
            ))}
          </div>
        </fieldset>
      </header>

      <dl className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5" aria-label="Indicadores de la estrategia">
        <Indicator
          label="Ganancia total"
          value={formatWholeDollars(own.endBalance)}
          detail={formatPercent(own.netReturn, { signed: true })}
          benchmark={versus(
            `${formatWholeDollars(index.endBalance)} (${formatPercent(index.netReturn, { signed: true })})`,
          )}
        />
        <Indicator
          label="Rendimiento anual (CAGR)"
          value={formatPercent(own.cagr, { signed: true })}
          benchmark={versus(formatPercent(index.cagr, { signed: true }))}
        />
        <Indicator
          label="Sharpe"
          help={
            <HelpTip term="el Sharpe">
              Cuánto rendimiento dio por cada unidad de riesgo que tomó: mayor es mejor.
            </HelpTip>
          }
          value={formatRatio(own.sharpe)}
          benchmark={versus(formatRatio(index.sharpe))}
        />
        <Indicator
          label="Peor caída"
          value={formatPercent(own.maxDrawdown)}
          tone="loss"
          benchmark={versus(formatPercent(index.maxDrawdown))}
        />
        <Indicator
          label="Volatilidad anual"
          value={formatPercent(own.volatility)}
          benchmark={versus(formatPercent(index.volatility))}
        />
      </dl>

      <Section
        id="growth-title"
        title={`Crecimiento de ${formatWholeDollars(meta.initialCapital)}`}
        description="Al acotar el periodo, cada curva vuelve a empezar en el mismo monto."
      >
        <PerformanceCharts
          pricing={pricing}
          series={series}
          styles={styles}
          benchmark={benchmark}
          initialCapital={meta.initialCapital}
        />
      </Section>

      <Section id="annual-title" title="Rendimiento por año">
        <AnnualReturnsChart pricing={pricing} series={series} benchmark={benchmark} windowEnd={meta.windowEnd} />
      </Section>
      <Section id="monthly-title" title="Rendimiento por mes" description="De la estrategia, en porcentaje.">
        <MonthlyHeatmap pricing={pricing} windowEnd={meta.windowEnd} />
      </Section>

      <Section
        id="periods-title"
        title="Por periodos"
        description="En qué periodos la estrategia le ganó a su control, la misma regla sin su señal."
      >
        <SubPeriodsTable rows={report.subPeriods} />
      </Section>

      <Section
        id="holdings-title"
        title="Cartera actual"
        description={`Al ${formatIsoDate(report.holdings.date)}, ordenada por peso.`}
      >
        <HoldingsSection holdings={report.holdings} />
      </Section>

      <div className="grid gap-6 lg:grid-cols-[3fr_2fr]">
        <Section id="attribution-title" title="¿De dónde salió el rendimiento?">
          <AttributionBars factors={report.attribution.factors} unit={report.attribution.unit} />
        </Section>
        <Section id="costs-title" title="Costos" description={`De la estrategia, con ${pricing.label.toLowerCase()}.`}>
          <dl className="flex flex-col divide-y divide-border text-sm">
            {[
              ["Comisiones", own.commissions],
              ["Slippage", own.slippage],
              ["Financiamiento", own.financing],
            ].map(([label, value]) => (
              <div key={String(label)} className="flex justify-between gap-3 py-2">
                <dt className="text-muted-foreground">{label}</dt>
                <dd className="font-medium tabular-nums">{value === null ? "—" : formatWholeDollars(Number(value))}</dd>
              </div>
            ))}
          </dl>
        </Section>
      </div>

      <Section
        id="verdict-title"
        title="Veredicto"
        description="Los criterios con los que el equipo evalúa la estrategia."
      >
        <VerdictList criteria={report.verdict} />
      </Section>

      <footer className="flex flex-col gap-1 border-t border-border pt-4">
        <HypotheticalResultsNote results={meta} />
        <p className="text-xs text-muted-foreground">
          {meta.trials} pruebas · Generado el {formatIsoDate(meta.generated)}
        </p>
      </footer>
    </div>
  );
}
