# Referencias metodológicas

Solo se registran pasajes efectivamente consultados. Las páginas son números de página del PDF local, no necesariamente de la edición impresa. No se leyó ningún libro completo: se extrajeron índices, se buscaron términos en todo el texto y se leyeron fragmentos de las páginas indicadas.

## 1. Inventario de `../referencias/Books/`

| Archivo (abreviado) | Páginas | Estado |
|---|---|---|
| Velu, Hardy y Nehren, *Algorithmic Trading and Quantitative Strategies*, Chapman & Hall/CRC, 2020 | 451 | Índice + pasajes leídos (§2) |
| Abner, *The ETF Handbook*, 2.ª ed., Wiley, 2016 | 371 | Índice + pasajes leídos |
| Chan, *Machine Trading*, Wiley, 2017 | 267 | Índice + pasajes leídos |
| Aldridge, *High-Frequency Trading*, 2.ª ed., Wiley, 2013 | 453 | Solo búsqueda de términos; alta frecuencia, no aplicable |
| Baddeley y Barrowclough, *Running Regressions*, CUP, 2009 | 312 | Solo búsqueda; posible apoyo futuro para regresiones |
| Chan, *Quantitative Trading*, 2.ª ed., Wiley, 2021 | 344 | Índice + pasajes leídos |
| Hastie, Tibshirani y Friedman, *The Elements of Statistical Learning*, 2.ª ed. (ESLII.pdf) | 764 | No consultado |
| Baxter y Rennie, *Financial Calculus* | 242 | No consultado (derivados) |
| *Python for Algorithmic Trading Cookbook* | 412 | Índice + pasaje de walk-forward |
| Grinold y Kahn, *Active Portfolio Management*, McGraw-Hill, 1999 | 621 | Índice + pasajes leídos |
| Hogg, Tanis y Zimmerman, *Probability and Statistical Inference*, Pearson, 2021 | 563 | No consultado |
| Sutton y Barto, *Reinforcement Learning* | 548 | No consultado |

## 2. Pasajes consultados y decisiones que sustentan

