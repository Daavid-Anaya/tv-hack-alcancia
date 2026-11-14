import type { Metadata } from "next";
import { SiteHeader } from "@/components/site-header";
import { WalletOpeningFlow } from "@/components/wallet-opening/wallet-opening-flow";

export const metadata: Metadata = {
  title: "Abre tu cartera · Alcancía",
};

export default function WalletOpeningPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto w-full max-w-md flex-1 px-4 py-8">
        <WalletOpeningFlow />
      </main>
    </>
  );
}
