import Link from "next/link";
import { ArrowRight, Coins, Receipt, ShieldCheck, Smartphone } from "lucide-react";
import { IconBadge } from "@/components/icon-badge";
import { PageShell } from "@/components/page-shell";
import { panelVariants } from "@/components/panel";
import { PUBLIC_PAGES } from "@/components/public/public-pages";
import { SavingsCalculator } from "@/components/public/savings-calculator";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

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

/** Public entry point (RF-22, F1 step 1): what Alcancía is, the calculator and the rest of the site. */
export default function HomePage() {
  return (
    <PageShell width="wide">
      <div className="flex flex-col gap-12 lg:gap-16">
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
              <Link href="#calculadora" className={buttonVariants({ variant: "ghost" })}>
                Calcula cuánto tendrías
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

        <section id="calculadora" className="flex scroll-mt-6 flex-col gap-4" aria-labelledby="calculator-section">
          <div className="flex flex-col gap-1">
            <h2 id="calculator-section" className="text-2xl font-normal tracking-tight">
              ¿Cuánto podrías juntar?
            </h2>
            <p className="text-muted-foreground">
              Elige cuánto ahorrarías y cada cuándo. Siempre es un rango, no una promesa.
            </p>
          </div>
          <SavingsCalculator />
        </section>

        <section className="flex flex-col gap-4" aria-labelledby="discover-title">
          <h2 id="discover-title" className="text-2xl font-normal tracking-tight">
            Conoce Alcancía
          </h2>
          <ul className="grid gap-3 sm:grid-cols-2 md:gap-4 lg:grid-cols-3">
            {PUBLIC_PAGES.map((page) => (
              <li key={page.href} className="flex">
                <Link
                  href={page.href}
                  className={cn(panelVariants({ interactive: true }), "group flex flex-1 flex-col gap-2")}
                >
                  <IconBadge icon={page.icon} className="mb-1" />
                  <span className="flex items-center gap-1.5 font-medium">
                    {page.title}
                    <ArrowRight
                      className="size-4 text-muted-foreground transition-transform group-hover:translate-x-0.5"
                      aria-hidden
                    />
                  </span>
                  <span className="text-sm text-muted-foreground">{page.summary}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </PageShell>
  );
}
