import type { Metadata } from "next";
import { PageShell } from "@/components/page-shell";
import { WalletView } from "@/components/wallet/wallet-view";

export const metadata: Metadata = {
  title: "Mi cartera · Alcancía",
};

export default function WalletPage() {
  return (
    <PageShell width="wide">
      <WalletView />
    </PageShell>
  );
}
