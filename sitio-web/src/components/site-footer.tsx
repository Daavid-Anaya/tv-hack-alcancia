import Link from "next/link";
import { PUBLIC_PAGES } from "@/components/public/public-pages";

const ACCOUNT_LINKS = [
  { href: "/registro", label: "Empezar a ahorrar" },
  { href: "/cuenta", label: "Mi cuenta" },
  { href: "/cartera", label: "Mi cartera" },
  { href: "/aportar", label: "Aportar" },
  { href: "/ahorro-programado", label: "Ahorro programado" },
  { href: "/enviar", label: "Enviar dinero" },
  { href: "/mi-estrategia", label: "Mi estrategia" },
  { href: "/retirar", label: "Retirar" },
] as const;

const LINK_CLASS =
  "inline-flex min-h-11 items-center text-sm text-muted-foreground underline-offset-4 hover:text-foreground hover:underline md:min-h-9";

/** PRD section 9: the site map, reachable from every page. */
export function SiteFooter() {
  return (
    <footer className="border-t border-border bg-card">
      <div className="mx-auto grid w-full max-w-6xl gap-8 px-4 py-10 md:grid-cols-[2fr_1fr] md:px-8">
        <nav aria-label="Conoce Alcancía">
          <p className="mb-2 text-sm font-medium">Conoce Alcancía</p>
          <ul className="grid gap-x-6 sm:grid-cols-2">
            <li>
              <Link href="/#calculadora" className={LINK_CLASS}>
                Calculadora
              </Link>
            </li>
            {PUBLIC_PAGES.map((page) => (
              <li key={page.href}>
                <Link href={page.href} className={LINK_CLASS}>
                  {page.title}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <nav aria-label="Tu cuenta">
          <p className="mb-2 text-sm font-medium">Tu cuenta</p>
          <ul className="grid gap-x-6 sm:grid-cols-2 md:grid-cols-1">
            {ACCOUNT_LINKS.map((link) => (
              <li key={link.href}>
                <Link href={link.href} className={LINK_CLASS}>
                  {link.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <p className="text-xs text-muted-foreground md:col-span-2">
          Demo del hackathon: no se mueve dinero real y las cifras son de ejemplo. Nuestro único WhatsApp y sitio son
          los oficiales; nunca te pediremos tu NIP.
        </p>
      </div>
    </footer>
  );
}
