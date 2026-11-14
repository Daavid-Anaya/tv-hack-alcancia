import type { IdentityDocument } from "@/domain/identity";

export const KYC_STATUS = {
  APPROVED: "approved",
  REJECTED: "rejected",
} as const;

export type KycStatus = (typeof KYC_STATUS)[keyof typeof KYC_STATUS];

export const KYC_REJECTION_REASON = {
  UNREADABLE_DOCUMENT: "unreadable_document",
  MISSING_SELFIE: "missing_selfie",
} as const;

export type KycRejectionReason = (typeof KYC_REJECTION_REASON)[keyof typeof KYC_REJECTION_REASON];

export interface KycRequest {
  readonly documentType: IdentityDocument;
  /** Name typed by the user; the partner checks it against the document. */
  readonly fullName: string;
  /** Reference to the captured document photo (file name or data URL in the demo). */
  readonly documentImage: string;
  /** Reference to the captured 3-second selfie. */
  readonly selfie: string;
}

export interface KycResult {
  readonly status: KycStatus;
  readonly reason: KycRejectionReason | null;
}

/** Identity verification partner (IE-02). */
export interface KycPort {
  verify(request: KycRequest): Promise<KycResult>;
}
