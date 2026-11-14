// Turns each strategy.json exported by the backtest engine into the light files the app ships.
// Usage: pnpm strategies (after replacing a file in data/strategies/ or editing data/strategies/sources.json).
import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { summarize } from "../src/domain/strategy-results.ts";
import { toStrategyReport } from "../src/infrastructure/strategy-export.ts";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const dataDir = join(root, "data", "strategies");
const outDir = join(root, "src", "infrastructure", "strategy-results");
const reportsDir = join(outDir, "reports");

const sources = JSON.parse(readFileSync(join(dataDir, "sources.json"), "utf8"));
rmSync(reportsDir, { recursive: true, force: true });
mkdirSync(reportsDir, { recursive: true });

const summaries = {};
for (const [strategyId, source] of Object.entries(sources)) {
  // One report per export file: strategies sharing a file (the example) share its report.
  const reportId = dirname(source.export).replaceAll("/", "-");
  const raw = JSON.parse(readFileSync(join(dataDir, source.export), "utf8"));
  const report = toStrategyReport(raw, { benchmark: source.benchmark, isSample: source.isSample });
  writeFileSync(join(reportsDir, `${reportId}.json`), JSON.stringify(report));
  summaries[strategyId] = summarize(report, reportId);
  console.log(`${strategyId}: ${source.export} -> reports/${reportId}.json`);
}
writeFileSync(join(outDir, "summaries.json"), `${JSON.stringify(summaries, null, 2)}\n`);
