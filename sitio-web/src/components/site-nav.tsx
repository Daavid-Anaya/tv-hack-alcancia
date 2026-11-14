"use client";

import { MessageCircle, PiggyBank, Send, User, Wallet } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/cuenta", label: "Mi cuenta", icon: User },
  { href: "/cartera", label: "Mi cartera", icon: Wallet },
  { href: "/aportar", label: "Ahorrar", icon: PiggyBank },
  { href: "/enviar", label: "Enviar", icon: Send },
  { href: "/whatsapp", label: "WhatsApp (demo)", icon: MessageCircle },
] as const;

const LINK_CLASS =
  "inline-flex min-h-11 items-center gap-2 rounded-full px-4 text-sm font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground focus-visible:outline-none focus-visible:ring-3 focus-visible:ring-ring/50";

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
                  <link.icon className="hidden size-4 lg:block" aria-hidden strokeWidth={1.75} />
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
