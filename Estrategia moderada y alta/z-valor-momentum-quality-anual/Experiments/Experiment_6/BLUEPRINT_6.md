# Blueprint — Experiment 6

---

## Experiment 6 — fuera del mercado bajo su media

**Written 2026-11-14, before any rule was coded.** Drafted with KaxaNuk-Researcher 1.34.0, commit ba7cd2f.

**Lo que ya se vio y lo que no.** Ningún libro con esta regla se ha corrido. Lo que sí se vio: la
medición del cruce del mercado (`RESULTS.md`, *Before any experiment*, `Data/medir_banderas.py`),
hecha sobre el libro a peso igual del Experimento 1, y el libro de máxima diversificación sin
filtro, que es el control. La consulta a los Experimentos 2, 3 y 5 (el archivo de pesos, el método
y el conteo de pruebas) se pide y se razona en la primera entrada de `JOURNAL_6.md`, guardada antes
de este archivo junto con la regla leída de vuelta y su consulta al índice. Nada aquí es fuera de
muestra.

### Thesis

*Escrita por el asistente; el dueño la firmó sin contestar las siete preguntas, que siguen abiertas.*
El libro de calidad y momentum es long-only y está casi siempre invertido, así que su peor pérdida
viene de las caídas del mercado entero: en la medición, nueve semestres empezaron con la media de
50 días de KN Core debajo de la de 200, y en uno solo, 2008-06, el libro a peso igual del
Experimento 1 rindió −56.4 %. La salida por acción no sirve contra eso: vende cada nombre por
separado, tarde y, desde 2015, justo antes del rebote. Un filtro del mercado entero apuesta a otra
cosa: que las caídas grandes del mercado son persistentes, y que el cruce de la media de 50 días por
debajo de la de 200 llega lo bastante temprano para salir antes de la mayor parte. **Esa
persistencia es la premisa, y no tiene todavía nota ni mecanismo escrito** (leads en *Key risks*).
Es un seguro que se paga cada vez que se sale y el libro sube después: en la medición, de 11
semestres con un cruce hacia abajo, en 10 el libro subió de la venta al rebalanceo. El experimento
es modesto a propósito: pregunta si un seguro contra un evento raro vale más de lo que cuesta.

### The claim this moves

**Claim 1, la señal combinada**, y sin moverlo a *confirmed*: el libro ya junta dos palancas que no
se han ganado su lugar bajo un blueprint (la máxima diversificación del Experimento 3, una
observación, y este filtro). Si las predicciones y el criterio de éxito se cumplen, el filtro se
gana su lugar frente al mismo libro sin él, y el claim 1 queda **untested** con una palanca de
riesgo medida; la máxima diversificación necesita su propio blueprint antes de que el claim cambie.
Si falla, el filtro se rechaza y se publica en *What is closed*; el claim 1 no cambia.

### Rules

- **Selection:** la de `quality_momentum` del Experimento 1, congelada: las 20 de mayor
  `r_puntaje_quality_momentum` entre las elegibles (`Data/Refinery/panel_puntajes.parquet`), en cada
  decisión semestral. La calidad se estandariza dentro de `current_sector`, una columna de hoy: la
  selección lleva esa mirada adelante, nombrada en *Key risks*.
- **Sizing:** máxima diversificación del KaxaNuk Portfolio Construction, el archivo de pesos
  `Experiments/Experiment_2/Portfolio/metodos_lab/max_diversification.csv` sin cambios.
- **El filtro:** el nivel de KN US Equity Core se construye con sus rendimientos diarios desde 1999
  (`Data/Curator/Benchmarks/KN_US_Equity_Core/KN_US_Equity_Core_Returns_Daily.csv`); su media
  simple de 50 días y la de 200 días, al cierre. **Fuera:** el primer cierre en que la de 50 queda
  debajo de la de 200, se vende el libro entero al VWAP del día hábil siguiente. **Dentro:** el
  primer cierre en que la de 50 vuelve a quedar arriba, se compra al VWAP del día siguiente el libro
  del rebalanceo vigente, con los pesos que ese rebalanceo fijó (reescalados entre las acciones que
  sigan cotizando), aunque falte mucho para el siguiente rebalanceo. **En un rebalanceo con el
  filtro fuera**, el libro no se compra; se compra cuando el filtro vuelve a estar dentro.
