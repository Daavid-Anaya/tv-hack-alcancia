export const CURRENCY = {
  USD: "USD",
  MXN: "MXN",
} as const;

export type Currency = (typeof CURRENCY)[keyof typeof CURRENCY];

/** An amount in integer minor units (cents). Floats never represent money. */
export interface Money {
  readonly cents: number;
  readonly currency: Currency;
}

export class InvalidAmountError extends Error {
  constructor(cents: number) {
    super(`Money must be a safe integer number of cents, received ${cents}`);
    this.name = "InvalidAmountError";
  }
}

export class CurrencyMismatchError extends Error {
  constructor(expected: Currency, received: Currency) {
    super(`Expected ${expected}, received ${received}`);
    this.name = "CurrencyMismatchError";
  }
}

export function money(cents: number, currency: Currency): Money {
  if (!Number.isSafeInteger(cents)) {
    throw new InvalidAmountError(cents);
  }
  return { cents, currency };
}

export const usd = (cents: number): Money => money(cents, CURRENCY.USD);

export const mxn = (cents: number): Money => money(cents, CURRENCY.MXN);

export function assertCurrency(amount: Money, expected: Currency): void {
  if (amount.currency !== expected) {
    throw new CurrencyMismatchError(expected, amount.currency);
  }
}

export function addMoney(a: Money, b: Money): Money {
  assertCurrency(b, a.currency);
  return money(a.cents + b.cents, a.currency);
}

export function subtractMoney(a: Money, b: Money): Money {
  assertCurrency(b, a.currency);
  return money(a.cents - b.cents, a.currency);
}
