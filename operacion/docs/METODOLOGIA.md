# Metodología del backtest

> **Guía de vigencia (2026-11-14).** El documento se escribió por etapas y conserva el historial.
>
> | Secciones | Estado | Vigente en su lugar |
> |---|---|---|
> | §2 (orden de eventos), §7 (métricas) y §9 (modo histórico) | Vigentes | Tasas en §13.3 |
> | §13 | Vigente para TAVAN y para el módulo | — |
> | §14 | Vigente para KHATAR | — |
> | §1, datos y calendario | Superada | §13.1 (Parquet), §14.1 (CSV) y §13.2: calendario NYSE explícito, no SPY |
> | §3, §5, §8, §9 y §11: menciones a SPY como benchmark, calendario o referencia de alpha | Superadas | §13.4 y D40: KN US Equity Core es el benchmark principal; SPY es solo comparación opcional |
> | §4 y §6 (protocolo de 16 candidatos) | Antecedente de la capa activa | §13.6 (EMA 50/200 fija, D42) |
> | §8 (limitaciones) | Superada | `ESTADO_ACTUAL.md` y `pendientes.yaml` |
> | §10 | Superada | `ESTRUCTURA_HTML.md` (reporte de cuatro pestañas) |

Código en `src/pensionadas/`. Todas las cifras en USD. Sin apalancamiento, sin ventas en corto y sin efectivo negativo (una violación detiene la corrida). Este módulo es de operación y evaluación; el componente de calidad de TAVAN corresponde al motor externo y no está incluido.

## 1. Productos y entradas

| Producto | Qué corre | Gestión activa |
|---|---|---|
| `tavan`: TAVAN Quality Momentum | Pasivos, benchmarks y el experimento táctico de §4 | Experimental; no valida Quality Momentum |
| `kivun`: KIVUN Trend Factor | Pasivos y benchmarks con una cartera externa | Deshabilitada: `gestion_activa.habilitada: true` se rechaza |
| `khatar`: KHATAR Riesgo Alternativo | Reproducción de los pesos del motor trend-vol-guard (§14); sin corrida por falta de precios de ETF | Deshabilitada (la táctica ya está en los pesos del motor) |

Las mismas restricciones valen para los tres productos:
- Moneda USD obligatoria.
- 70% invertido / 30% efectivo obligatorio: otra combinación se rechaza.
- Solo acciones estadounidenses del universo KN US Equity Core (inferido) y ETF declarados en `config/etf_elegibles.yaml` con moneda USD, bolsa y exposición subyacente. Un ETF de exposición alternativa para KHATAR debe declararse ahí con su exposición real: cotizar en USD no elimina el riesgo de sus subyacentes.

**Cartera** (`config/cartera_*.csv` o `.txt`; separador `,`, `;`, tabulador o `|`), columnas `ticker,peso`. Los pesos son fracciones del **patrimonio total** y suman 0.70 ± 1e-6. Se rechazan sin normalizar: pesos no numéricos, no finitos, negativos o cero, duplicados, tickers fuera del registro, pesos por encima de `peso_maximo_activo` y sumas distintas.

**Datos**: `../referencias/Time_Series/<ticker>.parquet`, leyendo solo las columnas y fechas necesarias. Calendario de sesiones: SPY. Efectivo: `DFF.parquet`. Control: `KN_US_Equity_Core.parquet`.

## 2. Orden de eventos por sesión (`motor.py`)

1. Interés del efectivo: `efectivo × DFF[t-1] × días_naturales / 360`.
2. Split (acciones × factor) y, después, dividendo bruto en efectivo en la fecha ex. Sin impuestos.
3. Ejecución a la **apertura real** de la sesión (`c_open`, bruto) de las órdenes generadas al cierre de t - retraso (retraso ≥ 1). Primero ventas, luego compras limitadas al efectivo después de costos. Sin apertura en la sesión, la orden se difiere: **nunca se opera con un precio arrastrado**.
4. Valuación al cierre bruto. Un activo sin dato se valúa a su último cierre válido solo mientras su racha sin cotización sea ≤ `max_sesiones_sin_cotizacion` (5 por defecto); al exceder el límite, **la corrida se detiene** (`BLOQUEADA.md`). Antes de simular también se calcula la racha máxima de cada instrumento en el periodo, y si excede el límite la configuración se rechaza.
5. La política observa el cierre y propone pesos objetivo.

Al final, el efectivo se concilia con el libro: capital + intereses + dividendos + ventas - compras - costos. Una diferencia mayor a 1e-6 del capital detiene la corrida.

**Tamaño**: `floor(peso × patrimonio_en_apertura / apertura)` acciones enteras. No se operan diferencias menores a 0.1% del patrimonio, salvo la venta total.

**Participación en volumen**: cada orden queda limitada a `participacion_maxima` (5%) × el monto operado medio en USD (`c_traded_value` = cierre bruto × volumen, verificado) de las `ventana_volumen_sesiones` (20) sesiones con dato **anteriores** a la sesión de ejecución. El volumen de la propia sesión nunca se usa, porque no se conoce en la apertura. El exceso se difiere a la siguiente sesión (evento `orden_limitada_volumen`). Sin historia de volumen, el control queda como `participacion_no_verificada`.

**Límites sectoriales: no verificados.** No hay clasificación sectorial en uso; la validación lo declara en cada corrida.

**Costos**: `nocional × spread_bps/1e4 + max(comisión_mínima, comisión_por_acción × cantidad)`. Base: 5 pb y comisión 0, porque no hay tarifa confirmada; la exclusión se declara.

