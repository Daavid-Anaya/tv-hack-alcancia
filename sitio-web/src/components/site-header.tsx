import Link from "next/link";
import { SiteNav } from "@/components/site-nav";

export function SiteHeader() {
  return (
    <header className="border-b border-border bg-background">
      <div className="mx-auto flex h-14 w-full max-w-6xl items-center gap-4 px-4 md:h-16 md:px-8">
        <Link href="/" className="text-lg font-semibold tracking-tight text-primary md:text-xl">
          Alcancía
        </Link>
        <SiteNav />
      </div>
    </header>
  );
}
