export const COUNTRY_CODE = {
  MX: "+52",
  US: "+1",
} as const;

export type CountryCode = (typeof COUNTRY_CODE)[keyof typeof COUNTRY_CODE];

const NATIONAL_NUMBER_LENGTH = 10;

export class InvalidPhoneError extends Error {
  constructor(phone: string) {
    super(`A phone number needs ${NATIONAL_NUMBER_LENGTH} digits, received "${phone}"`);
    this.name = "InvalidPhoneError";
  }
}

/** Mexico and the US both use 10-digit national numbers. */
export function normalizePhone(countryCode: CountryCode, nationalNumber: string): string {
  const digits = nationalNumber.replace(/\D/g, "");
  if (digits.length !== NATIONAL_NUMBER_LENGTH) {
    throw new InvalidPhoneError(nationalNumber);
  }
  return `${countryCode}${digits}`;
}
