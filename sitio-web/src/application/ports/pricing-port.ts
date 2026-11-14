import type { RemittancePricing } from "@/domain/remittance";

/** Remitter fee (IE-01) and live exchange rate with its FIX reference (IE-08). */
export interface PricingPort {
  current(): Promise<RemittancePricing>;
}
