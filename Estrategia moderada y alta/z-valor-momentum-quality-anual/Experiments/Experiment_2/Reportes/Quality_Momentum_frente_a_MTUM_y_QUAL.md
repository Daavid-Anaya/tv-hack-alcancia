# Quality + Momentum frente a MTUM y QUAL

Oct 15, 2026 · @José Adolfo

De 2013-12-02 a 2026-08-14, `quality_momentum` multiplicó su valor por 6.50, más que MTUM (6.10) y QUAL (4.81). Pero hasta el cierre de 2025 iba detrás de los dos: toda su ventaja llegó en los siete meses y medio de 2026. Pesadas por volumen entre 1 % y 20 %, las mismas 20 acciones llegan a casi 11, y ya iban adelante de los dos ETFs al cierre de 2025. En rendimiento por riesgo, en cambio, sin 2026 no le ganan a QUAL ni a SPY.

## Resumen

Con datos hasta el cierre de 2025, el orden era casi el inverso: `quality_solo` y `mercado` iban arriba, y `quality_momentum` y `momentum_solo` abajo. Los dos libros con momentum subieron más del 58 % en 2026 y pasaron al frente.

| Libro o ETF | Valor de 1 USD al 2026-08-14 | Valor de 1 USD al 2025-12-31 | Multiplicador solo de 2026 (al 14 de agosto) |
| --- | --: | --: | --: |
| Volumen entre 1 % y 20 %, semestral (exploración) | 10.87 | 6.04 | 1.80 |
| Volumen entre 1 % y 20 %, reajuste a 63 días (exploración) | 10.82 | 6.05 | 1.79 |
| `quality_momentum` | 6.50 | 4.10 | 1.59 |
| `quality_solo` | 6.12 | 5.09 | 1.20 |
| MTUM | 6.10 | 4.82 | 1.26 |
| `momentum_solo` | 5.95 | 3.64 | 1.64 |
| `mercado` | 5.63 | 4.96 | 1.13 |
| QUAL | 4.81 | 4.23 | 1.14 |

Todos empiezan con 1 USD el 2013-12-02 y pagan los mismos costos. Los valores de los libros se leen del valor diario que ya había calculado el motor; no se volvieron a correr.

Cifras que reporta el propio motor para los ETFs en esta ventana:

| ETF | Rendimiento anual (CAGR) | Volatilidad anual | Sharpe (tasa 0) | Caída máxima |
| --- | --: | --: | --: | --: |
| MTUM | 14.7 % | 20.1 % | 0.73 | −33.5 % (2020-03-23) |
| QUAL | 12.6 % | 16.9 % | 0.75 | −33.4 % (2020-03-23) |

## Crecimiento

&#91;embedded content: Valor diario del KaxaNuk Backtest Engine, al cierre de cada mes · 2013-12-02 a 2026-08-14\]

Las líneas punteadas son los ETFs, y la azul es `quality_momentum`. Pasa el cursor sobre una línea para ver su valor de cada mes.

## Año por año

&#91;embedded content: Valor diario del KaxaNuk Backtest Engine, cierre de cada año · 2013-12-02 a 2026-08-14\]

2013 cuenta solo diciembre, y 2026 llega hasta el 14 de agosto. `mercado` no fue el mejor en ningún año.

## Por rebalanceo

`quality_momentum` le gana a MTUM en 15 de los 26 periodos semestrales y a QUAL en 16. Ganar más periodos no lo llevó al frente antes de 2026: en los años completos de 2014 a 2025 le ganó a cada ETF solo en 5 de 12.

| Libro | Periodos en que gana a MTUM | Periodos en que gana a QUAL | Años completos en que gana a MTUM | Años completos en que gana a QUAL |
| --- | --: | --: | --: | --: |
| Volumen entre 1 % y 20 %, semestral (exploración) | 17 de 26 | 16 de 26 | 6 de 12 | 7 de 12 |
| Volumen entre 1 % y 20 %, reajuste a 63 días (exploración) | 17 de 26 | 14 de 26 | 6 de 12 | 7 de 12 |
| `quality_momentum` | 15 de 26 | 16 de 26 | 5 de 12 | 5 de 12 |
| `quality_solo` | 10 de 26 | 16 de 26 | 6 de 12 | 7 de 12 |
| `momentum_solo` | 9 de 26 | 13 de 26 | 4 de 12 | 5 de 12 |
| `mercado` | 12 de 26 | 16 de 26 | 5 de 12 | 7 de 12 |

Cada periodo va del cierre de un día de operación al cierre del siguiente; el primero empieza el 2013-12-02 y el último el 2026-06-01. El libro más parecido a cada ETF es `momentum_solo` para MTUM y `quality_solo` para QUAL: el primero le gana a su ETF en 9 de 26 periodos, y el segundo en 16.

## Los pesos por volumen del Experimento 2

