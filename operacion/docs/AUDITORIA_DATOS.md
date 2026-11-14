# Auditoría de datos locales (Fase 0)

Fecha: 2026-11-13. Rama: `operacion`. Alcance: lectura de esquemas, muestras y perfiles completos de `../referencias/`. No se modificó ningún original.

Estados: **[C]** comprobado con código sobre los archivos, **[I]** inferido, **[P]** pendiente de verificar.

Archivos de soporte:

- `docs/manifiesto_datos.csv`: 2,245 archivos con ruta, formato, bytes, md5, filas, cobertura, frecuencia, moneda, fuente y estado.
- `docs/cobertura_time_series.csv`: perfil por ticker (filas, fechas, duplicados, nulos, precios no positivos, saltos > 50%, rachas de cierre repetido, días con volumen cero, splits y dividendos).

Herramienta: Python 3.14 con `polars`, ejecutado con `uv` en un entorno temporal. En este equipo, el Control de Aplicaciones de Windows bloquea las DLL de `pyarrow` y de `pandas`; `polars`, `numpy`, `plotly`, `pyyaml` y `pytest` cargan correctamente **[C]**.

## 1. Inventario

| Conjunto | Ruta | Tamaño | Contenido | Cobertura |
|---|---|---|---|---|
| Precios por instrumento | `../referencias/Time_Series/*.parquet` | 768 MB, 2,205 archivos | 2,203 tickers con 17 columnas, más `DFF.parquet` y `KN_US_Equity_Core.parquet` | 1998-01-02 a 2026-08-14 **[C]** |
| Universo KN Core | `../referencias/Copia de KN_US_Equity_Core/` | 115 MB | Pesos diarios, membresía diaria 0/1, retorno diario del índice y lista de 2,203 tickers | 1998-12-31 a 2026-11-06 **[C]** |
| Modelo de factores | `../referencias/KN_US_Equity_Factor_Model_2026-11-06/` | 2.0 GB, 22 archivos | Retornos de 17 factores y contribuciones por acción y factor | 2000-01-03 a 2026-11-06, 6,753 sesiones **[C]** |
| Bot | `../referencias/live_trading_bot 9.py` | 15 KB, 358 líneas | Bot intradía MT5 de un solo símbolo | Ver sección 7 |
| Bibliografía | `../referencias/Books/` | 97 MB, 12 PDF | Ver `REFERENCIAS_METODOLOGICAS.md` | n/a |

Las 22 sumas md5 del modelo de factores coinciden con `MANIFEST.md5` **[C]**.

## 2. `Time_Series`: esquema y convenciones

Columnas, idénticas en los 2,203 archivos de instrumentos **[C]**: `m_date`, `m_open_split_adjusted`, `m_high_split_adjusted`, `m_low_split_adjusted`, `m_close`, `m_close_split_adjusted`, `m_close_dividend_and_split_adjusted`, `m_volume_split_adjusted`, `d_ex_dividend_date_dividend_split_adjusted`, `c_split_ratio`, `c_dividend_and_split_ratio`, `c_close_dividend_and_split_adjusted`, `c_open`, `c_open_dividend_and_split_adjusted`, `c_log_returns_total`, `c_traded_value`, `c_volume_dividend_and_split_adjusted`. Todas son `Float64`, salvo `m_date`, que es `Date`.