**Deslistados y cobertura**: un instrumento que no cotiza en la primera sesión, o cuya serie termina antes del fin, bloquea la corrida. No se vende al último cierre ni se rellenan precios, porque no existe un tratamiento verificable del valor final. **Exigir cobertura completa limita el universo a instrumentos que sobrevivieron todo el periodo y puede introducir sesgo de supervivencia**: los resultados de una cartera así describen sobrevivientes.

### 2.1 Huecos de datos y ventanas de indicadores

Los indicadores se calculan sobre las **observaciones** de cada activo, no sobre las sesiones del calendario, y su último valor se arrastra durante un hueco. Consecuencias:
- Una ventana de n observaciones abarca n + h sesiones si hubo h sesiones sin dato.
- Durante un hueco la señal queda congelada; cualquier cambio se ejecuta en la primera apertura real.
- En `momentum_absoluto` el rendimiento del activo (n observaciones) se compara con el efectivo de n sesiones: con huecos, los periodos difieren en h sesiones.
- Las medias exponenciales y el ADX de Wilder ponderan por observación.

Con el límite de 5 sesiones seguidas sin cotización, la distorsión por hueco queda acotada. En la cartera de ejemplo la racha máxima es 0 en todos los instrumentos, así que no hubo distorsión.

## 3. Carteras y referencias

| Serie | Definición | Costos |
|---|---|---|
| Pasivo buy-and-hold | Compra inicial a los pesos del archivo; deriva sin rebalanceo; dividendos al efectivo | Sí |
| Pasivo rebalanceado mensual | Pesos del archivo restablecidos con la señal del último cierre de cada mes y ejecutados en la siguiente apertura | Sí |
| Activa (solo TAVAN, experimental) | Ver §4 | Sí |
| Réplica SPY/efectivo | 70% SPY rebalanceado mensualmente en el mismo motor | Sí |
| SPY 100% con dividendos | Rendimiento total, base en la apertura ajustada de la primera sesión | No (teórico; el gasto del ETF ya está en el precio) |
| SPY/efectivo 70/30 | SPY con rendimiento total + DFF; rebalanceo al cierre de fin de mes y deriva entre fechas | No (teórico) |
| KN US Equity Core | Índice de retorno total [I], base en el cierre previo (no tiene apertura) | No (teórico, no invertible) |

El efectivo varía entre rebalanceos; no se garantiza un 30% continuo. El pasivo rebalanceado es la referencia contra la que se juzga la gestión activa.

## 4. Capa de gestión activa (solo TAVAN, EXPERIMENTAL)

- Una regla común para todos los activos, sin parámetros por ticker. Señal 1 = mantener o recomprar hasta el peso del archivo; 0 = vender toda la posición. El efectivo liberado queda en efectivo.
- En cada fin de mes, los activos con señal 1 vuelven a su peso. Exposición máxima al rebalancear: 70%.
- Señal sin historia suficiente = conservar el peso pasivo.
- Hay 16 candidatos fijados en `config/experimentos.yaml` (detalle de reglas en `REFERENCIAS_METODOLOGICAS.md` §3 y en el YAML). No se amplía la lista ni se cambia el criterio para conseguir un ganador.
- Prueba de causalidad por candidato: la señal se recalcula tras multiplicar ×3 los precios y alterar la tasa después de tres cortes, y debe coincidir celda por celda hasta cada corte.

## 5. Regímenes (`regimenes.py`)

- **Tiempo real (causal), por activo y SPY**: ADX(14) de Wilder con máximos, mínimos y cierres ajustados por split hasta t. Si ADX ≥ 20, la dirección es el signo del cambio de 20 sesiones de la SMA(50) del cierre de rendimiento total; si no, el régimen es lateral. Un cambio exige 5 sesiones de persistencia; la fecha de transición es la sesión que lo confirma.
- **Cartera, voto en tiempo real**: `puntaje(t) = Σ wᵢ·cᵢ(t) / Σ wᵢ`, sobre los activos con etiqueta en t, con c = +1/0/-1 y w = pesos del archivo. El **denominador es la suma de pesos con etiqueta**: con todos los activos etiquetados es exactamente el bloque invertido de 0.70, así que el 30% de efectivo no vota ni diluye. El puntaje está en [-1, 1] y equivale a (fracción alcista - fracción bajista) del bloque invertido. Alcista si es ≥ 1/3; bajista si es ≤ -1/3; lateral en otro caso. Ejemplos: 50% alcista + 50% lateral = 0.5, alcista; 40% alcista + 20% bajista + 40% lateral = 0.2, lateral. Probado en `test_voto_de_cartera_normaliza_por_bloque_invertido`.
- **Retrospectivo (descriptivo, usa el futuro)**: fechado de picos y valles con giros ≥ 15%; un tramo es lateral si su rendimiento anualizado es menor a 10% en valor absoluto. Para la cartera se aplica a la curva del **pasivo** rebalanceado, nunca a la activa. Solo describe y mide el retraso de detección.
- El reporte muestra bandas de fondo (tiempo real), una franja comparativa (tiempo real vs retrospectivo), una leyenda, la tabla de transiciones por serie y `regimenes_transiciones.csv` con ambas familias.

## 6. Protocolo de selección y separación de la prueba final

Partición: calibración 2000-01-03 a 2012-12-31, validación 2013-2019 y prueba final 2020-01-01 a 2026-08-14.

**Separación técnica**: la selección usa una copia del mercado **truncada en 2019-12-31** (`Mercado.truncar`). Candidatos, control de selección y pruebas de causalidad se calculan solo con esas sesiones. Solo el candidato elegido, si existe, se simula después en el periodo completo con la regla congelada. Las métricas de calibración y validación con el mercado truncado son idénticas a las de la simulación continua previa (diferencia máxima 0.0), lo que confirma que el motor no usaba datos futuros.

