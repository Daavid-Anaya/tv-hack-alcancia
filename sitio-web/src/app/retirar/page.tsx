import type { Metadata } from "next";
import { PageShell } from "@/components/page-shell";
import { WithdrawFlow } from "@/components/withdraw/withdraw-flow";

export const metadata: Metadata = {
  title: "Sacar dinero · Alcancía",
};

export default function WithdrawPage() {
  return (
    <PageShell width="focused">
      <WithdrawFlow />
    </PageShell>
  );
}