- `m_close` y `c_open` son precios **brutos**. Ejemplo AAPL 2020-08-27: `m_close` 500.04, `c_open` 508.57; después del split 4:1, el 2020-08-31 `m_close` vale 129.04 **[C]**.
- `c_split_ratio` es un **factor acumulado hacia atrás**, no un indicador de evento: en AAPL toma 0.25 antes del 2020-08-31 y 1.0 después **[C]**. Un split se detecta como un cambio de este factor.
- `m_close_dividend_and_split_adjusted` es un precio de retorno total. Su diferencia con la versión recalculada `c_close_...` es como máximo 0.0006 en AAPL **[C]**. Los dividendos aparecen en `d_ex_dividend_...` (AAPL 0.27 el 2026-05-11) **[C]**; la columna contiene el dividendo ajustado por split.
- Apertura: `c_open` es distinta del cierre en casi todas las sesiones (iguales en 0.1% de los días de AAPL; mediana de 1.3% en una muestra de 300 archivos) **[C]**. Permite ejecutar en la apertura de t+1. Que sea la subasta de apertura oficial es **[I]**.
- Volumen y monto operado (`c_traded_value`) están disponibles. Permiten un límite de participación.
- Moneda: no se declara en ningún archivo. USD es **[I]**: tickers de EE. UU., SPY presente y precios coherentes con NYSE y Nasdaq. No existen metadatos de tipo de instrumento, mercado ni moneda **[C]**. La verificación de elegibilidad exigida en §1.1 del mandato queda **[P]**.

### Rendimiento total sin doble conteo de dividendos **[C]**

Fórmula verificada para cada sesión t con dato:

- Factor de split: `c_split_ratio[t] / c_split_ratio[t-1]`.
- Dividendo bruto por acción: `d_ex_dividend_date_dividend_split_adjusted[t] / c_split_ratio[t]`.
- Rendimiento total: `factor * (m_close[t] + dividendo_bruto[t]) / m_close[t-1] - 1`.

Esta reconstrucción coincide con `c_close_dividend_and_split_adjusted` con un error diario máximo menor a 1e-15 en SPY, AAPL, MSFT, JNJ, JPM, XOM y PG (validación que registra cada corrida). La columna `m_close_dividend_and_split_adjusted` está **redondeada a 3 decimales**: en AAPL, cuyo precio ajustado en 1998 es menor a 1 USD, el redondeo acumula una diferencia de 0.4% en el crecimiento entre 1998 y 2026. Por eso el motor no la usa.

Convención del motor: contabilidad con precios brutos más eventos (acciones × factor de split y dividendo en efectivo en la fecha ex). Las señales y los benchmarks teóricos usan `c_*_dividend_and_split_adjusted`. Las dos vías nunca se suman, así que no hay doble conteo.

Señales sobre series ajustadas hacia atrás: el ajuste multiplica todo el pasado por una constante conocida después. Los indicadores usados son invariantes a esa escala (precio frente a su media, cruces, razones, ADX, RSI), por lo que no introducen información futura. La prueba de causalidad de cada corrida lo verifica alterando los precios posteriores a tres cortes.

### Calidad de `Time_Series` **[C]**

| Control | Resultado |
|---|---|
| Fechas duplicadas | 0 archivos |
| Orden temporal | Todos ordenados |
| Cierres o aperturas nulos | 0 |
| Cierres ≤ 0 | 0 |
| Variación diaria ajustada > 50% | 460 archivos. Los casos más extremos son centavos y quiebras (TXCCQ, AKRXQ, CETV, EPEGQ) y también NVAX y GME. Se investigaron muestras y son coherentes con precios reales de baja cotización. No se eliminan. |
| Racha de ≥ 5 cierres idénticos | 175 archivos (máximo 248, en TXCCQ). Indicio de precio obsoleto o sin negociación. |
| Días con volumen cero | 280 archivos |
| Calendario | Las fechas de AAPL, SPY, JPM y XOM coinciden con el calendario del índice KN Core. Las únicas diferencias son las 252 sesiones de 1998, anteriores al índice. |
| Fin de serie | 1,067 tickers terminan el 2026-08-14 (supervivientes); el resto termina antes. |
| Sufijos | 371 tickers con punto o dígito final (p. ej., `ADT1`, `AFS.A`). El dígito distingue tickers reutilizados **[I]**. |

## 3. Universo KN US Equity Core