Criterio (sin cambios): Sharpe neto ≥ Sharpe del pasivo rebalanceado + 0.10 y drawdown no peor en más de 2 pp; primero en calibración, con hasta 3 finalistas, y luego en validación. Si nadie pasa, se conserva el control. No hay recalibración, así que no se usa walk-forward.

**Exposición**: el Sharpe de una mezcla constante con efectivo es casi independiente del nivel de exposición. Para el CAGR se reporta la descomposición frente a un comparador teórico de exposición equivalente (efectivo + k × exceso del pasivo).

### 6.1 Qué ya se observó (para no llamar inédita una muestra vista)

- **Validación 2013-2019: observada.** Las métricas de validación de los 16 candidatos se mostraron en todos los reportes de TAVAN y en la conversación, aunque ningún candidato llegó a finalista.
- **Prueba 2020-2026, candidatos: no observada.** En las corridas `20261113-130844`, `-131144` y `-131700` los candidatos se simularon hasta 2026 en memoria, pero sus métricas y curvas de 2020-2026 no se calcularon, escribieron ni mostraron. Desde `20261113-141020` ya no se simulan después de 2019.
- **Prueba 2020-2026, pasivos y benchmarks: observada.** Las métricas del bloque de prueba del pasivo buy-and-hold, del pasivo rebalanceado, de la réplica SPY/efectivo y de los benchmarks aparecen en todos los reportes y en la conversación. En la Fase 0 se observó además el CAGR de SPY y KN Core del periodo completo.

## 7. Métricas (`metricas.py`)

Rendimientos diarios; volatilidad, Sharpe, Sortino, TE e IR anualizados con 252 sesiones. CAGR con días naturales / 365.25. Sortino con objetivo igual a la tasa libre de riesgo. Rotación = (compras + ventas) / 2 / patrimonio medio / años. Beta y alpha por MCO contra SPY con dividendos, con t de Newey-West de 5 rezagos; un alpha así no implica habilidad. Con menos de 63 sesiones, la métrica es "no disponible".

## 8. Limitaciones

- La cartera de ejemplo se eligió hoy: tiene sesgo de selección y de supervivencia. Sus resultados no son evidencia de ningún producto.
- Cobertura completa obligatoria (deslistados bloqueados): posible sesgo de supervivencia en cualquier cartera.
- Elegibilidad US Equity inferida; la ficha de SPY está declarada y pendiente de contrastar con el prospecto.
- DFF es una aproximación de la remuneración del efectivo. Dividendos en la fecha ex, sin impuestos.
- Costos supuestos. La participación usa el monto operado estimado al cierre. Sin control sectorial.
- Splits inversos pueden dejar fracciones de acción (se conservan).
- Las pruebas de software verifican cálculos; no son validación financiera.

## 9. Modo histórico: reproducción de rebalanceos dados

Se activa con `cartera.modo: historica` (`config/tavan_historico.yaml` para los 45 rebalanceos; `config/tavan_historico_2019.yaml` para el tramo continuo).

- **Entrada**: `ticker,fecha_rebalanceo,peso_objetivo` del motor externo. Hay que declarar `convencion_origen: suma_1_sin_efectivo`. Cada fecha debe sumar 1 ± 1e-6; si no, se rechaza (convención ambigua). Peso sobre el patrimonio = peso × 0.70.
- **Ejecución**: la señal se toma al cierre de la sesión anterior a cada `fecha_rebalanceo` y se ejecuta en la apertura de esa fecha, con las mismas reglas de costos, acciones enteras, participación y diferimiento. Lo que sale del archivo se vende y lo que entra se compra. Entre fechas no se opera: los pesos derivan y los dividendos van al efectivo.
- **Cobertura por tenencia**: cada posición debe ser elegible, cotizar en su fecha de compra y tener precio hasta la fecha en que se vende. Antes de simular se listan todas las excepciones con la evidencia que requieren y la corrida se bloquea. Durante la simulación, una posición abierta cuya serie termina también la detiene.
- **Fidelidad**: en cada rebalanceo se compara el peso realizado al cierre del día de ejecución con el objetivo. En el tramo 2019-2026 la desviación máxima fue de 0.33 pp e incluye el movimiento del precio entre la apertura y el cierre.
- **Diferencias deliberadas con el motor externo**:
  - Apertura en lugar de VWAP.
  - Dividendos al efectivo en lugar de precios ajustados.
  - 30% de efectivo en lugar de 2%.
  - Ninguna venta forzada al último precio.
  - Por todo lo anterior, las cifras no deben coincidir con las del motor.
- **Regímenes**: se muestran SPY y las tenencias del último rebalanceo; el voto de cartera usa los pesos vigentes de cada rebalanceo.
- **Sin capa activa**: primero se establece este control (D20). La gestión activa se evaluará después contra él.

## 10. Reporte HTML

Archivo local autocontenido: plotly.js embebido y datos del detalle en JSON dentro del HTML; no requiere internet. Abre con un resumen y secciones desplegables:

