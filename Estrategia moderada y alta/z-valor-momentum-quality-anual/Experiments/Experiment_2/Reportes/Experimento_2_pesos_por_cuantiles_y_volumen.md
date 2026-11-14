# Experimento 2: pesos por cuantiles y volumen

Oct 15, 2026 · @José Adolfo

Ninguna de las cuatro formas de pesar le gana a `mercado`, y ninguna le gana con claridad al peso igual. La mejor, volumen sin tope, sube el Sharpe de 0.507 a 0.568, pero no llega al 0.599 de `mercado` y antes de 2015 empata con el control (+0.002). El escalonado pierde en todas las ventanas, como predijo el analyzer.

## El backtest

Las 25 corridas del motor pasaron la verificación, y el control reproduce al Experimento 1 hasta el último decimal. Las cifras son del KaxaNuk Backtest Engine, netas de costos, de 2004-06-01 a 2026-08-14.

| Libro | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima | Exceso de CAGR vs control | Exceso de CAGR vs `mercado` |
| --- | --: | --: | --: | --: | --: | --: | --: |
| Peso igual (control) | 11.78 % | 23.23 % | 0.507 | 0.679 | −63.96 % | — | +0.69 |
| Escalonado | 10.35 % | 24.47 % | 0.423 | 0.568 | −69.86 % | −1.43 | −0.74 |
| Volumen con tope de 10 % | 12.89 % | 24.82 % | 0.519 | 0.695 | −66.35 % | +1.11 | +1.80 |
| Raíz del volumen | 13.95 % | 25.09 % | 0.556 | 0.745 | −66.00 % | +2.17 | +2.86 |
| Volumen sin tope | 16.39 % | 28.85 % | 0.568 | 0.764 | −67.57 % | +4.61 | +5.30 |
| `mercado` (benchmark) | 11.10 % | 18.52 % | 0.599 | 0.815 | −52.85 % | −0.68 | — |

El exceso está en puntos de CAGR por año. Contra `mercado` es el `Alpha` que reporta el motor; contra el control, la resta de dos CAGR del motor.

**Contra lo que fijó el blueprint antes de correr:**

- **Predicción 1, confirmada.** El escalonado pierde contra el control en las cinco ventanas. El orden del puntaje dentro de las 20 no paga.
- **Predicción 2, confirmada.** En las tres variantes de volumen, la ventaja es mayor desde 2015 que antes, con y sin 2026.
- **El kill switch no se dispara, pero por un empate.** Volumen sin tope supera al control en las tres ventanas; en la primera mitad, por 0.002 de Sharpe, que no es información.
- **Ninguna variante cumple el criterio de éxito.** Había que superar también a `mercado`, y el mejor Sharpe (0.568) queda debajo de 0.599.
- **Se queda el peso igual.** Las variantes de volumen ganan rendimiento con más volatilidad y más caída; volumen sin tope equivale a 5.5 acciones.

&#91;embedded content: KaxaNuk Backtest Engine 0.67.0, 25 corridas del 2026-10-15 · Sharpe con tasa 0, netos de costos\]

La ventaja del volumen aparece casi entera desde 2015 y no depende de 2026: sin 2026 es incluso mayor. Pero crece junto con la concentración, así que esta corrida no separa el volumen del tamaño de las empresas.

El Sortino, que solo castiga la volatilidad de las caídas, cuenta la misma historia por ventana:

| Sortino (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| Peso igual (control) | 0.679 | 0.432 | 0.942 | 0.594 | 0.797 |
| Escalonado | 0.568 | 0.296 | 0.855 | 0.466 | 0.679 |
| Volumen con tope de 10 % | 0.695 | 0.378 | 1.030 | 0.598 | 0.877 |
| Raíz del volumen | 0.745 | 0.426 | 1.063 | 0.662 | 0.937 |
| Volumen sin tope | 0.764 | 0.439 | 1.059 | 0.708 | 0.984 |

&#91;embedded content: Valor diario del KaxaNuk Backtest Engine, al cierre de cada trimestre · 2004-06-01 a 2026-08-14; mercado es la corrida del Experimento 1\]

Crecer más no es lo mismo que rendir más por riesgo. Sin tope, el libro cayó 67.6 % en 2009, contra 52.9 % de `mercado`, y su volatilidad fue 28.9 % contra 18.5 %. Todos los libros de las 20 acciones saltan en el segundo trimestre de 2026, con los precios que aún no se verifican.

## Contra SPY, MTUM y QUAL

> **Aviso: esta comparación está sesgada.** Se agregó después de ver los resultados y no decide nada; el kill switch y el criterio de éxito siguen siendo contra el control y contra `mercado`. Para no rehacer el backtest, los ETFs corrieron en el motor como libros de un solo activo y los libros no se volvieron a correr.

En la ventana completa, ningún libro supera el Sharpe de SPY: el mejor, volumen sin tope, tiene 0.568 contra 0.574. Desde 2015, las tres variantes de volumen sí lo superan.

| Sharpe (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| SPY | 0.574 | 0.398 | 0.770 | 0.552 | 0.731 |
| Volumen sin tope | 0.568 | 0.322 | 0.802 | 0.525 | 0.738 |
| Peso igual (control) | 0.507 | 0.320 | 0.708 | 0.442 | 0.594 |

| Sortino (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| SPY | 0.785 | 0.552 | 1.038 | 0.755 | 0.985 |
| Volumen sin tope | 0.764 | 0.439 | 1.059 | 0.708 | 0.984 |
| Peso igual (control) | 0.679 | 0.432 | 0.942 | 0.594 | 0.797 |

SPY, de 2004 a 2026: CAGR 10.52 % y caída máxima −54.31 %, contra 16.39 % y −67.57 % de volumen sin tope.

&#91;embedded content: ETFs: corridas del motor de un solo activo, con los costos del experimento; libros: su valor diario de la corrida 2004–2026 · 2013-12-02 a 2026-08-14\]

Al cierre de 2025, por cada dólar de 2013: volumen sin tope 8.91, MTUM 4.82, SPY 4.53, QUAL 4.23 y el control 4.10. El salto de los libros en el segundo trimestre de 2026 cae en los precios que no se han verificado.

**En qué dirección va el sesgo:**

- **A favor de los libros:**
  - el universo de los libros tiene sesgo de supervivencia, y los ETFs no;
  - desde 2013 queda fuera la crisis de 2008, donde los libros cayeron más que SPY;
  - los precios de 2026 de MU y WDC no están verificados, y solo tocan a los libros;
  - el mejor libro es el mejor de cuatro, sin deflactar.
- **En contra de los libros:** rotan 73 % en cada rebalanceo y pagan esa rotación; un ETF es un solo activo y casi no rota.
- **Sin dirección clara:**
  - SPY, MTUM y QUAL siguen sus propias reglas de índice, no las de esta estrategia;
  - desde 2013, las cifras de los libros salen del valor diario de su corrida de 2004 a 2026, no de una corrida nueva.

## Exploración: raíz del volumen entre 1 % y 20 %

> **Esto es una exploración, no evidencia.** La variante se eligió después de ver los resultados, y el blueprint dice que cambiar el tope o el exponente es otro experimento. Lleva el conteo de pruebas a 5 (8 con las del logaritmo). Si se adopta, se vuelve el Experimento 3, con su propio blueprint.

Poner límites a la raíz del volumen no cambia su resultado: el Sharpe se mueve 0.004 o menos en cada ventana. Lo que sí cambia es el riesgo: ninguna acción pasa de 20 %, y el libro nunca equivale a menos de 8.7 acciones (sin límites, 29.5 % y 7.4).

| Sharpe (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| Raíz entre 1 % y 20 % | 0.557 | 0.317 | 0.805 | 0.493 | 0.702 |
| Raíz del volumen, sin límites | 0.556 | 0.316 | 0.801 | 0.493 | 0.699 |
| Peso igual (control) | 0.507 | 0.320 | 0.708 | 0.442 | 0.594 |
| SPY | 0.574 | 0.398 | 0.770 | 0.552 | 0.731 |

| Sortino (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| Raíz entre 1 % y 20 % | 0.746 | 0.427 | 1.067 | 0.662 | 0.940 |
| Raíz del volumen, sin límites | 0.745 | 0.426 | 1.063 | 0.662 | 0.937 |
| Peso igual (control) | 0.679 | 0.432 | 0.942 | 0.594 | 0.797 |
| SPY | 0.785 | 0.552 | 1.038 | 0.755 | 0.985 |

- **Ventana completa:** CAGR 13.86 %, volatilidad 24.87 % y caída máxima −66.07 %. Un millón de 2004 termina en 19.75 millones.
- **Lo que no resuelve:** antes de 2015 sigue empatada con el control (0.317 contra 0.320). En la ventana completa sigue debajo de SPY (0.574) y de `mercado` (0.599).
- **Cuánto actúan los límites:** el máximo de 20 % corta en 18 de 45 fechas y el mínimo de 1 % solo en 3 posiciones de 899.

&#91;embedded content: Valor diario del KaxaNuk Backtest Engine, al cierre de cada trimestre · 2004-06-01 a 2026-08-14; SPY y mercado son sus corridas completas\]

### Semestre por semestre

Contra el peso igual, la ventaja por semestre es pequeña y casi pareja: gana 25 de 45 semestres, y antes de 2015 exactamente la mitad. Cada semestre va del cierre de un rebalanceo al cierre del siguiente; los rendimientos salen del valor diario del motor, así que son derivados, no cifras del motor.

| Raíz entre 1 % y 20 % contra | Semestres que gana | Antes de 2015 | Desde 2015 | Diferencia mediana | Peor semestre | Mejor semestre |
| --- | --: | --: | --: | --: | --: | --: |
| Peso igual (control) | 25 de 45 | 11 de 22 | 14 de 23 | +1.1 puntos | −6.4 puntos (2012-12) | +20.0 puntos (2023-12) |
| SPY | 27 de 45 | 12 de 22 | 15 de 23 | +1.8 puntos | −15.7 puntos (2008-06) | +65.5 puntos (2025-12) |
| `mercado` | 24 de 45 | 11 de 22 | 13 de 23 | +1.0 puntos | −15.1 puntos (2008-06) | +66.6 puntos (2025-12) |

&#91;embedded content: Valor diario del KaxaNuk Backtest Engine · 45 semestres, 2004-06-01 a 2026-08-14; rendimientos derivados de ese valor\]

El peor semestre del libro es el de la crisis: −55.2 % desde junio de 2008, contra −39.5 % de SPY. El mejor, +77.4 % desde diciembre de 2025, cae en los precios de 2026 que no se han verificado. El libro tuvo 10 semestres negativos, igual que el control; SPY tuvo 9.

## Exploración: logaritmo del volumen

> **También es exploración, no evidencia.** Con ella el conteo llegó a 6 libros, y con las de miles y millones, a 8. Se pidieron dos versiones, sin límites y entre 0.5 % y 20 %, pero los límites nunca actúan: son el mismo libro y se corrió una vez.

Pesar por el logaritmo del volumen da casi el mismo libro que el peso igual. El logaritmo aplasta las diferencias: dentro de las 20, el volumen va de 3.4 millones a 44,570 millones de USD, y los pesos solo van de 4.1 % a 6.1 %.

| Sharpe (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| Logaritmo del volumen | 0.512 | 0.319 | 0.719 | 0.446 | 0.605 |
| Peso igual (control) | 0.507 | 0.320 | 0.708 | 0.442 | 0.594 |
| Raíz entre 1 % y 20 % | 0.557 | 0.317 | 0.805 | 0.493 | 0.702 |
| SPY | 0.574 | 0.398 | 0.770 | 0.552 | 0.731 |

| Sortino (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| Logaritmo del volumen | 0.686 | 0.429 | 0.956 | 0.600 | 0.811 |
| Peso igual (control) | 0.679 | 0.432 | 0.942 | 0.594 | 0.797 |
| Raíz entre 1 % y 20 % | 0.746 | 0.427 | 1.067 | 0.662 | 0.940 |
| SPY | 0.785 | 0.552 | 1.038 | 0.755 | 0.985 |

- **Ventana completa:** CAGR 11.94 %, volatilidad 23.34 % y caída máxima −63.99 %. Un millón de 2004 termina en 13.38 millones, contra 12.93 del control.
- **Por semestre:** le gana al control en 27 de 45, pero por una mediana de 0.06 puntos, y nunca por más de 1.4. Es el control con otra etiqueta.
- **La unidad importa.** Se usó el volumen en dólares, como viene la columna. En millones de dólares, la inclinación sería algo mayor (pesos de 1.3 % a 9.1 %); probarlo sería otra prueba, con la unidad fijada antes.

## Exploración: el logaritmo en dólares, miles y millones

> **Exploración, no evidencia.** Con estas dos el conteo llega a 8 libros. La unidad es un parámetro escondido: la regla se llama igual, pero el resultado cambia.

Mientras mayor la unidad, más se inclina el libro hacia el volumen y más exceso da, aunque siempre poco: de +0.17 a +0.52 puntos de CAGR por año contra el control. Antes de 2015 la curva va al revés, y los tres quedan debajo del control.

| Ventana completa | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima | Exceso vs control | Exceso vs `mercado` | Exceso vs SPY |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| Logaritmo en dólares | 11.94 % | 23.34 % | 0.512 | 0.686 | −63.99 % | +0.17 | +0.85 | +1.42 |
| Logaritmo en miles | 12.03 % | 23.41 % | 0.514 | 0.688 | −64.02 % | +0.25 | +0.94 | +1.51 |
| Logaritmo en millones | 12.30 % | 23.65 % | 0.520 | 0.695 | −64.42 % | +0.52 | +1.21 | +1.78 |
| Peso igual (control) | 11.78 % | 23.23 % | 0.507 | 0.679 | −63.96 % | — | +0.69 | +1.26 |
| SPY | 10.52 % | 18.33 % | 0.574 | 0.785 | −54.31 % | −1.26 | −0.58 | — |

El exceso está en puntos de CAGR por año: contra `mercado` es el `Alpha` del motor, y contra el control y SPY la resta de dos CAGR del motor. Más CAGR que SPY no es más rendimiento por riesgo: SPY tiene mejor Sharpe y Sortino que los tres.

| Sharpe / Sortino (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| Logaritmo en dólares | 0.512 / 0.686 | 0.319 / 0.429 | 0.719 / 0.956 | 0.446 / 0.600 | 0.605 / 0.811 |
| Logaritmo en miles | 0.514 / 0.688 | 0.318 / 0.428 | 0.724 / 0.963 | 0.448 / 0.602 | 0.610 / 0.818 |
| Logaritmo en millones | 0.520 / 0.695 | 0.315 / 0.424 | 0.740 / 0.984 | 0.453 / 0.608 | 0.627 / 0.840 |
| Peso igual (control) | 0.507 / 0.679 | 0.320 / 0.432 | 0.708 / 0.942 | 0.442 / 0.594 | 0.594 / 0.797 |

Por semestre, los tres le ganan al control en 27 de 45, con una diferencia mediana de solo +0.06, +0.10 y +0.26 puntos.

### La escalera del volumen

Juntando todas las formas de pesar por volumen, el exceso sobre el control crece a medida que el libro se concentra. Antes de 2015 solo lo conservan las dos versiones de raíz y la de sin tope, y en esta última con más volatilidad.

| Forma de pesar | Acciones efectivas (mediana) | Exceso vs control, completa | Exceso vs control, antes de 2015 | Sharpe | Sortino |
| --- | --: | --: | --: | --: | --: |
| Logaritmo en dólares | 19.9 | +0.17 | −0.00 | 0.512 | 0.686 |
| Logaritmo en miles | 19.8 | +0.25 | −0.00 | 0.514 | 0.688 |
| Logaritmo en millones | 19.1 | +0.52 | −0.02 | 0.520 | 0.695 |
| Volumen con tope de 10 % | 14.3 | +1.11 | −0.58 | 0.519 | 0.695 |
| Raíz entre 1 % y 20 % | 13.6 | +2.08 | +0.20 | 0.557 | 0.746 |
| Raíz del volumen | 13.7 | +2.17 | +0.20 | 0.556 | 0.745 |
| Volumen sin tope | 5.5 | +4.61 | +1.08 | 0.568 | 0.764 |

Ninguna supera el Sharpe (0.599) ni el Sortino (0.815) de `mercado` en la ventana completa.

## Las cuatro variantes

Las cinco versiones compran las mismas 20 acciones en las mismas fechas; solo cambia cuánto pesa cada una. Mientras más se aleja una variante del peso igual, menos acciones cuentan de verdad en el libro.

| Variante | Cómo pesa cada acción | Peso máximo, mediana | Peso máximo, el mayor | Acciones efectivas, mediana | Acciones efectivas, mínimo |
| --- | --- | --: | --: | --: | --: |
| Peso igual (control) | 5 % cada una | 5.0 % | 5.0 % | 20.0 | 20.0 |
| Escalonado | por su lugar en el puntaje, 4 grupos de 5: 8 %, 6 %, 4 % y 2 % | 8.0 % | 8.0 % | 16.7 | 16.7 |
| Volumen con tope de 10 % | proporcional al valor operado de 63 días, máximo 10 % | 10.0 % | 10.0 % | 14.3 | 12.8 |
| Raíz del volumen | proporcional a la raíz del valor operado | 16.7 % | 29.5 % | 13.7 | 7.4 |
| Volumen sin tope | proporcional al valor operado | 35.7 % | 72.3 % | 5.5 | 1.9 |

*Acciones efectivas* = 1 entre la suma de los pesos al cuadrado: cuántas acciones a peso igual equivalen al libro. Se midió en las 45 fechas de decisión, de 2004 a 2026.

En la variante sin tope, la acción más pesada llegó a 72.3 % (AAPL, mayo de 2012) y a 69.6 % (NVDA, mayo de 2024). En la última decisión, mayo de 2026, es MU con 35.7 %, una de las acciones con saltos de precio en 2026 que no se han verificado.

## Dentro de las 20

&#91;embedded content: Data/analyzer.ipynb, sección 4.2 · 45 fechas de decisión, 2004 a 2026; 43 con retorno a 6 meses\]

A 6 meses, el grupo de las 5 con mejor puntaje rindió en promedio 1.82 puntos menos que el de las 5 peores, y le ganó solo en 48.8 % de las fechas. El volumen ordena a favor casi solo desde 2015: +0.011 antes de mayo de 2015 y +0.095 después.

## Concentración en el tiempo

&#91;embedded content: Pesos calculados con las 20 acciones de mayor puntaje y su volumen de 63 días · 45 fechas de decisión, 2004 a 2026\]

Las caídas más hondas de la variante sin tope coinciden con las épocas en que AAPL (2010 a 2012) y NVDA (2024 y 2025) estaban entre las 20 y dominaban el volumen. El tope de 10 % mantiene el libro entre 12.8 y 16.1 acciones efectivas en todas las fechas.

## Qué se espera y qué lo cancelaría

Esto quedó escrito en \`BLUEPRINT\_2.md\` antes de escribir la regla, y no cambia después. Las dos predicciones salen de las mediciones de arriba; su resultado está en \*El backtest\*.

| # | Predicción | De dónde sale | Qué la falsearía |
| --- | --- | --- | --- |
| 1 | El escalonado tiene menor Sharpe que el control en la ventana completa y en cada mitad | el puntaje ordena en contra dentro de las 20: −0.068 a 6 meses, negativo en las dos mitades | que el escalonado supere al control en alguna de las tres ventanas |
| 2 | En cada variante de volumen, la ventaja sobre el control es mayor desde 2015 que antes | el volumen ordena +0.011 antes de mayo de 2015 y +0.095 desde entonces | que en alguna variante de volumen la ventaja de la primera mitad sea igual o mayor |

**El criterio para descartar todo (kill switch), propuesto y pendiente de que lo confirmes:**

> Ninguna de las cuatro variantes supera el Sharpe del control en la ventana completa y en sus dos mitades. Entonces la forma de pesar no mejora el libro, y se queda el peso igual.

- **Ganar es más difícil que no perder.** Una variante gana solo si supera el Sharpe del control y el de `mercado` en las tres ventanas.
- **Sin 2026 también.** También se corre todo hasta el 2025-12-31, y el resultado tiene que sostenerse ahí, porque los precios de 2026 de MU y WDC no están verificados.
- **Se cuentan 4 pruebas.** El conteo se publica junto al ganador, si lo hay.
- **Las dos mitades se parten el 2015-06-01**, igual que en el Experimento 1.

## Cómo se midió y qué no dice

Las cifras de desempeño están solo en \*El backtest\* y salen del motor. Las de esta sección y de las tres anteriores son mediciones de los datos, hechas antes de correrlo.

- **La punta.** Son las 20 acciones de mayor puntaje combinado en cada fecha. Son las mismas que compra el libro del Experimento 1, que no usa buffer.
- **El orden.** Es la correlación de rangos (Spearman) entre cada columna y el retorno de los meses siguientes, dentro de las 20 y fecha por fecha; luego se promedia. Una fecha cuenta solo si las 20 tienen retorno: 43 fechas a 6 meses.
- **El ruido.** Con 20 acciones por fecha, cada correlación es muy ruidosa. El −0.068 del puntaje es 0.28 veces su variación entre fechas: una señal débil, no una prueba.
- **El volumen es casi tamaño.** Dentro de las 20, su correlación con la capitalización es 0.827. Si una variante de volumen gana, puede ser solo una inclinación a empresas grandes; lo diría la atribución.
- **La liquidez no abarata nada aquí.** El motor cobra el mismo deslizamiento, 5 pb, a todas las acciones. Así que una variante de volumen solo puede ganar por rendimiento, no por operar más barato.

Las cifras están en `RESULTS.md` (sección 4.2) y en `Experiments/Experiment_2/JOURNAL_2.md`. El reporte anterior, [Quality + Momentum frente a MTUM y QUAL](https://claude.ai/code/artifact/97780020-56a5-4430-9466-d1cd7df488a5), sigue sin cambios.