- `Membership_Daily`: matriz 7,006 × 2,203 con valores 0/1. Entre 622 y 916 miembros por sesión (mediana 812). La membresía cambia en 793 sesiones **[C]**. Miembros en la primera sesión de enero: 629 en 1999, 906 en 2015 y 719 en 2026 **[C]**.
- `Holdings_Daily`: pesos con suma por fila entre 0.99997 y 1.00003 que cambian todos los días. Peso individual máximo entre 2.2% y 7.9%. Al 2026-11-06, los mayores son AAPL (7.1%), NVDA (6.3%) y MSFT (5.6%) **[C]**. Patrón de un índice ponderado por capitalización **[I]**.
- `Returns_Daily` y `KN_US_Equity_Core.parquet`: índice de 1999-01-04 a 2026-11-06, sin nulos. En el parquet, `m_close` es igual al ajustado y `c_open` es igual a `m_close` **[C]**: el índice no tiene apertura propia.
- Comparación con SPY entre 1999-01-04 y 2026-08-14 **[C]**: índice ×10.46 (CAGR 8.88%), SPY retorno total ×10.19 (8.77%), SPY precio ×6.31 (6.90%). Correlación diaria 0.985, volatilidad anual 19.2% en ambos. Por lo tanto, el índice es de **retorno total** **[I]**, sin costos y no invertible.
- Supervivencia: la lista contiene deslistados (AAMRQ, ABKFQ, ACKHQ…) y 1,136 tickers terminan antes del 2026-08-14 **[C]**. Esto reduce el sesgo de supervivencia. Que la membresía se haya decidido solo con información disponible en cada fecha es **[P]**: el archivo es una copia generada en 2026 y no documenta su regla.

### Cruces de cobertura **[C]**

- 2,202 de 2,203 tickers del universo tienen precios. `SIX` no tiene archivo y es miembro durante 1,008 sesiones; fuera de él, ninguna sesión de miembro carece de precio.
- `SPY` tiene precios (1998-01-02 a 2026-08-14) y no forma parte del universo.
- **Brecha final:** la membresía y el modelo de factores llegan al 2026-11-06, pero los precios terminan el 2026-08-14. Quedan 59 sesiones y 41,092 días-miembro sin precios.
- Deslistados: en los no supervivientes, la mediana entre el último precio y la última sesión de membresía es de 1 día. **No hay retorno de deslistamiento**: la serie termina en el último cierre negociado **[C]**. El valor final que recibió el accionista en una quiebra no está en los datos **[P]**.

## 4. Liquidez USD: `DFF.parquet`

- 10,452 observaciones diarias de calendario, incluidos fines de semana, del 1998-01-02 al 2026-08-14. Sin nulos ni huecos. Tasa anual en decimal entre 0.0004 y 0.0706; último valor 0.0363 **[C]**.
- `DFF` corresponde a la tasa efectiva de fondos federales (serie FRED DFF) **[I]**: no hay documentación de fuente. Es una tasa interbancaria overnight, no lo que paga un broker por el efectivo. Base de devengo propuesta: Act/360 **[P]**.

## 5. Modelo de factores KN, experiment_3

- `Model_Returns_Daily`: 6,753 × 17 retornos diarios de Market, cinco estilos (Size, Value, Momentum, Beta, Residual_Volatility) y 11 sectores KN, sin nulos **[C]**.
- Los archivos por factor **no son exposiciones**: según el README, cada celda es la exposición al cierre anterior por el retorno del factor. Hay 2,152 tickers, todos en el universo; los 2,151 que no son SIX tienen precios **[C]**. La exposición se podría recuperar dividiendo entre el retorno del factor, con inestabilidad cuando ese retorno es cercano a cero **[I]**.
- El README lo marca como "provisional". No documenta el método de estimación, las ventanas ni si las exposiciones o las covarianzas usan información posterior **[P]**. Hasta verificarlo, no debe usarse para señales, solo para atribución ex post etiquetada como exploratoria.
- **No hay factor de calidad**, ni rentabilidad, ni fundamentales en ningún conjunto local **[C]**.
- El sector KN de cada acción y fecha podría inferirse del archivo sectorial con valor no nulo **[I]**. Serviría para límites sectoriales, con la misma reserva de método.

## 6. Ventana común utilizable **[C]**