1. **Resumen de estrategia**: periodo, capital inicial y final, rendimiento acumulado, CAGR, volatilidad, Sharpe, drawdown, costos y efectivo, con la misma fecha efectiva, capital y moneda para la cartera, la réplica SPY/efectivo con costos y las referencias teóricas. Una métrica imposible de calcular aparece como "no disponible" con su motivo.
2. **Alpha y beta frente a SPY**: `(r_p − rf) = a + b (r_SPY − rf) + e` con rendimientos diarios y rf = DFF[t−1] × días / 360. Alpha anual = 252 × a; errores de Newey-West con floor(4(n/100)^(2/9)) rezagos; IC 95% = ± 1.96 errores. Se reportan n y R². La reserva de efectivo reduce la exposición; la beta también depende de los activos, sus pesos y su evolución. Un alpha positivo no se interpreta como habilidad.
3. **Gráficas generales**: base 100, drawdown y composición histórica con efectivo. En modo histórico, un aviso indica cuántos rebalanceos del archivo se reproducen.
4. **Detalle por acción**: selector de ticker. Precio de cierre ajustado solo por splits y escala logarítmica. Cada marcador sale del libro de operaciones: triángulo verde lleno = entrada, verde hueco = aumento, rojo hueco = reducción, rojo lleno = salida. Se dibuja en la escala de splits (precio real × factor del día) y el cursor muestra fecha de señal, fecha de ejecución, cantidad, precio real, importe, costos, motivo y acciones antes/después. Fondo con régimen causal; franjas inferiores con causal y retrospectivo.
5. **Historial y contribución por acción**: tramos de tenencia, compras, ventas, dividendos, costos, resultado realizado (costo promedio) y no realizado, resultado neto, contribución sobre el capital, y rendimiento del activo mientras se tuvo y en todo el periodo (distinto del resultado de las operaciones). La conciliación Σ resultado neto + intereses = variación patrimonial se verifica en cada corrida.
6. **Indicadores utilizados**: en el control histórico ninguna operación proviene de indicadores; los regímenes solo describen.
7. A 12. Régimen de la cartera, otras gráficas, tablas completas, glosario, limitaciones, validaciones y enlaces a los CSV de respaldo.

Verificación (corrida vigente `20261113-153511`, mismas cifras que `20261113-153250`):
- **Marcadores**: 489 = 489 operaciones del CSV (ticker, fecha, lado, cantidad y precio); 0 fuera del rango máximo-mínimo del día en la escala de splits. La atribución concilia con una diferencia de 1.4e-9 USD.
- **Interacciones en Edge**, controlado con Playwright (13 de 13 comprobaciones):
  - 12 secciones; abrir y cerrar funciona.
  - La gráfica de detalle se dibuja al abrir la sección.
  - El selector cambia título, marcadores y tabla (NVDA 11, AAPL 11, MU 2, que coinciden con los datos).
  - El cursor real sobre un triángulo de NVDA muestra señal, ejecución, cantidad, precio real, importe, costos, motivo, acciones antes y después, y peso objetivo.
  - Los 20 enlaces apuntan a archivos existentes.
  - Al hacer clic en un CSV, Edge lo **descarga** (no lo muestra), con contenido idéntico al original.
  - Sin errores de JavaScript y sin solicitudes a internet.
- **Splits en el control 2019-2026**:
  - AAPL 2020-08-31, factor 4: se tenía; el motor pasó de 122 a 488 acciones.
  - NVDA 2024-06-10, factor 10: se tenía; de 48 a 480 acciones.
  - NVDA 2021-07-20, factor 4: sin posición, sin evento.
  - El motor registró 15 splits en total.
- **Splits en el ejemplo 2000-2026**, donde AAPL atraviesa cuatro splits con posición abierta: 2000-06-21 ×2 (901 → 1,802), 2005-02-28 ×2 (1,270 → 2,540), 2014-06-09 ×7 (349 → 2,443) y 2020-08-31 ×4 (926 → 3,704).

Los factores coinciden con el cambio de `c_split_ratio` en los datos.


## 11. Historial completo, eventos corporativos y componentes (2026-11-13)

- **Pesos**: 45 rebalanceos del libro `quality_momentum`, sin pesos antes de 2004-06-01. Las fechas de señal del motor son el último día hábil de mayo y noviembre; tres de ellas (2004-05-31, 2010-05-31, 2021-05-31) caen en Memorial Day, sin sesión. La información disponible equivale al cierre previo y la ejecución es la sesión siguiente, sin anticipación. Reproducir los pesos no demuestra que el motor los construyera sin información futura: su README declara que el sector es el actual y que el universo tiene sesgo de supervivencia, y el retraso de publicación de los fundamentales no está verificado.
- **Eventos corporativos**: ver `EVIDENCIA_REQUERIDA_HISTORICO.md` y D28. En el motor son un paso propio (2b), registrado como `evento_corporativo`. No generan triángulos de compraventa; en el detalle aparecen como rombos morados. En la atribución, el objetivo entrega su posición por efectivo + valor recibido y el adquirente recibe las acciones con esa base, sin costos.
- **Salidas**: cada ticker que sale del archivo se vende en la apertura del rebalanceo (o se convierte antes por evento); se verifica orden por orden.
- **Componentes**:
  - Pesos externos: deciden las compras y ventas.
  - Motor propio de simulación: restricciones operativas y contabilidad.
  - Eventos corporativos: movimientos forzados.
  - Indicadores de régimen: solo describen.
  - Gestión activa: **pendiente de definición o aprobación**; ningún candidato superó el criterio.
  - Lógica del bot de Bitcoin: solo como concepto en la clasificación de régimen y en el candidato experimental `puntaje_bot`, descartado; no interviene en el control.
- **Comparación principal**: Benchmark SPY con dividendos (100% invertido) y Control sin gestión táctica (70/30), con colores fijos en base 100 y drawdown. El control no es buy-and-hold: la selección y los rebalanceos externos son una estrategia activa. KN Core, SPY/efectivo 70/30 y la réplica con costos están en una sección secundaria.

## 12. KN Core verificado y capa activa EXPERIMENTAL sobre el control (2026-11-13)

