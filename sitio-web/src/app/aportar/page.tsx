import type { Metadata } from "next";
import { ContributeFlow } from "@/components/contribute/contribute-flow";
import { PageShell } from "@/components/page-shell";

export const metadata: Metadata = {
  title: "Ahorrar para mí · Alcancía",
};

export default function ContributePage() {
  return (
    <PageShell width="focused">
      <ContributeFlow />
    </PageShell>
  );
}
