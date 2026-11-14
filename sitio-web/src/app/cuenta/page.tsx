import type { Metadata } from "next";
import { AccountHome } from "@/components/account/account-home";
import { PageShell } from "@/components/page-shell";

export const metadata: Metadata = {
  title: "Mi cuenta · Alcancía",
};

export default function AccountPage() {
  return (
    <PageShell width="wide">
      <AccountHome />
    </PageShell>
  );
}
