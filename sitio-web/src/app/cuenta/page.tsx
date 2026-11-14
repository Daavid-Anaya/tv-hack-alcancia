import type { Metadata } from "next";
import { AccountHome } from "@/components/account/account-home";
import { SiteHeader } from "@/components/site-header";

export const metadata: Metadata = {
  title: "Mi cuenta · Alcancía",
};

export default function AccountPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto w-full max-w-md flex-1 px-4 py-8">
        <AccountHome />
      </main>
    </>
  );
}
