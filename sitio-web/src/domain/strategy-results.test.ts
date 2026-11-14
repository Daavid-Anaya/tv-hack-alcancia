import { describe, expect, it } from "vitest";
import { isPartialYear, monthlyGrid, rangeStartIndex, rebase } from "./strategy-results";

describe("isPartialYear", () => {
  it("marks the window's last year as partial unless it ends on December 31", () => {
    expect(isPartialYear(2026, "2026-08-14")).toBe(true);
    expect(isPartialYear(2025, "2026-08-14")).toBe(false);
    expect(isPartialYear(2025, "2025-12-31")).toBe(false);
  });
});

describe("rebase", () => {
  it("starts the visible range at the base and keeps the relative moves", () => {
    expect(rebase([500, 1_000, 1_500, 750], 1, 1_000_000)).toEqual([1_000_000, 1_500_000, 750_000]);
  });
});

describe("rangeStartIndex", () => {
  const dates = ["2016-08-12", "2021-08-20", "2025-08-08", "2025-08-15", "2026-08-14"];

  it("starts at the first date inside the last N years of the window", () => {
    expect(rangeStartIndex(dates, 1)).toBe(3);
    expect(rangeStartIndex(dates, 5)).toBe(1);
  });

  it("shows everything for the whole window or a range longer than the data", () => {
    expect(rangeStartIndex(dates, null)).toBe(0);
    expect(rangeStartIndex(dates, 50)).toBe(0);
  });
});

describe("monthlyGrid", () => {
  it("lays months out by year with the year's total and a gap for months without data", () => {
    const grid = monthlyGrid(
      [
        { year: 2000, month: 2, value: 0.15 },
        { year: 2000, month: 12, value: -0.02 },
        { year: 2001, month: 1, value: 0.03 },
      ],
      [
        { year: 2000, values: { strategy: -0.4 } },
        { year: 2001, values: { strategy: -0.25 } },
      ],
    );

    expect(grid).toHaveLength(2);
    expect(grid[0].year).toBe(2000);
    expect(grid[0].months).toHaveLength(12);
    expect(grid[0].months[0]).toBeNull();
    expect(grid[0].months[1]).toBe(0.15);
    expect(grid[0].months[11]).toBe(-0.02);
    expect(grid[0].total).toBe(-0.4);
    expect(grid[1]).toMatchObject({ year: 2001, total: -0.25 });
  });
});
