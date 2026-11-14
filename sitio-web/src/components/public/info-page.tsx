import Link from "next/link";
import type { ReactNode } from "react";
import { ChevronLeft } from "lucide-react";
import { PageShell } from "@/components/page-shell";
import { panelVariants } from "@/components/panel";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

/** One page of the public site (RF-22): title, a plain-language intro, its content and the way to start. */
export function InfoPage({
  title,
  intro,
  children,
}: {
  readonly title: string;
  readonly intro: ReactNode;
  readonly children: ReactNode;
}) {
  return (
    <PageShell width="wide">
      <article className="flex flex-col gap-10 lg:gap-12">
        <header className="flex max-w-3xl flex-col gap-3">
          <Link
            href="/"
            className="-ml-1 inline-flex min-h-11 w-fit items-center gap-1 text-sm text-muted-foreground hover:text-foreground"
          >
            <ChevronLeft className="size-4" aria-hidden />
            Inicio
          </Link>
          <h1 className="text-3xl font-normal leading-tight tracking-tight text-balance md:text-4xl">{title}</h1>
          <div className="text-lg text-muted-foreground">{intro}</div>
        </header>
        {children}
        <StartPanel />
      </article>
    </PageShell>
  );
}

/** A titled block inside an info page. */
export function InfoSection({
  id,
  title,
  children,
}: {
  readonly id: string;
  readonly title: string;
  readonly children: ReactNode;
}) {
  return (
    <section className="flex flex-col gap-4" aria-labelledby={id}>
      <h2 id={id} className="text-2xl font-normal tracking-tight">
        {title}
      </h2>
      {children}
    </section>
  );
}

function StartPanel() {
  return (
    <section
      className={cn(
        panelVariants({ tone: "hero" }),
        "flex flex-col gap-4 md:flex-row md:items-center md:justify-between",
      )}
      aria-labelledby="start-title"
    >
      <div className="flex flex-col gap-1">
        <h2 id="start-title" className="text-xl font-medium">
          Empieza con lo que puedas
        </h2>
        <p className="text-muted-foreground">Desde $50 pesos, sin descargar nada.</p>
      </div>
      <div className="flex flex-col gap-2 sm:flex-row">
        <Link href="/registro" className={buttonVariants({ size: "lg" })}>
          Empezar a ahorrar
        </Link>
        <Link href="/#calculadora" className={buttonVariants({ variant: "ghost", size: "lg" })}>
          Calcula cuánto tendrías
        </Link>
      </div>
    </section>
  );
}
