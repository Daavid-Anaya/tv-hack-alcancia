import type { Metadata } from "next";
import { SendMoneyFlow } from "@/components/send/send-money-flow";
import { SiteHeader } from "@/components/site-header";

export const metadata: Metadata = {
  title: "Enviar dinero · Alcancía",
};

export default function SendMoneyPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto w-full max-w-md flex-1 px-4 py-8">
        <SendMoneyFlow />
      </main>
    </>
  );
}
