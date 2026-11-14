import type { Metadata } from "next";
import { PageShell } from "@/components/page-shell";
import { ChangeStrategyFlow } from "@/components/strategy/change-strategy-flow";

export const metadata: Metadata = {
  title: "Mi estrategia · Alcancía",
};

export default function MyStrategyPage() {
  return (
    <PageShell width="focused">
      <ChangeStrategyFlow />
    </PageShell>
  );
}
