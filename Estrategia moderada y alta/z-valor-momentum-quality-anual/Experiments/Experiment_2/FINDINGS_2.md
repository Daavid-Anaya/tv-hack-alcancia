# Findings — Experiment 2

> **Latest valuable results only.** This file is rewritten when a result changes, not appended to —
> the running history is in [`JOURNAL_2.md`](JOURNAL_2.md), and the hypothesis this tested is in
> [`BLUEPRINT_2.md`](BLUEPRINT_2.md).
>
> **[`../../RESULTS.md`](../../RESULTS.md) is compiled from this file.** When a finding here
> changes, change it here first, then update the summary.

## Status

**Ninguna forma de pesar cumple el criterio de éxito, y el kill switch no se dispara.**

- **El criterio de éxito.** La mejor variante, `volumen_sin_tope`, tiene un Sharpe de 0.568 en la
  ventana completa, menor que el 0.599 de `mercado`.
- **El kill switch.** `volumen_sin_tope` supera al control en las tres ventanas, pero en la primera
  mitad lo hace por 0.002, un margen que la vara de `AGENTS.md` no cuenta como información. Además,
  el kill switch es la propuesta del blueprint y espera la confirmación del dueño.
- **Lo que se queda.** El peso igual sigue siendo la construcción del claim 1, y el estado del claim
  no cambia. Nada aquí es candidato al gate de `Paper_Trading/BITACORA.md`.

## The predictions, evaluated

| # | Prediction | Outcome | What it changed |
| --- | --- | --- | --- |
| 1 | El escalonado tiene menor Sharpe que el control en la ventana completa y en cada mitad | **Confirmada.** Pierde por 0.084 en la completa, 0.102 en la primera mitad y 0.066 en la segunda, y también en las dos corridas hasta 2025 | El orden del puntaje dentro de las 20 no paga: la sección 4.2 del analyzer lo anticipó, y el motor lo confirma neto de costos |
| 2 | En cada variante de volumen, la diferencia contra el control es mayor en la segunda mitad que en la primera | **Confirmada** en las tres variantes, hasta 2026-08-14 y hasta 2025-12-31. Primera mitad: −0.040, −0.004 y +0.002; segunda: +0.067, +0.093 y +0.094 (tope, raíz y sin tope) | Lo que gana el volumen lo gana desde 2015, como medía la sección 4.2. Antes de 2015 no ganó |

| # | Pista | Estado |
| --- | --- | --- |
| L1 | que pesar por volumen baje las comisiones por dólar | **No evaluada.** El motor da comisiones totales, que crecen con el valor del libro; hace falta el valor operado de cada orden |
| L2 | si la ventaja del volumen es solo inclinación al tamaño | **Abierta.** La ventaja crece con el peso del volumen y con la concentración a la vez, y esta corrida no los separa |
| L3 | si una diferencia de Sharpe es distinguible del azar con 4 pruebas | **Abierta.** No hay nota que dé el error estándar ni la deflación |
| L4 | DeMiguel et al. (2009): el peso igual es difícil de superar fuera de muestra | **Abierta.** Su nota no existe. Ninguna variante lo superó con claridad en las dos mitades |

## The book, priced by the engine

KaxaNuk Backtest Engine 0.67.0, corrido el 2026-10-15, de 2004-06-01 a 2026-08-14, con 0.0050 USD
por acción de comisión, 5 pb de deslizamiento y 2 % de reserva de efectivo. Todas las cifras son
del motor; `mercado` es su corrida del Experimento 1, del 2026-10-12. No es todavía una corrida
desde un clon limpio.

| Libro, ventana completa | CAGR | Volatilidad | Sharpe (tasa 0) | Sortino | Caída máxima |
| --- | ---: | ---: | ---: | ---: | ---: |
| `control` | 11.78 % | 23.23 % | 0.507 | 0.679 | −63.96 % |
| `escalonado` | 10.35 % | 24.47 % | 0.423 | 0.568 | −69.86 % |
| `volumen_tope_10` | 12.89 % | 24.82 % | 0.519 | 0.695 | −66.35 % |
| `volumen_raiz` | 13.95 % | 25.09 % | 0.556 | 0.745 | −66.00 % |
| `volumen_sin_tope` | 16.39 % | 28.85 % | 0.568 | 0.764 | −67.57 % |
| `mercado` | 11.10 % | 18.52 % | 0.599 | — | −52.85 % |

