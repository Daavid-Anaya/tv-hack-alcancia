import type { Metadata } from "next";
import { Globe, MessageCircle, UserRound } from "lucide-react";
import { IconBadge } from "@/components/icon-badge";
import { panelVariants } from "@/components/panel";
import { InfoPage, InfoSection } from "@/components/public/info-page";

export const metadata: Metadata = {
  title: "Cómo funciona · Alcancía",
};

const STEPS = [
  {
    title: "Abre tu cuenta con tu celular",
    body: "Te mandamos un código por SMS y confirmas quién eres con tu INE, pasaporte mexicano o matrícula consular y una selfie de 3 segundos.",
  },
  {
    title: "Contesta 5 preguntas",
    body: "Con tus respuestas sabemos tu perfil de riesgo y te asignamos una estrategia: KHATAR, TAVAN o KIVUN. Nadie invierte sin perfil.",
  },
  {
    title: "Ahorra como te acomode",
    body: "Con un ahorro programado que tú autorizas, o cuando puedas: en efectivo en OXXO, por transferencia o con tarjeta, desde $50 pesos.",
  },
  {
    title: "Tu dinero se invierte a tu nombre",
    body: "En dólares, repartido en dos bolsas: emergencias, para sacarlo rápido, y largo plazo, para tu retiro.",
  },
  {
    title: "Todo a la vista",
    body: "Ves tu saldo en dólares y en pesos, tu estrategia, la comisión y cada costo antes de confirmar. Cada movimiento te llega como aviso.",
  },
];

const DOORS = [
  {
    icon: Globe,
    title: "Sitio público",
    body: "Para conocer Alcancía, calcular cuánto tendrías y empezar.",
  },
  {
    icon: UserRound,
    title: "Tu cuenta en la web",
    body: "Para enviar, aportar, ver tu cartera, cambiar tu estrategia y retirar. Es la única puerta por la que sale dinero.",
  },
  {
    icon: MessageCircle,
    title: "WhatsApp oficial",
    body: "Para quien no quiere entrar a ninguna página: avisos, consultas y datos para pagar. Nunca saca dinero.",
  },
];

/** RF-22: how Alcancía works (PRD sections 1, 2.1, 2.3 and 9). */
export default function HowItWorksPage() {
  return (
    <InfoPage
      title="Cómo funciona"
      intro="Ahorrar para el retiro sin trámites, con lo que puedas y cuando puedas, desde la web o por WhatsApp, sin descargar ninguna app."
    >
      <InfoSection id="steps-title" title="En cinco pasos">
        <ol className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          {STEPS.map((step, index) => (
            <li key={step.title} className={panelVariants()}>
              <span className="mb-3 flex size-8 items-center justify-center rounded-full bg-primary text-sm font-medium text-primary-foreground">
                {index + 1}
              </span>
              <p className="font-medium">{step.title}</p>
              <p className="text-sm text-muted-foreground">{step.body}</p>
            </li>
          ))}
        </ol>
      </InfoSection>

      <InfoSection id="automatic-title" title="Un ahorro que ya viene propuesto">
        <div className="flex max-w-3xl flex-col gap-3 text-muted-foreground">
          <p>
            Al registrarte ves un ahorro programado ya propuesto, por ejemplo un monto fijo cada quincena. Para
            activarlo autorizas de forma expresa el cargo a una tarjeta o cuenta tuya. Nunca se cobra nada sin esa
            autorización.
          </p>
          <p>Te avisamos antes de cada cargo, y lo pausas, lo cambias o lo cancelas con un toque.</p>
          <p>
            Si vives en Estados Unidos y envías dinero a tu familia, cada envío es una sola operación con un solo
            destino: el ahorro no se toma del envío, va como operación aparte.
          </p>
        </div>
      </InfoSection>

      <InfoSection id="doors-title" title="Tres puertas, una misma cuenta">
        <ul className="grid gap-3 md:grid-cols-3">
          {DOORS.map((door) => (
            <li key={door.title} className={panelVariants()}>
              <IconBadge icon={door.icon} className="mb-3" />
              <p className="font-medium">{door.title}</p>
              <p className="text-sm text-muted-foreground">{door.body}</p>
            </li>
          ))}
        </ul>
      </InfoSection>
    </InfoPage>
  );
}
