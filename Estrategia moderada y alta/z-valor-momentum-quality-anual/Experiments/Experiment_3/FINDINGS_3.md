# Findings — Experiment 3

> **Latest valuable results only.** This file is rewritten when a result changes, not appended to —
> the running history is in [`JOURNAL_3.md`](JOURNAL_3.md), which points to the entries of
> [`JOURNAL_2.md`](../Experiment_2/JOURNAL_2.md) where the runs were made. **This experiment has no
> blueprint**: it is an exploration chosen after seeing results, recorded on its own.
>
> **[`../../RESULTS.md`](../../RESULTS.md) is compiled from this file.**

## Status

**Exploración cerrada, sin valor de prueba.** Los catorce métodos de asignación del KaxaNuk Lab
corrieron sobre las mismas 20 acciones de cada semestre que el control de peso igual. **Máxima
diversificación** es el único libro de las 20 acciones que supera en Sharpe y en Sortino a `mercado`
y al índice KN US Equity Core en la ventana completa. Es uno de 26 libros del Experimento 2, elegido
de una lista y sin corrida hasta 2025-12-31: una observación que merece un experimento con
blueprint, no un resultado.

## The predictions, evaluated

No hay predicciones: no hubo blueprint.

## The books, priced by the engine

KaxaNuk Backtest Engine 0.67.0, ventana 2004-06-01 a 2026-08-14, mismos costos, fechas y selección
que el control (0.005 USD por acción, 5 pb de deslizamiento, 2 % de efectivo). Un año de
rendimientos que termina el día de la decisión; todos sin cortos. KN index con los valores del Lab
(liquidez 0.5, peso mínimo 0.1 %). Black-Litterman sin vistas da el peso por capitalización.
Ordenados por Sortino. La fila del índice es derivada, con la misma fórmula.

| Libro | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima | Sortino hasta 2025 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| máxima diversificación | 13.03 % | 20.26 % | 0.643 | 0.869 | −54.69 % | — |
| KN US Equity Core (derivado) | 11.28 % | 18.73 % | 0.602 | 0.846 | −53.98 % | 0.813 |
| `mercado` | 11.10 % | 18.52 % | 0.599 | 0.815 | −52.85 % | — |
| media-varianza con restricciones | 10.43 % | 17.78 % | 0.587 | 0.800 | −42.72 % | — |
| media-varianza | 10.58 % | 18.68 % | 0.567 | 0.771 | −50.40 % | — |
| KN index | 14.85 % | 26.26 % | 0.565 | 0.763 | −62.11 % | 0.724 |
| risk parity | 11.70 % | 20.98 % | 0.558 | 0.750 | −57.29 % | 0.690 |
| HRP | 10.89 % | 19.86 % | 0.548 | 0.739 | −54.23 % | 0.706 |
| CVaR | 10.01 % | 18.49 % | 0.541 | 0.738 | −42.05 % | — |
| capitalización (= Black-Litterman) | 13.30 % | 24.54 % | 0.542 | 0.734 | −57.77 % | 0.708 |
| HERC | 10.90 % | 20.87 % | 0.522 | 0.707 | −52.85 % | 0.667 |
| inverse volatility | 11.33 % | 21.76 % | 0.521 | 0.700 | −59.69 % | 0.630 |
| NCO | 9.54 % | 18.69 % | 0.510 | 0.692 | −51.37 % | — |
| peso igual (control) | 11.78 % | 23.23 % | 0.507 | 0.679 | −63.96 % | 0.594 |
| feature weighting (por puntaje) | 11.20 % | 23.74 % | 0.472 | 0.633 | −66.35 % | 0.545 |
| CDaR | 7.27 % | 20.08 % | 0.362 | 0.486 | −52.78 % | — |

**Frente al índice KN US Equity Core** (`comparar_con_kn_core.py`, derivado): el índice y `mercado`
casi son lo mismo (correlación 0.997, tracking error 1.4 %). Máxima diversificación tiene IR de 0.20
contra el índice, a menos de un error estándar de cero en 22 años. Los cinco métodos de
optimización de riesgo tienen IR negativo (−0.03 a −0.21).

## Semester by semester

Derivado del valor diario del motor, 45 semestres de una operación a la siguiente
(`metodos_lab_por_semestre.py`; reporte *Métodos de asignación del Lab, semestre por semestre*).

| Libro | Mediana semestral | Peor semestre | Gana al control | Mejor método del semestre | Peor método del semestre | Sortino semestral mediano |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| máxima diversificación | 9.6 % | −43.9 % | 26 | 2 | 0 | 1.51 |
| KN index | 9.1 % | −47.4 % | 25 | 14 | 6 | 0.87 |
| capitalización | 6.0 % | −42.9 % | 24 | 0 | 2 | 0.89 |
| media-varianza con restricciones | 6.3 % | −30.4 % | 19 | 3 | 3 | 1.42 |
| CVaR | 6.3 % | −23.5 % | 21 | 6 | 6 | 1.34 |
| CDaR | 4.8 % | −30.9 % | 20 | 7 | 12 | 0.96 |
| peso igual (control) | 8.1 % | −56.3 % | — | — | — | 1.65 |

- **Máxima diversificación es el más parejo:** la mejor mediana, gana al control en 26 de 45
  semestres y nunca es el peor método.
- **KN index y capitalización ganan en pocos semestres grandes:** buen Sortino en la ventana
  completa, el peor Sortino semestral mediano.
- **Los métodos de riesgo pierden menos en la crisis** (semestre del 2008-06-02: CVaR −23.5 %,
  media-varianza con restricciones −30.4 %, control −56.3 %) y casi no aprovechan el semestre del
  2025-12-01 (CVaR +3.5 %, control +67.7 %).

## The trial count

Trece libros nuevos (los catorce métodos menos el peso igual, que es el control), todos dentro de los
26 del Experimento 2 en `RESULTS.md`. Ninguna corrida excluida; las primeras de los métodos de
optimización fallaron por pesos en notación científica y se repitieron tras corregir el escritor.
El Sharpe deflactado no se calculó.

## Attribution — is this the signal, or a factor exposure wearing its name?

No corrida.

## What is open, ranked

1. **Máxima diversificación como experimento con blueprint**, con control de peso igual y corridas
   en las dos mitades y hasta 2025-12-31.
2. **Las corridas hasta 2025 de los seis métodos que no la tienen.**
3. **Verificar los precios de 2026 de MU y WDC.**

## Caveats

| # | Caveat | Effect |
| --- | --- | --- |
| 1 | Exploración elegida después de ver resultados, sin blueprint | Nada aquí es evidencia |
| 2 | Seis métodos sin corrida hasta 2025 | No se sabe cuánto depende su resultado de 2026 |
| 3 | Las cifras semestrales, las del índice y los IR son derivadas | No son del motor |
| 4 | Precios de 2026 de MU y WDC sin verificar | Mueven sobre todo a los libros por capitalización y peso igual |
