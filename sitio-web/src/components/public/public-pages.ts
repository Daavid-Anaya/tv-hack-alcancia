import { CircleHelp, Coins, Layers, ListChecks, ShieldCheck, TrendingUp, Users, type LucideIcon } from "lucide-react";

export interface PublicPage {
  readonly href: string;
  readonly title: string;
  readonly summary: string;
  readonly icon: LucideIcon;
}

/** RF-22 / PRD section 9: the sections of the public site, in the order of the site map. */
export const PUBLIC_PAGES: readonly PublicPage[] = [
  {
    href: "/como-funciona",
    title: "Cómo funciona",
    summary: "Abres tu cuenta, ahorras con lo que puedas y tu dinero se invierte a tu nombre, en dólares.",
    icon: ListChecks,
  },
  {
    href: "/para-quien",
    title: "Para quién",
    summary: "Para quien trabaja en una empresa, por su cuenta o en Estados Unidos, y para su familia.",
    icon: Users,
  },
  {
    href: "/formas-de-aportar",
    title: "Formas de aportar",
    summary: "Ahorro programado, efectivo en OXXO, transferencia o tarjeta, desde $50 pesos.",
    icon: Coins,
  },
  {
    href: "/estrategias",
    title: "Estrategias y proyección",
    summary: "Tres estrategias, una por perfil de riesgo, y cuánto podrías tener a los 65.",
    icon: TrendingUp,
  },
  {
    href: "/dos-bolsas",
    title: "Dos bolsas",
    summary: "Emergencias para sacarlo rápido y largo plazo para tu retiro.",
    icon: Layers,
  },
  {
    href: "/seguridad",
    title: "Seguridad",
    summary: "Un solo sitio y un solo WhatsApp oficiales. Tu dinero solo sale a tu nombre.",
    icon: ShieldCheck,
  },
  {
    href: "/preguntas-frecuentes",
    title: "Preguntas frecuentes",
    summary: "Comisión, moneda, retiros, aportantes y más.",
    icon: CircleHelp,
  },
];
