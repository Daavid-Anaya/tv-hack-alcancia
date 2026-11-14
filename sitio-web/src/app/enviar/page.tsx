import type { Metadata } from "next";
import { SendMoneyFlow } from "@/components/send/send-money-flow";
import { PageShell } from "@/components/page-shell";

export const metadata: Metadata = {
  title: "Enviar dinero · Alcancía",
};

export default function SendMoneyPage() {
  return (
    <PageShell width="focused">
      <SendMoneyFlow />
    </PageShell>
  );
}
