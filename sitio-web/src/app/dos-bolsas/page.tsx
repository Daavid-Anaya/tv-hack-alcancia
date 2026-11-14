import type { Metadata } from "next";
import { LifeBuoy, Sprout } from "lucide-react";
import { IconBadge } from "@/components/icon-badge";
import { panelVariants } from "@/components/panel";
import { InfoPage, InfoSection } from "@/components/public/info-page";
import { usd } from "@/domain/money";
import { DEFAULT_EMERGENCY_GOAL, EMERGENCY_SHARE_PERCENT, allocateContribution } from "@/domain/pocket";
import { formatMoney } from "@/lib/format";
import { cn } from "@/lib/utils";

export const metadata: Metadata = {
  title: "Dos bolsas · Alcancía",
};

const CONTRIBUTION = usd(10_000);

/** RN-03 examples (SRS 5.1), computed with the same split the wallet uses. */
const EXAMPLES = [usd(0), usd(98_000), DEFAULT_EMERGENCY_GOAL].map((emergencyBalance) => ({
  emergencyBalance,
  ...allocateContribution({ amount: CONTRIBUTION, emergencyBalance, emergencyGoal: DEFAULT_EMERGENCY_GOAL }),
}));

const LONG_TERM_SHARE_PERCENT = 100 - EMERGENCY_SHARE_PERCENT;

/** RF-22: the two pockets (PRD rules RN-03, RN-04, RN-12, RN-15 and RN-16). */
export default function TwoPocketsPage() {
  const goal = formatMoney(DEFAULT_EMERGENCY_GOAL);
  return (
    <InfoPage
      title="Dos bolsas"
      intro="Tu cartera tiene dos bolsas, en dólares: una para los imprevistos y otra para tu retiro."
    >
      <div className="grid gap-3 md:grid-cols-2">
        <section className={cn(panelVariants(), "flex flex-col gap-2")} aria-labelledby="emergency-title">
          <IconBadge icon={LifeBuoy} className="mb-1" />
          <h2 id="emergency-title" className="text-xl font-medium">
            Emergencias
          </h2>
          <ul className="flex flex-col gap-1.5 text-sm text-muted-foreground">
            <li>No se invierte en las estrategias: se queda como saldo en dólares, disponible para sacarlo rápido.</li>
            <li>La retiras sin castigo.</li>
            <li>Su meta es de {goal}.</li>
          </ul>
        </section>
        <section className={cn(panelVariants(), "flex flex-col gap-2")} aria-labelledby="long-term-title">
          <IconBadge icon={Sprout} tone="positive" className="mb-1" />
          <h2 id="long-term-title" className="text-xl font-medium">
            Largo plazo
          </h2>
          <ul className="flex flex-col gap-1.5 text-sm text-muted-foreground">
            <li>Es tu ahorro para el retiro y se invierte en tu estrategia.</li>
            <li>Es ahorro voluntario, sin beneficio fiscal. No es un plan de pensiones con penalización.</li>
            <li>
              Lo puedes retirar antes de los 65 sin penalización, con una espera de 10 días y una confirmación
              adicional, para proteger tu ahorro de decisiones de un momento.
            </li>
          </ul>
        </section>
      </div>

      <InfoSection id="split-title" title="Cómo se reparte cada aportación">
        <p className="max-w-3xl text-muted-foreground">
          {EMERGENCY_SHARE_PERCENT} % va a emergencias y {LONG_TERM_SHARE_PERCENT} % a largo plazo, hasta que
          emergencias llega a {goal}; después, todo va a largo plazo. Si un retiro deja emergencias bajo su meta, te
          recomendamos reponerla y el reparto vuelve a empezar. Si al aportar eliges una bolsa, va completa ahí.
        </p>
        <div className={cn(panelVariants(), "overflow-x-auto p-0 md:p-0")}>
          <table className="w-full text-sm">
            <caption className="px-4 pt-4 text-left text-muted-foreground md:px-6">
              Ejemplos con una aportación de {formatMoney(CONTRIBUTION)}
            </caption>
            <thead>
              <tr className="border-b border-border text-left">
                <th scope="col" className="px-4 py-3 font-medium md:px-6">
                  Emergencias antes
                </th>
                <th scope="col" className="px-4 py-3 text-right font-medium">
                  A emergencias
                </th>
                <th scope="col" className="px-4 py-3 text-right font-medium md:px-6">
                  A largo plazo
                </th>
              </tr>
            </thead>
            <tbody className="tabular-nums">
              {EXAMPLES.map((example) => (
                <tr key={example.emergencyBalance.cents} className="border-b border-border last:border-0">
                  <td className="px-4 py-3 md:px-6">{formatMoney(example.emergencyBalance)}</td>
                  <td className="px-4 py-3 text-right">{formatMoney(example.emergency)}</td>
                  <td className="px-4 py-3 text-right md:px-6">{formatMoney(example.longTerm)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </InfoSection>
    </InfoPage>
  );
}
