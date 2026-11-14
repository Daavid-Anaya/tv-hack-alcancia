# Results

> **Executive summary of everything this repository has measured.**
>
> Experiment sections are compiled from the `FINDINGS_N.md` files and cite each one. **When a number
> changes, change it in `FINDINGS_N.md` first**, then update this file — a summary that leads its
> sources is how two numbers for the same book start to circulate.
>
> **One exception:** findings from step 3, `Data/analyzer.ipynb`, go straight into *Before any
> experiment* below: notebook outputs are stripped before committing, so a measurement that lives
> only in a cell output does not survive the commit.
>
> Every performance figure comes from the **KaxaNuk Backtest Engine**. There is no second backtest
> in this repository, by design.
>
> Every table below except *Known limitations* is empty by design: the shape is fixed, the numbers
> arrive from the pipeline.
> Delete this blockquote when the first one reports.

## The project in three sentences

Does the benchmark book work, with its headline numbers. What attribution says about where the
return comes from. Which lever earned its place after the benchmark, and which was rejected.

---

## Before any experiment: what the data already says

Hallazgos del paso 3, `Data/analyzer.ipynb`, medidos sobre la Refinery del 2026-10-12 (versión
0.12.0, commit 07cc9fd): 45 fechas de decisión con puntaje, de 2004-05-31 a 2026-05-29, y la base
hasta 2026-08-14. Ninguna cifra de aquí es de desempeño de un libro: esas salen solo del motor.

**Sección 1: qué aportó cada etapa, y los diagnósticos D1 a D6**

| Medida | Valor | Umbral |
| --- | ---: | --- |
| acciones vivas por fecha, mediana | 3,242 | — |
| elegibles por fecha, mediana (rango) | 447 (277–564) | — |
| con los cinco descriptores, mediana (rango) | 392 (231–466) | — |
| D1: filas de estado financiero antes de su publicación | 0 | 0 |
| D1: rezago mediano de cierre a publicación, en días | 40.5 | 35–50 |
| D2: trimestres con dos versiones o más | 0.2 % | 5–15 %. Fuera de rango: casi siempre hay una sola versión, y no se sabe si es la original |
| D3: bajas que caen más de 30 % en su último mes | 12.0 % | cola izquierda gruesa |
| D4: cobertura de la ventana 12-1 entre las vivas | 95.6 % | más de 97 % con historia suficiente. Se mide sobre todas las vivas, incluidas las que no tienen historia |
| D5: saltos con forma de split sin ajustar | 2,906 | cercano a 0 |
| D5: saltos en el día de un split | 285 | 0 |
| D5: días anulados por error de la base | 3,429 | se anula el día, no la acción |
| D6: acciones con más de un sector en el tiempo | 0 % | 0 % quiere decir que el sector es el de hoy: look-ahead con nombre |
| archivos con error | 0 | 0 |

**Sección 2: qué diversificación hay de verdad**

| Medida | Media | Mediana | Rango |
| --- | ---: | ---: | --- |
| Spearman entre el z medio de Quality y el de Momentum, por fecha | 0.019 | −0.003 | −0.147 a 0.184 |
| peso de Quality en el puntaje combinado (HRP) | 0.658 | 0.684 | 0.563 a 0.772 |

**Sección 3: los z son lo que dicen ser.** La media de los z de Momentum por fecha tiene un valor
absoluto máximo de 0.0115. La de Quality, por fecha y sector, es cercana a 0.

**Sección 4: coeficiente de información.** Es la correlación de Spearman, dentro de cada fecha,
entre la señal y el retorno total desde el cierre del día de operación, promediada sobre las fechas.
Cada señal está orientada para que el signo esperado sea positivo. Los horizontes (1, 3, 6 y 12
meses) y las poblaciones se fijaron antes de medir. A 6 meses las ventanas no se traslapan; a 12,
dos ventanas seguidas comparten 6 meses.

IC medio por horizonte en la **población con puntaje**, de la que elige la regla:

