import type { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

const TONE = {
  primary: "bg-primary/10 text-primary",
  positive: "bg-positive/10 text-positive",
  muted: "bg-muted text-muted-foreground",
} as const;

/** Decorative icon in a soft circle; the text next to it carries the meaning. */
export function IconBadge({
  icon: Icon,
  tone = "primary",
  className,
}: {
  readonly icon: LucideIcon;
  readonly tone?: keyof typeof TONE;
  readonly className?: string;
}) {
  return (
    <span className={cn("flex size-10 shrink-0 items-center justify-center rounded-full", TONE[tone], className)}>
      <Icon className="size-5" aria-hidden strokeWidth={1.75} />
    </span>
  );
}
