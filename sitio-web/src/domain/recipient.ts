export const PAYOUT_METHOD = {
  SPIN_OXXO: "spin_oxxo",
  FINABIEN: "finabien",
  BANK_DEPOSIT: "bank_deposit",
} as const;

export type PayoutMethod = (typeof PAYOUT_METHOD)[keyof typeof PAYOUT_METHOD];

export interface Recipient {
  readonly id: string;
  readonly name: string;
  /** International format, see normalizePhone. */
  readonly phone: string;
  readonly payoutMethod: PayoutMethod;
}

export class InvalidRecipientError extends Error {
  constructor(reason: string) {
    super(`Invalid recipient: ${reason}`);
    this.name = "InvalidRecipientError";
  }
}

/** RF-03: name, phone and payout method (RF-06). */
export function createRecipient(input: Recipient): Recipient {
  const name = input.name.trim();
  if (name.length === 0) {
    throw new InvalidRecipientError("a name is required");
  }
  return { ...input, name };
}
