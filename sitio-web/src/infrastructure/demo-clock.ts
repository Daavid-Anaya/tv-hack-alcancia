import type { Clock } from "@/application/ports/system-ports";
import type { KeyValueStorage } from "./local-storage-account-repository";

const DAY_MS = 24 * 60 * 60 * 1000;

/**
 * Real time plus an offset the presenter can move forward, so the demo can show what happens
 * after a waiting period (RN-16) without waiting. The offset survives reloads.
 */
export class DemoClock implements Clock {
  static readonly KEY = "alcancia-demo:clock-offset-ms";

  constructor(
    private readonly storage: KeyValueStorage,
    private readonly realNow: () => Date = () => new Date(),
  ) {}

  private offsetMs(): number {
    const offset = Number(this.storage.getItem(DemoClock.KEY) ?? 0);
    return Number.isFinite(offset) ? offset : 0;
  }

  now(): Date {
    return new Date(this.realNow().getTime() + this.offsetMs());
  }

  advanceDays(days: number): void {
    this.storage.setItem(DemoClock.KEY, String(this.offsetMs() + days * DAY_MS));
  }

  reset(): void {
    this.storage.removeItem(DemoClock.KEY);
  }
}
