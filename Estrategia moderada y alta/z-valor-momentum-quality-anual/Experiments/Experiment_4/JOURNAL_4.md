# Journal — Experiment 4

> **Append-only, dated, oldest first.** Every iteration of this experiment, in the order it
> happened. Maintained by the AI as work proceeds. Earlier entries are never edited; a correction is
> a new entry.
>
> The hypothesis is in [`BLUEPRINT_4.md`](BLUEPRINT_4.md); the results that survive will be in
> `FINDINGS_4.md`. Experiment 1 is the shared context: the benchmark and the data step are in
> [`JOURNAL_1.md`](../Experiment_1/JOURNAL_1.md).

**Entry format:**

```
## YYYY-MM-DD — short topic

- Idea / question:
- What we tried / considered:
- Outcome / decision:
- Open threads:
```

---

## 2026-11-13 — Lectura cruzada del Experimento 2, escrita antes del blueprint

- Idea / question: la idea de este experimento nació de un informe del Experimento 2
  (`Experiments/Experiment_2/exploracion/influencia_quality_momentum.py`, informe *Cuánto influyó
  Quality y cuánto Momentum*): con un tercio del peso HRP, Momentum aporta 56 % del puntaje de las
  20 elegidas, y en promedio 10.2 de las 20 están también en el top 20 de Momentum solo.
- What we tried / considered: AGENTS.md prohíbe leer otro experimento para decidir este, salvo que
  la petición y la razón se escriban aquí primero. Se escriben ahora, después de que esas cifras ya
  se leyeron en la conversación: la lectura ocurrió antes de este registro, y se dice.
- Outcome / decision: se usan solo como origen de la pregunta (por qué Momentum pesa más de lo que
  dice su peso), no como fuente de ninguna predicción del blueprint. Las predicciones salen de la
  lectura de la regla de abajo. También se leyeron antes los resultados del Experimento 1
  (`quality_solo` con Sharpe 0.537 sobre `quality_momentum` con 0.507): queda contado en el
  blueprint.
- Open threads: ninguno.

## 2026-11-13 — La regla leída de vuelta

- Idea / question: confirmar, antes de escribir el blueprint, que la regla describe el libro que el
  dueño quiere.
- What we tried / considered: la regla en una frase: *el mismo puntaje del Experimento 1, con los
  mismos pesos HRP del control en cada fecha, pero con los z de `r_ra_12_1` y `r_ra_6_1` llevados a
  los percentiles 5 y 95 antes de estandarizar, como los de Quality; se compran las 20 de mayor
  puntaje a peso igual.* Una consulta en la terminal, no guardada, sobre
  `Data/Refinery/panel_elegibles.parquet` y `pesos_senales.parquet` en la fecha de decisión
  2025-11-28 (operación 2025-12-01), con la población `completos` de `puntajes_z` (243 acciones).
  - Pesos fijos del control: ROE 0.203, apalancamiento 0.194, variabilidad 0.194, 12-1 0.203,
    6-1 0.206.
  - Las 20 en orden: UI, LRCX, MPWR, FIX, KLAC, NVDA, IDXX, APH, EBAY, ANET, AMD, MU, SCCO, CIEN,
    TER, WBD, TEL, JNJ, V, NEM.
  - La última que entra es NEM (puntaje 0.760); la primera que queda fuera es P (0.741). El corte lo
    pone el número de acciones, 20.
  - El z de Momentum más alto baja de cerca de 3.0 a 2.12 y 2.14: muchas acciones quedan empatadas
    en el tope, así que la cola deja de ordenar.
  - Frente al control salen AVGO y WDC; entran JNJ y TER. La parte de Quality del puntaje de las 20
    (Σ w·z de Quality entre Σ del puntaje) pasa de 24.1 % a 28.1 %. Coincidencias con el top 20 de
    `r_puntaje_momentum`: 13, contra 15 del control.
  - Recalcular el HRP sobre los z acotados, como decía el primer borrador, subía Quality a 0.834 y
    cambiaba 8 acciones: mezclaba dos canales, y el crítico lo objetó. Por eso los pesos quedan fijos.
- Outcome / decision: el dueño respondió: «firma, escríbelo y guarda una versión», y antes había
  confirmado el interruptor de apagado («Confirmo»).
- Open threads: recalcular el HRP sobre los z acotados es otro experimento, con este como control.

## 2026-11-13 — la regla y las corridas: el experimento falla

- Idea / question: correr el Experimento 4 como dice el blueprint.
- What we tried / considered:
  - El dueño pidió hacerlo con Codex para ahorrar tokens. Codex escribió `puntaje_acotado` en
    `Data/Refinery/custom_calculations.py` (función nueva; ninguna existente cambió),
    `experiment_4.ipynb`, los archivos de pesos y la corrida de la ventana completa, y se detuvo
    después de correr la primera mitad sin guardarla. Las tres ventanas restantes (dos mitades y
    hasta 2025-12-31) las corrió Claude, una a la vez, con los mismos archivos de pesos y costos.
  - La comprobación del 2025-11-28 pasó: salen AVGO y WDC, entran JNJ y TER, como en la regla leída
    de vuelta. Las cuatro corridas pasaron `verificar_corrida`.
  - Cifras del motor (Sharpe con tasa 0) frente al control `quality_momentum` del Experimento 1:

  | Ventana | Sharpe | Sortino | CAGR | Caída máxima | Sharpe del control | Diferencia |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | completa, 2004-06-01 a 2026-08-14 | 0.449 | 0.606 | 10.10 % | −60.21 % | 0.507 | −0.058 |
  | primera mitad, a 2015-06-01 | 0.274 | 0.372 | 6.25 % | −60.21 % | 0.320 | −0.046 |
  | segunda mitad, de 2015-06-01 | 0.632 | 0.847 | 14.02 % | −36.56 % | 0.708 | −0.076 |
  | hasta 2025-12-31 | 0.382 | 0.518 | 8.31 % | −60.21 % | 0.442 | −0.060 |

  El Sharpe del control hasta 2025 es el del control del Experimento 2, el mismo libro
  (`JOURNAL_2.md`).
- Outcome / decision: **el interruptor de apagado se dispara**: el libro no supera al control por
  0.05, y de hecho queda debajo en las cuatro ventanas. La idea se abandona sin ajustes. Las tres
  predicciones sobre la selección se cumplieron (cambian 2.0 acciones por fecha en promedio; la
  parte de Quality sube de 44.1 % a 47.9 %; la coincidencia con el top 20 de Momentum baja de 10.2 a
  8.8): el recorte hizo lo que se esperaba en el libro y el libro rindió menos.
- Open threads: ninguno de este experimento. Recalcular el HRP sobre los z acotados queda en la
  lista abierta del blueprint, pero no tiene ya argumento nuevo.
