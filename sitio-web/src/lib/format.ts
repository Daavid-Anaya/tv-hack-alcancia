import type { Money } from "@/domain/money";

const amountFormat = new Intl.NumberFormat("es-MX", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

/** "$1,234.50 USD" — the currency is always explicit (RF-14). */
export function formatMoney(amount: Money): string {
  const sign = amount.cents < 0 ? "-" : "";
  return `${sign}$${amountFormat.format(Math.abs(amount.cents) / 100)} ${amount.currency}`;
}

/** Parses "25", "25.5" or "1,250.50" into cents; null when it is not a valid amount. */
export function parseAmountToCents(value: string): number | null {
  const normalized = value.replace(/,/g, "").trim();
  if (!/^\d+(\.\d{1,2})?$/.test(normalized)) return null;
  const [whole, fraction = ""] = normalized.split(".");
  return Number(whole) * 100 + Number(fraction.padEnd(2, "0"));
}

/** "+12135550199" → "+1 •••• 0199" */
export function maskPhone(phone: string): string {
  const countryCode = phone.startsWith("+52") ? "+52" : "+1";
  return `${countryCode} •••• ${phone.slice(-4)}`;
}

const rateFormat = new Intl.NumberFormat("es-MX", { minimumFractionDigits: 2, maximumFractionDigits: 4 });

/** "$17.95 MXN por dólar" */
export function formatRate(pesosPerDollar: number): string {
  return `$${rateFormat.format(pesosPerDollar)} MXN por dólar`;
}

const dateTimeFormat = new Intl.DateTimeFormat("es-MX", {
  day: "numeric",
  month: "short",
  hour: "2-digit",
  minute: "2-digit",
});

const timeFormat = new Intl.DateTimeFormat("es-MX", { hour: "2-digit", minute: "2-digit" });

/** RF-21: date and time of a movement, in the viewer's time zone. */
export function formatDateTime(iso: string, options: { readonly timeOnly?: boolean } = {}): string {
  const date = new Date(iso);
  return options.timeOnly ? timeFormat.format(date) : dateTimeFormat.format(date);
}