| Requisito | Disponible |
|---|---|
| Precios y apertura para ejecutar | 1998-01-02 a 2026-08-14 |
| Universo point-in-time aparente | 1998-12-31 a 2026-11-06 |
| Liquidez DFF | 1998-01-02 a 2026-08-14 |
| Benchmark KN Core / SPY | 1999-01-04 / 1998-01-02 a 2026-08-14 |
| Factores (solo atribución) | 2000-01-03 a 2026-11-06 |

Con un calentamiento de 12 meses para momentum desde 1998, la primera señal posible cae en enero de 1999. La fecha efectiva común propuesta es **2000-01-03** a **2026-08-14**, unos 26.6 años **[P: decisión]**.

## 7. Bot `live_trading_bot 9.py`

Se leyó y no se ejecutó ni se importó.

- Propósito: comprar y cerrar posiciones largas en el símbolo `BITCOIN` de MetaTrader 5, con velas de 1 y 5 minutos, en un bucle infinito cada 60 s **[C]**.
- Conexiones: `mt5.initialize()` usa la sesión abierta del terminal; `mt5.order_send` envía **órdenes reales** de compra y venta (líneas 236 y 300). También usa `account_info` y `positions_get` **[C]**.
- Credenciales: no hay claves, contraseñas, logins ni números de cuenta en el archivo **[C]**. El riesgo es operativo: ejecutarlo opera la cuenta abierta en el terminal.
- Dependencias: `MetaTrader5`, `ta`, `pandas` y `numpy`. Escribe `trading_log.csv` en el directorio de trabajo **[C]**.
- Fallos observados **[C]**:
  - `last['NVOL'] > high_nv` compara con un cuantil calculado sobre una ventana que incluye la observación actual.
  - El dimensionamiento usa `ATR_MULT=1.6`, pero el stop usa `STOP_ATR=2.5`, así que el riesgo real no coincide con `RISK_PCT`.
  - `max(vol, min_lot)` puede superar el riesgo y el saldo.
  - No verifica el `retcode` de los cierres.
  - El diccionario de log repite la clave `profit_pct`.
  - `quit()` dentro de la librería; `utcnow()` está obsoleto.
  - El spread se compara con umbrales absolutos (180) sin unidad.
  - TP1 cierra la mitad sin marcar estado, así que puede repetirse en cada minuto.
  - No tiene licencia declarada.
- Reutilizable: solo ideas, ninguna aplicable directamente. Por ejemplo, el registro estructurado de cada decisión con sus condiciones y la verificación de `lot_step` y tamaño mínimo. Su lógica es intradía, en cripto y técnica; no se relaciona con TAVAN, el universo USD de acciones ni la frecuencia mensual. **Recomendación: no reutilizar código.**

## 8. Riesgos de control de versiones

`../referencias/` (unos 2.9 GB, con libros protegidos) e `../INSTRUCCIONES_OPERACION.md` no están versionados ni ignorados. Un `git add .` los incluiría. Propuesta pendiente de aprobación: añadir `../referencias/` y `reports/` a `.gitignore` y usar rutas configurables.

## 9. Limitaciones que condicionan conclusiones

1. Sin fundamentales point-in-time: no es posible calcular "calidad" con datos locales.
2. Sin retorno de deslistamiento: sesgo optimista en quiebras si se valúa al último cierre.
3. La construcción de la membresía no está documentada: los resultados sobre el universo KN son exploratorios hasta verificar la regla.
4. El modelo de factores es provisional y su método no está documentado.
5. No hay costos observados (spread histórico, comisiones): todos serán supuestos con sensibilidad.
6. Precios hasta 2026-08-14: no hay datos fuera de muestra posteriores a esa fecha.

## 10. Nueva versión de `Time_Series` (reemplazo intencional del usuario, 2026-11-13)