- **Por qué 50 y 200:** son la convención del cruce, la que usó la medición, fijada antes de
  cualquier libro con este filtro. Su frecuencia, de la consulta al índice guardada en la entrada
  de la regla leída de vuelta de `JOURNAL_6.md`: 11 cruces hacia abajo desde 2004, uno cada dos
  años. No se barren; otra ventana es otro experimento.
- **Cash:** lo que el filtro deja fuera más la reserva de 2 % es efectivo, sin interés configurado
  en el motor, como en los Experimentos 1 a 5. El Sharpe del motor es con tasa 0.
- **Costs, inside the engine:** 0.005 USD por acción sobre el precio sin ajustar, deslizamiento de
  5 pb, reserva de 2 %. **Fila de estrés registrada ahora:** el libro y su control con 15 pb de
  deslizamiento. El modelo no tiene impacto de mercado ni capacidad.
- **Delistings and gaps:** una posición cuyos precios terminan la vende el motor a su último
  precio. Una fecha de salida o entrada en que falta el precio de alguna posición se pasa al día
  hábil siguiente.
- **Timing:** rebalanceo semestral (decisión el último día hábil de mayo y de noviembre, operación
  al VWAP del día siguiente) y, entre rebalanceos, solo las salidas y entradas del filtro. Cada una
  es una fecha extra del archivo de pesos.
- **Lag:** el filtro se lee al cierre de *t* y se opera al VWAP de *t+1*.
- **Control:** el mismo libro de máxima diversificación, **sin el filtro**, en sus mismas fechas de
  rebalanceo. Difiere solo en el filtro. **Contraste de referencia, no control:** el mismo libro con
  el efectivo medio del filtro en toda la ventana, fijo en cada rebalanceo, para separar el momento
  de salir de tener menos exposición. **No es operable**: ese promedio solo se conoce al final de
  la ventana; es un contrafactual y se lee como tal.
- **Ventanas:** completa (2004-06-01 a 2026-08-14), dos mitades cortadas en la operación del
  2015-06-01, y hasta 2025-12-31. Benchmark del motor: `KN_CORE`.
- **Screens deliberately absent:** ningún stop por acción (otra palanca: mezclarlas impide saber cuál
  trabajó) y ninguna banda: el filtro es binario, todo dentro o todo fuera.

### What this experiment should show

| # | Prediction | Where it comes from | What would falsify it |
| --- | --- | --- | --- |
| 1 | En **más de la mitad** de los semestres con un cruce hacia abajo dentro del semestre, el libro sin filtro **sube** del día de la venta al rebalanceo: salir cuesta | `RESULTS.md`, *Before any experiment*, golden cross del mercado: en 10 de 11 de esos semestres el libro a peso igual subió de la venta al rebalanceo | el libro sin filtro sube en la mitad de esos semestres o menos, contado semestre por semestre, de la venta al rebalanceo |
| 2 | El libro con filtro le gana al control en Sharpe **en la primera mitad y no en la segunda** | la misma medición, como dirección: la única pérdida grande que el filtro evitaría en los semestres que empezaron debajo, 2008-06 (×0.67 con ella, ×1.53 sin ella, libro a peso igual), cae en la primera mitad. La medición no dice cómo se reparten los demás semestres entre las mitades | Sharpe con filtro ≤ control en la primera mitad, o > control en la segunda |
| L1 | Que comprar de vuelta en el cruce hacia arriba, a mitad del periodo, no recupere lo perdido en las falsas alarmas | **lead**: ninguna medición cubre la entrada; medir lo que hizo el libro del cruce hacia abajo al cruce hacia arriba, antes de predecirlo | — |

**Lo que se observa sin predecir:** el Sharpe, el Sortino y la caída máxima frente a KN Core y al
control; los días fuera; la rotación y los costos; la fila de estrés. Ninguna medición predice un
número de desempeño y este blueprint no lo hace.

### Success criteria

1. Le gana **al control (el libro sin filtro) y a KN Core**, en Sharpe y en Sortino, netos, en la
   ventana completa, en las dos mitades y hasta 2025 — el criterio P1 de `Paper_Trading/BITACORA.md`.
2. Reproducible desde una copia con las carpetas de datos vacías (S5); hasta que esa corrida exista,
   el experimento no puede declararse un éxito, solo *pasa en las cifras*.