| Referencia | Ubicación | Idea aplicable | Limitación | Decisión |
|---|---|---|---|---|
| Chan 2021 | PDF p. 66-67, "Are the Data Survivorship-Bias Free?", Ej. 3.3 | El sesgo de supervivencia infla los resultados | Ejemplo ilustrativo | La cartera de ejemplo se declara con sesgo de supervivencia; deslistados bloquean la corrida |
| Chan 2021 | PDF p. 89-90, "Look-Ahead Bias" | Rezagar las señales y hacer una comprobación final de anticipación | Ejemplos en MATLAB/R | Ejecución en t+1 como mínimo; prueba de alteración del futuro en cada candidato |
| Chan 2021 | PDF p. 91-92, "Data-Snooping Bias" | Pocos parámetros; validación fuera de muestra | Regla empírica | Hasta 3 parámetros declarados por regla (el puntaje del bot conserva sus constantes heredadas, fijas); 16 candidatos fijados antes de correr |
| Chan 2021 | PDF p. 114-115, "Transaction Costs" | Sin costos no hay backtest realista | Sin parámetros para este universo | 5 pb por lado + sensibilidad 0/10/25 |
| Chan 2021 | PDF p. 176, "Is the use of stop loss a good risk management practice?" | Ante saltos discontinuos, el stop se ejecuta a precios peores y realiza la pérdida | Opinión del autor con argumento | Se descartan los stops ATR del bot (las sesiones bursátiles tienen gaps y aquí solo hay precio de apertura y cierre) |
| Chan 2021 | PDF p. 192 | Reoptimización con conjunto creciente = walk-forward | | Sin reoptimización: parámetros fijos, así que no se requiere walk-forward (ver METODOLOGIA §6) |
| Chan 2017 | PDF p. 47-48 | Con datos sin sesgo de supervivencia, solo se predicen activos con datos válidos | Usa CRSP | Señal no disponible = conservar el peso pasivo |
| Velu et al. 2020 | PDF p. 180-181, §5.3.1-5.3.2 | Las reglas de entrada y salida deben juzgarse ajustando por la fracción del tiempo fuera del mercado (Sweeney 1988; Fama y Blume 1966); definiciones de SMA, EWA y reglas de media móvil | Supuesto de prima de riesgo constante | Descomposición de la diferencia de CAGR en efecto de exposición y efecto de sincronización; candidatos SMA y EMA |
| Velu et al. 2020 | PDF p. 182 | Regla con bandas de Bollinger | | No incluida: el bot solo usa la pendiente de la banda superior para el régimen |
| Velu et al. 2020 | PDF p. 204 | Seguimiento de tendencia; "el momentum parece durar alrededor de un año y luego revertirse" | Resultado citado para futuros | Ventanas de momentum de 126 y 252 sesiones |
| Velu et al. 2020 | PDF p. 145, §4.2 | Modelos de cambio de régimen y de punto de cambio | Modelos estadísticos no implementados | Se usa una regla simple y causal (ADX + pendiente) por transparencia; los modelos de Markov quedan fuera de alcance |
| Grinold y Kahn 1999 | Cap. 5, PDF p. 117-118 | Information ratio | | TE e IR contra SPY con dividendos |
| Grinold y Kahn 1999 | PDF p. 283 | Hay más estabilidad que inestabilidad en volatilidades y correlaciones | Afirmación general del texto | Los regímenes se tratan como descripción y filtro, no como predicción |
| Grinold y Kahn 1999 | PDF p. 565-568 | La supervivencia genera persistencia aparente | Sobre fondos | Prudencia con resultados de la cartera de ejemplo |
| Abner 2016 | PDF p. 131 y 183 | El volumen no equivale a liquidez; TCA para órdenes grandes | Institucional | SPY: réplica con costos, distinta del índice teórico |
| *Python for Algorithmic Trading Cookbook* | PDF p. 186-187 | Ejemplo de particiones móviles para walk-forward | Ejemplo de librería | Referencia para una futura versión con recalibración |

No hay en `Books/` una definición de un factor de **calidad** aplicable [P].

## 3. Bot de referencia `live_trading_bot 9.py`

Se leyó y no se ejecutó, no se importó ni se conectó a MT5. Opera BITCOIN en velas de 1 y 5 minutos.

### 3.1 Reutilizable (como concepto, reimplementado y probado)

| Elemento del bot | Uso aquí | Verificación |
|---|---|---|
| EMA, MACD, RSI, ADX de Wilder (`ta`) | Reimplementados en `src/pensionadas/indicadores.py` sobre precios diarios | Pruebas de valores conocidos y de causalidad (`tests/test_entradas.py`) |
| Clasificación Bullish/Bearish/Sideways con ADX y pendiente | Régimen causal: ADX(14) ≥ 20 y pendiente de 20 sesiones de la SMA(50) | Confirmación de 5 sesiones; estadísticas de retraso y cambios |
| Puntaje de condiciones (≥ 3) | Candidato `puntaje_bot` | Evaluado y descartado por el protocolo |
| Registro estructurado de cada decisión | Libro de operaciones y eventos por corrida | CSV en `reports/<run_id>/` |
| Respetar `lot_step` y tamaño mínimo | Acciones enteras, redondeo hacia abajo y efectivo residual conciliado | Pruebas de redondeo y conciliación |

### 3.2 Ideas que requirieron adaptación

- Horizontes: 9/26 en velas M1 pasa a cruces diarios 20/100 y 50/200, y a MACD 12/26/9. El filtro M5 `EMA26` creciente pasa a EMA(130) creciente en 5 sesiones, aproximadamente un horizonte semanal.
- Régimen: la pendiente de la media de la banda de Bollinger superior pasa a la pendiente de la SMA(50). El umbral de ADX se reduce de 22 a 20 para datos diarios; `puntaje_bot` conserva 22.
- NVOL: la volatilidad de rendimientos negativos se conserva (30 sesiones contra su cuantil 45% de 50 sesiones), sin el multiplicador ×100 ni los riesgos asociados.
- Señal de entrada a estado de tenencia: el bot solo decide entradas, y sus salidas son TP/SL. Aquí cada regla define mantener o vender en cada cierre, con ejecución en la siguiente apertura.

