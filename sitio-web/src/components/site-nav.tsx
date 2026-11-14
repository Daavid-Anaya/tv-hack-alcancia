"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/cuenta", label: "Mi cuenta" },
  { href: "/cartera", label: "Mi cartera" },
  { href: "/aportar", label: "Ahorrar" },
  { href: "/enviar", label: "Enviar" },
  { href: "/whatsapp", label: "WhatsApp (demo)" },
] as const;

const LINK_CLASS =
  "inline-flex min-h-11 items-center rounded-full px-4 text-sm font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring/50";

/** Full navigation from tablets up; phones keep a single shortcut to the account. */
export function SiteNav() {
  const pathname = usePathname();

  return (
    <>
      <nav aria-label="Principal" className="ml-auto hidden md:block">
        <ul className="flex items-center gap-1">
          {LINKS.map((link) => {
            const isCurrent = pathname === link.href;
            return (
              <li key={link.href}>
                <Link
                  href={link.href}
                  aria-current={isCurrent ? "page" : undefined}
                  className={cn(LINK_CLASS, isCurrent && "bg-muted text-foreground")}
                >
                  {link.label}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
      {pathname === "/cuenta" ? null : (
        <Link href="/cuenta" className={cn(LINK_CLASS, "ml-auto md:hidden")}>
          Mi cuenta
        </Link>
      )}
    </>
  );
}
