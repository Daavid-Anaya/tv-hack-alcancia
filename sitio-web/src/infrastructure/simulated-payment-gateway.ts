import type { PaymentGatewayPort, PaymentInstructions } from "@/application/ports/payment-gateway-port";
import { PAYMENT_METHOD, type PaymentMethod } from "@/domain/deposit";
import { mxn, type Money } from "@/domain/money";

/** Example OXXO deposit fee for the demo (RN-09); the real one comes from the cash partner (IE-03). */
export const DEMO_OXXO_FEE = mxn(1_200);

/** Prefix of the demo CLABE: a made-up bank and branch, so it cannot be mistaken for a real account. */
const DEMO_CLABE_PREFIX = "999180";

function randomDigits(length: number): string {
  const values = crypto.getRandomValues(new Uint8Array(length));
  return Array.from(values, (value) => String(value % 10)).join("");
}

/** Same account, same CLABE: a stable 12-digit hash of the account id. */
function personalDigits(accountId: string): string {
  let hash = 0;
  for (const char of accountId) {
    hash = (hash * 31 + char.charCodeAt(0)) % 1_000_000_000_000;
  }
  return String(hash).padStart(12, "0");
}

export class SimulatedPaymentGateway implements PaymentGatewayPort {
  constructor(private readonly generateCode: () => string = () => randomDigits(12)) {}

  async fee(method: PaymentMethod): Promise<Money> {
    return method === PAYMENT_METHOD.OXXO_CASH ? DEMO_OXXO_FEE : mxn(0);
  }

  async instructions(method: PaymentMethod, accountId: string): Promise<PaymentInstructions> {
    switch (method) {
      case PAYMENT_METHOD.OXXO_CASH:
        return { method, reference: `93${this.generateCode()}` };
      case PAYMENT_METHOD.TRANSFER:
        return { method, reference: `${DEMO_CLABE_PREFIX}${personalDigits(accountId)}` };
      case PAYMENT_METHOD.DEBIT_CARD:
        return { method, reference: null };
    }
  }
}
