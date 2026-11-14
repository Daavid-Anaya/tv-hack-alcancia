import type { PaymentMethod } from "@/domain/deposit";
import type { Money } from "@/domain/money";

export interface PaymentInstructions {
  readonly method: PaymentMethod;
  /** OXXO code or personal CLABE; null when she pays with her card on the spot. */
  readonly reference: string | null;
}

/** Cash at OXXO, SPEI and card collection (IE-03, IE-04). */
export interface PaymentGatewayPort {
  /** RN-09: third-party fee in pesos for that method. */
  fee(method: PaymentMethod): Promise<Money>;
  instructions(method: PaymentMethod, accountId: string): Promise<PaymentInstructions>;
}
