import { describe, expect, it } from "vitest";
import {
  InvalidClabeError,
  PAYOUT_ACCOUNT_KIND,
  cardPayoutAccount,
  clabePayoutAccount,
  isValidClabe,
} from "./payout-account";

describe("isValidClabe", () => {
  it("accepts 18 digits whose last digit is the Banxico check digit", () => {
    expect(isValidClabe("002010077777777771")).toBe(true);
    expect(isValidClabe("012180001234567899")).toBe(true);
  });

  it("rejects a wrong check digit, another length or non-digits", () => {
    expect(isValidClabe("002010077777777772")).toBe(false);
    expect(isValidClabe("00201007777777777")).toBe(false);
    expect(isValidClabe("0020100777777777710")).toBe(false);
    expect(isValidClabe("00201007777777777a")).toBe(false);
  });

  it("ignores spaces typed between digit groups", () => {
    expect(isValidClabe("002 010 07777777777 1")).toBe(true);
  });
});

describe("payout accounts (RN-17: always in the holder's name)", () => {
  it("builds a CLABE destination showing only its last digits", () => {
    expect(clabePayoutAccount("002 010 077777777771", "Rosa Hernández")).toEqual({
      kind: PAYOUT_ACCOUNT_KIND.CLABE,
      reference: "002010077777777771",
      label: "Cuenta CLABE terminación 7771",
      holderName: "Rosa Hernández",
    });
  });

  it("refuses an invalid CLABE", () => {
    expect(() => clabePayoutAccount("123", "Rosa Hernández")).toThrow(InvalidClabeError);
  });

  it("reuses the card already authorized for scheduled saving", () => {
    expect(cardPayoutAccount("Tarjeta terminación 4242", "Juan Pérez")).toEqual({
      kind: PAYOUT_ACCOUNT_KIND.CARD,
      reference: "Tarjeta terminación 4242",
      label: "Tarjeta terminación 4242",
      holderName: "Juan Pérez",
    });
  });
});
