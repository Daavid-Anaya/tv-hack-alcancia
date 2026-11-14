import type { Metadata } from "next";
import { RegistrationWizard } from "@/components/registration/registration-wizard";
import { PageShell } from "@/components/page-shell";

export const metadata: Metadata = {
  title: "Regístrate · Alcancía",
};

export default function RegistrationPage() {
  return (
    <PageShell width="focused">
      <RegistrationWizard />
    </PageShell>
  );
}
