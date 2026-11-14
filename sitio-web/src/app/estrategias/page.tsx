import type { Metadata } from "next";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { panelVariants } from "@/components/panel";
import { InfoPage, InfoSection } from "@/components/public/info-page";
import { HypotheticalResultsNote, SampleDataBadge } from "@/components/strategy/hypothetical-results-note";
import { STRATEGIES } from "@/domain/strategy";
import { StaticStrategyResults } from "@/infrastructure/static-strategy-results";
import { formatPercent } from "@/lib/format";
import { RISK_LEVEL_LABEL } from "@/lib/labels";
import { cn } from "@/lib/utils";

export const metadata: Metadata = {
  title: "Estrategias y proyección · Alcancía",
};

const results = new StaticStrategyResults();

/** RF-22: the three strategies with hypothetical results (RN-10, RN-11, RN-13) and the way to the calculator. */
export default function StrategiesPage() {
  return (
    <InfoPage
      title="Estrategias y proyección"
      intro="Tu dinero de largo plazo se invierte a tu nombre en una de tres estrategias, la que corresponde a tu perfil de riesgo."
    >
      <InfoSection id="strategies-title" title="Una estrategia por perfil">
        <ul className="grid gap-3 lg:grid-cols-3">
          {STRATEGIES.map((strategy) => {
            const summary = results.summary(strategy.id);
            return (
              <li key={strategy.id} className={cn(panelVariants(), "flex flex-col gap-3")}>
                <div className="flex flex-col gap-1">
                  <p className="text-sm text-muted-foreground">
                    Riesgo {RISK_LEVEL_LABEL[strategy.riskLevel].toLowerCase()}
                  </p>
                  <h3 className="text-xl font-medium">
                    {strategy.name} <span className="font-normal text-muted-foreground">| {strategy.subtitle}</span>
                  </h3>
                </div>
                <SampleDataBadge results={summary} />
                <dl className="grid grid-cols-2 gap-2">
                  <div className="flex flex-col">
                    <dt className="text-xs text-muted-foreground">Ganancia anual hipotética</dt>
                    <dd className="font-medium tabular-nums">{formatPercent(summary.cagr, { signed: true })}</dd>
                  </div>
                  <div className="flex flex-col">
                    <dt className="text-xs text-muted-foreground">Peor caída</dt>
                    <dd className="font-medium tabular-nums text-destructive">{formatPercent(summary.maxDrawdown)}</dd>
                  </div>
                </dl>
                <HypotheticalResultsNote results={summary} className="flex-1" />
                <Link
                  href={`/estrategias/${strategy.id}`}
                  className="inline-flex min-h-11 w-fit items-center gap-1 text-sm font-medium text-primary underline-offset-4 hover:underline"
                >
                  Ver resultados de {strategy.name}
                  <ArrowRight className="size-4" aria-hidden />
                </Link>
              </li>
            );
          })}
        </ul>
        <p className="max-w-3xl text-sm text-muted-foreground">
          La clasificación y las cifras son referenciales mientras el modelo sigue en desarrollo. Son resultados
          hipotéticos de un backtest: no prometen ganarle al mercado y los rendimientos pueden ser menores, incluso
          negativos.
        </p>
      </InfoSection>

      <InfoSection id="profile-title" title="Tu perfil decide, tú eliges">
        <div className="flex max-w-3xl flex-col gap-3 text-muted-foreground">
          <p>
            Nadie invierte sin perfil de riesgo. Contestas 5 preguntas y te asignamos la estrategia de tu perfil: bajo,
            KHATAR; moderado, TAVAN; alto, KIVUN.
          </p>
          <p>
            Puedes cambiarla por cualquiera de las otras, de mayor o menor riesgo. Ves la que te corresponde, confirmas
            que eliges otra por decisión propia y lo validas con un código por SMS. Tu decisión queda registrada.
          </p>
        </div>
      </InfoSection>

      <InfoSection id="projection-title-section" title="¿Cuánto podrías tener a los 65?">
        <div className={cn(panelVariants({ tone: "subtle" }), "flex max-w-3xl flex-col gap-3")}>
          <p className="text-muted-foreground">
            La proyección siempre es un rango, con sus supuestos a la vista y ya descontada la comisión del fondo. Nunca
            una sola cifra.
          </p>
          <Link
            href="/#calculadora"
            className="inline-flex min-h-11 w-fit items-center gap-1 text-sm font-medium text-primary underline-offset-4 hover:underline"
          >
            Ir a la calculadora
            <ArrowRight className="size-4" aria-hidden />
          </Link>
        </div>
      </InfoSection>
    </InfoPage>
  );
}
