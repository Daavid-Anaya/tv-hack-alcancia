import type { ExchangeRates, PricingPort } from "@/application/ports/pricing-port";
import { usd } from "@/domain/money";
import type { RemittancePricing } from "@/domain/remittance";

/** Example figures for the demo; the real ones come from the remitter (IE-01) and the rate source (IE-08). */
export const DEMO_PRICING: RemittancePricing = {
  sendFee: usd(299),
  appliedRate: 17.95,
  referenceRate: 18.2,
};

export const DEMO_CONTRIBUTION_RATES: ExchangeRates = {
  appliedRate: 18.45,
  referenceRate: 18.2,
};

export class SimulatedPricing implements PricingPort {
  async current(): Promise<RemittancePricing> {
    return DEMO_PRICING;
  }

  async contributionRates(): Promise<ExchangeRates> {
    return DEMO_CONTRIBUTION_RATES;
  }
}
