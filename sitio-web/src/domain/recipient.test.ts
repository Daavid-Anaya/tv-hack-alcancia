import { describe, expect, it } from "vitest";
import { InvalidRecipientError, PAYOUT_METHOD, createRecipient } from "./recipient";

describe("RF-03 / RF-06 recipients", () => {
  it("registers a recipient with name, phone and payout method", () => {
    expect(
      createRecipient({
        id: "r1",
        name: "  María López  ",
        phone: "+522221234567",
        payoutMethod: PAYOUT_METHOD.SPIN_OXXO,
      }),
    ).toEqual({ id: "r1", name: "María López", phone: "+522221234567", payoutMethod: PAYOUT_METHOD.SPIN_OXXO });
  });

  it("offers the three payout methods: Spin at OXXO, Finabien and bank deposit", () => {
    expect(Object.values(PAYOUT_METHOD)).toEqual(["spin_oxxo", "finabien", "bank_deposit"]);
  });

  it("requires a name", () => {
    expect(() =>
      createRecipient({ id: "r1", name: " ", phone: "+522221234567", payoutMethod: PAYOUT_METHOD.FINABIEN }),
    ).toThrow(InvalidRecipientError);
  });
});