| Señal | 1 mes | 3 meses | 6 meses | 12 meses |
| --- | ---: | ---: | ---: | ---: |
| `r_z_roe` | 0.0065 | 0.0054 | 0.0181 | 0.0264 |
| `r_z_apalancamiento` | −0.0245 | −0.0085 | −0.0072 | −0.0092 |
| `r_z_variabilidad` | −0.0035 | −0.0045 | −0.0022 | −0.0063 |
| `r_z_ra_12_1` | 0.0124 | 0.0046 | −0.0027 | 0.0042 |
| `r_z_ra_6_1` | 0.0286 | 0.0107 | 0.0103 | −0.0137 |
| `r_puntaje_quality_momentum` | −0.0007 | 0.0010 | 0.0037 | 0.0039 |
| `r_puntaje_quality` | −0.0135 | −0.0051 | 0.0036 | 0.0040 |
| `r_puntaje_momentum` | 0.0211 | 0.0094 | 0.0045 | −0.0041 |

IC medio por horizonte en **todas las acciones vivas**, con los descriptores crudos orientados. Es
contexto: más fechas, algunas antes de 2004, sin sector, e incluye micro caps y precios bajo 5 USD:

| Descriptor | 1 mes | 3 meses | 6 meses | 12 meses |
| --- | ---: | ---: | ---: | ---: |
| `r_roe` | 0.0271 | 0.0348 | 0.0694 | 0.0906 |
| `r_apalancamiento` (menos es mejor) | −0.0037 | −0.0179 | −0.0245 | −0.0326 |
| `r_variabilidad_utilidades` (menos es mejor) | −0.0042 | 0.0052 | 0.0185 | 0.0278 |
| `r_ra_12_1` | 0.0230 | 0.0391 | 0.0435 | 0.0509 |
| `r_ra_6_1` | 0.0165 | 0.0243 | 0.0354 | 0.0384 |

Las 52 filas, con desviación, cociente, fracción de fechas con el signo esperado y número de
fechas, están en `Data/Analyzer/information_coefficient.csv`, que git ignora y el analyzer regenera.
Las de 6 meses se copian completas abajo.

A 6 meses, el horizonte del libro. Son 44 fechas en la población con puntaje; en todas las vivas,
54 para ROE y apalancamiento, 51 para momentum y 45 para variabilidad:

| Población | Señal | IC medio | Desviación | IC / desviación | Fechas con signo esperado |
| --- | --- | ---: | ---: | ---: | ---: |
| con puntaje | `r_z_roe` | 0.018 | 0.076 | 0.239 | 54.5 % |
| con puntaje | `r_z_apalancamiento` | −0.007 | 0.074 | −0.098 | 45.5 % |
| con puntaje | `r_z_variabilidad` | −0.002 | 0.099 | −0.022 | 47.7 % |
| con puntaje | `r_z_ra_12_1` | −0.003 | 0.168 | −0.016 | 56.8 % |
| con puntaje | `r_z_ra_6_1` | 0.010 | 0.148 | 0.069 | 61.4 % |
| con puntaje | `r_puntaje_quality_momentum` | 0.004 | 0.140 | 0.027 | 56.8 % |
| con puntaje | `r_puntaje_quality` | 0.004 | 0.100 | 0.036 | 50.0 % |
| con puntaje | `r_puntaje_momentum` | 0.005 | 0.162 | 0.028 | 61.4 % |
| todas las vivas | `r_roe` | 0.069 | 0.114 | 0.610 | 68.5 % |
| todas las vivas | `r_apalancamiento` (menos es mejor) | −0.024 | 0.098 | −0.249 | 42.6 % |
| todas las vivas | `r_variabilidad_utilidades` (menos es mejor) | 0.018 | 0.095 | 0.195 | 48.9 % |
| todas las vivas | `r_ra_12_1` | 0.044 | 0.114 | 0.382 | 68.6 % |
| todas las vivas | `r_ra_6_1` | 0.035 | 0.084 | 0.424 | 68.6 % |

**Sección 4.1, a 6 meses, en la población con puntaje:**

