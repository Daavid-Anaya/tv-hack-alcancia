import type { Metadata } from "next";
import { SiteHeader } from "@/components/site-header";
import { WalletView } from "@/components/wallet/wallet-view";

export const metadata: Metadata = {
  title: "Mi cartera · Alcancía",
};

export default function WalletPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto w-full max-w-md flex-1 px-4 py-8">
        <WalletView />
      </main>
    </>
  );
}
