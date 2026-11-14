import type { Metadata } from "next";
import { ContributeFlow } from "@/components/contribute/contribute-flow";
import { SiteHeader } from "@/components/site-header";

export const metadata: Metadata = {
  title: "Ahorrar para mí · Alcancía",
};

export default function ContributePage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto w-full max-w-md flex-1 px-4 py-8">
        <ContributeFlow />
      </main>
    </>
  );
}
