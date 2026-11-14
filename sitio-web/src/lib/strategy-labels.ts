/** Spanish names for the engine's factor and sector keys; unknown keys are shown as delivered. */
const FACTOR_LABEL: Readonly<Record<string, string>> = {
  market: "Mercado",
  beta: "Beta",
  momentum: "Momentum",
  size: "Tamaño",
  value: "Valor",
  residual_volatility: "Volatilidad residual",
  idiosyncratic: "Selección propia",
  communication: "Comunicaciones",
  consumer_discretionary: "Consumo discrecional",
  consumer_staples: "Consumo básico",
  energy: "Energía",
  financials: "Finanzas",
  health_care: "Salud",
  industrials: "Industria",
  materials: "Materiales",
  real_estate: "Bienes raíces",
  technology: "Tecnología",
  utilities: "Servicios públicos",
};

const SECTOR_LABEL: Readonly<Record<string, string>> = {
  Technology: "Tecnología",
  "Consumer Cyclical": "Consumo cíclico",
  "Consumer Defensive": "Consumo básico",
  "Communication Services": "Comunicaciones",
  Industrials: "Industria",
  "Financial Services": "Servicios financieros",
  Utilities: "Servicios públicos",
  Healthcare: "Salud",
  Energy: "Energía",
  "Basic Materials": "Materiales",
  "Real Estate": "Bienes raíces",
};

export const IDIOSYNCRATIC_FACTOR = "idiosyncratic";

export function factorLabel(key: string): string {
  return FACTOR_LABEL[key] ?? key;
}

export function sectorLabel(key: string): string {
  return SECTOR_LABEL[key] ?? key;
}
