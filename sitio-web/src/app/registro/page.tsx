import type { Metadata } from "next";
import { RegistrationWizard } from "@/components/registration/registration-wizard";
import { SiteHeader } from "@/components/site-header";

export const metadata: Metadata = {
  title: "Regístrate · Alcancía",
};

export default function RegistrationPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto w-full max-w-md flex-1 px-4 py-8">
        <RegistrationWizard />
      </main>
    </>
  );
}
