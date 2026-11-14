import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="border-b border-border">
      <div className="mx-auto flex h-14 w-full max-w-md items-center px-4">
        <Link href="/" className="text-lg font-semibold tracking-tight text-primary">
          Alcancía
        </Link>
      </div>
    </header>
  );
}