| Señal | IC, primera mitad (22 fechas) | IC, desde mayo de 2015 (22 fechas) |
| --- | ---: | ---: |
| `r_puntaje_quality_momentum` | 0.0005 | 0.0069 |
| `r_puntaje_quality` | −0.0060 | 0.0132 |
| `r_puntaje_momentum` | 0.0037 | 0.0053 |

- La correlación en el tiempo entre el IC de Quality y el de Momentum es **0.272**, sobre 44
  fechas.
- El IC del combinado supera al de Quality en 56.8 % de las fechas y al de Momentum en 45.5 %. Le
  gana a los dos a la vez solo en 11.4 %.

**Lo que dice.** Dentro de la población de la que elige la regla, los tres puntajes casi no ordenan
los retornos de los 6 meses siguientes. Su IC está entre 0.004 y 0.005, apenas 0.03 de su propia
desviación entre fechas, y el signo esperado sale en la mitad de las fechas o poco más.

Sobre todas las acciones vivas, las mismas señales sí ordenan: ROE 0.069 y momentum 0.035–0.044.
Esta sección no separa si la diferencia viene del tamaño, de las fechas o de la construcción.

El momentum 6-1 ordena a un mes (0.029) y se apaga a los 6, como anticipaba su persistencia de
0.009 (sección 5). Los aciertos de Quality y de Momentum no caen en fechas distintas: su IC se
mueve junto (0.272).

**Lo que no dice.** Si un libro de 20 acciones gana dinero. El IC mide el orden de toda la
población; el libro solo compra la punta.

**Sección 4.2: dentro de la punta.** Medida el 2026-10-15 sobre la misma Refinery. La punta son
las 20 acciones de mayor `r_puntaje_quality_momentum` en cada fecha, las que compra la regla del
Experimento 1, que no tiene buffer. Es el Spearman, dentro de esas 20 y por fecha, entre cada
columna y el retorno futuro, promediado. Una fecha cuenta solo si las 20 tienen retorno. Lo que se
esperaba, escrito antes de medir: un orden cercano a cero para el puntaje, y ninguna expectativa con
fuente para el volumen.

| Columna | 1 mes | 3 meses | 6 meses | 12 meses |
| --- | ---: | ---: | ---: | ---: |
| `r_puntaje_quality_momentum` | −0.004 | −0.063 | −0.068 | −0.068 |
| `volumen_63d` | 0.111 | 0.053 | 0.054 | 0.063 |

A 6 meses, con 43 fechas:

| Columna | IC medio | Desviación | IC / desviación | Fechas positivas | Primera mitad | Desde mayo de 2015 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `r_puntaje_quality_momentum` | −0.068 | 0.240 | −0.283 | 39.5 % | −0.073 | −0.063 |
| `volumen_63d` | 0.054 | 0.205 | 0.264 | 58.1 % | 0.011 | 0.095 |

- **Por grupos de 5, a 6 meses.** El retorno medio, del grupo de mayor puntaje al de menor, es
  7.07 %, 6.51 %, 7.33 % y 8.89 %. El primero menos el último promedia −1.82 % (mediana −2.42 %), y
  es positivo en 48.8 % de las fechas.
- **Volumen y tamaño.** Dentro de la punta, el Spearman entre `volumen_63d` y la capitalización
  promedia 0.827 (de 0.519 a 0.953): pesar por volumen es casi pesar por tamaño.

**Lo que dice.** Dentro de la punta, el puntaje no ordena a favor: a 3, 6 y 12 meses las de mayor
puntaje rindieron un poco menos, en las dos mitades. Con 20 pares por fecha cada correlación es
ruidosa, y el cociente de −0.28 en 43 fechas no llega a ser concluyente. El volumen ordena un poco a
favor, sobre todo a un mes (0.111, positivo en 72.7 % de las fechas), y a 6 meses casi solo desde
2015.

**Lo que no dice.** Cuánto rinde un libro pesado así, neto de costos. Eso es del motor.

**Sección 5: persistencia y rotación**

