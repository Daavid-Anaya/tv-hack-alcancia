import { KYC_REJECTION_REASON, type KycRejectionReason } from "@/application/ports/kyc-port";
import { IDENTITY_DOCUMENT, type IdentityDocument } from "@/domain/identity";
import { PAYOUT_METHOD, type PayoutMethod } from "@/domain/recipient";
import { SAVING_FREQUENCY, type SavingFrequency } from "@/domain/scheduled-saving";
import { RISK_LEVEL, type RiskLevel } from "@/domain/strategy";

/** Interface copy in simple Spanish (RNF-02). */
export const IDENTITY_DOCUMENT_LABEL: Record<IdentityDocument, string> = {
  [IDENTITY_DOCUMENT.INE]: "INE",
  [IDENTITY_DOCUMENT.MX_PASSPORT]: "Pasaporte mexicano",
  [IDENTITY_DOCUMENT.CONSULAR_ID]: "Matrícula consular",
};

export const PAYOUT_METHOD_LABEL: Record<PayoutMethod, string> = {
  [PAYOUT_METHOD.SPIN_OXXO]: "Tarjeta Spin en OXXO",
  [PAYOUT_METHOD.FINABIEN]: "Sucursal Finabien",
  [PAYOUT_METHOD.BANK_DEPOSIT]: "Depósito a cuenta bancaria",
};

export const PAYOUT_METHOD_HINT: Record<PayoutMethod, string> = {
  [PAYOUT_METHOD.SPIN_OXXO]: "Cobra en cualquier OXXO con su tarjeta y su NIP.",
  [PAYOUT_METHOD.FINABIEN]: "Ideal en pueblos y zonas rurales.",
  [PAYOUT_METHOD.BANK_DEPOSIT]: "Llega directo a su cuenta de banco.",
};

export const FREQUENCY_LABEL: Record<SavingFrequency, string> = {
  [SAVING_FREQUENCY.WEEKLY]: "Cada semana",
  [SAVING_FREQUENCY.BIWEEKLY]: "Cada quincena",
  [SAVING_FREQUENCY.MONTHLY]: "Cada mes",
};

export const RISK_LEVEL_LABEL: Record<RiskLevel, string> = {
  [RISK_LEVEL.LOW]: "Bajo",
  [RISK_LEVEL.MODERATE]: "Moderado",
  [RISK_LEVEL.HIGH]: "Alto",
};

export const KYC_REJECTION_MESSAGE: Record<KycRejectionReason, string> = {
  [KYC_REJECTION_REASON.UNREADABLE_DOCUMENT]:
    "No pudimos leer tu identificación. Busca un lugar con buena luz y que se vean las cuatro esquinas.",
  [KYC_REJECTION_REASON.MISSING_SELFIE]: "Nos falta tu selfie. Grábala de nuevo, son solo 3 segundos.",
};
