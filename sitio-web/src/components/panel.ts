import { cva, type VariantProps } from "class-variance-authority";

/**
 * The single card look of the site. Applied as classes so each panel keeps its own element
 * (section, li, label, dl…); change it here and every panel follows.
 */
export const panelVariants = cva("rounded-xl border", {
  variants: {
    tone: {
      default: "border-border bg-card shadow-panel",
      /** Something to notice: the assigned strategy, a consent, a payment code. */
      highlight: "border-primary/40 bg-primary/5",
      /** Simulated third-party screens, such as the store terminal. */
      dashed: "border-dashed border-border bg-card",
    },
    size: {
      none: "",
      default: "p-4 md:p-5",
      lg: "p-5 md:p-6",
    },
  },
  defaultVariants: { tone: "default", size: "default" },
});

export type PanelVariants = VariantProps<typeof panelVariants>;
