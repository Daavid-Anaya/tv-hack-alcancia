import { describe, expect, it } from "vitest";
import { COUNTRY_CODE, InvalidPhoneError, normalizePhone } from "./phone";

describe("phone numbers", () => {
  it("normalizes 10-digit numbers from Mexico and the US to international format", () => {
    expect(normalizePhone(COUNTRY_CODE.MX, "222 123 4567")).toBe("+522221234567");
    expect(normalizePhone(COUNTRY_CODE.US, "(213) 555-0199")).toBe("+12135550199");
  });

  it("rejects numbers that do not have 10 digits", () => {
    expect(() => normalizePhone(COUNTRY_CODE.MX, "12345")).toThrow(InvalidPhoneError);
    expect(() => normalizePhone(COUNTRY_CODE.US, "2135550199 1")).toThrow(InvalidPhoneError);
  });
});