- **KN US Equity Core verificado** (`kn_core.py`): r(t) = Σ_i w_i(t−1)·r_i(t), con los pesos diarios publicados y el rendimiento total local. Se concilia con la serie publicada en el periodo de cada corrida histórica y se reporta la correlación, el error de seguimiento, la diferencia máxima y el peso sin precio. Sigue siendo una referencia teórica sin costos.
- **Capa activa EXPERIMENTAL** (`GestionActivaHistorica`):
  - En cada rebalanceo externo, los activos del archivo con señal encendida van a su peso externo × 0.70 y los de señal apagada quedan en 0.
  - Entre rebalanceos, una señal que se apaga vende la posición completa a efectivo y una que se enciende recompra hasta el peso externo sobre el patrimonio de ese día.
  - No hay redistribución del efectivo ni compras forzadas para volver al 70%.
  - Los eventos corporativos se aplican igual que en el control.
  - Selección con el protocolo pre-registrado y datos truncados al fin de la validación.
  - Si nadie pasa, no hay curva activa y la comparación principal queda en dos series.

## 13. Versión de datos del Data Curator, KN como benchmark y EMA 50/200 fija (2026-11-13, tarde)

Prevalece sobre las secciones anteriores donde difieran (ver `../ACTUALIZACION_OPERACION_PLAN.md`).

### 13.1 Precios (`datos.leer_instrumento`)
- Esquema `data_curator_sharadar` (176 columnas). Se leen 11; las columnas brutas `m_open/m_high/m_low/m_volume` están vacías por diseño de Sharadar y nunca se usan.
- Ejecución y valuación con precios brutos: cierre `m_close` (único precio exacto); apertura bruta = `m_open_split_adjusted` × q, con q = `m_close` / `m_close_split_adjusted` del mismo día (método de la documentación del Data Curator; precisión limitada por el redondeo a 3 decimales del ajustado).
- Split en t: `s_split_date_numerator` / `s_split_date_denominator`; se contrasta con q[t−1]/q[t] (tolerancia 2%).
- Dividendo bruto en la fecha ex = `d_ex_dividend_date_dividend` (en acciones de hoy) × q (AAPL 2020-08-07: 0.205 × 4 = 0.82 USD).
- Escisiones: `config/escisiones.csv` (efectivo equivalente implícito en closeadj; aproximado). Toda otra diferencia > 0.5% entre el rendimiento total propio y closeadj dentro de una tenencia detiene la corrida.
- Monto operado = cierre ajustado × volumen ajustado; el límite de participación se aplica, pero queda «no verificado» (doble ajuste de volumen de Sharadar en algunos splits).
- Máximo, mínimo y cierre ajustados por split alimentan el ADX de los regímenes (descriptivos).

### 13.2 Calendario
`config/calendario_sesiones.csv`, generado con `pensionadas calendario` según NYSE Rule 7.2 y 10 cierres extraordinarios con motivo (2001-09-11 a 14, 2004-06-11, 2007-01-02, 2012-10-29/30, 2018-12-05, 2025-01-09). Contraste: 0 fechas de KN fuera del calendario, 0 sesiones del calendario sin KN, 0 fechas de los 7,747 Parquet fuera del calendario y ninguna sesión con menos de 500 archivos. La ausencia de datos de un instrumento no se interpreta como mercado cerrado.

### 13.3 Tasas: tres conceptos separados
| Concepto | Serie | Uso |
|---|---|---|
| Remuneración del efectivo | `efectivo.remuneracion`: DFF o cero | Interés acreditado a la caja de las carteras y de la mezcla KN/efectivo |
| Tasa de referencia | DFF siempre (`metricas.tasa_referencia`) | Exceso de Sharpe, Sortino y alpha/beta |
| Objetivo de Sortino | DFF (`metricas.objetivo_sortino`) | Desviación bajista de los excesos |

Conversión: rf_t = DFF[t−1] × días naturales(t−1, t) / 360. La tasa efectiva del día t−1 devenga la noche (y el fin de semana o feriado) hasta t; DFF (FRED) trae los 7 días con la tasa del último día hábil en fines de semana. Disponibilidad: el Banco de la Reserva Federal de Nueva York publica la tasa efectiva de t hacia las 9:00 ET del día hábil siguiente y FRED la incorpora después; desplazar una fila no garantiza que estuviera disponible antes de la apertura. Por eso DFF solo se usa contablemente (interés y métricas ex post) y ninguna decisión de la corrida depende de ella. Procedencia: valores coincidentes con los movimientos publicados del FOMC en 12 fechas contrastadas (p. ej. 0.37% tras el alza del 2015-12-16, 0.25% tras el recorte del 2020-03-15, 4.83% tras el recorte del 2024-09-18); el archivo no trae metadatos: FRED DFF es inferencia [I].

### 13.4 Benchmark
KN US Equity Core, serie publicada de rendimientos diarios (`KN_US_Equity_Core_Returns_Daily.csv`); nivel = producto acumulado de (1 + r). Base en el cierre de la sesión previa al inicio (no tiene apertura). Referencia teórica: sin costos, 100% invertida, no invertible. Tratamiento de dividendos: retorno total inferido porque la reconstrucción con sus pesos y el rendimiento total propio de los componentes la sigue con TE 0.32% (2015-2026); el proveedor no lo declara en los archivos locales. La reconstrucción contrasta, no sustituye, la serie publicada. KN/efectivo 70/30: rebalanceo al cierre de fin de mes, deriva entre fechas, sin costos. SPY solo como comparación opcional.

