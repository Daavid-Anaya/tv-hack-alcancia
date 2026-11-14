# Experimentos con pesos

Oct 19, 2026 · @José Adolfo

Ninguna de las 13 formas de pesar las mismas 20 acciones le gana a `mercado` (Sharpe 0.599) en rendimiento por riesgo. La mejor, el volumen entre 1 % y 20 % con los pesos recalculados a los 63 días (Sharpe 0.590), es la única que supera a SPY (0.574), y es exploración, no evidencia. Inclinar el libro hacia el volumen ayuda un poco, casi siempre desde 2015; reajustar los pesos a los 63 días es lo primero que ayuda también antes. Inclinarlo hacia el puntaje lo empeora, y más mientras más empinada la escalera.

## Aviso: qué es evidencia y qué es exploración

De las 13 formas de pesar de este reporte, solo 4 son evidencia; las otras 9 son exploración, y ninguna decide nada todavía.

| Grupo | Formas de pesar | Qué vale |
| --- | --- | --- |
| Del blueprint del Experimento 2 | escalonado 8-6-4-2 %, volumen con tope de 10 %, volumen sin tope, raíz del volumen | evidencia: la hipótesis se escribió antes de correrlas |
| Exploraciones | raíz entre 1 % y 20 %; logaritmo del volumen en dólares, miles y millones; volumen con tope de 20 %; escalonado por grupos y por lugar con máximo de 20 %; volumen entre 1 % y 20 %, semestral y con reajuste a 63 días | observación: se eligieron después de ver resultados |

- **El conteo es de 13 libros.** La mejor de 13 sale favorecida por azar, y no se ha calculado cuánto (el Sharpe deflactado).
- **El control** es el libro de peso igual del Experimento 1: las mismas 20 acciones, en las mismas fechas.
- **SPY es una referencia externa**, agregada después de ver los resultados. Sigue sus propias reglas de índice.
- **Los precios de 2026 de MU y WDC no están verificados.** Por eso cada forma de pesar también se corre hasta el 2025-12-31.
- **El universo tiene sesgo de supervivencia,** que favorece a todos los libros frente a SPY.

## Las 13 formas de pesar, de mejor a peor

Ordenadas por Sharpe en la ventana completa, de 2004 a 2026. Arriba están las que pesan por volumen con algo de concentración; abajo, las que pesan por el lugar en el puntaje.

| Forma de pesar | Acciones efectivas | CAGR | Sharpe | Sortino | Caída máxima | Exceso vs control | Exceso vs `mercado` | Exceso vs SPY |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| `mercado` (benchmark) | — | 11.10 % | 0.599 | 0.815 | −52.85 % | −0.68 | — | +0.57 |
| Entre 1 % y 20 %, reajuste a 63 días (exploración) | 9.8 | 15.62 % | 0.590 | 0.794 | −68.22 % | +3.85 | +4.54 | +5.10 |
| SPY (referencia) | — | 10.52 % | 0.574 | 0.785 | −54.31 % | −1.26 | −0.57 | — |
| Volumen con tope de 20 % *(exploración)* | 9.8 | 14.74 % | 0.572 | 0.767 | −67.13 % | +2.96 | +3.65 | +4.22 |
| Entre 1 % y 20 %, semestral (exploración) | 9.8 | 14.66 % | 0.570 | 0.765 | −67.34 % | +2.88 | +3.57 | +4.13 |
| Volumen sin tope | 5.5 | 16.39 % | 0.568 | 0.764 | −67.57 % | +4.61 | +5.30 | +5.87 |
| Raíz entre 1 % y 20 % *(exploración)* | 13.6 | 13.86 % | 0.557 | 0.746 | −66.07 % | +2.08 | +2.77 | +3.34 |
| Raíz del volumen | 13.7 | 13.95 % | 0.556 | 0.745 | −66.00 % | +2.17 | +2.86 | +3.43 |
| Logaritmo en millones *(exploración)* | 19.1 | 12.30 % | 0.520 | 0.695 | −64.42 % | +0.52 | +1.21 | +1.78 |
| Volumen con tope de 10 % | 14.3 | 12.89 % | 0.519 | 0.695 | −66.35 % | +1.11 | +1.80 | +2.37 |
| Logaritmo en miles *(exploración)* | 19.8 | 12.03 % | 0.514 | 0.688 | −64.02 % | +0.25 | +0.94 | +1.51 |
| Logaritmo en dólares *(exploración)* | 19.9 | 11.94 % | 0.512 | 0.686 | −63.99 % | +0.17 | +0.85 | +1.42 |
| **Peso igual (control)** | 20.0 | 11.78 % | 0.507 | 0.679 | −63.96 % | — | +0.69 | +1.26 |
| Escalonado 8-6-4-2 % | 16.7 | 10.35 % | 0.423 | 0.568 | −69.86 % | −1.43 | −0.74 | −0.17 |
| Escalonado por grupos, máx. 20 % *(exploración)* | 10.6 | 10.06 % | 0.384 | 0.515 | −73.13 % | −1.72 | −1.03 | −0.47 |
| Escalonado por lugar, máx. 20 % *(exploración)* | 8.2 | 8.68 % | 0.317 | 0.426 | −77.42 % | −3.10 | −2.41 | −1.84 |