Son las mismas 20 acciones de `quality_momentum`, en las mismas fechas, pero pesadas por su volumen operado, con ninguna arriba de 20 % ni debajo de 1 %. Una se rebalancea cada semestre; la otra vuelve a calcular los pesos 63 días de bolsa después de cada operación, sin cambiar las acciones. Llegan a 10.87 y 10.82, casi el doble que MTUM (6.10) y QUAL (4.81).

Cifras del motor para los dos libros, corridos desde 2013-12-02 con los mismos costos que los ETFs. SPY, que no estaba en este reporte, va como referencia.

| 2013-12-02 a 2026-08-14 | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima |
| --- | --: | --: | --: | --: | --: |
| Volumen entre 1 % y 20 %, semestral | 19.9 % | 25.1 % | 0.793 | 1.059 | −35.5 % |
| Volumen entre 1 % y 20 %, reajuste a 63 días | 19.8 % | 25.2 % | 0.788 | 1.053 | −35.9 % |
| SPY | 13.3 % | 16.8 % | 0.792 | 1.071 | −33.1 % |
| QUAL | 12.6 % | 16.9 % | 0.748 | 1.026 | −33.4 % |
| MTUM | 14.7 % | 20.1 % | 0.733 | 0.986 | −33.5 % |

| 2013-12-02 a 2025-12-31 | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima |
| --- | --: | --: | --: | --: | --: |
| Volumen entre 1 % y 20 %, semestral | 15.5 % | 22.4 % | 0.689 | 0.926 | −35.5 % |
| Volumen entre 1 % y 20 %, reajuste a 63 días | 15.5 % | 22.6 % | 0.685 | 0.923 | −35.9 % |
| SPY | 12.8 % | 16.9 % | 0.757 | 1.024 | −33.1 % |
| QUAL | 12.2 % | 17.1 % | 0.712 | 0.977 | −33.4 % |
| MTUM | 13.4 % | 19.4 % | 0.689 | 0.927 | −33.5 % |

Todas las caídas máximas son del 2020-03-23. Con 2026, los dos libros superan a MTUM y QUAL en Sharpe y Sortino, y empatan con SPY en Sharpe. Sin 2026 empatan con MTUM y quedan debajo de QUAL y SPY: rinden más, pero con más volatilidad.