### 13.5 Métricas frente a KN
- Alpha y beta: MCO de excesos diarios sobre DFF contra los de KN; inferencia (t, IC 95%) con Newey-West, floor(4(n/100)^(2/9)) rezagos.
- Tracking error: desviación estándar de los rendimientos activos diarios (cartera − KN) × raíz(252). IR = media de rendimientos activos × 252 / TE; no disponible si TE < 1e-8. No usan HAC y no son coeficientes de la regresión.
- Exceso de CAGR frente a KN se muestra aparte y no se llama alpha.

### 13.6 Capa activa EXPERIMENTAL EMA 50/200 (fija)
- Señal por activo con el rendimiento total propio: EMA(50) > EMA(200) → mantener o recomprar hasta el peso externo vigente; EMA(50) ≤ EMA(200) → vender a efectivo. Señal al cierre de t; ejecución en la apertura de t + 1.
- Inicialización: EMA recursiva con alpha = 2/(n+1), sembrada con el primer cierre disponible de la ventana de carga (800 días naturales antes del inicio, ≈ 550 sesiones); NaN durante las primeras n − 1 sesiones con dato. El peso residual de la semilla en la EMA(200) tras 550 sesiones es (1 − 2/201)^550 ≈ 0.4%. Se calcula solo sobre sesiones con dato del activo; en huecos se arrastra el último valor (un hueco no propaga NaN).
- Sin señal válida (calentamiento) el peso queda en efectivo y se registra (`activa_sin_senal.csv`); el control no usa este criterio. En la corrida de referencia hubo 0 casos.
- Rebalanceo externo: lo que sale del archivo se vende (prioridad de la salida externa); los activos con señal favorable van a su peso externo; los demás a 0. Entre rebalanceos, un cambio de señal genera una orden; un objetivo nuevo reemplaza la orden diferida del mismo activo.
- Sin compras forzadas para volver a 70%; sin apalancamiento ni cortos; mismos costos y restricciones que el control.
- Límite de 20%: los objetivos de la activa nunca superan el peso externo; el límite no genera órdenes y los excesos por deriva se registran en la auditoría de concentración.
- No hay búsqueda de parámetros ni selección. La curva se muestra siempre y se etiqueta EXPERIMENTAL; el protocolo previo de 16 candidatos (sin ganador) se conserva.

## 14. KHATAR Riesgo Alternativo: motor trend-vol-guard (2026-11-13, noche)

**Archivo:** `../referencias/motor_khatar/motor_trend-vol-guard.csv`, SHA-256 `27dea747…62608`, intacto. Su contenido:
- CSV ancho: columna `Ticker` y 38 columnas de fecha (último día hábil de junio y diciembre, 2007-12-31 a 2026-06-30);
- 19 ETF; valores decimales sin nulos ni negativos.
- Solo pesos históricos por fecha: no trae señales separadas, parámetros, reglas ni código.

**Unidades (SUPUESTO explícito, no documentado):** cada columna suma entre 0.989983 y 0.989996. El redondeo a 6 decimales explica a lo sumo ~1e-5, no el 1%; pero que cada columna sume 0.99 **no demuestra** una reserva intencional del motor: puede ser redondeo o una convención del autor. No hay documentación que lo aclare. Mientras no se confirme (P07), se conservan los pesos recibidos como fracción del patrimonio total del motor y el faltante queda como efectivo.

**Patrones visibles en los pesos** (inferidos de los datos, no documentados):
- Los 14 ETF de riesgo toman 0, medio peso o peso pleno (0.070714 = 0.99/14): patrón de filtro de tendencia.
- En 11 fechas todos se reducen proporcionalmente (p. ej., 2008-12-31, 2020-06-30): patrón de control de volatilidad.
- El remanente va por partes iguales a 5 ETF del Tesoro (SHY, IEI, IEF, TLH, TLT); la exposición total en valores es siempre 99%.

**Transformación** (convención `fraccion_patrimonio_motor_sin_normalizar`, antes `…_con_reserva`, renombrada en D53):
- `peso_patrimonio = 0.70 × peso_motor`, una sola vez y sin normalizar.
- Resultado: 69.3% invertido en ETF y 30.7% de efectivo objetivo en cada ejecución. No se normaliza para obtener 70/30 exacto ni se presenta el 0.7% adicional como reserva documentada del motor.
- No se elimina la reasignación al Tesoro que muestran los pesos.

**Fechas (SUPUESTO explícito, no documentado):**
- cada columna se trata como fecha de señal (cierre con el que el motor habría calculado los pesos);
- la ejecución ocurre en la apertura de la sesión NYSE siguiente, con 2008-01-02 como primera ejecución;
- desplazar la ejecución impide que nuestra simulación use precios posteriores a la señal, pero **no demuestra** que el motor no haya usado información posterior al construir los pesos: el motor, sus datos y su periodo de diseño no están documentados.

**Normalización reproducible:** `pensionadas importar-pesos` (`cartera.importar_pesos_anchos`) → `config/khatar_pesos_motor.csv`. Conserva los valores originales y documenta la procedencia; los ceros, que indican un activo fuera de cartera, no generan fila.

**Capas y comparaciones:**
- La táctica de tendencia y volatilidad ya está en los pesos: no se aplica la EMA de TAVAN ni otra capa.
- No se fabrica un control sin gestión táctica, porque el archivo no contiene una política comparable.
- KHATAR es una sola cartera, «KHATAR — reproducción de pesos históricos» (tipo `reproduccion_historica`), frente a KN US Equity Core (y KN/efectivo 70/30 como referencia teórica). No se llama «control sin gestión táctica» porque las reglas internas del motor se desconocen. Sí se mantiene que no añadimos una capa táctica propia. La corrida 212729 guardó la cartera en sus archivos con el nombre anterior; el contrato la renombra desde `config/khatar_producto.yaml` (`nombres_previos`).