| Sharpe | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `control` | 0.507 | 0.320 | 0.708 | 0.442 | 0.594 |
| `escalonado` | 0.423 | 0.218 | 0.642 | 0.345 | 0.505 |
| `volumen_tope_10` | 0.519 | 0.280 | 0.775 | 0.445 | 0.654 |
| `volumen_raiz` | 0.556 | 0.316 | 0.801 | 0.493 | 0.699 |
| `volumen_sin_tope` | 0.568 | 0.322 | 0.802 | 0.525 | 0.738 |

| Sortino | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `control` | 0.679 | 0.432 | 0.942 | 0.594 | 0.797 |
| `escalonado` | 0.568 | 0.296 | 0.855 | 0.466 | 0.679 |
| `volumen_tope_10` | 0.695 | 0.378 | 1.030 | 0.598 | 0.877 |
| `volumen_raiz` | 0.745 | 0.426 | 1.063 | 0.662 | 0.937 |
| `volumen_sin_tope` | 0.764 | 0.439 | 1.059 | 0.708 | 0.984 |

| Exceso de CAGR, ventana completa, en puntos | vs `control` | vs `mercado` (`Alpha` del motor) |
| --- | ---: | ---: |
| `escalonado` | −1.43 | −0.74 |
| `volumen_tope_10` | +1.11 | +1.80 |
| `volumen_raiz` | +2.17 | +2.86 |
| `volumen_sin_tope` | +4.61 | +5.30 |
| `control` | — | +0.69 |

El exceso contra el control es la resta de dos CAGR del motor. El Sortino de `mercado` en la
ventana completa es 0.815.

**El control reproduce el Experimento 1** a todos los decimales que da el motor (criterio de éxito
2). El `Information Ratio` y el `Tracking Error` del motor no se citan: salen de un benchmark
redondeado (`JOURNAL_1.md`, 2026-10-12).

### Contra SPY, MTUM y QUAL: referencias externas, sesgadas

**Se agregaron el 2026-10-19, después de ver los resultados, y no deciden nada.** El kill switch y
el criterio de éxito siguen siendo contra el control y contra `mercado`. Los ETFs corrieron en el
motor como libros de un solo activo, con los mismos costos; los libros no se volvieron a correr.

| Sharpe, motor | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
| --- | ---: | ---: | ---: | ---: | ---: |
| SPY | 0.574 | 0.398 | 0.770 | 0.552 | 0.731 |
| `control` | 0.507 | 0.320 | 0.708 | 0.442 | 0.594 |
| `volumen_sin_tope` | 0.568 | 0.322 | 0.802 | 0.525 | 0.738 |

| Sortino, motor | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
| --- | ---: | ---: | ---: | ---: | ---: |
| SPY | 0.785 | 0.552 | 1.038 | 0.755 | 0.985 |
| `control` | 0.679 | 0.432 | 0.942 | 0.594 | 0.797 |
| `volumen_sin_tope` | 0.764 | 0.439 | 1.059 | 0.708 | 0.984 |

En la ventana completa ningún libro supera a SPY (CAGR 10.52 %, Sharpe 0.574, Sortino 0.785, caída
máxima −54.31 %). Desde 2015, las tres variantes de volumen sí en Sharpe; en Sortino, solo la raíz
y sin tope, y por poco.

MTUM y QUAL existen desde 2013, así que se comparan desde la operación del 2013-12-02. Los
múltiplos de los libros son su valor diario de la corrida 2004–2026, no cifras del motor:

| Valor final entre valor inicial, desde 2013-12-02 | Hasta 2025-12-31 | Hasta 2026-08-14 |
| --- | ---: | ---: |
| `volumen_sin_tope` | 8.91 | 14.14 |
| `volumen_raiz` | 5.82 | 9.74 |
| `volumen_tope_10` | 4.83 | 8.48 |
| `control` | 4.10 | 6.50 |
| `escalonado` | 3.50 | 5.97 |
| MTUM | 4.82 | 6.10 |
| SPY | 4.53 | 5.17 |
| QUAL | 4.23 | 4.81 |

**El sesgo, en qué dirección va:**

- **A favor de los libros:** el sesgo de supervivencia de su universo; la ventana desde 2013, que
  deja fuera la crisis de 2008, donde cayeron más que SPY; los precios de 2026 sin verificar, que
  solo los tocan a ellos; y que el mejor sea el mejor de cuatro, sin deflactar.
