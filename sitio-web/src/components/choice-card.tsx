import type { LucideIcon } from "lucide-react";
import type { ComponentProps, ReactNode } from "react";
import { IconBadge } from "@/components/icon-badge";
import { panelVariants } from "@/components/panel";
import { cn } from "@/lib/utils";

interface ChoiceCardProps extends Omit<ComponentProps<"input">, "type" | "className" | "title"> {
  readonly title: ReactNode;
  readonly hint?: ReactNode;
  /** Optional picture of the option; the title still says it in words. */
  readonly icon?: LucideIcon;
}

/** Large radio option: the whole card is tappable (RNF-01). */
export function ChoiceCard({ title, hint, icon, ...inputProps }: ChoiceCardProps) {
  return (
    <label
      className={cn(
        panelVariants(),
        "flex min-h-11 cursor-pointer items-start gap-3 transition-colors has-[:checked]:border-primary has-[:checked]:bg-primary/5 has-[:focus-visible]:ring-3 has-[:focus-visible]:ring-ring/50",
      )}
    >
      <input type="radio" className="mt-0.5 size-5 shrink-0 accent-primary" {...inputProps} />
      {icon ? <IconBadge icon={icon} className="-my-0.5" /> : null}
      <span className="flex flex-col gap-1">
        <span className="text-base font-medium">{title}</span>
        {hint ? <span className="text-sm text-muted-foreground">{hint}</span> : null}
      </span>
    </label>
  );
}
