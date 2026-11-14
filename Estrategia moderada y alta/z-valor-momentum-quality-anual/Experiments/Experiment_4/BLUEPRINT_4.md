# Blueprint — Experiment 4

---

## Experiment 4 — Momentum recortado como Quality

**Written 2026-11-13, before any rule was coded.** Drafted with KaxaNuk-Researcher 1.34.0, commit ba7cd2f.

### Thesis

Los z de Quality se llevan a los percentiles 5 y 95 antes de estandarizarse; los de Momentum, no:
solo se recortan en ±3. Este experimento cambia esa sola asimetría: Momentum recibe el mismo
acotado 5–95, por simetría con una regla que ya existe (MSCI, sección 2.2.1, la que el Experimento
1 aplicó a Quality), no por un valor elegido. La hipótesis es modesta: con colas comparables, las
acciones con momentum extremo dejan de ganar el top 20 solo por su cola, y el libro queda un poco
más cerca de una combinación de los dos factores, que es lo que dice el claim 2. *Falta el porqué
económico en palabras del dueño (las siete preguntas quedaron sin contestar).*

**En contra, y dicho antes de correr:**
- Blitz, Baltussen y van Vliet (2020) ponen las caídas fuertes del momentum en el lado corto, que
  este libro no tiene: si el riesgo del libro es beta de mercado, recortar colas no lo reduce.
- La nota de Bartram et al. (2021), citando a Hsu et al., pone el apalancamiento y la estabilidad
  de utilidades entre las fuentes menos confiables de la prima de calidad, y Blitz et al. (2020)
  dan a la pierna larga de rentabilidad el Sharpe más bajo de los cinco factores (0.31, Table 1).
  `RESULTS.md`, analyzer sección 4, da a `r_z_apalancamiento` y `r_z_variabilidad` IC negativos a
  6 meses en la población con puntaje (−0.007 y −0.002). Mover peso relativo hacia Quality no es
  obviamente bueno.
- **Ya se conocen los resultados del Experimento 1:** `quality_solo` (Sharpe 0.537) le ganó a
  `quality_momentum` (0.507) en la ventana completa (`JOURNAL_1.md`, 2026-10-12). Esta idea se
  escribió después de verlo; queda contado en el conteo de pruebas.

### The claim this moves

**Claim 2, la combinación, para esta construcción.** Si el libro cumple los criterios de éxito, el
claim 2 pasa a **confirmed as a book** para el puntaje compuesto con Momentum acotado. Si no los
cumple, este experimento no lo confirma; el estado del claim 2 para el libro sin acotar lo decide
el Experimento 1, con su propia regla de estado, en `FINDINGS_1.md`.

### Rules

- **Selection:** la población con puntaje del Experimento 1 (`universo_elegible`, `puntajes_z`). En
  `puntajes_z`, los z de `r_ra_12_1` y `r_ra_6_1` usan `percentil = 0.05` en lugar de `0.0`, sobre
  la misma población `completos` y dentro de cada fecha, sin sector. Nada más cambia en esa función.
  La columna nueva es `r_puntaje_quality_momentum_acotado`; `r_puntaje_quality_momentum`,
  `r_puntaje_quality` y `r_puntaje_momentum` del Experimento 1 no se tocan.
- **Pesos de las señales:** los pesos HRP del control en cada fecha
  (`Data/Refinery/pesos_senales.parquet`, columna `r_puntaje_quality_momentum|…`), aplicados a los z
  acotados con `puntaje_compuesto`. **No se recalcula el HRP:** recalcularlo cambia los pesos
  (Quality pasa de 0.59 a 0.83 el 2025-11-28) y mezclaría un segundo canal con el de las colas.
  Se compran las 20 de mayor puntaje, sin buffer.
- **Sizing:** peso igual, como `quality_momentum`.
- **Cash:** 2 % de reserva y la tasa del Experimento 1 (`Experiments/backtest_engine.py`).
- **Costs, inside the engine:** 0.005 USD por acción sobre el precio sin ajustar y 5 pb de
  deslizamiento. No modela capacidad, impacto de mercado ni impuestos.
- **Delistings and gaps:** el motor vende al último precio; un hueco dentro de una serie se
  excluye por nombre.
- **Timing:** fin de mayo y de noviembre, fundamentales al cierre del mes anterior. Sin banda.
- **Lag:** decisión al cierre del último día hábil; operación al VWAP del siguiente día hábil.
- **Control:** `quality_momentum` del Experimento 1: mismos pesos de señales, universo, tamaño,
  fechas y costos; solo cambia el acotado 5–95 de los dos z de Momentum.