### 3.3 Descartado

- Dimensionamiento por riesgo (`RISK_PCT / (ATR_MULT*ATR + spread)`): es incoherente con el stop real (`STOP_ATR=2.5`), y `max(vol, min_lot)` puede superar el riesgo y el saldo. Los pesos vienen del archivo de cartera.
- TP1/TP2/SL por ATR: los gaps de apertura impiden ejecutar al nivel; además, TP1 sin estado se repite cada minuto.
- Filtro de spread absoluto (180) y `spread <= 0.9*ATR`: no hay datos de spread y la unidad no está definida.
- Cuantil de NVOL que incluye la observación actual en `high_nv` para elevar el riesgo: no se usa para dimensionar.
- `order_send` sin revisar el `retcode` de cierres, `quit()`, claves duplicadas en el log y `utcnow()` obsoleto.
- Bucle en vivo de 60 s y conexión a cuenta: fuera de alcance (no hay broker ni operaciones reales).

## 4. Decisiones de la reproducción histórica (2026-11-13)

Fuentes consultadas para esta tarea: el README del motor externo y los pasajes siguientes. Las páginas son del PDF local.

| Fuente | Ubicación verificada | Idea | Decisión | Limitación |
|---|---|---|---|---|
| README del motor (`../referencias/motor_quality_momentum/README.md`) | Tablas "Cómo funciona" y "Las columnas" | Señal el último día hábil de mayo y noviembre; compra el primer día hábil siguiente; si no cotiza, el día siguiente con precio; `peso_objetivo` es una fracción del libro; reserva de efectivo del 2% como parámetro aparte; VWAP diario | Señal al cierre de la sesión previa a `fecha_rebalanceo` y ejecución ese día; orden diferida sin cotización; pesos × 0.70 | El VWAP no puede reproducirse; la reserva del 2% se sustituye por el 30% del mandato |
| Velu et al. 2020 | PDF p. 33-34 (subasta de apertura) | La apertura es el principal mecanismo de formación de precio tras un periodo sin negociación | Se ejecuta a la apertura del día de rebalanceo | El impacto de mercado no se modela fuera del spread supuesto |
| Velu et al. 2020 | PDF p. 346-347 (VWAP y POV) | El VWAP es un plan de ejecución que reparte la orden según un perfil de volumen intradía | No se imita el VWAP con datos diarios; la diferencia apertura vs VWAP queda como diferencia de reproducción | Sin datos intradía no se cuantifica esa diferencia |
| Grinold y Kahn 1999 | PDF p. 393-395 (Cap. 14) | Rebalancear con más frecuencia que el horizonte de la señal reacciona a ruido con el mismo costo | Se opera solo en las 45 fechas, sin reajustes intermedios; tolerancia de 0.1% | |
| Chan 2021 | PDF p. 62 y 67 (Ej. 3.3) | Las bases sin supervivientes incluyen los deslistados; el ejemplo usa el último precio de cotización para ilustrar el sesgo | No se adopta la venta forzada al último precio sin evidencia del valor recibido; esos casos bloquean | Elegir un tramo sin casos puede dejar fuera periodos con deslistados (sesgo) |
| Chan 2021 | PDF p. 63 ("Are the Data Split and Dividend Adjusted?") | Los ajustes por split y dividendo deben ser correctos y consistentes | Precios brutos + eventos; dividendos al efectivo; sin doble conteo (verificado < 1e-15) | El motor externo usa precios ajustados (reinversión implícita en la acción): diferencia de reproducción |
| Chan 2021 | PDF p. 69-70 | Sharpe y drawdown máximo como medidas principales; el CAGR por sí solo es engañoso | El reporte y el criterio usan Sharpe y drawdown; el CAGR se muestra con su duración | |
