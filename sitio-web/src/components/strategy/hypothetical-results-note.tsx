import { FlaskConical } from "lucide-react";
import type { StrategySummary } from "@/domain/strategy-results";
import { cn } from "@/lib/utils";

type NoteSource = Pick<StrategySummary, "disclaimer" | "trials">;

/** RN-13 and the engine README: every screen with results shows its disclaimer and the number of trials. */
export function HypotheticalResultsNote({
  results,
  className,
}: {
  readonly results: NoteSource;
  readonly className?: string;
}) {
  return (
    <p className={cn("text-xs text-muted-foreground", className)}>
      {results.disclaimer} Variantes probadas: {results.trials}. Probar muchas variantes eleva el riesgo de sobreajuste.
    </p>
  );
}

type SampleSource = Pick<StrategySummary, "isSample" | "name" | "experiment">;

/** Visible while a strategy shows the engine's example instead of its own results. */
export function SampleDataBadge({
  results,
  className,
}: {
  readonly results: SampleSource;
  readonly className?: string;
}) {
  if (!results.isSample) return null;
  return (
    <p
      className={cn(
        "inline-flex w-fit items-center gap-1.5 rounded-full border border-dashed border-primary/40 bg-primary/8 px-2.5 py-0.5 text-xs font-medium text-foreground",
        className,
      )}
    >
      <FlaskConical className="size-3.5 shrink-0 text-primary" aria-hidden />
      <span>
        Datos de ejemplo
        <span className="font-normal text-muted-foreground">
          {" "}
          · {results.name}, {results.experiment}
        </span>
      </span>
    </p>
  );
}
