# Journal — Experiment 6

> **Append-only, dated, oldest first.** Every iteration of this experiment, in the order it
> happened. Maintained by the AI as work proceeds.
>
> **Earlier entries are never edited.** The one exception is correcting an error, and the correction
> is written as a new entry saying what was wrong — not by rewriting the original.
>
> The hypothesis is in [`BLUEPRINT_6.md`](BLUEPRINT_6.md); the results that survive are in
> [`FINDINGS_6.md`](FINDINGS_6.md); what to try next is in each entry's open threads.

**Paths and figures inside entries are as they were written.** Where a path has since moved the
entry is left alone — it was correct on its date.

**Entry format:**

```
## YYYY-MM-DD — short topic

- Idea / question:
- What we tried / considered:
- Outcome / decision:
- Open threads:
```

---

## 2026-11-14 — consulta a otros experimentos, y la regla leída de vuelta

- Idea / question: un filtro de régimen del libro entero (el cruce 50/200 de KN US Equity Core)
  sobre el libro de máxima diversificación, elegido por el dueño ("la 3, haz el stop del libro
  entero por régimen") entre tres opciones, después de que el stop por acción del Experimento 5 ya
  tenía resultado visto.
- What we tried / considered:
  - **Consulta a otros experimentos, pedida y razonada.** Se leen el Experimento 2 (el archivo de
    pesos `Experiments/Experiment_2/Portfolio/metodos_lab/max_diversification.csv`, que es el libro
    sin cambios), el Experimento 3 (que el método es máxima diversificación del KaxaNuk Portfolio
    Construction y su resultado como observación) y el Experimento 5 (cómo se escriben fechas
    extra al VWAP del día para que el motor no toque las demás posiciones, y el conteo de sus
    variantes). La razón: el libro es el de esos experimentos y el conteo de pruebas tiene que
    incluir la búsqueda que lo eligió. No se toma de ellos ningún umbral ni ventana: las medias
    50/200 son la convención que ya usó la medición de `Data/medir_banderas.py`.
  - **La regla, en una frase:** cada semestre, las 20 de mayor puntaje quality-momentum, pesadas por
    máxima diversificación; si la media de 50 días de KN Core cruza por debajo de la de 200, se
    vende todo al día siguiente y se queda en efectivo; cuando vuelve a cruzar hacia arriba, se
    compra el libro del rebalanceo vigente, aunque falte mucho para el siguiente.
  - **Fecha de ejemplo, decisión del 2008-05-30** (operación 2008-06-02), leída del panel
    `Data/Refinery/panel_puntajes.parquet` con una consulta sin guardar: 407 acciones con puntaje;
    las 20 primeras por `r_puntaje_quality_momentum` son STR1 1.353, KWKAQ 1.189, MDRIQ 1.185,
    FTI1 1.108, HAL 1.091, SCCO 1.060, MOS 0.966, CLF 0.963, OXY 0.939, WDC 0.864, CHRW 0.850,
    MCHP 0.833, EOG 0.808, PAYX 0.808, UPLMQ 0.788, SLB 0.772, JOY 0.765, ATVI 0.764, WMT 0.747
    y HES 0.723, la última dentro; la primera fuera es AFL, 0.695, en el lugar 21. Máxima
    diversificación da peso a 14 y deja en cero a STR1, MDRIQ, HAL, CLF, OXY y SLB.
  - **El filtro ese día**, del nivel de KN Core construido con sus rendimientos desde 1999
    (`Data/Curator/Benchmarks/KN_US_Equity_Core/KN_US_Equity_Core_Returns_Daily.csv`), consulta sin
    guardar: la media de 50 días (1.330) estaba debajo de la de 200 (1.360). El cruce hacia abajo
    fue el 2008-01-08 y el de vuelta arriba el 2009-06-18, así que el libro de 2008-06 nunca se
    compra y el de 2009-06 se compra el 2009-06-19. Desde 2004 hay 22 cruces, 11 hacia abajo:
    2004-08-20, 2006-07-26, 2008-01-08, 2010-07-08, 2011-08-17, 2015-09-04, 2016-01-08, 2018-12-10,
    2020-03-31, 2022-03-08 y 2025-04-17.
  - El borrador pasó dos veces por el crítico del blueprint (18 objeciones al stop por acción, que
    llevaron a cambiar la pregunta, y 13 a este filtro, todas atendidas).
- Outcome / decision: el dueño, en sus palabras: "confirmo el kill switch, fírmalo, escríbelo y
  guarda una versión". Sin banda de no operar: el filtro es todo dentro o todo fuera. La tesis
  queda escrita por el asistente; las siete preguntas siguen sin contestar.
- Open threads: las filas de Faber (2007), Kaminski & Lo (2014) y Daniel & Moskowitz (2016) en
  `Bibliotheca/BIBLIOGRAPHY.md`, que agrega el dueño; el lead L1 (lo que cuesta entrar en el cruce
  hacia arriba), por medir antes de cualquier predicción sobre la entrada.
