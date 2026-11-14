export const PAYOUT_ACCOUNT_KIND = {
  CARD: "card",
  CLABE: "clabe",
} as const;

export type PayoutAccountKind = (typeof PAYOUT_ACCOUNT_KIND)[keyof typeof PAYOUT_ACCOUNT_KIND];

/** Where a withdrawal goes. RN-17: always an account or card in the holder's name. */
export interface PayoutAccount {
  readonly kind: PayoutAccountKind;
  /** The CLABE digits, or the card description already authorized by the user. */
  readonly reference: string;
  /** What the user sees: never the full account number. */
  readonly label: string;
  readonly holderName: string;
}

export class InvalidClabeError extends Error {
  constructor() {
    super("A CLABE has 18 digits and a valid check digit");
    this.name = "InvalidClabeError";
  }
}

const CLABE_LENGTH = 18;
const CLABE_WEIGHTS = [3, 7, 1] as const;

function normalizeClabe(value: string): string {
  return value.replace(/\s+/g, "");
}

/** Banxico check digit: weights 3, 7, 1 over the first 17 digits. */
export function isValidClabe(value: string): boolean {
  const digits = normalizeClabe(value);
  if (!new RegExp(`^\\d{${CLABE_LENGTH}}$`).test(digits)) return false;
  const sum = [...digits.slice(0, CLABE_LENGTH - 1)].reduce(
    (total, digit, index) => total + ((Number(digit) * CLABE_WEIGHTS[index % CLABE_WEIGHTS.length]) % 10),
    0,
  );
  return (10 - (sum % 10)) % 10 === Number(digits[CLABE_LENGTH - 1]);
}

export function clabePayoutAccount(clabe: string, holderName: string): PayoutAccount {
  const digits = normalizeClabe(clabe);
  if (!isValidClabe(digits)) {
    throw new InvalidClabeError();
  }
  return {
    kind: PAYOUT_ACCOUNT_KIND.CLABE,
    reference: digits,
    label: `Cuenta CLABE terminación ${digits.slice(-4)}`,
    holderName,
  };
}

/** The card the user already authorized for scheduled saving, which is in her name. */
export function cardPayoutAccount(description: string, holderName: string): PayoutAccount {
  return { kind: PAYOUT_ACCOUNT_KIND.CARD, reference: description, label: description, holderName };
}