- **En contra de los libros:** rotan 73 % por rebalanceo y pagan esa rotación; los ETFs son un solo
  activo y casi no rotan.
- **Sin dirección clara:** SPY, MTUM y QUAL siguen sus propias reglas de índice, y la comparación se
  agregó después de ver los resultados.

## What the benchmark actually is, structurally

Las cinco versiones compran las mismas 20 acciones, en las mismas 45 fechas, con una sola posición
excluida (PHLY, 2008-11-28). Lo que cambia es la concentración, medida antes de correr:

| Libro | Peso máximo, mediana | Acciones efectivas, mediana | Acciones efectivas, mínimo | Rotación de objetivo a objetivo |
| --- | ---: | ---: | ---: | ---: |
| `control` | 5.0 % | 20.0 | 20.0 | 72.7 % |
| `escalonado` | 8.0 % | 16.7 | 16.7 | 75.8 % |
| `volumen_tope_10` | 10.0 % | 14.3 | 12.8 | 73.0 % |
| `volumen_raiz` | 16.7 % | 13.7 | 7.4 | 72.5 % |
| `volumen_sin_tope` | 35.7 % | 5.5 | 1.9 | 73.2 % |

Una concentración así es un riesgo, no una virtud. `volumen_sin_tope` llegó a tener 72.3 % en AAPL
(2012) y 69.6 % en NVDA (2024), y su volatilidad es 28.85 % contra 23.23 % del control.

## The trial count

**4 variantes del blueprint y 9 exploraciones, 13 libros en total.** Las corridas de las mitades y
las que terminan el 2025-12-31 no suman. No hay corridas excluidas ni corregidas. No se calculó
ningún Sharpe deflactado (pista L3).

**La exploración, fuera del blueprint.** El 2026-10-19 el dueño pidió la raíz del volumen con un
máximo de 20 % y un mínimo de 1 % por acción. Se eligió después de ver los resultados, así que es
una observación, no evidencia. Dio lo mismo que `volumen_raiz`, a 0.004 de Sharpe o menos en cada
ventana:

| Sharpe | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
| --- | ---: | ---: | ---: | ---: | ---: |
| raíz entre 1 % y 20 % | 0.557 | 0.317 | 0.805 | 0.493 | 0.702 |
| `volumen_raiz` | 0.556 | 0.316 | 0.801 | 0.493 | 0.699 |

Su Sortino, en el mismo orden de ventanas: 0.746, 0.427, 1.067, 0.662 y 0.940, contra 0.745, 0.426,
1.063, 0.662 y 0.937 de `volumen_raiz`. Su exceso de CAGR en la ventana completa es +2.08 puntos
contra el control y +2.77 contra `mercado`.

Lo que cambia es la concentración: ninguna acción pasa de 20 % y el libro nunca equivale a menos de
8.7 acciones, contra 29.5 % y 7.4 sin límites.

**La segunda exploración**, el mismo día: pesar por el logaritmo natural del volumen en dólares, sin
límites y entre 0.5 % y 20 %. Los límites nunca actúan, así que es un solo libro. Los pesos van de
4.1 % a 6.1 %, y el resultado es casi el del control: Sharpe 0.512 contra 0.507 en la ventana
completa, 0.319 contra 0.320 antes de 2015 y 0.719 contra 0.708 desde entonces. Su Sortino es
0.686, 0.429 y 0.956 en esas tres ventanas, y su exceso de CAGR en la completa es +0.17 puntos contra
el control.

**La tercera y la cuarta**: el mismo logaritmo con el volumen en miles y en millones de dólares. La
unidad es un parámetro escondido: mientras mayor, más se inclina el libro hacia el volumen. Se lee
como curva:

| Logaritmo del volumen, ventana completa | Sharpe | Sortino | Sharpe antes de 2015 | Exceso de CAGR vs `control` | vs `mercado` |
| --- | ---: | ---: | ---: | ---: | ---: |
| en dólares | 0.512 | 0.686 | 0.319 | +0.17 | +0.85 |
| en miles | 0.514 | 0.688 | 0.318 | +0.25 | +0.94 |
| en millones | 0.520 | 0.695 | 0.315 | +0.52 | +1.21 |
| `control` | 0.507 | 0.679 | 0.320 | — | +0.69 |

