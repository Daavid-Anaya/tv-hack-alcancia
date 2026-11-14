export const IDENTITY_DOCUMENT = {
  INE: "ine",
  MX_PASSPORT: "mx_passport",
  CONSULAR_ID: "consular_id",
} as const;

export type IdentityDocument = (typeof IDENTITY_DOCUMENT)[keyof typeof IDENTITY_DOCUMENT];

/** RF-01: only Mexican documents; US documents are never requested. */
export const ACCEPTED_IDENTITY_DOCUMENTS: readonly IdentityDocument[] = [
  IDENTITY_DOCUMENT.INE,
  IDENTITY_DOCUMENT.MX_PASSPORT,
  IDENTITY_DOCUMENT.CONSULAR_ID,
];

export interface VerifiedIdentity {
  readonly documentType: IdentityDocument;
  /** ISO-8601 timestamp of the partner's approval. */
  readonly verifiedAt: string;
}
