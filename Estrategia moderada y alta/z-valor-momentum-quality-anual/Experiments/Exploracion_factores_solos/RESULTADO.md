# Quality solo y Momentum solo: la combinación gana con el mismo método de pesos

## Estado

Las 32 corridas del plan (Quality solo y Momentum solo, por volumen 1–20 % con reajuste a 63 días
y por máxima diversificación, sin stop y con el stop que eligió el dueño) pasaron la verificación
de cobertura en el KaxaNuk Backtest Engine 0.67.0, el 2026-11-14, con `KN_CORE` de benchmark.
Ninguna recompra antes del rebalanceo en las versiones con stop.

## Cifras

Derivadas del valor diario del motor y de los rendimientos de KN Core con la misma fórmula (tasa 0),
como el reporte del 2026-11-14. CAGR, Sharpe, Sortino y caída máxima; ventanas completa / primera
mitad / segunda mitad / hasta 2025. Sharpe:

| Libro | Quality solo | Momentum solo | Quality-Momentum |
| --- | --- | --- | --- |
| Máx. diversificación | 0.467 / 0.174 / 0.832 / 0.434 | 0.571 / 0.421 / 0.719 / 0.531 | **0.668 / 0.458 / 0.887 / 0.637** |
| Volumen 63 d | 0.479 / 0.212 / 0.776 / 0.456 | 0.605 / **0.384** / 0.824 / 0.522 | **0.613** / 0.367 / **0.874 / 0.541** |
| Máx. diversificación, stop 20 % | 0.551 / 0.401 / 0.719 / 0.513 | 0.691 / 0.739 / 0.655 / 0.656 | **0.809 / 0.788 / 0.829 / 0.800** |
| Volumen 63 d, stop 25 % | 0.535 / 0.371 / 0.700 / 0.513 | 0.653 / **0.627** / 0.681 / 0.583 | **0.683** / 0.577 / **0.784 / 0.627** |
| KN US Equity Core | 0.602 / 0.440 / 0.780 / 0.580 | | |

CAGR en la ventana completa: Quality 9.0 / 10.6 / 8.2 / 10.4 %, Momentum 11.7 / 17.3 / 11.1 /
16.5 %, Quality-Momentum 13.5 / 16.2 / 13.2 / 16.1 % (en el orden de las filas). Caída máxima en la
completa: Quality −60 / −65 / −37 / −53 %, Momentum −57 / −69 / −41 / −50 %, Quality-Momentum
−55 / −68 / −32 / −51 %.

## Lectura

- **Con el mismo método de pesos, la combinación le gana a cada factor solo** en Sharpe en la
  ventana completa, en la segunda mitad y hasta 2025, en los cuatro libros. La excepción es la
  primera mitad de los libros por volumen, donde Momentum solo va adelante (0.384 contra 0.367 sin
  stop, 0.627 contra 0.577 con stop).
- **Quality solo es el más débil**: debajo de KN Core en Sharpe en la ventana completa con los
  cuatro métodos; solo en la segunda mitad le gana al índice sin stop.
- **Momentum solo por volumen tiene el CAGR más alto (17.3 %) y la peor caída (−69 %)**.
- Sobre el claim 2 de `OBJECTIVE.md`: es la dirección que el claim predice, con construcciones que
  no son las del blueprint y con datos ya vistos. Es una observación, no evidencia.

## Conteo

8 variantes, 32 corridas, ninguna excluida.

## Archivos

`PLAN.md`, fijado antes de correr; `explorar.py`; los resúmenes del motor en
`Resultados/resumen.csv` y, para las versiones con stop,
`../Experiment_5/Resultados/Backtest/resumen_{quality,momentum}_*_stop_*.csv`.
