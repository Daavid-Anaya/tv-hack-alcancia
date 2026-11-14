import type { Metadata } from "next";
import { PageShell } from "@/components/page-shell";
import { SavingManager } from "@/components/saving/saving-manager";

export const metadata: Metadata = {
  title: "Ahorro programado · Alcancía",
};

export default function ScheduledSavingPage() {
  return (
    <PageShell width="focused">
      <SavingManager />
    </PageShell>
  );
}
