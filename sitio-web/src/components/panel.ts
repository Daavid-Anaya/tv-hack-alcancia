import { cva, type VariantProps } from "class-variance-authority";

/**
 * The single card look of the site. Applied as classes so each panel keeps its own element
 * (section, li, label, dl…); change it here and every panel follows.
 */
export const panelVariants = cva("rounded-xl border", {
  variants: {
    tone: {
      default: "border-border bg-card shadow-panel",
      /** The one number of the screen: balances, the projected range. */
      hero: "border-primary/15 bg-linear-to-br from-primary/8 via-card to-card shadow-panel dark:border-primary/25 dark:from-primary/16",
      /** Supporting information that should not compete with the main cards. */
      subtle: "border-transparent bg-muted/60",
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
    /** Cards the whole surface of which is clickable (options, consents). */
    interactive: {
      true: "cursor-pointer transition-[translate,box-shadow,border-color,background-color] duration-150 hover:-translate-y-0.5 hover:border-primary/30 hover:shadow-panel-raised motion-reduce:transition-none motion-reduce:hover:translate-y-0",
      false: "",
    },
  },
  defaultVariants: { tone: "default", size: "default", interactive: false },
});

export type PanelVariants = VariantProps<typeof panelVariants>;
