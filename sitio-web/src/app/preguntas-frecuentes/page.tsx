import type { Metadata } from "next";
import { ChevronDown } from "lucide-react";
import { panelVariants } from "@/components/panel";
import { InfoPage } from "@/components/public/info-page";
import { cn } from "@/lib/utils";

export const metadata: Metadata = {
  title: "Preguntas frecuentes · Alcancía",
};

/** Answers taken from the PRD rules and the team's decisions (sections 2.2, 6 and 8). */
const QUESTIONS = [
  {
    question: "¿Cuánto cobra Alcancía?",
    answer:
      "La comisión del fondo es de 0.53 % al año sobre tu saldo. Alcancía no cobra por aportar. Los costos de terceros, como la comisión de OXXO, el envío o el margen del tipo de cambio, se muestran en dinero antes de confirmar.",
  },
  {
    question: "¿En qué moneda está mi ahorro?",
    answer:
      "En dólares. Lo que aportas en pesos se convierte al tipo de cambio del momento, que ves antes de confirmar. El riesgo del tipo de cambio lo asumes tú, por eso tu saldo siempre se muestra en dólares y en pesos.",
  },
  {
    question: "¿Cuánto es lo mínimo para aportar?",
    answer:
      "$50 pesos. Los máximos dependen de la cuenta con la que pagas y de las reglas de la distribuidora; te mostramos los límites que te aplican y te avisamos antes de llegar al tope.",
  },
  {
    question: "¿Necesito descargar una app?",
    answer: "No. Usas Alcancía desde este sitio o por nuestro WhatsApp oficial.",
  },
  {
    question: "¿Puedo dividir un envío entre mi familia y mi ahorro?",
    answer:
      "No. Cada envío es una sola operación con un solo destino: tu familiar, tu propia cartera o la cartera de tu familiar si eres su aportante. El ahorro programado va como operación aparte.",
  },
  {
    question: "¿Puedo sacar mi dinero antes de los 65?",
    answer:
      "Sí. La bolsa de emergencias se retira sin castigo. La de largo plazo también se puede retirar sin penalización, con una espera de 10 días y una confirmación adicional. El dinero solo sale a una cuenta o tarjeta a tu nombre, y nunca por WhatsApp.",
  },
  {
    question: "¿Tiene beneficio fiscal?",
    answer:
      "No. La bolsa de largo plazo es ahorro voluntario sin beneficio fiscal. No es un plan de pensiones con penalización.",
  },
  {
    question: "¿Puedo cambiar de estrategia?",
    answer:
      "Sí, por cualquiera de las otras, de mayor o menor riesgo. Confirmas que es tu decisión, la validas con un código por SMS y queda registrada.",
  },
  {
    question: "¿Los resultados están garantizados?",
    answer:
      "No. Las cifras de las estrategias son resultados hipotéticos de un backtest, con el número de variantes probadas y el aviso de riesgo de sobreajuste. Nunca prometemos ganarle al mercado.",
  },
  {
    question: "¿Mi familiar puede aportar a mi cartera?",
    answer:
      "Sí, como aportante registrado. Tú lo aceptas, él verifica su identidad y declara su relación. Solo puede depositar, nunca retirar, y el dinero que aporta es tuyo.",
  },
  {
    question: "¿Quién cuida mi dinero?",
    answer:
      "Se invierte a tu nombre a través de una operadora o distribuidora de fondos autorizada por la CNBV. El dinero lo mueven y custodian entidades reguladas.",
  },
];

/** RF-22: frequently asked questions, as native disclosure widgets. */
export default function FaqPage() {
  return (
    <InfoPage title="Preguntas frecuentes" intro="Lo que más nos preguntan, en pocas palabras.">
      <div className="flex max-w-3xl flex-col gap-3">
        {QUESTIONS.map((item) => (
          <details key={item.question} className={cn(panelVariants(), "group p-0 md:p-0")}>
            <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3 px-4 py-3 font-medium md:px-6 md:py-4 [&::-webkit-details-marker]:hidden">
              {item.question}
              <ChevronDown
                className="size-5 shrink-0 text-muted-foreground transition-transform group-open:rotate-180"
                aria-hidden
              />
            </summary>
            <p className="px-4 pb-4 text-muted-foreground md:px-6 md:pb-5">{item.answer}</p>
          </details>
        ))}
      </div>
    </InfoPage>
  );
}
