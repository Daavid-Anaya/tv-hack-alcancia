import type { Metadata } from "next";
import { PageShell } from "@/components/page-shell";
import { WhatsAppDemo } from "@/components/whatsapp/whatsapp-demo";

export const metadata: Metadata = {
  title: "WhatsApp (simulado) · Alcancía",
};

export default function WhatsAppPage() {
  return (
    <PageShell width="wide">
      <WhatsAppDemo />
    </PageShell>
  );
}