Auditoría de solo lectura: `uv run python -m pensionadas auditar --directorio ../referencias/Time_Series --destino ../reports/auditoria_datos_20261113 --manifiesto-previo ../reports/20261113-163451_tavan_8637b1bf73/manifiesto_corrida.json --calendario config/calendario_sesiones.csv --kn "../referencias/Copia de KN_US_Equity_Core/KN_US_Equity_Core_Returns_Daily.csv"`. Resultado en `../reports/auditoria_datos_20261113/` (`inventario.csv` con SHA-256 por archivo y `auditoria.json`). Las secciones 1 a 9 describen la versión anterior y se conservan como antecedente. El manifiesto previo `docs/manifiesto_datos.csv` no se sobrescribe.

### 10.1 Inventario por rol **[C]**
| Rol | Archivos | Nota |
|---|---|---|
| precio_ohlcv | 7,747 | Un único esquema de 176 columnas (Data Curator/Sharadar); 1997-12-31 a 2026-08-14; 3,024 llegan al 2026-08-14; sin fechas duplicadas, desordenadas ni cierres no positivos o nulos |
| tasa | 1 | `DFF.parquet` (m_date, rate), 1998-01-02 a 2026-08-14, 7 días por semana; idéntico (md5) al de la versión anterior |
| catalogo | 1 | `Copia de tickers_bulk.csv` (73,980 filas × 28 columnas, estructura TICKERS de Sharadar) |
| otro | 2 | `.gitkeep`, `desktop.ini`: se listan y nunca se cargan |

Versión de datos (hash del inventario ordenado): `dcde3a8050ab2786…`. Ya no existen `SPY.parquet` ni `KN_US_Equity_Core.parquet`; KN se toma de su serie publicada en `Copia de KN_US_Equity_Core/`.

### 10.2 Comparación con la corrida 16:34 (`20261113-163451`) **[C]**
De sus 202 entradas: 198 modificadas (mismo nombre, otro contenido y otro esquema), 1 igual (`DFF.parquet`) y 3 ausentes en esta carpeta (`SPY.parquet`, `KN_US_Equity_Core.parquet` y `pesos_por_rebalanceo.csv`, que vive en otra carpeta). Hay 7,552 archivos nuevos. Un hash detecta el cambio pero no recupera los archivos anteriores: la corrida 16:34 no puede regenerarse exactamente y ninguna corrida nueva la reproduce.

### 10.3 Semántica de columnas **[C]**
Verificada contra la documentación del Data Curator 0.51 (proveedor Sharadar) y casos conocidos:
- `m_close` es el precio bruto: AAPL 500.04 el 2020-08-27 y 129.04 el 2020-08-31, tras el split 4:1.
- Los precios ajustados vienen redondeados a 3 decimales.
- `c_split_ratio` cambió de convención (ahora bruto/ajustado = 4.000018 antes del split) y es ruidoso: se usa `s_split_date_*`.
- `d_ex_dividend_date_dividend` está en acciones de hoy: 0.205 el 2020-08-07, cuando el pago fue 0.82 antes del split. La columna `_split_adjusted` está vacía.
- Máximo, mínimo, apertura y volumen solo existen ajustados por split.
- En los 350 tickers de la historia hay 550 eventos de split, consistentes con los precios salvo MNST, TIE y KMI1 fuera de tenencia.
- Las escisiones no aparecen como dividendo. Las que caen en tenencias son seis (FTI1 2008-08-01, MYGN 2009-06-15, OXY 2014-12-01 y 2020-08-03, VAR 2017-01-30, T 2022-04-11) y se tratan en `config/escisiones.csv`.

### 10.4 Catálogo **[C]**
- Tablas SEP, SF1, SF2, SF3B y SFP. El ticker se repite entre tablas (18,683 tickers con más de una fila) y es único dentro de las tablas de precios (SEP, SFP): 30,706 tickers.
- Foto actual (`lastupdated` máx. 2026-08-18): no point-in-time.
- Tiene categoría, moneda, bolsa, domicilio, sector e industria actuales.
- El ticker `DFF` del catálogo es un ETD de Bank of America, no la tasa.
- No se infiere domicilio estadounidense por cotizar en USD.

