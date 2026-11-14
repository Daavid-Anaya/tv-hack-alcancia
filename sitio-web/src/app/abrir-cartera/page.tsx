import type { Metadata } from "next";
import { PageShell } from "@/components/page-shell";
import { WalletOpeningFlow } from "@/components/wallet-opening/wallet-opening-flow";

export const metadata: Metadata = {
  title: "Abre tu cartera · Alcancía",
};

export default function WalletOpeningPage() {
  return (
    <PageShell width="focused">
      <WalletOpeningFlow />
    </PageShell>
  );
}
