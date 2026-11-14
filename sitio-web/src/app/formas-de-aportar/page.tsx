import type { Metadata } from "next";
import Link from "next/link";
import { ArrowLeftRight, CalendarClock, CreditCard, Landmark, Send, Store } from "lucide-react";
import { IconBadge } from "@/components/icon-badge";
import { panelVariants } from "@/components/panel";
import { InfoPage, InfoSection } from "@/components/public/info-page";
import { cn } from "@/lib/utils";

export const metadata: Metadata = {
  title: "Formas de aportar · Alcancía",
};

const WAYS = [
  {
    icon: CalendarClock,
    title: "Ahorro programado",
    body: "Un monto fijo cada semana, quincena o mes, cargado a una tarjeta o cuenta a tu nombre. Solo con tu autorización expresa, con aviso antes de cada cargo, y lo pausas o cancelas cuando quieras.",
    href: "/ahorro-programado",
    link: "Ver mi ahorro programado",
  },
  {
    icon: Store,
    title: "Efectivo en OXXO",
    body: "Pides tu código en la web o por WhatsApp (opción 5) y pagas en caja. La comisión de OXXO se muestra en pesos antes de pagar y la pagas tú.",
    href: "/aportar",
    link: "Aportar",
  },
  {
    icon: Landmark,
    title: "Transferencia",
    body: "Transfiere desde tu banco a tu CLABE personal de Alcancía. También la puedes pedir por WhatsApp.",
    href: "/aportar",
    link: "Aportar",
  },
  {
    icon: CreditCard,
    title: "Tarjeta",
    body: "Aporta con tu tarjeta de débito desde la web.",
    href: "/aportar",
    link: "Aportar",
  },
  {
    icon: Send,
    title: "Desde Estados Unidos",
    body: "Al enviar dinero eliges un solo destino: tu familiar, tu propia cartera o la cartera de tu familiar si eres su aportante registrado.",
    href: "/enviar",
    link: "Enviar dinero",
  },
];

/** RF-22: ways to contribute (PRD sections 1, 2.1 and rules RN-01, RN-02, RN-04, RN-06, RN-08, RN-09, RN-22). */
export default function WaysToContributePage() {
  return (
    <InfoPage
      title="Formas de aportar"
      intro="Aporta desde $50 pesos, como te acomode. Alcancía no te cobra por aportar."
    >
      <InfoSection id="ways-title" title="Elige cómo">
        <ul className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          {WAYS.map((way) => (
            <li key={way.title} className={cn(panelVariants(), "flex flex-col gap-2")}>
              <IconBadge icon={way.icon} className="mb-1" />
              <p className="font-medium">{way.title}</p>
              <p className="flex-1 text-sm text-muted-foreground">{way.body}</p>
              <Link
                href={way.href}
                className="inline-flex min-h-11 w-fit items-center text-sm font-medium text-primary underline-offset-4 hover:underline"
              >
                {way.link}
              </Link>
            </li>
          ))}
        </ul>
      </InfoSection>

      <InfoSection id="rules-title" title="Lo que pasa con cada peso">
        <div className={cn(panelVariants({ tone: "subtle" }), "flex max-w-3xl items-start gap-3")}>
          <IconBadge icon={ArrowLeftRight} />
          <ul className="flex flex-col gap-2 text-muted-foreground">
            <li>Tu ahorro vive en dólares. Lo que aportas en pesos se convierte al tipo de cambio del momento.</li>
            <li>
              Antes de confirmar ves el tipo de cambio que aplicamos, el de referencia (FIX de Banxico) y la diferencia
              en pesos.
            </li>
            <li>Cada aportación se reparte entre tus dos bolsas, salvo que elijas una: entonces va completa ahí.</li>
            <li>Las comisiones de terceros, como la de OXXO, se muestran en pesos antes de pagar.</li>
          </ul>
        </div>
      </InfoSection>
    </InfoPage>
  );
}