### 10.5 Casos históricos
| Ticker | Catálogo | Serie local | Estado |
|---|---|---|---|
| ASN | Archstone-Smith, acción común doméstica, Colorado, deslistada 2007-10-04 | Sí | Resuelto: elegible por la regla del mandato |
| EQR | Equity Residential, Illinois, activa | Sí | Resuelto |
| SHPG | Shire PLC, «Domestic Common Stock» según Sharadar, domicilio Reino Unido, relacionada SHPGY, deslistada 2019-01-07 | Sí | Pendiente: decisión del usuario (el reto admite cualquier acción; el mandato es US Equity) |
| BLS, FRX1 | Acciones domésticas deslistadas | Sí | Con evento documentado; no simulados en el tramo vigente |

Los 45 rebalanceos quedan bloqueados solo por SHPG (2013-12-02, 2014-06-02 y 2015-06-01).

## 11. Precios CSV de los 19 ETF de KHATAR (recibidos 2026-11-13)

Archivos `../referencias/Time_Series/<TICKER>.csv`, uno por ETF, añadidos por el usuario; no se modificaron ni se copiaron. Lectura en `datos.leer_instrumento_csv` (METODOLOGIA §14.1). Los Parquet existentes de acciones siguen leyéndose igual; un ticker con ambos formatos se rechaza.

### 11.1 Formato **[C]**

- Extensión `.csv`, delimitador coma, encabezado `date,open,high,low,close,volume,adjusted_close`, fechas ISO `YYYY-MM-DD`, precios a 2 decimales, volumen entero.
- Moneda y proveedor **no declarados** en los archivos. USD se **infiere** del catálogo TICKERS (bolsas de EE. UU., `currency = USD`) **[I]**.
- `open/high/low/close` son brutos: los splits aparecen como saltos (EEM 3:1 el 2008-07-24; XLB, XLE, XLK, XLU y XLY 2:1 el 2025-12-05, confirmado por el comunicado de State Street del 2025-11-20). `adjusted_close` está ajustado hacia atrás por splits y distribuciones **[C]**.
- No hay columnas de dividendos ni splits: se infieren del `adjusted_close` **[I]**. Volumen tratado como ajustado por splits, por su continuidad en los splits **[I]**: el control de participación no queda verificado (P03).
- No hay aperturas ni volúmenes faltantes que haya que rellenar; no se inventó ninguno.

### 11.2 Cobertura y calidad **[C]**

Para los 19: 0 fechas duplicadas, 0 nulos, 0 precios no positivos, 0 sesiones NYSE faltantes entre la primera y la última fila. Cada archivo trae las últimas 5,000 filas (IEI y TLH empiezan en su primera fecha del catálogo, 2007-01-11). Todas las tenencias (2008-01-02 a 2026-08-14) tienen precio en la compra, durante la tenencia y en la venta.

«Dif. CAGR propio − ajustado»: CAGR 2008-01-02 a 2026-08-14 del rendimiento total reconstruido (cierre bruto + eventos inferidos) menos el del `adjusted_close`. «Hallazgos de calidad»: días con diferencia diaria > 0.5% entre ambos.

