# Solicitud de datos al responsable del motor Quality + Momentum

**Asunto:** Series diarias de ASN, EQR y SHPG para reproducir los 45 rebalanceos de `Experiment_1/quality_momentum`

Hola:

Estamos reproduciendo los 45 rebalanceos del libro `Experiment_1/quality_momentum` (archivo `pesos_por_rebalanceo.csv`, md5 e89a070a17a697497701f13d8c2a9426) con 70% invertido y 30% en efectivo. Hoy podemos reproducir 22 de 45. Los demás quedan bloqueados porque nuestra base local no tiene series de tres instrumentos que el libro mantuvo. Les pedimos una exportación desde la misma fuente que usó el motor (Sharadar, según su README).

## Instrumentos y periodos

| Ticker en el motor | Nombre en el motor | Tenencia en el libro (compra → venta en la apertura) | Periodo solicitado (incluye 12 meses previos para indicadores) |
|---|---|---|---|
| ASN | ARCHSTONE SMITH TRUST | 2004-12-01 → 2005-06-01; 2006-12-01 → 2007-06-01 | 2003-12-01 a 2007-06-01, inclusive |
| EQR | EQUITY RESIDENTIAL | 2006-12-01 → 2007-06-01 | 2005-12-01 a 2007-06-01, inclusive |
| SHPG | SHIRE PLC | 2013-12-02 → 2014-12-01; 2015-06-01 → 2015-12-01 | 2012-12-03 a 2015-12-01, inclusive |

Si les resulta más sencillo, la historia completa de cada instrumento también nos sirve.

## Campos por sesión

1. Fecha de la sesión.
2. Precios **brutos**, sin ajustar: apertura, máximo, mínimo y cierre.
3. Volumen bruto de la sesión.
4. Dividendos: fecha ex, fecha de pago, monto por acción en el momento del pago y tipo (ordinario, especial, devolución de capital).
5. Splits y cualquier otro evento que cambie el número de acciones: fecha y factor.
6. Moneda de cada precio y de cada dividendo.
7. Si es posible, también las versiones ajustadas por splits y por dividendos y splits que usó el motor, para conciliar.

## Identificación de cada instrumento

1. Identificador permanente de la fuente (por ejemplo, `permaticker` de Sharadar) y, si existen, CUSIP, ISIN o FIGI.
2. Historial de tickers y de nombres, con fechas (correspondencias de ticker).
3. Bolsa de cotización, país de constitución, categoría del instrumento (acción ordinaria nacional, ADR, REIT u otra) y, en el caso de un ADR, la razón ADR/acción subyacente.
4. Fecha y motivo de su baja de la bolsa, si ocurrió dentro del periodo.

## Para qué se usan

- Valuar diariamente las posiciones entre compra y venta, y ejecutar ambas en la apertura de la fecha de rebalanceo.
- Conciliar con los precios de ejecución que registra `operaciones.csv` del motor.
- SHPG requiere además una decisión de elegibilidad de nuestro mandato (acciones de EE. UU. y ETF en USD): cotizar en EE. UU. en USD no la convierte en empresa estadounidense. Su categoría y país de constitución son necesarios para esa decisión.

Formato preferido: CSV o Parquet, una fila por sesión y por instrumento, con encabezados en texto.

Gracias.