**Universo:**
- Los 19 son ETF cotizados en EE. UU. en USD (catálogo TICKERS) y quedan declarados en `config/etf_elegibles.yaml` con su exposición subyacente.
- EFA y EEM invierten fuera de EE. UU.; GLD (oro) y DBC (futuros de materias primas) no son acciones; los 5 ETF del Tesoro son bonos.
- El mandato admite ETF de EE. UU. en USD sin definir exposiciones: la decisión queda pendiente (P13), sin restricciones inventadas.
- Exposición: cada comprobación con enlace, documento, fecha y dato en `config/evidencia_etf.csv` (8 ETF sectoriales por analogía con XLB).
- El límite de 20% del reto es por acción individual y no aplica a ETF. El peso objetivo máximo de un ETF es 11.13%; el realizado, 11.71% (SHY, 2009-03-03).

### 14.1 Precios CSV de los ETF (esquema `csv_ohlcv_ajustado`, `datos.leer_instrumento_csv`)

- Columnas `date,open,high,low,close,volume,adjusted_close`. `open/high/low/close` son precios **brutos** (los splits aparecen como saltos); `adjusted_close` está ajustado hacia atrás por splits y distribuciones. Ambos a 2 decimales.
- No hay columnas de dividendos ni splits: se **infieren** del cambio del factor `r[t] = (adj/close)[t] / (adj/close)[t−1]`. En una serie ajustada hacia atrás `r` solo sube con un evento; los descensos son ruido de redondeo. Cota de ruido por año calendario = 1.5 × mayor descenso del año + 1e-6.
  - Split: `r` ≈ entero ≥ 2 (±1%) y el cierre cae ≈ 1/r.
  - Distribución en efectivo: `D[t] = close[t−1] · (1 − 1/r[t])`.
- Contabilidad: precio bruto + distribución inferida acreditada al efectivo en la fecha ex. El `adjusted_close` **no** se usa para valorar: solo para inferir eventos y para auditar (`rt_sharadar` en la tabla interna), así que no se duplican dividendos.
- **Inferido ≠ confirmado.** Un abono inferido del `adjusted_close` no es un dividendo oficial verificado. Solo los eventos de `config/eventos_etf_confirmados.csv` están contrastados con un documento. El contrato v2 separa ambos grupos (`evidencia_tecnica.eventos_clasificacion`): en la corrida 212729 hay 9 confirmados y 1,758 abonos inferidos (366,603 USD).
- **Distribuciones grandes:** una distribución inferida mayor que el 5% del cierre previo, dentro de una tenencia, detiene la corrida si no figura en `archivo_eventos_confirmados` con su tratamiento (`corrida._distribuciones_grandes`). Una distribución en acciones no se trata automáticamente como efectivo.
- La ejecución usa el `open` bruto de la sesión de ejecución; no se inventan aperturas.
- Volumen: se trata como ajustado por splits (es continuo en los splits de EEM 2008 y XLB/XLE/XLK/XLU/XLY 2025); el monto operado es cierre ajustado por split × volumen. El control de participación no queda verificado (P03).
- Si un ticker tiene `.parquet` y `.csv` a la vez se rechaza: no se mezclan fuentes.
- Discrepancias entre el rendimiento total propio y el ajustado > 0.5% dentro de una tenencia detienen la corrida, salvo las listadas con motivo y fuente en `config/discrepancias_revisadas.csv` (3 de GLD en 2008; ver AUDITORIA_DATOS §11).

### 14.2 Corrida `reports/20261113-212729_khatar_ac5cbc42fb`

- Periodo simulado: 2008-01-02 (primera ejecución) a 2026-08-14 (último dato de DFF); 4,685 sesiones; los 38 rebalanceos (2008-01-02 a 2026-07-01). Los precios llegan a 2026-11-12, pero la corrida se corta donde termina DFF.
- Benchmark KN US Equity Core (serie publicada). Sin EMA, sin comparable pasivo inventado. KN/efectivo 70/30 es referencia teórica.
- Resultado **exploratorio**: depende de los supuestos de convención y fechas.

### 14.3 XLF 2016-09-19: evento real frente a tratamiento aproximado

