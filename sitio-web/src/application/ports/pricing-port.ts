import type { RemittancePricing } from "@/domain/remittance";

export interface ExchangeRates {
  /** Pesos per dollar applied to the operation. */
  readonly appliedRate: number;
  /** Banxico FIX, pesos per dollar. */
  readonly referenceRate: number;
}

/** Remitter fee (IE-01) and live exchange rates with their FIX reference (IE-08). */
export interface PricingPort {
  /** Dollars sent or withdrawn that arrive in pesos (F2, F8). */
  current(): Promise<RemittancePricing>;
  /** Pesos saved that become dollars (F4, F5): the applied rate is above FIX. */
  contributionRates(): Promise<ExchangeRates>;
}
