"""
Las columnas `c_*` -- paso 3 de 8. En esta estrategia no se define ninguna nueva: las series
llegan ya curadas en la carpeta de Sharadar (ver `Data/curator.py`), con estas `c_*` calculadas
por el KaxaNuk Data Curator, y la estrategia lee las que siguen.

- `c_market_cap`: precio sin ajustar por acciones en circulación de la última publicación. Lo usan
  el universo de cada fecha (85 % de la capitalización) y el libro de mercado.
- `c_daily_traded_value_sma_63d`: valor operado promedio de 63 días, para el filtro de liquidez.
- `c_last_twelve_months_net_income`: utilidad de los últimos 12 meses, numerador del ROE.
- `c_earnings_per_share`: BPA de los últimos 12 meses, en la base de acciones de hoy, para la
  variabilidad de utilidades.
- `c_split_ratio`: ratio acumulado de splits posteriores (sin ajustar entre ajustado), para
  detectar un ajuste fallido el día de un split.
- `c_log_returns_dividend_and_split_adjusted`: log-retorno total diario, para los diagnósticos de
  Fase 0, y para Momentum si se pide retorno total.
- `c_vwap`: VWAP sin ajustar, el precio sobre el que el motor cobra la comisión.
- `c_vwap_dividend_and_split_adjusted`: VWAP con dividendos y splits, el precio al que el motor
  ejecuta.

**Una propiedad medida que cambia el código.** El BPA de la base (`fis_basic_earnings_per_share` y
`c_earnings_per_share`) viene ajustado por todos los splits, también los posteriores: el de AAPL
en 2013 es 0.268 = 7.51 / 28. Un crecimiento entre dos fechas ya está en la misma base de
acciones, así que la Refinery no lo corrige por splits.

Si algún día se descarga con el Curator lo que falta (ver `Universe/Data_Issues.csv`), las mismas
columnas tienen que venir en esos archivos: un esquema distinto en la misma carpeta vuelve
condicional cada lectura.
"""
