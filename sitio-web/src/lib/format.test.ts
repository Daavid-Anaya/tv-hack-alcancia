import { describe, expect, it } from "vitest";
import { mxn, usd } from "@/domain/money";
import { formatMoney, formatRate, maskPhone, parseAmountToCents } from "./format";

describe("format helpers", () => {
  it("formats money with its currency", () => {
    expect(formatMoney(usd(123_450))).toBe("$1,234.50 USD");
    expect(formatMoney(mxn(5_000))).toBe("$50.00 MXN");
    expect(formatMoney(usd(-250))).toBe("-$2.50 USD");
  });

  it("parses typed amounts into cents without floats", () => {
    expect(parseAmountToCents("25")).toBe(2_500);
    expect(parseAmountToCents("25.5")).toBe(2_550);
    expect(parseAmountToCents("1,250.05")).toBe(125_005);
    expect(parseAmountToCents("0.1")).toBe(10);
    expect(parseAmountToCents("abc")).toBeNull();
    expect(parseAmountToCents("10.999")).toBeNull();
  });

  it("masks phones leaving the last four digits", () => {
    expect(maskPhone("+12135550199")).toBe("+1 •••• 0199");
    expect(maskPhone("+522221234567")).toBe("+52 •••• 4567");
  });

  it("formats exchange rates in pesos per dollar", () => {
    expect(formatRate(17.95)).toBe("$17.95 MXN por dólar");
    expect(formatRate(18.2)).toBe("$18.20 MXN por dólar");
    expect(formatRate(18.2135)).toBe("$18.2135 MXN por dólar");
  });
});
