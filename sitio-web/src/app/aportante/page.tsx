import type { Metadata } from "next";
import { ContributorInvitations } from "@/components/contributors/contributor-invitations";
import { PageShell } from "@/components/page-shell";

export const metadata: Metadata = {
  title: "Aportar a un familiar · Alcancía",
};

export default function ContributorPage() {
  return (
    <PageShell width="focused">
      <ContributorInvitations />
    </PageShell>
  );
}