- **El exceso está en puntos de CAGR por año.**
- **Acciones efectivas:** a cuántas acciones de peso igual equivale el libro, en la mediana de las 45 fechas.
- **Todos los libros de las 20 acciones caen más que `mercado` y SPY:** entre −64 % y −77 %, contra −53 % y −54 %. Por eso un CAGR más alto no basta para ganarles en Sharpe o Sortino.

## Los escalonados con máximo de 20 %

Los dos pierden contra el peso igual en todas las ventanas, como esperábamos, y el más empinado pierde más. Dentro de las 20 acciones, las de mejor puntaje no rinden más: darles más peso solo concentra el libro en ellas.

- **Por grupos:** 20 % la #1 del puntaje, 10 % cada una de la #2 a la #5, 5 % de la #6 a la #10 y 1.5 % de la #11 a la #20.
- **Por lugar:** cada lugar pesa menos que el anterior. La #1 pesa 20 %, la #2 16.7 % y la #10 2.5 %; las cinco primeras suman 71 %.

| Sharpe / Sortino (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| Peso igual (control) | 0.507 / 0.679 | 0.320 / 0.432 | 0.708 / 0.942 | 0.442 / 0.594 | 0.594 / 0.797 |
| Escalonado 8-6-4-2 % | 0.423 / 0.568 | 0.218 / 0.296 | 0.642 / 0.855 | 0.345 / 0.466 | 0.505 / 0.679 |
| Escalonado por grupos, máx. 20 % | 0.384 / 0.515 | 0.222 / 0.299 | 0.555 / 0.743 | 0.320 / 0.431 | 0.441 / 0.596 |
| Escalonado por lugar, máx. 20 % | 0.317 / 0.426 | 0.145 / 0.194 | 0.498 / 0.671 | 0.248 / 0.334 | 0.376 / 0.510 |

- **Es una curva:** mientras más peso recibe la parte alta del puntaje, peor el libro (Sharpe 0.507, 0.423, 0.384 y 0.317). Lo anticipaba la medición de los datos: dentro de las 20, el puntaje ordena en contra (−0.068 a 6 meses).
- **También caen más:** −73 % por grupos y −77 % por lugar, contra −64 % del control.
- **El escalonado por lugar se corrió dos veces.** La primera vez el motor rechazó su archivo de pesos, porque las acciones #19 y #20 pesan tan poco (0.007 % y 0.0006 %) que quedaron escritas en notación científica. Ninguna de esas corridas dio cifras.

## El volumen con tope de 20 %

Subir el tope de 10 % a 20 % da el mejor Sharpe y el mejor Sortino de los libros de las 20 acciones que solo se rebalancean cada semestre, pero sigue sin superar a `mercado` y sigue perdiendo contra el control antes de 2015. Esperábamos un resultado entre el tope de 10 % y el sin tope: el CAGR quedó entre los dos, y el Sharpe quedó un poco arriba de ambos.

| Ventana completa | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima | Acciones efectivas | Exceso vs control | Exceso vs `mercado` | Exceso vs SPY |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| Volumen con tope de 10 % | 12.89 % | 24.82 % | 0.519 | 0.695 | −66.35 % | 14.3 | +1.11 | +1.80 | +2.37 |
| Volumen con tope de 20 % | 14.74 % | 25.76 % | 0.572 | 0.767 | −67.13 % | 9.8 | +2.96 | +3.65 | +4.22 |
| Volumen sin tope | 16.39 % | 28.85 % | 0.568 | 0.764 | −67.57 % | 5.5 | +4.61 | +5.30 | +5.87 |
| Peso igual (control) | 11.78 % | 23.23 % | 0.507 | 0.679 | −63.96 % | 20.0 | — | +0.69 | +1.26 |

| Sharpe / Sortino (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| Volumen con tope de 10 % | 0.519 / 0.695 | 0.280 / 0.378 | 0.775 / 1.030 | 0.445 / 0.598 | 0.654 / 0.877 |
| Volumen con tope de 20 % | 0.572 / 0.767 | 0.306 / 0.415 | 0.841 / 1.114 | 0.500 / 0.672 | 0.728 / 0.972 |
| Volumen sin tope | 0.568 / 0.764 | 0.322 / 0.439 | 0.802 / 1.059 | 0.525 / 0.708 | 0.738 / 0.984 |
| Peso igual (control) | 0.507 / 0.679 | 0.320 / 0.432 | 0.708 / 0.942 | 0.442 / 0.594 | 0.594 / 0.797 |

- **Antes de 2015 pierde contra el control**, 0.306 contra 0.320 de Sharpe. Toda su ventaja viene de la segunda mitad, donde tiene el mejor Sharpe (0.841).
- **Sin 2026 el sin tope es mejor:** 0.525 contra 0.500 en la completa. La ventaja del tope de 20 % en la ventana completa depende en parte de 2026.
- **El tope corta en 38 de las 45 fechas,** y el libro equivale a 9.8 acciones. Es menos concentrado que el sin tope (5.5), pero mucho más que el de 10 % (14.3).

## El volumen entre 1 % y 20 %, cada semestre y con reajuste a 63 días

Dos exploraciones más. La primera es el volumen con tope de 20 % y un mínimo de 1 % por acción, rebalanceado cada semestre: el mínimo casi no cambia nada (Sharpe 0.570, contra 0.572 del tope solo). La segunda deja las mismas acciones del semestre y vuelve a calcular los pesos 63 días de bolsa después de cada operación, con el volumen promedio de 63 días de esa fecha. Es el mejor Sharpe y el mejor Sortino de los libros de las 20 acciones, y el único que supera a SPY en los dos, pero sigue debajo de `mercado`.

| Ventana completa | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima | Exceso vs control | Exceso vs `mercado` | Exceso vs SPY |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| Entre 1 % y 20 %, semestral | 14.66 % | 25.69 % | 0.570 | 0.765 | −67.34 % | +2.88 | +3.57 | +4.13 |
| Entre 1 % y 20 %, reajuste a 63 días | 15.62 % | 26.49 % | 0.590 | 0.794 | −68.22 % | +3.85 | +4.54 | +5.10 |

| Sharpe / Sortino (motor) | Completa | Mitad 1 | Mitad 2 | Completa sin 2026 | Mitad 2 sin 2026 |
| --- | --: | --: | --: | --: | --: |
| Peso igual (control) | 0.507 / 0.679 | 0.320 / 0.432 | 0.708 / 0.942 | 0.442 / 0.594 | 0.594 / 0.797 |
| Entre 1 % y 20 %, semestral | 0.570 / 0.765 | 0.305 / 0.415 | 0.838 / 1.111 | 0.498 / 0.670 | 0.725 / 0.969 |
| Entre 1 % y 20 %, reajuste a 63 días | 0.590 / 0.794 | 0.355 / 0.485 | 0.839 / 1.114 | 0.521 / 0.705 | 0.728 / 0.976 |

- **Casi toda la mejora es de antes de 2015:** 0.355 contra 0.305 de Sharpe. Es el primer libro que le gana al peso igual en la primera mitad (0.320) por más que ruido. Desde 2015 la diferencia con el semestral es de 0.001, que no es información.
- **Esperábamos una diferencia pequeña, y en total lo fue:** 0.019 de Sharpe y 0.96 puntos de CAGR, neto de operar 89 veces en lugar de 45. Lo que no esperábamos es dónde cayó.
- **Sin 2026 se sostiene:** 0.521 contra 0.498 en la ventana completa.
- **Cómo se reajusta:** hay 44 reajustes intermedios, porque el último semestre no llega a 63 días. Salen 11 posiciones que ese día no tenían precio o volumen, y la rotación media de un objetivo al siguiente es de 40 %.
- **Es el mejor de 13, elegido después de ver resultados, y sin deflactar.** Una ventaja de 0.019 de Sharpe sobre su control no se distingue del azar con lo que hay hoy. Para tomarlo como regla haría falta un Experimento 3 con su blueprint.

## Crecimiento de 1 millón

&#91;embedded content: Valor diario del KaxaNuk Backtest Engine, al cierre de cada trimestre · 2004-06-01 a 2026-08-14; SPY y mercado son sus corridas completas\]

Los escalonados empiezan arriba del control en 2004–2008, pero la crisis los hunde más y nunca lo recuperan. El tope de 20 % se separa del control desde 2020, y su ventaja en millones sobre el control se duplica en 2026 (de 4.9 a 10.7 millones), con los precios que no se han verificado. La gráfica no incluye los dos libros entre 1 % y 20 %.

## Semestre por semestre

Contra el peso igual, casi todas ganan alrededor de la mitad de los 45 semestres: la diferencia se hace en pocos semestres grandes, no de forma pareja. Solo los tres escalonados pierden más semestres de los que ganan.

| Forma de pesar | Gana al control | Antes de 2015 (de 22) | Desde 2015 (de 23) | Diferencia mediana vs control | Gana a SPY | Gana a `mercado` |
| --- | --: | --: | --: | --: | --: | --: |
| Entre 1 % y 20 %, reajuste a 63 días (exploración) | 29 de 45 | 13 | 16 | +1.09 | 27 | 26 |
| Volumen con tope de 20 % *(exploración)* | 26 de 45 | 12 | 14 | +1.10 | 27 | 25 |
| Entre 1 % y 20 %, semestral (exploración) | 27 de 45 | 13 | 14 | +1.20 | 26 | 26 |
| Volumen sin tope | 25 de 45 | 12 | 13 | +1.14 | 28 | 27 |
| Raíz entre 1 % y 20 % *(exploración)* | 25 de 45 | 11 | 14 | +1.06 | 27 | 24 |
| Raíz del volumen | 26 de 45 | 11 | 15 | +1.06 | 27 | 25 |
| Logaritmo en millones *(exploración)* | 27 de 45 | 12 | 15 | +0.26 | 26 | 23 |
| Volumen con tope de 10 % | 25 de 45 | 10 | 15 | +0.68 | 24 | 23 |
| Logaritmo en miles *(exploración)* | 27 de 45 | 12 | 15 | +0.10 | 26 | 23 |
| Logaritmo en dólares *(exploración)* | 27 de 45 | 12 | 15 | +0.06 | 26 | 23 |
| **Peso igual (control)** | — | — | — | — | 26 | 23 |
| Escalonado 8-6-4-2 % | 19 de 45 | 10 | 9 | −0.18 | 26 | 23 |
| Escalonado por grupos, máx. 20 % *(exploración)* | 22 de 45 | 10 | 12 | −0.23 | 26 | 25 |
| Escalonado por lugar, máx. 20 % *(exploración)* | 18 de 45 | 8 | 10 | −0.64 | 25 | 24 |

Cada semestre va del cierre de un rebalanceo al cierre del siguiente. Los rendimientos salen del valor diario del motor, así que son derivados; la diferencia está en puntos porcentuales del semestre.

## Cómo se hizo

Todas las corridas son del KaxaNuk Backtest Engine 0.67.0, con los mismos costos y las mismas fechas.

- **Selección:** las 20 acciones de mayor puntaje combinado de calidad y momentum, en cada último día hábil de mayo y noviembre, de 2004 a 2026. Se opera al VWAP del día hábil siguiente.
- **Costos:** 0.005 USD por acción de comisión, 5 pb de deslizamiento y 2 % de reserva de efectivo.
- **Ventanas:**
  - la completa, de 2004-06-01 a 2026-08-14;
  - dos mitades, partidas el 2015-06-01;
  - dos que terminan el 2025-12-31, para dejar fuera los precios de 2026 sin verificar.
- **De dónde sale cada cifra:**
  - CAGR, volatilidad, Sharpe (tasa 0), Sortino y caída máxima: del motor;
  - exceso contra `mercado`: el `Alpha` del motor;
  - exceso contra el control y contra SPY: la resta de dos CAGR del motor;
  - semestres y crecimiento: del valor diario del motor, así que son derivados.
- **No se usa** el `Information Ratio` del motor: sale de un benchmark redondeado a 2 decimales.
- **Una corrección:** la primera corrida del volumen con tope de 20 % pudo leer precios a medio escribir. Se borró sin leerse y se repitió, con las variantes corriendo una tras otra.
- **Registro:** cada paso está en `Experiments/Experiment_2/JOURNAL_2.md`, y las cifras en `FINDINGS_2.md`. Los reportes anteriores, [Experimento 2: pesos por cuantiles y volumen](https://claude.ai/code/artifact/444a0c08-187b-4166-be4e-af0983092093) y [Quality + Momentum frente a MTUM y QUAL](https://claude.ai/code/artifact/97780020-56a5-4430-9466-d1cd7df488a5), no cambian.
