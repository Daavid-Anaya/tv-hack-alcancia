# Cobertura de los 45 rebalanceos y evidencia pendiente

> **Vigencia (2026-11-14).**
> - **Sección A** (eventos corporativos documentados): vigente como evidencia.
> - **Sección B:** parcialmente superada. ASN y EQR llegaron con la nueva versión de `Time_Series` (resuelto R02, `AUDITORIA_DATOS.md` §10.5). Para los 45 rebalanceos solo queda SHPG, que es una decisión de mandato (P04 en `ESTADO_ACTUAL.md`). La solicitud de datos asociada está archivada en `historico/SOLICITUD_PRECIOS_MOTOR.md`.

Archivo reproducido: `../referencias/motor_quality_momentum/libros/Experiment_1/quality_momentum/pesos_por_rebalanceo.csv` (md5 e89a070a17a697497701f13d8c2a9426), 45 rebalanceos de 2004-06-01 a 2026-06-01. No existen pesos anteriores a 2004-06-01 en ningún libro del motor: los precios de 2000-2004 solo preparan indicadores.

Estado (2026-11-13): **reproducción parcial**. `uv run python -m pensionadas validar --config config/tavan_historico.yaml` (45 rebalanceos) se bloquea por 6 posiciones de 3 tickers. La corrida de control usa el tramo continuo más largo sin casos pendientes que termina en la última fecha común: 2015-12-01 a 2026-08-14, con 22 rebalanceos (`config/tavan_historico_2015.yaml`). La regla es fija y no se eligió por desempeño.

## A. Resueltos con eventos corporativos documentados (15 posiciones, 15 tickers)

Detalle, términos y fuentes en `config/eventos_corporativos.csv`. Cada evento convierte la posición en la primera sesión posterior a la última cotización. No se vende al último cierre ni se asigna recuperación cero. Las acciones recibidas se venden en la apertura del siguiente rebalanceo, porque no están en los pesos.

| Ticker | Entrada | Última cotización | Evento (fuente oficial) | Comprobación con precios locales | Probado en simulación |
|---|---|---|---|---|---|
| UCL1 | 2005-06-01 | 2005-08-10 | Chevron: 27.60 USD + 0.618 CVX | 27.60 + 0.618 × 62.48 = 66.21 vs 66.10 | Sí (`160534`) |
| VPI | 2005-12-01 | 2006-01-30 | Occidental: 20.00 USD + 0.42 OXY | 59.68 vs 59.62 | Sí (`160534`) |
| WGR | 2006-06-01 | 2006-08-23 | Anadarko: 61.00 USD | 61.00 vs 60.99 | Sí (`160534`) |
| BLS | 2006-12-01 | 2006-12-29 | AT&T: 1.325 T | 47.37 vs 47.11 | No: su rebalanceo incluye ASN y EQR |
| GLDN1 | 2007-12-03 | 2008-02-28 | VimpelCom: 105.00 USD | 105.00 vs 105.02 | Sí (`160540`) |
| DNA1 | 2008-12-01 | 2009-03-26 | Roche: 95.00 USD | 95.00 vs 94.97 | Sí (`160540`) |
| ROH | 2008-12-01 | 2009-04-01 | Dow: 78.97 USD (78.00 + 0.97) | 78.97 vs 78.94 | Sí (`160540`) |
| MVL | 2009-12-01 | 2009-12-31 | Disney: 30.00 USD + 0.7452 DIS | 54.03 vs 54.08 | Sí (`160540`) |
| MIL1 | 2010-06-01 | 2010-07-14 | Merck KGaA: 107.00 USD | 107.00 vs 106.95 | Sí (`160540`) |
| CHSI | 2012-06-01 | 2012-07-02 | SXC (CTRX): 28.00 USD + 0.6606 | 92.06 vs 92.00 | Sí (`160540`) |
| FRX1 | 2014-06-02 | 2014-06-30 | Actavis (AGN): 26.04 USD + 0.3306 | 100.09 vs 99.00 | No: su rebalanceo incluye SHPG |
| SIRO | 2015-12-01 | 2016-02-26 | DENTSPLY: 1.8142 XRAY | 110.59 vs 109.97 | Sí (control `160838`) |
| LLTC | 2016-12-01 | 2017-03-10 | Analog Devices: 46.00 USD + 0.2321 ADI | 65.08 vs 65.00 | Sí (control) |
| ANDV | 2018-06-01 | 2018-09-28 | Marathon: ~87% en 1.87 MPC y ~13% en 152.27 USD | 153.89 vs 153.50 | Sí (control); **aproximado**: el 8-K dice "aproximadamente 87%" |
| ESRX | 2018-12-03 | 2018-12-20 | Cigna: 48.75 USD + 0.2434 CI | 92.51 vs 92.33 | Sí (control) |

Identificadores locales:
- **Actavis = `AGN`**: inferido por precio. El 2014-07-01 cotizaba a 224 USD; Forest usó 219 USD como referencia para las fracciones.
- **SXC = `CTRX`**: la empresa se renombró Catamaran.
- **New Cigna = `CI`**.

## B. Pendientes que impiden reproducir los 45 (6 posiciones, 3 tickers)

| Ticker | Nombre (según el motor) | Rebalanceos | Problema | Evidencia o decisión requerida |
|---|---|---|---|---|
| ASN | ARCHSTONE SMITH TRUST | 2004-12-01, 2006-12-01 | Sin serie local; fuera del registro (universo KN) | Serie diaria de precios brutos, dividendos y splits en USD (por ejemplo, exportación Sharadar del motor) y confirmación de que es US Equity |
| EQR | EQUITY RESIDENTIAL | 2006-12-01 | Ídem | Ídem |
| SHPG | SHIRE PLC | 2013-12-02, 2014-06-02, 2015-06-01 | Ídem; además es un emisor no estadounidense que cotiza en EE. UU. | Serie de precios **y decisión de mandato**: ¿un ADR o una acción extranjera cotizada en USD cuenta como US Equity? No se excluye ni se sustituye sin su decisión |

Con esa evidencia, la corrida completa es `config/tavan_historico.yaml`.

## C. Salidas de cartera

En el control, las 297 salidas por cambio de pesos tienen venta ejecutada en la apertura del rebalanceo o fueron convertidas antes por un evento. En los tramos de verificación: 30 y 176. La ausencia de un ticker en el archivo no se toma como venta: se comprueba la orden ejecutada (validación `salidas_de_cartera`).
