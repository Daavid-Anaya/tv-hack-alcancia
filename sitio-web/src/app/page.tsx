import Link from "next/link";
import { PageShell } from "@/components/page-shell";
import { buttonVariants } from "@/components/ui/button";
import { panelVariants } from "@/components/panel";
import { Coins, Receipt, ShieldCheck, Smartphone } from "lucide-react";
import { IconBadge } from "@/components/icon-badge";

const HIGHLIGHTS = [
  { icon: Coins, title: "Desde $50 pesos", body: "Aporta cuando puedas: efectivo en OXXO, transferencia o tarjeta." },
  {
    icon: ShieldCheck,
    title: "A tu nombre, en dólares",
    body: "Tu dinero se invierte a tu nombre y siempre ves tu saldo en dólares y en pesos.",
  },
  { icon: Smartphone, title: "Sin descargar nada", body: "Desde este sitio o por nuestro WhatsApp oficial." },
  { icon: Receipt, title: "Comisión de 0.53 % al año", body: "Todo costo se muestra en dinero antes de confirmar." },
];

/** Public entry point of the demo (RF-22, F1 step 1). */
export default function HomePage() {
  return (
    <PageShell width="wide">
      <div className="flex flex-col gap-10 lg:gap-12">
        <div className="grid gap-8 md:gap-10 lg:grid-cols-2 lg:items-center lg:gap-16 lg:py-8">
          <section className="flex flex-col gap-4 md:gap-6">
            <h1 className="text-3xl font-normal tracking-tight leading-tight text-balance md:text-5xl">
              Ahorra para tu retiro, con lo que puedas y cuando puedas.
            </h1>
            <p className="text-lg text-muted-foreground md:text-xl">Sin trámites y con todo a la vista.</p>
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
              <Link href="/registro" className={buttonVariants({ size: "lg" })}>
                Empezar a ahorrar
              </Link>
              <Link href="/cuenta" className={buttonVariants({ variant: "ghost" })}>
                Ya tengo cuenta
              </Link>
            </div>
          </section>

          <ul className="grid gap-3 sm:grid-cols-2 md:gap-4">
            {HIGHLIGHTS.map((highlight) => (
              <li key={highlight.title} className={panelVariants()}>
                <IconBadge icon={highlight.icon} className="mb-3" />
                <p className="font-medium">{highlight.title}</p>
                <p className="text-sm text-muted-foreground">{highlight.body}</p>
              </li>
            ))}
          </ul>
        </div>

        <p className="max-w-3xl text-xs text-muted-foreground">
          Demo del hackathon: no se mueve dinero real y las cifras son de ejemplo. Nuestro único WhatsApp y sitio son
          los oficiales; nunca te pediremos tu NIP.
        </p>
      </div>
    </PageShell>
  );
}