| Señal | Persistencia media entre rebalanceos (Spearman) |
| --- | ---: |
| `r_z_roe` | 0.840 |
| `r_z_apalancamiento` | 0.939 |
| `r_z_variabilidad` | 0.911 |
| `r_z_ra_12_1` | 0.422 |
| `r_z_ra_6_1` | 0.009 |

| Puntaje | Fracción del top 20 que cambia por rebalanceo |
| --- | ---: |
| `r_puntaje_quality` | 0.364 |
| `r_puntaje_quality_momentum` | 0.727 |
| `r_puntaje_momentum` | 0.835 |

**Las caídas dentro del semestre: ¿siguen o se revierten?** (`Data/medir_caidas.py`, 2026-11-13).
Medido antes de cualquier blueprint de stop loss, sobre las 899 posiciones del libro
`quality_momentum` del Experimento 1 en 45 semestres. Una posición se "dispara" el primer cierre en
que cae el umbral desde su entrada; la venta sería al VWAP del día siguiente, y se mide lo que la
acción hizo de ahí al siguiente rebalanceo. Derivado del valor ajustado, bruto de costos; no es
desempeño de un libro. El mercado es el índice KN US Equity Core (antes se leía contra `mercado`;
las cifras cambiaron en la décima).

| Umbral | Disparos | Después del disparo, media | Positivas después | Exceso sobre KN Core después | Efecto del stop por posición del libro |
| --- | ---: | ---: | ---: | ---: | ---: |
| −10 % | 414 | +6.6 % | 65.5 % | +1.8 % | −2.7 pp |
| −15 % | 259 | +3.8 % | 59.1 % | −0.2 % | −0.9 pp |
| −20 % | 174 | +2.3 % | 55.2 % | +0.3 % | −0.4 pp |
| −25 % | 127 | +3.6 % | 56.7 % | +1.9 % | −0.4 pp |
| −30 % | 84 | +1.4 % | 53.6 % | +1.6 % | −0.1 pp |
| 1 desviación del semestre | 184 | +3.6 % | 60.3 % | +0.7 % | −0.7 pp |
| 1.5 desviaciones | 73 | +1.1 % | 60.3 % | +1.1 % | −0.1 pp |
| 2 desviaciones | 34 | +6.3 % | 50.0 % | +6.2 % | −0.2 pp |

- **En toda la curva, la acción que cae sigue en promedio subiendo**, y su exceso sobre el mercado
  después del disparo es cercano a cero: no hay continuación propia de la acción que un stop pueda
  cobrar. Ningún umbral tiene efecto positivo en la ventana completa.
- **El signo cambia entre mitades.** Antes de 2015, de −15 % para abajo las acciones disparadas
  siguieron cayendo (efecto del stop de +0.1 a +0.4 pp por posición); desde 2015 se recuperaron
  (−0.2 a −1.8 pp). Una regla que cambia de signo entre mitades no es una propiedad estable.
- **Es peor en las caídas de todo el mercado.** Cuando el mercado ya había caído 10 % al disparo,
  las acciones disparadas con umbral fijo suben después 2 % a 15 % en promedio: el stop vende en el
  fondo.
- **El libro entero** cayó 10 % dentro del semestre en 13 de 45 semestres. Siguió cayendo en 3
  (2008-06, −50 % más; 2021-12, −12 %; 2022-12, −2 %) y se recuperó en los otros 10. Lo que un
  stop del libro ahorraría depende casi todo de 2008, un solo evento.

**Lo que permite y lo que prohíbe a un blueprint:** no hay base para predecir que un stop loss por
acción mejore el libro; la medición predice lo contrario. Un stop del libro entero descansa en un
evento; es una pregunta de régimen de mercado, no de selección.

