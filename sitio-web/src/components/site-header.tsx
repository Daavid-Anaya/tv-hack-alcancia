import { PiggyBank } from "lucide-react";
import Link from "next/link";
import { SiteNav } from "@/components/site-nav";

export function SiteHeader() {
  return (
    <header className="border-b border-border bg-card">
      <div className="mx-auto flex h-14 w-full max-w-6xl items-center gap-4 px-4 md:h-16 md:px-8">
        <Link href="/" className="flex items-center gap-2 text-lg font-medium tracking-tight md:text-xl">
          <span className="flex size-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
            <PiggyBank className="size-5" aria-hidden strokeWidth={1.75} />
          </span>
          Alcancía
        </Link>
        <SiteNav />
      </div>
    </header>
  );
}
