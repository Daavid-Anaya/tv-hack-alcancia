# Findings — Experiment 1

> **Latest valuable results only.** This file is rewritten when a result changes, not appended to —
> the running history is in [`JOURNAL_1.md`](JOURNAL_1.md), and the hypothesis this tested is in
> [`BLUEPRINT_1.md`](BLUEPRINT_1.md).
>
> **[`../../RESULTS.md`](../../RESULTS.md) is compiled from this file.** When a finding here
> changes, change it here first, then update the summary.

## Status

**Corrido el 2026-10-12: 32 libros válidos. Las reglas quedan congeladas desde hoy, 2026-11-13.**
`quality_momentum` es el benchmark declarado y la vara contra la que se miden los experimentos
siguientes; no es candidato a graduarse. **El kill switch, las reglas de estado y las predicciones 1
y 2 no se evaluaron:** se juzgan con el IR frente a `mercado`, y el IR del motor 0.67.0 no sirve,
porque redondea a dos decimales los rendimientos del benchmark (`JOURNAL_1.md`, 2026-10-12). El
blueprint prohíbe calcularlo a mano, así que el claim 1 y el claim 2 siguen **untested**.

## The predictions, evaluated

| # | Prediction | Outcome | What it changed |
| --- | --- | --- | --- |
| 1 | El combinado no le gana al mejor factor solo, en IR frente a `mercado`, en la ventana completa o en alguna mitad | **No evaluada**: el IR del motor no es válido. Como descripción, sin valor de prueba: en Sharpe, `quality_solo` (0.537) le gana a `quality_momentum` (0.507) en la ventana completa y en la segunda mitad (0.800 contra 0.708); en la primera mitad casi empatan (0.318 contra 0.320) | El claim 2 sigue sin evaluarse. Que Quality solo vaya adelante en Sharpe ya se sabía al escribir el Experimento 4, y ahí quedó dicho |
| 2 | Elegir 20 por puntaje no le gana a comprar toda la población, en IR frente a `mercado` | **No evaluada**, por la misma razón. En Sharpe, `poblacion_igual` (0.561) va arriba de `quality_momentum` (0.507) en la ventana completa | Nada todavía |
| L1 | El libro de solo Quality tendría menos volatilidad y menos caída que `mercado` (la dirección de la nota de Bartram para el índice de calidad) | **No se dio**: `quality_solo` tuvo 20.53 % de volatilidad y −61.08 % de caída, contra 18.52 % y −52.85 % de `mercado` | La calidad de esta construcción no es defensiva |

## The book, priced by the engine

KaxaNuk Backtest Engine 0.67.0, corrida del 2026-10-12, ventana 2004-06-01 a 2026-08-14, capital
inicial de 1,000,000 USD, 0.005 USD por acción, 5 pb de deslizamiento y 2 % de efectivo. El Sharpe
es con tasa 0: el motor divide el CAGR entre la volatilidad. La corrida desde una copia con las
carpetas de datos vacías está pendiente.

| Libro, ventana completa | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima |
| --- | ---: | ---: | ---: | ---: | ---: |
| `mercado` (benchmark) | 11.10 % | 18.52 % | 0.599 | 0.815 | −52.85 % |
| `quality_momentum` | 11.78 % | 23.23 % | 0.507 | 0.679 | −63.96 % |
| `quality_solo` | 11.02 % | 20.53 % | 0.537 | 0.730 | −61.08 % |
| `momentum_solo` | 10.87 % | 24.46 % | 0.445 | 0.594 | −65.32 % |
| `mercado_igual` | 10.78 % | 18.91 % | 0.570 | 0.770 | −54.56 % |
| `poblacion_igual` | 10.49 % | 18.69 % | 0.561 | 0.760 | −54.15 % |

Por mitades, cortadas en la decisión de mayo de 2015, cada una corrida propia del motor:

| Libro | Sharpe 1.ª mitad | Sharpe 2.ª mitad | Sortino 1.ª | Sortino 2.ª |
| --- | ---: | ---: | ---: | ---: |
| `quality_momentum` | 0.320 | 0.708 | 0.432 | 0.942 |
| `quality_solo` | 0.318 | 0.800 | 0.438 | 1.077 |
| `momentum_solo` | 0.268 | 0.627 | 0.358 | 0.835 |
| `mercado_igual` | 0.480 | 0.679 | 0.651 | 0.911 |
| `poblacion_igual` | 0.460 | 0.684 | 0.628 | 0.922 |

**Hasta 2025-12-31** (múltiplos del valor diario del motor, derivados): `quality_momentum` 4.10,
`quality_solo` 5.09, `mercado` 4.96. La ventaja de `quality_momentum` en la ventana completa llega en
2026 (×1.586), con los saltos de Micron y WDC sin verificar.

## What the benchmark actually is, structurally

Veinte acciones a peso igual, dos rebalanceos al año (fin de mayo y de noviembre, operación al VWAP
del día hábil siguiente). Comisiones de 16,138 USD y deslizamiento de 104,314 USD en 22 años, contra
1,117 y 5,062 de `mercado`. Es más volátil que el mercado y cae más en 2008.

## The trial count

Seis libros, cada uno en tres ventanas (completa y dos mitades), con y sin el diagnóstico D5: 32
corridas válidas, ninguna excluida. Los libros son los declarados en el blueprint, no variantes
rankeadas: una variante (`quality_momentum`) y sus controles. MTUM y QUAL se agregaron después de
ver los resultados, como referencias descriptivas (`JOURNAL_1.md`, 2026-10-15). El Sharpe
deflactado no se calculó.

## Attribution — is this the signal, or a factor exposure wearing its name?

**No corrida.** El paso 6 queda pendiente; los archivos de factores de KaxaNuk ya están en
`Data/Curator/Factors/KN_US_Equity_Factor_Model/`.

## What is open, ranked

1. **Un IR válido** frente a `mercado` para evaluar el kill switch y las predicciones: una versión
   del motor que no redondee el benchmark, o una decisión escrita del dueño para calcularlo con el
   valor diario.
2. **Verificar los precios de 2026 de MU y WDC** con una fuente independiente.
3. **La atribución** del paso 6.
4. **La corrida desde una copia vacía**, que pide el criterio de éxito 1.

## Caveats

| # | Caveat | Effect |
| --- | --- | --- |
| 1 | El IR y el Tracking Error del motor 0.67.0 usan el benchmark redondeado | Ninguno se cita; el kill switch no se evaluó |
| 2 | Precios de 2026 de MU y WDC sin verificar | La ventaja de la ventana completa depende de 2026 |
| 3 | Quality se estandariza con `current_sector`, el sector de hoy | Look-ahead con nombre; lo anterior a una reclasificación queda mal asignado |
| 4 | El Sharpe del motor usa tasa 0 | No es comparable con un Sharpe que reste la tasa libre de riesgo |
