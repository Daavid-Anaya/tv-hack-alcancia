import { STRATEGY_SERIES, type SeriesInfo } from "@/domain/strategy-results";

export interface SeriesStyle {
  readonly color: string;
  readonly width: number;
  /** SVG dash pattern, so two neutral series differ by more than color. */
  readonly dash?: string;
}

/** Colors validated with the dataviz palette script; see --series-* in globals.css. */
const STRATEGY_STYLE: SeriesStyle = { color: "var(--series-strategy)", width: 2.5 };
const BENCHMARK_STYLE: SeriesStyle = { color: "var(--series-reference)", width: 1.5 };
const COMPARISON_STYLES: readonly SeriesStyle[] = [
  { color: "var(--series-orange)", width: 1.5 },
  { color: "var(--series-aqua)", width: 1.5 },
  { color: "var(--series-reference)", width: 1.5, dash: "5 4" },
];

/**
 * The strategy is the protagonist (brand color, thicker); comparisons are thinner and muted.
 * Styles follow the series, never its position on screen, so hiding one does not repaint the rest.
 */
export function seriesStyles(series: readonly SeriesInfo[], benchmark: string): Record<string, SeriesStyle> {
  let comparison = 0;
  return Object.fromEntries(
    series.map(({ key }) => {
      if (key === STRATEGY_SERIES) return [key, STRATEGY_STYLE];
      if (key === benchmark) return [key, BENCHMARK_STYLE];
      const style = COMPARISON_STYLES[comparison % COMPARISON_STYLES.length];
      comparison += 1;
      return [key, style];
    }),
  );
}
