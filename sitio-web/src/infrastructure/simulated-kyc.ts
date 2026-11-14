import {
  KYC_REJECTION_REASON,
  KYC_STATUS,
  type KycPort,
  type KycRequest,
  type KycResult,
} from "@/application/ports/kyc-port";

interface SimulatedKycOptions {
  /** Lets the demo force a rejection to show the retry path (F1). */
  readonly shouldReject?: () => boolean;
  /** Simulated partner latency in milliseconds. */
  readonly delayMs?: number;
}

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

/** Demo stand-in for the identity partner (Didit / Incode, IE-02). */
export class SimulatedKyc implements KycPort {
  constructor(private readonly options: SimulatedKycOptions = {}) {}

  async verify(request: KycRequest): Promise<KycResult> {
    if (this.options.delayMs) {
      await wait(this.options.delayMs);
    }
    if (!request.selfie) {
      return { status: KYC_STATUS.REJECTED, reason: KYC_REJECTION_REASON.MISSING_SELFIE };
    }
    if (!request.documentImage || this.options.shouldReject?.()) {
      return { status: KYC_STATUS.REJECTED, reason: KYC_REJECTION_REASON.UNREADABLE_DOCUMENT };
    }
    return { status: KYC_STATUS.APPROVED, reason: null };
  }
}