| ETF | Filas | Desde | Hasta | 1.ª tenencia | Rebalanceos con peso | Dividendos inferidos 2008-2026 | Splits inferidos | Distribuciones > 5% | Dif. CAGR propio − ajustado | Hallazgos de calidad | SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| XLB | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 38 | 74 | [(2025-12-05, 2.0)] | — | -0.003 pp | 0 | `888e2abda025172f50cdeb4093a7fa7f9823385a7e7d7965d3e11f66823119de` |
| XLE | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 37 | 75 | [(2025-12-05, 2.0)] | — | -0.008 pp | 0 | `f33c072dd231240ee565b6c246e0ae57676de3a239801f5349aa6a6d3d95e1c5` |
| XLF | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 38 | 72 | — | [(2016-09-19, 0.2295)] | -0.063 pp | 0 | `10b43e505d5dc40e6bb6b3e9408b00c4d6f1dc4e5fb10833b4906bccb4f75f93` |
| XLI | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 37 | 74 | — | — | +0.009 pp | 0 | `b6ab68af232f6ac84cc5b03c3802df69f3c174f69e885098a8d0164d981e44a5` |
| XLK | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 38 | 73 | [(2025-12-05, 2.0)] | — | -0.008 pp | 0 | `4f28dff8106a954be675029c456da874e61ba75cd2e2ceb43310ffc3580d511a` |
| XLP | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 38 | 74 | — | — | +0.006 pp | 0 | `2f8f38a49c558e1b93da6e2d7487f7e17c3dd72735c2645e7f9dd8c6aa00b8b6` |
| XLU | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 38 | 74 | [(2025-12-05, 2.0)] | — | -0.006 pp | 0 | `e2cf888d4b1710365e5c1a5c05789744de696c5be4a422fc2bb67d5fd536986a` |
| XLV | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 37 | 75 | — | — | +0.001 pp | 0 | `5950c891668a0036badef5bbab96a39153253ab8c8abd5999153659e81ba033c` |
| XLY | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 37 | 73 | [(2025-12-05, 2.0)] | — | +0.002 pp | 0 | `c1b86617138144d36652b504cb88afa41a5ec86f2e4a48ed29670d67684b5199` |
| EFA | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 36 | 38 | — | — | +0.004 pp | 0 | `52317f6bfe96b2db242fa3a8e4ee4164fcb9a18c1dbff7daabd8d82d1118df71` |
| EEM | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 37 | 39 | [(2008-07-24, 3.0)] | — | -0.007 pp | 0 | `0166a1f8502b3aa6e2350c4252310d6ba57471f1a063789528121f144fc24fff` |
| VNQ | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 36 | 74 | — | — | -0.011 pp | 0 | `2825c6d3cff12b20761969a603b7da94a054df3c7b2ffb03fb66acc40384406a` |
| GLD | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 38 | 0 | — | — | +0.000 pp | 3 | `fd190cf9e03c711d49be063a1d7f37c7f0849ef48aa21bc3686177d2cf907f2b` |
| DBC | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 38 | 7 | — | [(2024-12-23, 0.0531)] | +0.004 pp | 0 | `11b78d47db5effb167f03d4ab030374b0b306a26848c71afe354a7235708c45d` |
| SHY | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 33 | 212 | — | — | -0.018 pp | 0 | `da598255be43a12051ba4127dbc1ed09e347803677326c710a65216408a5a447` |
| IEI | 4992 | 2007-01-11 | 2026-11-12 | 2008-01-02 | 33 | 223 | — | — | -0.002 pp | 0 | `8fef31fe1178654683fa56174e3ad451349841e121eee7e89651cdf9ee02e1b2` |
| IEF | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 33 | 223 | — | — | +0.002 pp | 0 | `93c140cf08005bdbcc13c08019c7dee81d75739e5b3b80143d9bbb059d991150` |
| TLH | 4992 | 2007-01-11 | 2026-11-12 | 2008-01-02 | 33 | 223 | — | — | +0.004 pp | 0 | `8799128a31ff8148624ae09b8166bd6adf5d9403c2b278405bfbef1e49e1c8b9` |
| TLT | 5000 | 2006-12-28 | 2026-11-12 | 2008-01-02 | 33 | 223 | — | — | -0.001 pp | 0 | `7c60178dbe6ad7cc726072492efec09a6cebee170af3048bdde4d51703767f9e` |

Observaciones:
Las columnas «Dividendos inferidos» y «Splits inferidos» salen del `adjusted_close`. **No son dividendos oficiales verificados.** Estado de cada evento declarado (`config/eventos_etf_confirmados.csv`; fuentes clasificadas en `config/evidencia_etf.csv`):
- **3 confirmados con documento primario:** XLF 2016-09-19 (distribución en especie de XLRE) y DBC 2024-12-23 y 2025-12-22.
- **6 splits inferidos sin documento consultado:** EEM 2008 y los cinco Select Sector de 2025. Se ven en los datos (el cierre cae a 1/2 o 1/3 y el volumen se mantiene continuo), pero sus referencias (CME, Business Wire) no se pudieron abrir y **no los confirman**.
- **Umbral del 5%:** es una alerta para revisar distribuciones grandes antes de simular. No valida las distribuciones menores, que siguen siendo inferidas.

