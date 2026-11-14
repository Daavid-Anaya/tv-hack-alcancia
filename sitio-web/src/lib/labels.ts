import { KYC_REJECTION_REASON, type KycRejectionReason } from "@/application/ports/kyc-port";
import { RELATIONSHIP, type Relationship } from "@/domain/contributor";
import { PAYMENT_METHOD, type PaymentMethod } from "@/domain/deposit";
import { IDENTITY_DOCUMENT, type IdentityDocument } from "@/domain/identity";
import { POCKET, type Pocket } from "@/domain/pocket";
import { PAYOUT_METHOD, type PayoutMethod } from "@/domain/recipient";
import {
  SAVING_DESTINATION,
  SAVING_FREQUENCY,
  type SavingDestination,
  type SavingFrequency,
} from "@/domain/scheduled-saving";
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

/** RN-20: what the recipient needs to cash out. */
export const PAYOUT_REQUIREMENT: Record<PayoutMethod, string> = {
  [PAYOUT_METHOD.SPIN_OXXO]: "Cobra en OXXO con su tarjeta Spin y su NIP, o con el código del envío y su INE.",
  [PAYOUT_METHOD.FINABIEN]: "Cobra en sucursal Finabien con el código del envío y su INE.",
  [PAYOUT_METHOD.BANK_DEPOSIT]: "Le llega a su cuenta de banco; no tiene que ir a ningún lado.",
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

export const PAYMENT_METHOD_LABEL: Record<PaymentMethod, string> = {
  [PAYMENT_METHOD.OXXO_CASH]: "Efectivo en OXXO",
  [PAYMENT_METHOD.TRANSFER]: "Transferencia",
  [PAYMENT_METHOD.DEBIT_CARD]: "Tarjeta de débito",
};

export const PAYMENT_METHOD_HINT: Record<PaymentMethod, string> = {
  [PAYMENT_METHOD.OXXO_CASH]: "Te damos un código y pagas en caja.",
  [PAYMENT_METHOD.TRANSFER]: "A tu CLABE personal, desde la app de tu banco.",
  [PAYMENT_METHOD.DEBIT_CARD]: "Pagas aquí mismo con tu tarjeta.",
};

export const POCKET_LABEL: Record<Pocket, string> = {
  [POCKET.EMERGENCY]: "Emergencias",
  [POCKET.LONG_TERM]: "Largo plazo",
};

/** F10 step 2: the contributor's relationship, as he declares it about the holder. */
export const RELATIONSHIP_LABEL: Record<Relationship, string> = {
  [RELATIONSHIP.CHILD]: "Soy su hijo o hija",
  [RELATIONSHIP.GRANDCHILD]: "Soy su nieto o nieta",
  [RELATIONSHIP.SIBLING]: "Soy su hermano o hermana",
  [RELATIONSHIP.SPOUSE]: "Soy su pareja",
  [RELATIONSHIP.OTHER_FAMILY]: "Otro familiar",
};

/** The same relationship, as the holder reads it in WhatsApp. */
export const RELATIONSHIP_TO_HOLDER: Record<Relationship, string> = {
  [RELATIONSHIP.CHILD]: "tu hijo o hija",
  [RELATIONSHIP.GRANDCHILD]: "tu nieto o nieta",
  [RELATIONSHIP.SIBLING]: "tu hermano o hermana",
  [RELATIONSHIP.SPOUSE]: "tu pareja",
  [RELATIONSHIP.OTHER_FAMILY]: "un familiar tuyo",
};

/** F10 step 4: "Cartera de María López" for a family wallet, "Mi cartera" for the own one. */
export function savingDestinationLabel(destination: SavingDestination): string {
  return destination.kind === SAVING_DESTINATION.FAMILY_WALLET
    ? `Cartera de ${destination.receiverName}`
    : "Mi cartera";
}