- **Su ventaja no depende solo de 2026.** Al cierre de 2025 ya valían 6.04 y 6.05, contra 4.82 de MTUM y 4.23 de QUAL, mientras `quality_momentum` iba detrás de los dos (4.10).
- **Ganan más años que `quality_momentum`:** 6 de 12 contra MTUM y 7 de 12 contra QUAL, contra 5 y 5. En periodos semestrales le ganan a MTUM en 17 de 26; a QUAL, el semestral en 16 y el de 63 días en 14.
- **Aquí el reajuste a 63 días no ayuda:** 10.82 contra 10.87. Cuadra con el Experimento 2, donde casi toda su mejora es de antes de 2015, y esta ventana empieza a finales de 2013.
- **2026 sigue pesando:** su multiplicador de 2026 es 1.80 y 1.79, más que el de cualquier ETF, y depende de los mismos precios de Micron y WDC sin verificar.
- **En riesgo, la ventaja depende de 2026.** Hasta 2025 rinden de 2 a 3 puntos más por año que los ETFs, pero con más volatilidad (22 % contra 17 % a 19 %). Su Sharpe (0.69) empata con MTUM y queda debajo de QUAL (0.71) y SPY (0.76). Solo con 2026 pasan a MTUM y QUAL.
- **Son exploración:** se eligieron después de ver resultados, entre 13 libros. Están en [Experimentos con pesos](https://claude.ai/code/artifact/a46ce242-d235-4b8a-8703-b6d27eed671b).

## Tracking error frente a MTUM, QUAL y el compuesto

El tracking error mide cuánto se aparta cada día un libro de su referencia. Aquí va contra MTUM, contra QUAL y contra un compuesto que pone 50 % en cada uno, la versión en ETFs de un libro de quality y momentum. `quality_momentum` se parece más a MTUM que a QUAL, y pesar por volumen lo aleja de los tres.

| 2013-12-02 a 2026-08-14 | TE vs MTUM | TE vs QUAL | TE vs compuesto | Exceso medio vs compuesto | IR vs compuesto |
| --- | --: | --: | --: | --: | --: |
| `quality_momentum` | 8.8 % | 12.8 % | 9.7 % | +2.1 | 0.21 |
| `quality_solo` | 12.0 % | 6.4 % | 8.1 % | +0.9 | 0.11 |
| `momentum_solo` | 9.1 % | 15.1 % | 11.4 % | +1.8 | 0.15 |
| Volumen entre 1 % y 20 %, semestral | 10.8 % | 15.6 % | 12.4 % | +6.9 | 0.56 |
| Volumen entre 1 % y 20 %, reajuste a 63 días | 10.9 % | 15.8 % | 12.5 % | +6.9 | 0.55 |
| `mercado` | 8.7 % | 3.8 % | 4.3 % | +0.1 | 0.02 |
| SPY | 9.5 % | 3.2 % | 4.9 % | −0.7 | −0.14 |

| 2013-12-02 a 2025-12-31 | TE vs MTUM | TE vs QUAL | TE vs compuesto | Exceso medio vs compuesto | IR vs compuesto |
| --- | --: | --: | --: | --: | --: |
| `quality_momentum` | 8.1 % | 9.9 % | 7.8 % | −0.5 | −0.07 |
| `quality_solo` | 11.2 % | 6.4 % | 7.9 % | +1.0 | 0.12 |
| `momentum_solo` | 8.2 % | 12.6 % | 9.6 % | −1.1 | −0.12 |
| Volumen entre 1 % y 20 %, semestral | 9.1 % | 11.6 % | 9.4 % | +3.3 | 0.35 |
| Volumen entre 1 % y 20 %, reajuste a 63 días | 9.2 % | 11.8 % | 9.6 % | +3.3 | 0.35 |
| `mercado` | 7.6 % | 3.7 % | 3.9 % | +0.6 | 0.16 |
| SPY | 8.4 % | 3.2 % | 4.4 % | −0.2 | −0.05 |

- **`quality_momentum` se mueve como MTUM.** Su tracking error es de 8.8 % contra MTUM y de 12.8 % contra QUAL, con correlación diaria de 0.91 y 0.81. Aunque la mitad del puntaje es calidad, las 20 acciones se comportan como un libro de momentum. El libro que sí sigue a QUAL es `quality_solo` (6.4 %).
- **Pesar por volumen aleja el libro de los índices:** contra el compuesto, 12.4 % de tracking error contra 9.7 % del peso igual. Concentrar en menos acciones es apartarse más.
- **Sin 2026, `quality_momentum` pierde contra el compuesto** (−0.5 puntos al año, IR de −0.07). Los libros por volumen le ganan por 3.3 puntos, con un IR de 0.35. En 12 años, un IR de 0.35 queda a unos 1.2 errores estándar de cero (el IR por la raíz de los años), así que no se distingue del azar. Con 2026 sube a 0.56, cerca de 2, pero con los precios sin verificar.
- **`mercado` y SPY casi son QUAL:** se apartan de él solo 3.8 % y 3.2 % al año. Un índice amplio ya trae mucha calidad, y por eso QUAL es difícil de superar en rendimiento por riesgo.

Cómo se calculó: con los rendimientos diarios del valor que dio el motor, así que son cifras derivadas. El tracking error es la desviación estándar de la diferencia diaria, por la raíz de 252. El exceso medio es el promedio de esa diferencia por 252, en puntos al año; no es la resta de dos CAGR. El IR es el exceso medio entre el tracking error. El compuesto se rebalancea cada día a 50 % y 50 %, y los ETFs son sus corridas en el motor, con la misma reserva de efectivo que los libros.

## Cómo se hizo y qué no dice

Los ETFs corrieron en el mismo motor y con los mismos costos que los libros, así que la comparación es directa. Aun así, este reporte no decide nada del experimento.

**Cómo se hizo**

- **Datos.** Precios diarios ajustados por dividendos de FMP: MTUM desde 2013-04-18 y QUAL desde 2013-07-18, sin huecos ni datos vacíos.
- **Corridas.** Cada ETF corrió en el KaxaNuk Backtest Engine 0.67.0 como libro de un solo activo, en las mismas 26 fechas de operación que los libros, desde 2013-12-02 (la primera después de que existe QUAL) hasta 2026-08-14.
- **Costos.** Los del experimento: 0.005 USD por acción de comisión, 5 pb de deslizamiento y 2 % de reserva de efectivo. La comisión de administración de cada ETF ya viene descontada en su precio.
- **Los libros.** El valor de 1 USD y los periodos ganados salen del valor diario que el motor calculó el 2026-10-12, y el 2026-10-29 para los dos libros pesados por volumen; son derivadas, no cifras del motor. El CAGR, la volatilidad, el Sharpe, el Sortino y la caída máxima de los dos libros por volumen sí son del motor: se corrieron el 2026-10-29 desde 2013-12-02, y su valor final coincide con el derivado.

**Qué no dice**

- **No decide nada.** MTUM y QUAL se agregaron después de ver los resultados. El kill switch sigue siendo el IR contra `mercado`, y el blueprint no cambia.
- **La ventaja de 2026 no está verificada.** Coincide con los saltos de Micron y WDC, que todavía no se han confirmado con otra fuente. Antes de creer esa ventaja hay que revisar esos precios.
- **El motor no da IR ni tracking error válidos.** Redondea a 2 decimales los rendimientos diarios del benchmark. Los de la sección de tracking error se calcularon aparte, con el valor diario del motor. El IR contra `mercado`, que es el kill switch, sigue sin calcularse: cambiar cómo se mide es una decisión aparte.
- **El CAGR del motor se lee un poco bajo.** Cuenta los años como días hábiles entre 252: 13.15 años en una ventana de 12.7.

Los reportes del motor y la tabla por año y por rebalanceo están en `Experiments/Experiment_1/Backtest/referencias_etf/`, que git ignora.