**Dos señales de salida más: la bandera de volatilidad bajista y el golden cross**
(`Data/medir_banderas.py`, 2026-11-13). Las mismas 899 posiciones y la misma lectura que la tabla
anterior: disparo al cierre, venta al VWAP del día siguiente, y lo que la acción hizo hasta el
siguiente rebalanceo. La bandera exige a la vez una volatilidad de rango de 10 días con z robusto
≥ k, un Sortino de 10 días negativo y un rendimiento de 5 días con z robusto ≤ −k, los z dentro de
la población con puntaje del semestre. El golden cross es la media de 50 días del cierre ajustado
cruzando por debajo de la de 200 (evento), o estando debajo (estado).

| Señal | Disparos | Días desde la entrada, mediana | Después del disparo, media | Exceso sobre KN Core después | Efecto por posición del libro | 1.ª mitad | 2.ª mitad |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bandera, k = 1.5 | 411 | 27 | +7.3 % | +3.2 % | −3.3 pp | −0.8 pp | −2.5 pp |
| bandera, k = 2.0 | 304 | 36 | +9.0 % | +4.7 % | −3.1 pp | −1.0 pp | −2.1 pp |
| bandera, k = 2.5 | 214 | 34 | +7.2 % | +3.1 % | −1.8 pp | −0.7 pp | −1.1 pp |
| golden cross, evento | 318 | 73 | +2.6 % | −0.4 % | −1.0 pp | −0.2 pp | −0.8 pp |
| golden cross, estado | 341 | 69 | +3.1 % | −0.4 % | −1.2 pp | −0.3 pp | −1.0 pp |

- **La bandera vende justo antes del rebote.** Las acciones marcadas le ganan al mercado después
  (+3.1 % a +4.7 %), en toda la curva y en las dos mitades: es la reversión de corto plazo que
  `OBJECTIVE.md` advierte con Paleologo. Casi nunca se dispara con el mercado cayendo (9 de 304
  con k = 2.0): el z relativo hace lo que promete, y aun así pierde.
- **El golden cross por acción llega tarde y no aporta:** después del cruce la acción rinde lo que
  el mercado, y vender le cuesta al libro cerca de 1 pp por semestre, en las dos mitades. Solo 25
  posiciones se compraron con la media de 50 ya debajo.
- **El golden cross del mercado** (índice KN US Equity Core): cruzó hacia abajo dentro de 11
  semestres, y en 10 el libro subió después de la venta (2020-03-31: +28.7 % hasta el rebalanceo);
  solo en 2021-12 la venta ahorró (−6.1 %). Nueve semestres empezaron con el mercado ya debajo: el
  libro rindió −1.1 % en promedio y +7.3 % de mediana; compuestos, esos nueve semestres dejan ×0.67,
  y sin 2008-06 (−56.4 %) dejan ×1.53. Lo que un filtro de mercado ahorraría es casi todo 2008.

**Lo que permite y lo que prohíbe a un blueprint:** ninguna de las dos salidas por acción tiene una
medición que la apoye; las dos predicen que el libro pierde. Un filtro de mercado descansa en un
solo evento.

---

## The experiments

Each experiment ranks its variants over **one window shared by all of them**, and those windows can
differ between experiments.

> **Compare a winner's Sharpe with its own experiment's control.** Windows can differ between
> experiments, so a winner is comparable to its own control row, not to another experiment's
> headline; `vs control` is the column to compare across experiments.