Observaciones:
- **XLF 2016-09-19: distribución EN ESPECIE de acciones de XLRE**, no en efectivo **[C]**. Documentos leídos:
  - suplemento 497 del 2016-09-02 («in-kind distribution of the XLRE shares»);
  - memo OCC #39575 del 2016-08-25 (ex 2016-09-19, registro 2016-09-21, pago 2016-09-22);
  - N-CSR de 2016 (92,087,173 acciones de XLRE distribuidas como dividendo especial).

  El `adjusted_close` implica 4.432178 USD por acción. La razón de 0.139146 XLRE por acción (≈ 4.44356 USD al 2016-09-16) solo consta en una página que no se pudo abrir. Tratamiento e impacto: METODOLOGIA §14.3.
- **DBC:** 2024-12-23, inferido 1.110336 USD frente al oficial 1.11582 (10-K 2025, documento primario); 2025-12-22, inferido 0.74 frente al oficial 0.74424.
  - La corrida 20261113-212729 usó los inferidos.
  - La corrida 20261114-093709 usa los oficiales (`config/dividendos_oficiales_khatar.csv`): +36.62 USD de patrimonio final (METODOLOGIA §14.5).
- **GLD:** no genera ingresos ni distribuye (ficha del emisor), y en los datos no se infiere ningún dividendo.
  - *Convención que debería cumplir el ajustado:* en una serie ajustada hacia atrás, el cociente `adjusted_close/close` es constante entre eventos y solo cambia en la fecha ex de una distribución o de un split. En un fondo sin distribuciones debería ser 1.
  - *Lo observado:* en 2008 el cociente varía de un día a otro sin evento (0.99768, 1.0, 0.99781, 1.00379, 1.0, 0.99460… en septiembre; 0.99510 el 2008-10-07) y supera 1 el 2008-09-16. No es coherente con esa convención, y la causa en el proveedor no se conoce.
  - *Tratamiento:* el cierre bruto no muestra saltos en esas fechas. Se usa el cierre bruto y no se corrige ningún valor. Las 3 fechas en que la diferencia diaria supera 0.5% se aceptan solo porque están listadas con motivo y fuente en `config/discrepancias_revisadas.csv`; cualquier otra discrepancia detendría la corrida.
- La diferencia de CAGR es ≤ 0.063 pp por año en los 19 ETF (la mayor, XLF, por el redondeo de su distribución de 2016).

### 11.3 Identidad y exposición de los ETF (evidencia externa, separada de los CSV)

La evidencia sobre los **ETF** no dice nada sobre los **CSV de precios**:
- **Procedencia de los CSV:** aportados por el usuario. Proveedor, moneda, metodología de ajuste y base del volumen no declarados. Solo se conocen su contenido y sus SHA-256 (§11.1-11.2).
- **Evidencia de los ETF:** `config/evidencia_etf.csv` registra cada comprobación con enlace exacto, documento, fecha del documento, fecha de consulta, dato y si el documento se leyó (`leido`) o solo se localizó (`no_leido`: 403 o tiempo agotado).

Resultado:
- Con documento propio leído: XLB, EFA, EEM, VNQ, GLD, DBC y los 5 del Tesoro.
- XLE, XLF, XLI, XLK, XLP, XLU, XLV y XLY se asumen por analogía con XLB (misma familia Select Sector), sin documento propio.
- VNQ siguió el MSCI US REIT Index hasta 2018-02-01 y el MSCI US IMI Real Estate 25/50 desde 2018-07-24 (hoja F0986 de Vanguard). Entre 2008 y 2018 su exposición fue a REIT.
- Los índices de los ETF del Tesoro son los actuales (ICE); su historia de índices no se verificó.

Todos cotizan en EE. UU. en USD. EFA y EEM invierten fuera de EE. UU., y GLD y DBC no son acciones. Si esas exposiciones son admisibles es una decisión del usuario **no tomada** (P13).