3. Las predicciones evaluadas en `FINDINGS_6.md`, incluidas las que fallen.

**Conteo de pruebas.** Este experimento es una variante (el libro, el control, el contraste del
efectivo y la fila de estrés, en cuatro ventanas). La familia que eligió este libro: las 26
variantes del Experimento 2 (los 13 métodos del Lab incluidos), la del Experimento 4, las 3 de la
mezcla de factores y las 26 salidas del Experimento 5 (3 del golden cross, 2 del stop con recompra
a 63 días y 17 del barrido, en `RESULTS.md`; y las 4 de recompra dentro del periodo, registradas en
`JOURNAL_5.md` el 2026-11-14 y que pasan a `RESULTS.md` al terminar). N = 57 después de los libros
declarados del Experimento 1. La frecuencia del filtro ya se conoce y no es un criterio; los días
fuera y las salidas por año se publican. El Sharpe deflactado no se calcula.

### What would falsify it

**Kill switch, confirmado por el dueño el 2026-11-14:** si el libro con
filtro no le gana al mismo libro sin filtro en Sharpe **y** en Sortino **en las dos mitades**, el
filtro de régimen se abandona y no se ajusta. La tesis dice que el filtro paga en las caídas persistentes del mercado; la
predicción 2 dice que solo pasará en una mitad, y si eso pasa, la tesis no basta para un libro.

**Changes that may not rescue it:** las ventanas de las medias (50 y 200), la media exponencial en
lugar de la simple, una banda alrededor del cruce, la regla de entrada (esperar al rebalanceo, o
entrar parcial), el índice del filtro (otro distinto de KN Core), el libro (peso igual, volumen),
agregar un stop por acción, la fecha de corte de las mitades y el interés del efectivo. Cada uno es
un experimento nuevo y una prueba más.

### Key risks

- **Un solo evento.** La medición dice que lo que el filtro ahorra es casi todo 2008: sin 2008-06,
  los semestres con el mercado debajo dejan ×1.53. Un resultado de la ventana completa que dependa
  de un semestre se lee así.
- **Falsas alarmas.** En la medición, tras el cruce del 2020-03-31 el libro a peso igual subió
  +28.7 % hasta el rebalanceo. Cuánto cuesta entrar en el cruce hacia arriba no está medido (L1).
- **La medición es de otro libro.** Las cifras de la medición son del libro a peso igual del
  Experimento 1, brutas de costos; para este libro sirven como dirección, no como tamaño.
- **`current_sector` en la selección**: la calidad se estandariza con el sector de hoy; un periodo
  anterior a una reclasificación queda mal atribuido.
- **Supervivencia y datos sucios.** El universo conserva las deslistadas; los saltos de MU y WDC
  en 2026 siguen sin verificar, y la ventana hasta 2025 existe por eso.
- **La señal puede no ser lo que gana.** Estar fuera en 2008 es beta baja en el momento justo; la
  atribución (paso 6) tiene que separarlo de la selección.
- **Contra la idea:** la propia medición (en 10 de 11 semestres con cruce, salir costó). La nota
  `Bibliotheca/Papers/Bartram_2021_Navigating_the_factor_zoo_around_the_world.md` dice que el
  timing de factores es difícil de explotar después de costos (p. 36); trata de factores, no del
  mercado, y el dueño decide si pesa aquí. En `Bibliotheca/` no hay nota
  sobre filtros de tendencia ni sobre stops; Faber (2007), *A Quantitative Approach to Tactical
  Asset Allocation*, Kaminski & Lo (2014), *When do stop-loss rules stop losses?*, y Daniel &
  Moskowitz (2016), *Momentum Crashes*, son leads, y sus filas en `BIBLIOGRAPHY.md` las agrega el
  dueño.

### Open questions this experiment deliberately does not answer

| # | Question | Why it is not answered here |
| --- | --- | --- |
| 1 | ¿El filtro ayuda igual al libro a peso igual o al de volumen? | otro libro; sería otra variante |
| 2 | ¿Una entrada distinta (esperar al rebalanceo) cuesta menos en las falsas alarmas? | la entrada es una regla fijada aquí; cambiarla es otro experimento |
| 3 | ¿La máxima diversificación se gana su lugar frente a peso igual? | necesita su propio blueprint |
| 4 | ¿Se sostiene fuera de muestra? | solo el paper trading lo puede decir |