- **Screens deliberately absent:** ningún filtro de sector, volatilidad o régimen; cada uno sería
  otra palanca.

### What this experiment should show

"Parte de Quality" se define como Σ w·z de las tres señales de Quality de las 20 elegidas, entre
Σ del puntaje de esas 20, con los pesos fijos del control.

| # | Prediction | Where it comes from | What would falsify it |
| --- | --- | --- | --- |
| 1 | El efecto es chico: en promedio cambian 4 acciones o menos de las 20 por fecha | lectura de la regla del 2025-11-28 (`JOURNAL_4.md`, 2026-11-13): cambian 2 | el promedio de las 45 fechas pasa de 4 |
| 2 | La parte de Quality sube en promedio frente al control, sin pasar de 50 % | lectura del 2025-11-28: 24.1 % → 28.1 %; el acotado solo toca colas | el promedio no sube, o pasa de 50 % |
| 3 | Baja la coincidencia con el top 20 de `r_puntaje_momentum` (sin acotar) | lectura del 2025-11-28: 15 → 13 | el promedio no baja |
| L1 | **Lead:** la rotación baja frente al control | sin medición; medir en el analyzer antes | — |
| L2 | **Lead:** el IC a 6 meses del puntaje acotado frente a 0.0037 del control | `RESULTS.md` sección 4 mide solo el control; correr la sección 4 con la columna nueva | — |

Observado sin predicción: CAGR, Sharpe, Sortino, caída máxima y rotación.

### Success criteria

1. Sharpe del motor, neto, **al menos 0.05 mayor** que el de `quality_momentum`, y mayor que el de
   `quality_solo`, `momentum_solo` y `mercado`, en la ventana completa 2004-06-01 a 2026-08-14 **y**
   en cada mitad, definidas como en el Experimento 1: de la operación de 2004-06 a la de mayo de
   2015, y de ahí al fin, cada una como corrida propia del motor. El Sortino se reporta al lado. La medida es el Sharpe y no el IR, porque el IR del
   motor no sirve (redondea el benchmark, `JOURNAL_1.md`, 2026-10-12).
2. Se reproduce desde una copia con las carpetas de datos vacías, con cada Verify pasando.
3. Opera dos veces al año.
4. Cada predicción se evalúa en `FINDINGS_4.md`, también las que fallen.

La corrida hasta 2025-12-31 se reporta como sensibilidad por los precios sin verificar de MU y WDC;
no decide.

**Conteo de pruebas:** este libro es 1 prueba más (una sola variante; las mitades y la corrida hasta
2025 son ventanas, no variantes). Antes: los libros del Experimento 1, 26 del Experimento 2 y la
mirada a los resultados del Experimento 1 antes de escribir esta idea.

### What would falsify it

**El Sharpe del motor no supera al de `quality_momentum` por 0.05 o más en la ventana completa y en
las dos mitades.** Es el interruptor de apagado; el dueño lo confirmó el 2026-11-13. No pueden
rescatarlo: el percentil (5–95), el límite de ±3, recalcular el HRP, estandarizar Momentum por
sector, el número de acciones, la forma de pesar, las fechas o los cortes de las mitades.

### Key risks

- **Look-ahead con nombre:** Quality sigue estandarizado dentro de `current_sector`, el sector de
  hoy, y las clases secundarias se excluyen con la categoría de hoy. Este experimento no lo cambia
  ni lo agrava (los pesos son los del control), pero el libro sigue seleccionando sobre ello.
- **Efecto pequeño:** si cambian 2 acciones por fecha, la diferencia de Sharpe puede quedar en el
  ruido; por eso el margen de 0.05 y las dos mitades.
- **Concentración:** 12 de las 20 elegidas el 2025-11-28 son de tecnología (13 en el control).
- **MU y WDC:** el acotado saca a WDC el 2025-12-01 y deja a MU; sus precios de 2026 no están
  verificados.
- **La señal puede no ser lo que gana:** eso lo decide el paso 6.

### Open questions this experiment deliberately does not answer

| # | Question | Why it is not answered here |
| --- | --- | --- |
| 1 | ¿Qué pasa si además se recalcula el HRP sobre los z acotados? | segundo canal; otro experimento con este como control |
| 2 | ¿Estandarizar Momentum por sector? | segundo cambio, y trae el look-ahead de `current_sector` |
| 3 | ¿Otra forma de pesar las 20? | es tamaño, no selección |
| 4 | ¿Escalar Momentum por su volatilidad? | sin nota en la biblioteca |
