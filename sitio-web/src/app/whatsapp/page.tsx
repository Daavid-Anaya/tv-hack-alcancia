import type { Metadata } from "next";
import { SiteHeader } from "@/components/site-header";
import { WhatsAppDemo } from "@/components/whatsapp/whatsapp-demo";

export const metadata: Metadata = {
  title: "WhatsApp (simulado) · Alcancía",
};

export default function WhatsAppPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto w-full max-w-md flex-1 px-4 py-8">
        <WhatsAppDemo />
      </main>
    </>
  );
}
