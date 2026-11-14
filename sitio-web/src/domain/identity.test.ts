import { describe, expect, it } from "vitest";
import { ACCEPTED_IDENTITY_DOCUMENTS, IDENTITY_DOCUMENT } from "./identity";

describe("RF-01 identity documents", () => {
  it("accepts only Mexican documents: INE, passport and consular ID", () => {
    expect(ACCEPTED_IDENTITY_DOCUMENTS).toEqual([
      IDENTITY_DOCUMENT.INE,
      IDENTITY_DOCUMENT.MX_PASSPORT,
      IDENTITY_DOCUMENT.CONSULAR_ID,
    ]);
  });
});
