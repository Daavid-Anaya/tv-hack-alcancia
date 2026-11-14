import type { ReactNode } from "react";
import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import { cn } from "@/lib/utils";

/**
 * Page widths shared by every route.
 * - focused: one-task flows; a readable column, framed as a card from tablets up.
 * - wide: overviews; multi-column layouts that use the screen on tablets and desktops.
 */
const LAYOUT = {
  focused: {
    frame: "md:px-8 md:py-12",
    main: "max-w-md md:max-w-xl md:rounded-2xl md:border md:border-border md:bg-card md:p-10 md:shadow-panel",
  },
  wide: {
    frame: "",
    main: "max-w-6xl md:px-8 md:py-10 lg:py-12",
  },
} as const;

export type PageWidth = keyof typeof LAYOUT;

export function PageShell({ width, children }: { readonly width: PageWidth; readonly children: ReactNode }) {
  const layout = LAYOUT[width];
  return (
    <>
      <SiteHeader />
      <div className={cn("flex flex-1 flex-col", layout.frame)}>
        <main className={cn("mx-auto w-full px-4 py-8", layout.main)}>{children}</main>
      </div>
      <SiteFooter />
    </>
  );
}
