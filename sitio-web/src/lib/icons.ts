import { CreditCard, HandCoins, Landmark, Sprout, Store, Umbrella, type LucideIcon } from "lucide-react";
import { PAYMENT_METHOD, type PaymentMethod } from "@/domain/deposit";
import { POCKET, type Pocket } from "@/domain/pocket";
import { PAYOUT_METHOD, type PayoutMethod } from "@/domain/recipient";

/** One icon per domain concept, so the same idea looks the same on every screen. */
export const PAYMENT_METHOD_ICON: Record<PaymentMethod, LucideIcon> = {
  [PAYMENT_METHOD.OXXO_CASH]: Store,
  [PAYMENT_METHOD.TRANSFER]: Landmark,
  [PAYMENT_METHOD.DEBIT_CARD]: CreditCard,
};

export const PAYOUT_METHOD_ICON: Record<PayoutMethod, LucideIcon> = {
  [PAYOUT_METHOD.SPIN_OXXO]: Store,
  [PAYOUT_METHOD.FINABIEN]: HandCoins,
  [PAYOUT_METHOD.BANK_DEPOSIT]: Landmark,
};

export const POCKET_ICON: Record<Pocket, LucideIcon> = {
  [POCKET.EMERGENCY]: Umbrella,
  [POCKET.LONG_TERM]: Sprout,
};
