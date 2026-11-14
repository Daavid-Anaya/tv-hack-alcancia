import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { PageShell } from "@/components/page-shell";
import { StrategyReportView } from "@/components/strategy/strategy-report-view";
import { STRATEGIES, type Strategy } from "@/domain/strategy";
import { loadStrategyReport } from "@/infrastructure/strategy-report-loader";

type Params = Promise<{ id: string }>;

export function generateStaticParams() {
  return STRATEGIES.map((strategy) => ({ id: strategy.id }));
}

function findStrategy(id: string): Strategy {
  const strategy = STRATEGIES.find((candidate) => candidate.id === id);
  if (!strategy) notFound();
  return strategy;
}

export async function generateMetadata({ params }: { params: Params }): Promise<Metadata> {
  const strategy = findStrategy((await params).id);
  return { title: `${strategy.name} · Resultados hipotéticos · Alcancía` };
}

export default async function StrategyPage({ params }: { params: Params }) {
  const strategy = findStrategy((await params).id);
  const report = await loadStrategyReport(strategy.id);
  return (
    <PageShell width="wide">
      <StrategyReportView strategy={strategy} report={report} />
    </PageShell>
  );
}