| Exp | Book | CAGR | Sharpe | Max DD | Control Sharpe | vs control | Status | Findings |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **1** | las 20 de mayor puntaje Quality + Momentum, peso igual | 11.78 % | 0.507 | −63.96 % | — | — | **the benchmark**; reglas congeladas el 2026-11-13; kill switch sin evaluar (IR del motor inválido) | [`FINDINGS_1.md`](Experiments/Experiment_1/FINDINGS_1.md) |
| **2** | las mismas 20, pesadas por volumen sin tope | 16.39 % | 0.568 | −67.57 % | 0.507 | +0.061 | **sin éxito**: no supera el 0.599 de `mercado`; antes de 2015 empata con el control (+0.002) | [`FINDINGS_2.md`](Experiments/Experiment_2/FINDINGS_2.md) |
| **3** | las mismas 20, máxima diversificación (exploración de los métodos del Lab, sin blueprint) | 13.03 % | 0.643 | −54.69 % | 0.507 | +0.136 | **observación**: mejor Sortino de los 14 métodos (0.869), sin corrida hasta 2025 | [`FINDINGS_3.md`](Experiments/Experiment_3/FINDINGS_3.md) |
| **4** | Momentum acotado 5–95 como Quality, pesos HRP del control | 10.10 % | 0.449 | −60.21 % | 0.507 | −0.058 | **falsificado**: debajo del control en las cuatro ventanas; se abandona | [`FINDINGS_4.md`](Experiments/Experiment_4/FINDINGS_4.md) |
| **5** | las mismas 20, con el golden cross de cada acción como stop (exploración, sin blueprint) | 10.87 % | 0.585 | −39.25 % | 0.507 | +0.078 | **observación**: +0.048 del momento de la venta en la completa, pero +0.171 en la 1.ª mitad y −0.085 en la 2.ª, frente al mismo libro con 16 % de efectivo fijo; casi todo 2008. Sobre máxima diversificación (0.659 contra 0.643), el contraste con el mismo efectivo da 0.662: la salida no suma. Sobre volumen a 63 días, 0.657 contra 0.590 sin stop y 0.603 con el mismo efectivo; el momento de la venta, −0.097 en la 2.ª mitad | [`JOURNAL_5.md`](Experiments/Experiment_5/JOURNAL_5.md) |

La fila del Experimento 2 es su mejor variante de cuatro, en la ventana completa, de 2004-06-01 a
2026-08-14; las cifras son del motor. El escalonado, la otra idea, pierde contra el control en todas
las ventanas (−0.084 de Sharpe en la completa).

### Against the world

The same book measured against every benchmark it reports against, over one stated window.

**Does it reproduce?** Re-run from a wiped working copy and state the drift. Curator output rebases
every dividend-adjusted column on a re-pull, so a Sharpe moving in the third decimal is that effect,
not a strategy change.

**Experimento 2 contra SPY, MTUM y QUAL** ([`FINDINGS_2.md`](Experiments/Experiment_2/FINDINGS_2.md)).
Son referencias externas, agregadas después de ver los resultados y **sesgadas**; no deciden ningún
estado. Las cifras son del motor, de 2004-06-01 a 2026-08-14:

| Libro | CAGR | Sharpe | Sortino | Caída máxima |
| --- | ---: | ---: | ---: | ---: |
| `volumen_sin_tope` | 16.39 % | 0.568 | 0.764 | −67.57 % |
| `control` | 11.78 % | 0.507 | 0.679 | −63.96 % |
| SPY | 10.52 % | 0.574 | 0.785 | −54.31 % |
| `mercado` | 11.10 % | 0.599 | 0.815 | −52.85 % |

MTUM y QUAL existen desde 2013. Desde el 2013-12-02 hasta el 2025-12-31, y según el valor diario
del motor, `volumen_sin_tope` multiplicó su valor por 8.91, MTUM por 4.82, SPY por 4.53, QUAL por
4.23 y el control por 4.10.

### The trial count

**How many variants were ranked, in each experiment, plus any excluded run.** Published because a
reader cannot discount a best-of-N result without knowing N.

