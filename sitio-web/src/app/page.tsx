import Link from "next/link";
import { SiteHeader } from "@/components/site-header";
import { buttonVariants } from "@/components/ui/button";

const HIGHLIGHTS = [
  { title: "Desde $50 pesos", body: "Aporta cuando puedas: efectivo en OXXO, transferencia o tarjeta." },
  { title: "A tu nombre, en dólares", body: "Tu dinero se invierte a tu nombre y siempre ves tu saldo en dólares y en pesos." },
  { title: "Sin descargar nada", body: "Desde este sitio o por nuestro WhatsApp oficial." },
  { title: "Comisión de 0.53 % al año", body: "Todo costo se muestra en dinero antes de confirmar." },
];

/** Public entry point of the demo (RF-22, F1 step 1). */
export default function HomePage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto flex w-full max-w-md flex-1 flex-col gap-8 px-4 py-10">
        <section className="flex flex-col gap-4">
          <h1 className="text-3xl font-semibold leading-tight">Ahorra para tu retiro, con lo que puedas y cuando puedas.</h1>
          <p className="text-lg text-muted-foreground">Sin trámites y con todo a la vista.</p>
          <div className="flex flex-col gap-2">
            <Link href="/registro" className={buttonVariants({ size: "lg" })}>
              Empezar a ahorrar
            </Link>
            <Link href="/cuenta" className={buttonVariants({ variant: "ghost" })}>
              Ya tengo cuenta
            </Link>
          </div>
        </section>

        <ul className="grid gap-3">
          {HIGHLIGHTS.map((highlight) => (
            <li key={highlight.title} className="rounded-xl border border-border p-4">
              <p className="font-medium">{highlight.title}</p>
              <p className="text-sm text-muted-foreground">{highlight.body}</p>
            </li>
          ))}
        </ul>

        <p className="text-xs text-muted-foreground">
          Demo del hackathon: no se mueve dinero real y las cifras son de ejemplo. Nuestro único WhatsApp y sitio son los
          oficiales; nunca te pediremos tu NIP.
        </p>
      </main>
    </>
  );
}