El exceso crece con la inclinación, en la misma dirección que la raíz y en pequeño; antes de 2015 la
curva va al revés y los tres quedan debajo del control. Una regla con logaritmo tiene que fijar su
unidad en el blueprint.

**La quinta, sexta y séptima**: el volumen con tope de 20 %, y dos escalonados con máximo de 20 %
por acción, uno por grupos (20 % la #1, 10 % de la #2 a la #5, 5 % de la #6 a la #10 y 1.5 % el
resto) y otro por lugar (cada lugar pesa menos que el anterior; las cinco primeras suman 71 %).

| Ventana completa | Sharpe | Sortino | Sharpe antes de 2015 | Caída máxima | Exceso de CAGR vs `control` | vs `mercado` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| volumen con tope de 20 % | 0.572 | 0.767 | 0.306 | −67.13 % | +2.96 | +3.65 |
| escalonado por grupos | 0.384 | 0.515 | 0.222 | −73.13 % | −1.72 | −1.03 |
| escalonado por lugar | 0.317 | 0.426 | 0.145 | −77.42 % | −3.10 | −2.41 |

Los escalonados pierden en todas las ventanas, y más mientras más empinada la escalera: es la curva
que anticipaba la sección 4.2 del analyzer. El tope de 20 % tiene el mejor Sharpe y Sortino de los
libros de las 20 acciones, por un margen que no es información sobre el sin tope, y sigue debajo de
`mercado` y de SPY.

**La octava y la novena**: el volumen entre 1 % y 20 % por acción, rebalanceado cada semestre, y la
misma regla con los pesos recalculados 63 días de bolsa después de cada operación semestral, con el
volumen de esa fecha y sin cambiar las acciones.

| Ventana completa | Sharpe | Sortino | Sharpe antes de 2015 | Sharpe desde 2015 | Caída máxima | Exceso de CAGR vs `control` | vs `mercado` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| entre 1 % y 20 %, semestral | 0.570 | 0.765 | 0.305 | 0.838 | −67.34 % | +2.88 | +3.57 |
| entre 1 % y 20 %, reajuste a 63 días | 0.590 | 0.794 | 0.355 | 0.839 | −68.22 % | +3.85 | +4.54 |

El reajuste sube el Sharpe 0.019 en la ventana completa, neto de operar el doble de veces, y casi
toda la mejora es de antes de 2015. Es el único libro de las 20 acciones que supera a SPY en Sharpe
y Sortino, y sigue debajo de `mercado`. Es el mejor de 13, elegido después de ver resultados.

Desde 2013-12-02, en la ventana de MTUM y QUAL, el motor da a los dos un Sharpe de 0.793 y 0.788,
arriba de MTUM (0.733) y QUAL (0.748) y empatado con SPY (0.792). Hasta 2025 bajan a 0.689 y 0.685:
empatan con MTUM y quedan debajo de QUAL (0.712) y SPY (0.757). La ventaja frente a los ETFs en
rendimiento por riesgo depende de los precios de 2026 sin verificar.

## Attribution — is this the signal, or a factor exposure wearing its name?

**No corrida.** Las entradas del modelo de factores y del Brinson-Fachler no existen todavía. La
pregunta que más importa aquí es la pista L2: si la ventaja del volumen es inclinación al tamaño. El
contrafactual que la resolvería es el mismo libro pesado por capitalización, que sería otro
experimento.

## What is open, ranked

1. **Las mismas 20 pesadas por capitalización.** Si da lo mismo que `volumen_sin_tope`, el volumen
   es tamaño (pista L2).
2. **La confirmación del kill switch** por el dueño.
3. **La nota de Bailey & López de Prado** para descontar la mejor de cuatro (pista L3).

## Caveats

| # | Caveat | Effect |
| --- | --- | --- |
| 1 | El margen de `volumen_sin_tope` en la primera mitad es 0.002 de Sharpe | No es información: "supera al control en las tres ventanas" descansa en un empate |
| 2 | La mejor de cuatro, sin deflactar | Las diferencias de 0.05 a 0.06 en la ventana completa pueden ser azar |
| 3 | `mercado` no tiene corrida por mitades | El criterio de éxito 1 se decide en la ventana completa, donde ya falla |
| 4 | Sesgo de supervivencia y sector de hoy | Los mismos del Experimento 1 |
| 5 | El kill switch no está confirmado por el dueño | Si lo cambia, la evaluación se vuelve a leer con su condición |