**Evento real.**
- Documentos primarios leídos (suplemento 497 de la SEC del 2016-09-02 y N-CSR de 2016): XLF entregó a sus accionistas acciones de XLRE, en especie, como dividendo especial. Fueron 92,087,173 acciones de XLRE en total.
- Fuente secundaria leída (aviso OCC #39575, copia de MIAX): ex 2016-09-19, registro 2016-09-21, pago 2016-09-22, efectivo solo por fracciones; la razón estaba por determinar.
- La razón de 0.139146 XLRE por acción de XLF y su valor de 4.44356 USD al 2016-09-16 solo constan en una referencia no consultada. **No están verificados.**

**Tratamiento aproximado (lo que hace la simulación; no es una ejecución comprobada).**
- La corrida no recibe acciones de XLRE ni las vende. En la fecha ex acredita en efectivo un valor equivalente y lo remunera a DFF hasta el rebalanceo del 2017-01-03, donde se reinvierte según los pesos.
- Equivale a suponer que las acciones de XLRE se vendieron a ese valor en la fecha ex, sin costos. Esa venta no ocurrió en ningún registro.

**Cálculo de los 12,095.41 USD.**
1. Factor de ajuste del CSV: `r = (adj/close)[2016-09-19] / (adj/close)[2016-09-16] = (16.07/19.31) / (15.96/23.61) = 1.23110`.
2. Distribución implícita por acción: `D = close[2016-09-16] × (1 − 1/r) = 23.61 × 0.18772 = 4.432178 USD`. Es la convención multiplicativa del ajuste (METODOLOGIA §14.1).
3. Acciones de XLF en cartera: 2,729, desde la compra del 2016-07-01. `2,729 × 4.432178 = 12,095.41 USD`, el 0.96% del patrimonio del 2016-09-19 (1,256,600 USD).
4. Coincide con el valor de la referencia no consultada (4.44356 USD) con una diferencia de 0.26%. Esa coincidencia no lo verifica.

**Sensibilidad de 4,837 USD** (reinvertir en XLF, que es lo que supone el `adjusted_close` y probablemente el motor):
1. Rendimiento de XLF del cierre del 2016-09-19 (19.31) a la apertura del 2017-01-03 (23.61): +22.268% en precio.
2. Rendimiento del efectivo en el mismo lapso: +0.1307%. Se calcula componiendo DFF/360 por cada fecha del archivo de DFF entre el 2016-09-19 y el 2017-01-02; aproxima la acumulación del motor.
3. Diferencia al 2017-01-03: `12,095.41 × (0.22268 − 0.00131) = 2,677.63 USD`.
4. Llevada al final con el crecimiento de la cartera desde el 2017-01-03 (`2,319,076.40 / 1,283,812.31 = 1.80640`): **+4,836.87 USD**. Supone que el importe adicional habría crecido como la cartera.
5. Con el dividendo inferido de XLF del 2016-12-16 (0.106662 USD) reinvertido, el rendimiento es +22.827% y el resultado **+4,958.84 USD**. Efecto sobre el CAGR: ≈ +1.2 pb en ambos casos.

**Lo que falta para simular las acciones recibidas y su venta:**
- la razón oficial de XLRE por acción de XLF y el tratamiento de fracciones (efectivo por fracción), de un documento primario;
- la serie diaria de XLRE (apertura, cierre, distribuciones) del 2016-09-19 al 2017-01-03, con su procedencia;
- una regla para las acciones recibidas: conservarlas hasta el siguiente rebalanceo y venderlas en su apertura, o venderlas en la primera apertura posible, con los mismos costos. Hoy no existe esa regla y XLRE no está en el universo del motor;
- confirmar con el autor del motor cómo trató la distribución (precios ajustados implican reinversión en XLF).

Con eso habría que hacer una corrida nueva y conservar ambas versiones. **Que el impacto estimado sea pequeño no convierte el tratamiento en un cambio de texto:** es un hallazgo financiero no incorporado a la simulación.

### 14.4 Fecha de los abonos: ex frente a pago

- El motor acredita cada abono al efectivo en la **fecha ex**, en el paso 2 de la sesión, antes de ejecutar las órdenes de apertura de esa misma sesión (`motor.py`, orden de eventos). En la realidad, el efectivo llega en la fecha de pago, días después. Las fechas de pago de los abonos inferidos no se conocen.
- **Efecto sobre compras:** en 16 rebalanceos hubo abonos el mismo día de ejecución (80 abonos, 7,445 USD) y en 30 dentro de las 5 sesiones previas (159 abonos, 32,529 USD; máximo 0.27% del patrimonio). Ninguna orden quedó limitada por efectivo (no hay eventos `orden_parcial` y el efectivo mínimo fue 262,059 USD). El adelanto no habilitó compras que no se habrían podido hacer; solo cambia el momento en que el efectivo figura disponible.
- **Efecto sobre intereses:** el efectivo gana DFF desde la fecha ex. Con un desfase de 5, 10 o 15 días naturales, el interés adelantado sería ≈ 98, 195 o 293 USD en todo el periodo (cota con la tasa DFF de la fecha ex).
- **Conciliación:** comprueba que la contabilidad cuadra (efectivo, operaciones, abonos e intereses). No prueba que los insumos sean económicamente exactos: abonos inferidos, fechas ex y efectivo equivalente de XLRE.

### 14.5 DBC con importes oficiales: corrida `20261114-093709_khatar_1b334fdc0f`

- **Configuración:** `config/khatar_historico_dbc_oficial.yaml`, idéntica a `config/khatar_historico.yaml` salvo `archivo_dividendos_oficiales: config/dividendos_oficiales_khatar.csv`. Ese archivo sustituye el valor inferido por el oficial del 10-K 2025 de DBC en las mismas fechas ex: 1.11582 USD el 2024-12-23 (antes 1.110336) y 0.74424 USD el 2025-12-22 (antes 0.74). No cambia la estrategia.
- **Comparación con `20261113-212729`, que se conserva:**

  | | 212729 (inferido) | 093709 (oficial) | Diferencia |
  |---|---|---|---|
  | Abono DBC 2024-12-23 | 4,259.25 | 4,280.29 | +21.04 |
  | Abono DBC 2025-12-22 | 2,408.70 | 2,422.50 | +13.80 |
  | Patrimonio final (USD) | 2,319,076.40 | 2,319,113.01 | +36.62 |
  | Primera fecha distinta | — | 2024-12-23 | — |
  | CAGR | 4.62182% | 4.62190% | +0.00009 pp |
  | Volatilidad | 8.53038% | 8.53038% | −0.000004 pp |
  | Sharpe / Sortino | 0.40064 / 0.54507 | 0.40065 / 0.54508 | +0.00001 |
  | Drawdown máx. | −22.7398% | −22.7398% | 0 |
  | Alpha anual vs KN | −0.80405% | −0.80397% | +0.00009 pp |
  | Beta | 0.373898 | 0.373898 | −0.0000001 |
  | Operaciones / costos | 661 / 9,154.03 USD | 661 / 9,154.03 USD | 0 / 0 |

  Ninguna operación cambió de cantidad.