| Exp | Variantes rankeadas | Corridas excluidas | Sharpe deflactado |
| --- | ---: | --- | --- |
| 1 | 1 libro declarado y 5 controles, en tres ventanas: 32 corridas | ninguna | no calculado |
| 2 | 26: escalonado, volumen con tope de 10 %, volumen sin tope y raíz del volumen, más 22 exploraciones fuera del blueprint (los trece métodos distintos de asignación del KaxaNuk Lab, completos y registrados como Experimento 3; raíz del volumen entre 1 % y 20 %; logaritmo del volumen en dólares, miles y millones; volumen con tope de 20 %; escalonado con máximo de 20 % por grupos y por lugar; volumen entre 1 % y 20 %, semestral y con reajuste a 63 días) | ninguna; las primeras corridas del tope de 20 % y del escalonado por lugar se repitieron sin leerse (`JOURNAL_2.md`) | no calculado |
| 4 | 1 variante, en cuatro ventanas (completa, dos mitades y hasta 2025) | ninguna | no calculado |
| 5 | 3 variantes del golden cross como stop (peso igual, máxima diversificación y volumen a 63 días) y sus contrastes con el mismo efectivo; 2 del stop de 20 % con recompra a 63 días (peso igual y máxima diversificación) y sus contrastes; y el barrido de ese stop, 15 / 20 / 25 % por 21 / 63 / 126 días, sobre máxima diversificación y volumen a 63 días (17 variantes nuevas, 68 corridas, leído como curva en `JOURNAL_5.md`); y 4 de recompra dentro del periodo, 20 % con 10 y 42 días en volumen y 42 y 84 en máxima diversificación (16 corridas). Todo en cuatro ventanas; exploración elegida después de ver la medición | la primera corrida del stop (ver *Excluded runs*) | no calculado |
| exploración | mezclas fijas Quality/Momentum 70/30, 50/50 y 30/70 y su control (`Experiments/Exploracion_mezcla_factores/`), en cuatro ventanas: la 50/50 empata con el control en la completa (0.506 contra 0.507) y ninguna le gana en la primera mitad ni hasta 2025 | ninguna | no calculado |
| exploración | Quality solo y Momentum solo pesados por volumen 1–20 % con reajuste a 63 días y por máxima diversificación, sin stop y con el stop elegido (`Experiments/Exploracion_factores_solos/`), 8 variantes en cuatro ventanas: con el mismo método, la combinación le gana a cada factor solo en Sharpe salvo en la primera mitad por volumen, donde Momentum solo va adelante (derivado) | ninguna | no calculado |

---

## What stands — reuse, do not rebuild

A result, a module or a method later work should start from rather than re-derive. One line each,
with its number.

## What is closed — do not re-propose without a new argument

Each rejected idea, with the number that rejected it. A negative result costs real work and stops
the next person repeating it; this list is where that value is stored.

### The uncomfortable one

The finding that qualifies the idea itself rather than a lever — the claim in `OBJECTIVE.md` that
turned out weaker than stated. Every honest project has one; write it here rather than letting it
sit in a findings file.

## Open leads, ranked

The single highest-value run outstanding, and what it would settle. Then the next.

## Excluded runs

Variants removed from the tables above rather than reported with a caveat. **A metric computed over
a truncated or rejected run does not belong in the same column as a complete one**, and excluding by
name with a reason is how that stays honest.

| Variant | Why |
| --- | --- |
| `quality_momentum_golden_cross`, primera corrida (Exp. 5) | en cada fecha de salida el motor ajustó también las otras acciones, 2.3 % del valor del libro por fecha en mediana: sus pesos se calcularon al cierre anterior y el motor opera al VWAP del día. Se vio en las órdenes del motor; los pesos se calculan ahora al VWAP del día de la venta y los ajustes bajaron a 0.006 % (`JOURNAL_5.md`) |

## Known limitations

| # | Limitation | Effect |
| --- | --- | --- |
| 1 | **Nothing is out of sample.** No experiment has reached step 7 | Every number here is in-sample, and in-sample selection is what the deflation literature warns about |
| 2 | **No experiment has a control arm** differing in exactly one thing | Which lever earned a margin is inferred from per-lever rows, not measured |
| 3 | Classification buckets use today's labels, not point-in-time | Anything reclassified mid-window is misattributed before its move — the `current_*` prefix marks exactly this |
| 4 | Delisting exits use one day of hindsight | A position is sold on the last day it still has a fill price, knowable only the day after |
| 5 | Curator output is not reproducible across download dates | Dividend adjustment is computed from the present, so a re-pull rebases every adjusted column |
| 6 | The Deflated Sharpe Ratio has never been computed | The one number that would say whether a winner survives its own trial count |

> **Under the bar in [`AGENTS.md`](AGENTS.md), most numbers above are a reason to run an experiment
> rather than a result.**
