# Findings — Experiment 4

> **Latest valuable results only.** This file is rewritten when a result changes, not appended to —
> the running history is in [`JOURNAL_4.md`](JOURNAL_4.md), and the hypothesis this tested is in
> [`BLUEPRINT_4.md`](BLUEPRINT_4.md).
>
> **[`../../RESULTS.md`](../../RESULTS.md) is compiled from this file.**

## Status

**Falsificado.** Acotar los z de Momentum en los percentiles 5 y 95, como los de Quality, no mejora
el libro: su Sharpe queda **debajo** del control `quality_momentum` en las cuatro ventanas, cuando
el criterio pedía superarlo por 0.05. El interruptor de apagado que el dueño confirmó se dispara y
la idea se abandona sin ajustes. El claim 2 no se confirma con esta construcción; su estado lo
sigue decidiendo el Experimento 1.

## The predictions, evaluated

| # | Prediction | Outcome | What it changed |
| --- | --- | --- | --- |
| 1 | En promedio cambian 4 acciones o menos de las 20 por fecha | **Confirmada**: 2.0 en promedio | El efecto en la selección fue tan chico como se esperaba |
| 2 | La parte de Quality del puntaje de las 20 sube frente al control, sin pasar de 50 % | **Confirmada**: 47.9 % contra 44.1 % | Las colas de Momentum sí empujaban la selección, pero poco |
| 3 | Baja la coincidencia con el top 20 de `r_puntaje_momentum` | **Confirmada**: 8.8 contra 10.2 | El libro se aleja de Momentum, y eso no pagó |
| L1 | La rotación baja frente al control | **No evaluada**: sin medición | — |
| L2 | El IC a 6 meses del puntaje acotado frente al del control | **No evaluada**: la sección 4 del analyzer no se corrió con la columna nueva | — |

La selección cambió exactamente como se predijo, y el libro rindió menos. Lo que se pierde es la
parte de Momentum que el recorte quita: las acciones con momentum extremo que salen del libro
(como AVGO y WDC el 2025-12-01) eran, en promedio, las que más aportaban.

## The book, priced by the engine

KaxaNuk Backtest Engine 0.67.0, corridas del 2026-11-13, capital inicial de 1,000,000 USD, 0.005 USD
por acción, 5 pb de deslizamiento, 2 % de efectivo, benchmark `MERCADO`. Sharpe con tasa 0.

| Ventana | Sharpe | Sortino | CAGR | Volatilidad | Caída máxima | Sharpe del control | Diferencia |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| completa, 2004-06-01 a 2026-08-14 | 0.449 | 0.606 | 10.10 % | 22.50 % | −60.21 % | 0.507 | −0.058 |
| primera mitad, a 2015-06-01 | 0.274 | 0.372 | 6.25 % | 22.82 % | −60.21 % | 0.320 | −0.046 |
| segunda mitad, de 2015-06-01 | 0.632 | 0.847 | 14.02 % | 22.19 % | −36.56 % | 0.708 | −0.076 |
| hasta 2025-12-31 (sensibilidad) | 0.382 | 0.518 | 8.31 % | 21.75 % | −60.21 % | 0.442 | −0.060 |

Cae un poco menos que el control en la ventana completa (−60.2 % contra −64.0 %), pero gana menos.
Queda también debajo de `quality_solo` (0.537), `momentum_solo` (0.445 en la completa, apenas
arriba) y `mercado` (0.599).

## The trial count

Una variante, en cuatro ventanas. Antes de ella: los libros del Experimento 1, 26 del Experimento 2
(13 de ellos registrados como Experimento 3) y la mirada a los resultados del Experimento 1 antes de
escribir la idea. Ninguna corrida excluida. El Sharpe deflactado no se calculó.

## Attribution — is this the signal, or a factor exposure wearing its name?

No corrida: el libro no superó a su control, así que no hay ventaja que atribuir.

## What is open, ranked

1. Nada de esta idea. Recalcular el HRP sobre los z acotados ya no tiene argumento: el canal de las
   colas, que era la tesis, restó.

## Caveats

| # | Caveat | Effect |
| --- | --- | --- |
| 1 | La regla, el notebook y la ventana completa los hizo Codex; las otras tres ventanas, Claude, con los mismos archivos de pesos | Las cuatro pasaron `verificar_corrida`; el notebook se revisó y `ruff` pasa |
| 2 | Precios de 2026 de MU y WDC sin verificar | No cambia el veredicto: el libro pierde también hasta 2025 |
| 3 | Quality se estandariza con `current_sector` | El mismo look-ahead con nombre que el control |
