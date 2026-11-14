# Preparacion para distribucion - 2026-11-14

Copia del proyecto sin datos de proveedores, carteras, credenciales, historial Git ni salidas. Rutas y correos personales sustituidos; notebooks sin salidas; universo solo con encabezado. No se recalcularon resultados.

# Changelog

Every notable change to this repository, newest first. The format is
`## X.Y.Z (YYYY-MM-DD)` with `### Added / Changed / Deprecated / Fixed / Removed`, and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) in its numbering.

## What a version number means here

This is a research repository, not a library, so there is no public API to version. What the team
depends on is **the results and the pipeline that produces them**, so that is what the number
tracks:

| Bump | Means | Triggered by |
| --- | --- | --- |
| **MAJOR** | **Published results are invalidated.** Anything quoted from an earlier version has to be re-derived before it can be repeated | Changing the universe, the date window, the backtest engine or its cost model, or the definition of an existing strategy. Removing a stage |
| **MINOR** | **New capability; existing results still stand** | A new experiment, signal, stage, diagnostic or document. Anything additive |
| **PATCH** | **Nothing about any result changes** | Bug fixes in tooling, documentation, repository hygiene, refactors that produce identical output |

Three conventions follow from reading it that way:

- **A result that changes is a MAJOR bump even if the code change was one line.** Severity is
  measured in what a reader has to throw away, not in the size of the diff.
- **Re-running the pipeline on refreshed data is not a version bump at all.** The strategy did not
  change; only the data did. Say so in the entry and leave the number alone.
- **While on `0.x`, a result-invalidating change bumps MINOR** — the standard pre-1.0 convention.

**1.0.0 is reserved** for the first strategy that reaches **paper trading** (step 7) with its
results reproduced from a clean clone. Until then the leading zero is doing real work: it says the
results are still moving.

## How to write an entry

One entry per change-set, newest at the top. Under the heading, **one sentence saying what a reader
has to do differently** — that is the part people actually read. Then the lists, each item written
for somebody who was not in the room:

- **Say what moved and why, not what file you touched.** "The regime model lives in the Refinery so
  a penalty sweep costs no download" is an entry; "updated custom_calculations.py" is a diff.
- **Name anything that invalidates a number**, and say which number.
- **A removal is a change-set too.** Deleting a stage that nobody could trace is worth an entry.

---

## 0.22.1 (2026-11-14)

### Added

- **`Experiments/Exploracion_factores_solos/RESULTADO.md`**: las 32 corridas de Quality solo y
  Momentum solo terminaron, todas válidas. Con el mismo método de pesos, la combinación le gana a
  cada factor solo en Sharpe, salvo en la primera mitad de los libros por volumen. Sus resúmenes
  en `Resultados/` y, los de las versiones con stop, en `Experiments/Experiment_5/Resultados/`.

### Changed

- **`RESULTS.md`**: la fila de esta exploración en el conteo de pruebas. Ningún número anterior
  cambió.

## 0.22.0 (2026-11-13)

### Added

- **Experimento 4, corrido y falsificado.** `puntaje_acotado` en `Data/Refinery/custom_calculations.py`
  (función nueva; las existentes no cambian), `Experiments/Experiment_4/experiment_4.ipynb` y
  `FINDINGS_4.md`. Momentum acotado 5–95 queda debajo del control en las cuatro ventanas (Sharpe
  0.449 contra 0.507 en la completa); el interruptor de apagado se dispara.

- **`Data/medir_caidas.py`** y **`Data/medir_banderas.py`**: mediciones antes de cualquier stop loss,
  sobre las posiciones de `quality_momentum`. Un stop por caída, la bandera de volatilidad bajista y
  el golden cross por acción venden, en promedio, antes de que la acción rinda lo que el mercado o
  más; sus cifras van en `RESULTS.md`, *Before any experiment*.
- **`Experiments/Experiment_5/`**, exploración sin blueprint: el golden cross de cada acción como
  stop (`exploracion_golden_cross_stop.py`) y su contraste con el mismo efectivo sin stop
  (`exploracion_control_efectivo.py`). Sharpe 0.585 contra 0.507 del control en la ventana
  completa, pero frente al contraste el momento de la venta da +0.171 en la primera mitad y −0.085
  en la segunda: casi todo es 2008. La primera corrida se excluye por nombre.
  El mismo stop sobre máxima diversificación y sobre el libro por volumen a 63 días repite el
  patrón; `comparar_con_kn_core_ventanas.py` compara todos los libros con el índice KN Core.
  `exploracion_stop_recompra.py`: stop de caída con recompra, y su barrido de 15 / 20 / 25 % por
  21 / 63 / 126 días sobre máxima diversificación y volumen a 63 días (17 variantes, 68 corridas).
  La curva es estable, pero lo que gana es salir hasta el rebalanceo, no la recompra, y ninguna
  combinación iguala la segunda mitad sin stop.
  Recomprar dentro del mismo periodo (4 variantes más) empeora el libro cuanto antes se hace.
- **`Data/escribir_benchmark_kn_core.py`**: el índice KN US Equity Core como serie de precios
  (`KN_CORE`), benchmark del motor desde ahora por decisión del dueño; los scripts del Experimento 5
  lo usan por omisión.
- **Paso 6 sobre las dos variantes que eligió el dueño** (máxima diversificación con stop de 20 % y
  volumen a 63 días con stop de 25 %), con KaxaNuk Attribution Analysis 0.7.0 y el KN US Equity
  Factor Model: `atribucion_factores.py` (el rendimiento del libro en exceso de la tasa del
  Tesoro, por factor) y `atribucion_activa.py` (Brinson-Fachler por sector KN y el modelo de
  factores activo contra KN Core, con el benchmark reconciliado: 12.58 % contra 12.44 % al año).
  Volumen le gana al índice 5.4 puntos al año, 70 % idiosincrático; máxima diversificación 2.1, casi
  todo antes de 2015. Las tablas resumen del motor y de la atribución quedan en
  `Experiments/Experiment_5/Resultados/`, como texto; los libros de Excel del motor y las tablas
  diarias siguen fuera de git.
- **`Experiments/Exploracion_mezcla_factores/`**: tres mezclas fijas de Quality y Momentum contra el
  HRP original; ninguna le gana (`RESULTADO.md`, `Resultados/resumen.csv`).
- **`Experiments/Exploracion_factores_solos/`**: Quality solo y Momentum solo, pesados por volumen
  y por máxima diversificación, con y sin stop; `PLAN.md` fijado antes de correr y `explorar.py`.
  Las corridas no habían terminado al guardar esta versión.
- **Experimento 6, firmado** (en dos versiones guardadas aparte, antes de esta): el filtro de
  régimen del libro entero con el cruce 50/200 de KN Core, sobre máxima diversificación;
  `JOURNAL_6.md` y `BLUEPRINT_6.md`, sin regla escrita todavía.

### Changed

- **`RESULTS.md`**: las filas y el conteo de pruebas de los Experimentos 4 y 5, las mediciones de
  las salidas y la corrida excluida. Ningún número anterior cambió.

## 0.21.0 (2026-11-13)

### Added

- **`Experiments/Experiment_1/FINDINGS_1.md`**, escrito: 32 corridas válidas, las cifras del motor
  en la ventana completa y en las dos mitades con el Sortino, y las reglas congeladas. El kill
  switch y las predicciones 1 y 2 quedan sin evaluar porque el IR del motor no es válido.
- **`Experiments/Experiment_3/`**: la exploración de pesos con los catorce métodos del KaxaNuk
  Lab, registrada como experimento propio y sin blueprint (`JOURNAL_3.md`, `FINDINGS_3.md`). Los
  scripts y las corridas se quedan en `Experiments/Experiment_2/exploracion/`.
- **`Experiments/Experiment_4/`**: `JOURNAL_4.md` y `BLUEPRINT_4.md`, Momentum acotado 5–95 como
  Quality con los pesos HRP del control, escritos antes de la regla.
- **`exploracion/comparar_con_kn_core.py`** y **`exploracion/metodos_lab_por_semestre.py`**: los
  libros frente al índice KN US Equity Core y los métodos del Lab semestre por semestre, con el
  Sortino; cifras derivadas del valor diario del motor. `exploracion_metodos_lab.py` gana
  `--solo-completa`.

### Changed

- **`RESULTS.md`**: filas de los Experimentos 1, 3 y 4 y el conteo de pruebas del Experimento 1.
  Ningún número publicado cambió.

## 0.20.0 (2026-11-12)

### Added

- **`Experiments/Experiment_2/exploracion/exploracion_metodos_lab.py`**: los métodos de asignación
  del KaxaNuk Lab sobre las mismas 20 acciones de cada semestre, trece de KaxaNuk Portfolio
  Construction 2.0.0 y el peso por capitalización, sin cortos y con un año de rendimientos que
  termina el día de la decisión. Exploración en pausa: corrieron ocho de catorce y sus cifras
  están en `JOURNAL_2.md`. El conteo de libros pasa a 26.

### Fixed

- **`escribir_archivo_de_pesos`** escribe los pesos en decimal fijo, con doce cifras. Un peso
  diminuto en notación científica hacía que el motor rechazara el archivo entero. Ningún libro ya
  corrido tenía pesos así, así que ninguna cifra publicada cambia.

## 0.19.0 (2026-11-04)

### Added

- **Dos exploraciones más del Experimento 2**, que llevan el conteo a 13: el volumen entre 1 % y
  20 % semestral, y con los pesos recalculados a los 63 días de bolsa sin cambiar las acciones. El
  reajuste da el mejor Sharpe de los libros de las 20 acciones (0.590), casi todo antes de 2015, y
  sigue debajo de `mercado`. Los dos, corridos también desde 2013-12-02 para compararlos con MTUM y
  QUAL (`--desde-2013`): sin 2026 empatan con MTUM y quedan debajo de QUAL y SPY en Sharpe.
- **Mediciones derivadas del valor diario del motor**, en `Experiments/Experiment_2/exploracion/`:
  `comparar_etf_desde_2013.py` (los libros frente a MTUM y QUAL), `tracking_error_etf.py` (tracking
  error contra MTUM, QUAL y un compuesto 50/50; el del motor no sirve porque redondea el benchmark),
  `influencia_quality_momentum.py` (cuánto pesó cada factor en el puntaje y en las 20 elegidas),
  `factor_ganador_por_semestre.py` (qué factor convenía cada semestre: el que llevó la selección
  ganó 18 de 45) y `macro_y_factor_ganador.py` (el desempleo y las tasas del Tesoro no anticipan al
  factor ganador; la expectativa, escrita antes, queda falseada).
- **`Experiments/Experiment_2/Reportes/Cuanto_influyo_Quality_y_Momentum.md`**, y los otros dos
  reportes actualizados.

### Changed

- **`.gitignore`** deja fuera `Data/Macro/*.csv`, las series de FRED que baja `macro_y_factor_ganador.py`.

Ninguna cifra publicada cambia: lo nuevo son exploraciones y mediciones, y el conteo de libros pasa
de 11 a 13 en `RESULTS.md`.

## 0.18.0 (2026-10-28)

**MINOR** — la Refinery corrige el volumen contado dos veces en los splits que el universo marca, y
el universo elegible, los puntajes y el top 20 de cada fecha no cambian. Los experimentos 1 y 2 no
se vuelven a correr: con la corrección, solo moverían los libros por volumen del Experimento 2, en
una fecha.

**Qué hacer distinto:** correr `Universe/universe.ipynb` y luego `Data/refinery.py`, en ese orden;
sin `Universe/Volumen_Corregido.csv`, la Refinery no corrige y lo dice. Un experimento nuevo lee el
volumen ya corregido.

### Changed

- **`Data/refinery.py`** lee `Universe/Volumen_Corregido.csv` y pasa a cada archivo sus splits; y
  **`custom_calculations.valor_operado_corregido`** divide entre el factor el valor operado diario
  anterior a cada uno y recalcula el promedio de 63 días como lo calcula el Data Curator, una media
  de 63 días de bolsa completos, así que fuera de los días corregidos sale idéntico. La Refinery lee
  también `c_daily_traded_value`.
- **Qué movió, contra los paneles de antes, corridos el 2026-10-28:** `volumen_63d` en 1,295 filas
  de `panel_senales.parquet` (130 acciones), 97 de `panel_elegibles.parquet` (30 acciones) y 30 de
  `panel_puntajes.parquet` (12 acciones), en la mediana 33 % menos. Las filas de los tres paneles,
  todos los descriptores `r_*`, los z-scores, los puntajes, los pesos HRP de las señales, los
  retornos futuros, los días sospechosos y el top 20 de las 45 fechas son idénticos: ninguna acción
  elegible cruza el piso de 3 M USD. En el top 20, una sola posición cambia de volumen: NVDA el
  2007-11-30, de 444.3 M a 429.5 M USD.
- **Cifras que se moverían si se volvieran a correr, y no se vuelven a correr:** en el Experimento
  2, el peso de NVDA en la operación de 2007-12-03 en los libros por volumen (`volumen_sin_tope`
  3.46 % → 3.35 %, `volumen_raiz` 5.71 % → 5.62 %), y con él sus cifras del motor; y el orden del
  volumen dentro de las 20 acciones de la sección 4.2 de `Data/analyzer.ipynb`, por esa misma fila.
  `FINDINGS_2.md` y `RESULTS.md` quedan como están, con la limitación en `JOURNAL_2.md`. Nada del
  Experimento 1 cambia: ninguno de sus libros lee el volumen salvo por el filtro de liquidez.

## 0.17.0 (2026-10-28)

**MINOR** — lo que la plantilla de estrategia añadió hasta su 0.20.0 y no mueve ninguna cifra: el
chequeo de splits del ejemplo de KaxaNuk, una revisión del valor operado vacío, la puerta de
graduación en dos capas, reglas de seguridad y de proceso, y orden en el repositorio. Ningún libro
ni ninguna cifra de los experimentos 1 y 2 cambia.

**Qué hacer distinto:** correr `Universe/universe.ipynb` antes que la Refinery: escribe
`Universe/Volumen_Corregido.csv`. Leer la puerta de graduación en dos capas — solidez S1 a S5,
luego desempeño P1 a P3 — en `Paper_Trading/BITACORA.md`. Antes de subir, `security`.

### Changed

- **El chequeo de splits de `Universe/universe.ipynb` es el de Golden Flow**, el ejemplo trabajado
  de KaxaNuk (skill `data-curator-custom-calculations`; *issue* 42 del Data Curator): en un split de
  5:4 o más, el valor operado cae a menos de 10 % de 1/factor mientras las acciones operadas se
  mueven menos de 15 %, con 30 días de bolsa a cada lado. En la base marca 174 splits en 163
  acciones, como `aviso`, en lugar de los 279 en 250 acciones de la regla anterior, que medía otra
  cosa: los dos criterios no coinciden en ninguna acción (`JOURNAL_2.md`, 2026-10-28). Los splits
  marcados se escriben también en `Universe/Volumen_Corregido.csv`, para la Refinery.
- **`Paper_Trading/BITACORA.md`: la puerta de graduación en dos capas**, de la plantilla 0.20.0:
  solidez (S1 sin sesgo de supervivencia, S2 sin look-ahead, S3 sin sobreajuste, S4 costos y
  capacidad declarados, S5 reproducible) y después desempeño (P1 a P3, los criterios 1 a 3 de
  antes), con tres resultados: gradúa, sólida y dependiente del régimen, o no sólida. Ningún
  experimento se había graduado, así que nada se vuelve a juzgar. `AGENTS.md` y la nota de Jensen
  en `Bibliotheca/BIBLIOGRAPHY.md` llaman P2 al antiguo criterio 2.
- **`AGENTS.md`**: el código de las librerías del Lab no se lee; una versión nueva de una librería
  es un cambio entre experimentos; las llaves unen o el proceso se detiene; `security` antes de
  subir y qué nunca sale de la estrategia; la regla se lee antes del blueprint; en *Research
  integrity*, la fila 2 (cómo sale un nombre cuyo precio se corta, regla que fija el blueprint), la
  fila 5 (Verify detiene una corrida truncada) y los párrafos sobre la puerta y sobre Verify. Sale
  la regla de marcar el contenido del ejemplo, que era de la plantilla.
- **`Config/.env.template` y `SETUP.md`**: `KNPC_API_KEY_KAXANUK` y `KN_ANALYTICS_PATH`, vacíos.
- **La dirección del KaxaNuk Researcher es `KaxaNuk/Researcher`**, y el ejemplo es `golden-flow`, en
  `README.md`, `AGENTS.md`, `SETUP.md` y `Bibliotheca/BIBLIOGRAPHY.md`. Los blueprints conservan su
  sello *Drafted with*.
- **`.gitignore`** deja fuera cualquier `.env`, `*.env`, `.env.*` (menos `.env.template`),
  `.kaxanuk_license`, el maestro de un libro en paper y `Universe/Volumen_Corregido.csv`.
- **`LICENSE`** nombra a José Ramírez como titular.

### Added

- **Una revisión en la sección 7 de `Universe/universe.ipynb`**: se detiene si más de 5 % de los
  archivos con series trae el valor operado vacío, como lo trae Sharadar con el Data Curator 0.51.0
  (*issue* 40). Sin ella, el filtro de liquidez dejaría fuera a todo el universo sin avisar.
- **`.gitattributes`**, de la plantilla: finales de línea normalizados.

### Removed

- **`apm.yml`**: la versión de la estrategia vive solo en `pyproject.toml`.

## 0.16.0 (2026-10-20)

**MINOR** — tres revisiones que la plantilla añadió y esta estrategia no tenía: el valor operado en
cada split, la severidad del registro con las exclusiones leídas de él, y una sección Verify que
detiene el universo y los dos experimentos cuando lo que escribieron está mal; más el contrato de
atribución de la plantilla. Ninguna cifra cambia: los splits rotos entran al registro como aviso,
y un libro cambia solo cuando el dueño bloquea una acción por nombre.

**Qué hacer distinto:** correr `Universe/universe.ipynb` antes que cualquier experimento; sin la
columna `severidad` en `Data_Issues.csv`, los experimentos se detienen en su sección 0. Después,
`experiment_1.ipynb` y `experiment_2.ipynb` hasta su sección 8.

### Added

- **El chequeo *valor operado roto en un split***, en la sección 4 de `Universe/universe.ipynb`
  (plantilla 0.17.0): en cada split, la mediana de `c_daily_traded_value` de los 30 días de bolsa
  siguientes contra la de los 30 anteriores. Se marca roto cuando la razón queda más cerca del
  factor que de 1 y el valor operado se movió al menos tres veces. Importa aquí porque el filtro de
  liquidez y los pesos por volumen del Experimento 2 leen el valor operado. **Solo se evalúan
  splits de 3:1 o más (1:3 los inversos)**: con un factor menor, el movimiento natural alrededor
  del split no se distingue de un volumen contado dos veces, y esos splits quedan sin revisar, con
  su conteo a la vista.
- **Los splits rotos entran como `aviso`, no como `bloqueante`**, por decisión del dueño
  (`JOURNAL_2.md`, 2026-10-20): el chequeo dice dónde salta la serie y no de qué lado está el dato
  malo, y de las 250 acciones que marca en la base solo 20 entran alguna vez al universo. Una acción
  se bloquea nombrándola en `BLOQUEADAS_POR_SPLIT`, en la misma celda, con su razón en el journal.
  Es una desviación de la plantilla, que bloquea por nombre.
- **Una sección Verify** al final del universo (7) y de los experimentos 1 y 2 (8), plantilla
  0.11.0: releen lo que escribió el notebook y levantan un error. El universo: maestro contra
  semilla, un conteo por chequeo, severidades en orden, cobertura de la semilla. Los experimentos:
  cada archivo de pesos releído contra su libro, ningún nombre bloqueante en ningún libro o ventana,
  y ninguna corrida del motor truncada.
- **`securities_panel.excluidas_del_registro`** y **`backtest_engine.revisar_archivo_de_pesos`**,
  las dos funciones compartidas que usan las secciones 0 y 8.
- **`Data/hand_supplied.py`**, el contrato de la plantilla, sin código todavía: lo nombra el
  contrato de atribución.

### Changed

- **`Universe/Data_Issues.csv` lleva una columna `severidad`**, las filas `bloqueante` primero. Una
  fila bloqueante saca a la acción de todo libro, por nombre y en toda la historia; las filas que
  ya existían (`sin archivo de series`, `archivo fuera de la semilla`) son `aviso` y no sacan a
  nadie.
- **Los experimentos 1 y 2 leen las exclusiones en su sección 0** y las sacan de los paneles en la
  sección 1. Hoy no hay filas bloqueantes, así que ningún libro cambia.
- **`Experiments/attribution_analysis.py` trae el contrato de la plantilla 0.14.0**: los dos pesos
  un día después, la comparación contra los miembros que la estrategia puede valuar y la
  conciliación del benchmark dentro de un punto al año. Ninguna atribución se ha corrido en esta
  estrategia, así que ninguna cifra se rehace.
- **`pyproject.toml` pasa a 0.16.0**: se había quedado en 0.14.0 cuando este archivo ya iba en
  0.15.0.

## 0.15.0 (2026-10-15)

**MINOR** — el Experimento 2 prueba cuatro formas de pesar las 20 acciones del Experimento 1, y
ninguna cumple su criterio de éxito: se queda el peso igual. Ningún resultado del Experimento 1
cambia, y su control se reproduce a todos los decimales.

**Qué hacer distinto:** citar las cifras del Experimento 2 desde `FINDINGS_2.md`, con su conteo de
4 pruebas. El `Information Ratio` del motor sigue sin citarse.

### Added

- **La sección 4.2 del analyzer**: el orden del puntaje y del volumen dentro de las 20 acciones que
  compra la regla, en `Data/Analyzer/punta.csv` y en `RESULTS.md`, con su Verify. El puntaje ordena
  en contra (−0.068 a 6 meses) y el volumen apenas a favor (+0.054).
- **El Experimento 2**: blueprint escrito antes de la regla, con su huella SHA-256 en
  `JOURNAL_2.md`; el notebook, 25 corridas del motor y `FINDINGS_2.md`. Las predicciones 1 y 2 se
  confirmaron; el kill switch propuesto no se dispara, por un margen de 0.002 en la primera mitad, y
  espera la confirmación del dueño.
- **`portfolio_construction.pesos_escalonados` y `pesos_proporcionales`**, este último con tope
  opcional por acción. Ninguno nombra una columna de la estrategia.
- **SPY, MTUM y QUAL como referencias externas del Experimento 2**: SPY descargado de FMP desde
  2004, y once corridas del motor de un solo activo. Están en `FINDINGS_2.md` y en *Against the
  world*, con el aviso de que la comparación está sesgada y no decide ningún estado.
- **Siete exploraciones fuera del blueprint del Experimento 2**, observaciones y no evidencia, que
  llevan el conteo a 11 libros: la raíz del volumen entre 1 % y 20 % por acción, que da lo mismo que
  la raíz sin límites con menos concentración; el logaritmo del volumen en dólares, miles y millones,
  que da casi el control y un exceso que crece con la unidad; el volumen con tope de 20 %, el mejor
  Sharpe de los libros de las 20 acciones; y dos escalonados con máximo de 20 %, los peores.
- **`Experiments/Experiment_2/exploracion/`**: los scripts de las exploraciones, tal como corrieron,
  con un README; y **`Experiments/Experiment_2/Reportes/`**: los tres reportes de Claude Docs
  exportados a Markdown, sin sus gráficas.
- **El Sortino y el exceso de retorno** en las tablas de `FINDINGS_2.md`, `RESULTS.md` y el
  reporte: el `Portfolio Sortino Ratio` y el `Alpha` del motor, y la resta de CAGR contra el
  control y contra SPY.
- **`JOURNAL_1.md`**: la corrida de los 32 libros del Experimento 1 y el error del motor que
  invalida su `Information Ratio` y su `Tracking Error`; y MTUM y QUAL como referencias externas,
  descriptivas, agregadas después de ver los resultados.

## 0.14.0 (2026-10-12)

**MINOR** — el Experimento 1 tiene construido lo que declaró su blueprint: los dos controles de peso
igual, la regla de D5, las corridas por mitad y el benchmark `MERCADO`. Ningún libro de la
estrategia ha corrido, y la Refinery da las mismas seis salidas de antes.

**Qué hacer distinto:** volver a correr `Data/refinery.py`, que ahora escribe
`Data/Refinery/dias_sospechosos.parquet`, antes del experimento.

### Added

- **Controles** en la sección 2 del experimento: `mercado_igual` (el universo elegible a peso igual)
  y `poblacion_igual` (la población con puntaje a peso igual).
- **La regla de D5**:
  - `custom_calculations.dias_sospechosos`, que reúne lo que anula `saltos_erroneos` y los saltos con
    forma de split;
  - `forma_de_split`, movida de `Data/refinery.py`, que la sigue usando para D5;
  - el archivo `dias_sospechosos.parquet`, con 5,462 días;
  - `backtest_engine.posiciones_sospechosas` y `excluir_posiciones`, para la segunda versión de cada
    libro.
- **`backtest_engine.huecos_al_rebalancear`**: las posiciones que el motor rechazaría por falta de
  precio en un rebalanceo. En este experimento son 0.
- **`backtest_engine.escribir_benchmark`**: el valor diario neto de una corrida como archivo de
  precios, para que el motor reporte el `Information Ratio` de los demás libros contra `MERCADO`.
  `Tracking Error` se suma a las estadísticas que se leen.
- **Las mitades**: un archivo de pesos por mitad, partido el 2015-06-01. La sección 4 corre
  `mercado` primero y los otros cinco libros en tres ventanas.

## 0.13.1 (2026-10-12)

**PATCH** — `Experiments/backtest_engine.py` corre en el motor instalado, el 0.67.0, y la
verificación de una corrida deja de rechazar las completas. Ningún resultado cambia: ningún libro de
la estrategia ha corrido.

**Qué hacer distinto:** `configuracion_del_motor` y `verificar_corrida` piden ahora el nombre del
benchmark, un archivo de precios de `Data/Curator/Time_Series/`.

### Fixed

- **`verificar_corrida` rechazaba cualquier corrida completa.** Contaba como pedidos los días hábiles
  de lunes a viernes, y los feriados de bolsa, unos nueve al año, los dejaban debajo del 99 %. Un
  año valuado entero daba 252 de 260, o 96.9 %. Ahora cuenta los días que cotiza el benchmark
  dentro de la ventana. Se encontró con un libro de prueba de dos acciones que no es de la
  estrategia.
- **El benchmark es obligatorio en el motor 0.67.0**, y `configuracion_del_motor` lo pasa siempre.
- **El archivo de pesos se escribe en formato horizontal** (`Ticker` y una columna por día de
  operación). En la 0.67.0 el formato vertical pide una primera columna `date_column`, aunque la
  documentación del motor dice `date`. El horizontal se detecta igual en las dos versiones.
- **La comisión.** El docstring de `configuracion_del_motor` y la sección 4 del experimento dicen
  lo que se midió: 0.0050 USD por acción real con `commission_cents = 0.005`.

## 0.13.0 (2026-10-12)

**MINOR** — el Experimento 1 tiene su hipótesis escrita: el benchmark elegido, la historia del
repositorio en el journal, lo que el analyzer ya sabe en `RESULTS.md` y, en el commit siguiente,
solo, el `BLUEPRINT_1.md`. Ninguna regla ni ningún resultado cambia, y el motor no ha corrido
ningún libro de la estrategia.

**Qué hacer distinto:** leer `Experiments/Experiment_1/BLUEPRINT_1.md` antes de tocar la sección 4
del experimento. `BLUEPRINT_ESCRITO = True` se pone después de ajustar
`Experiments/backtest_engine.py` al motor 0.67.0.

### Added

- **`RESULTS.md`, *Before any experiment***: las mediciones de las secciones 1 a 5 del analyzer,
  con el coeficiente de información. A 6 meses, dentro de la población de la que elige la regla,
  los tres puntajes casi no ordenan los retornos (IC de 0.004 a 0.005).
- **`BRAINSTORMING_1.md`**: la elección del benchmark. El libro de mercado es el principal y SPY con
  dividendos la referencia externa; el peso igual entra como control, en dos versiones.
- **`JOURNAL_1.md`**: seis entradas.
  - la copia del repositorio y la etapa de datos, que corre solo con la base descargada;
  - el benchmark;
  - la construcción medida antes del blueprint;
  - las decisiones del dueño;
  - la calibración de la comisión en el motor 0.67.0, que cobra 0.005 USD por acción real.
- **`BLUEPRINT_1.md`**, en su propio commit:
  - la tesis, con la razón económica del dueño;
  - las reglas, con cuatro controles: `quality_solo`, `momentum_solo`, `mercado_igual` y
    `poblacion_igual`;
  - dos predicciones, siete pistas y el kill switch, que es el IR frente a `mercado`.

## 0.12.0 (2026-10-11)

**MINOR** — el analyzer mide el coeficiente de información (sección 4): si cada señal ordena los
retornos que vienen después de cada fecha de decisión. Ninguna regla ni ningún resultado cambia: la
Refinery da el mismo panel, los mismos puntajes y los mismos pesos, y el motor sigue sin correr.

**Qué hacer distinto:** volver a correr `Data/refinery.py` antes de `Data/analyzer.ipynb`, que ahora
lee `Data/Refinery/retornos_futuros.parquet`.

### Added

- **Retornos futuros** (`retornos_futuros` y `futuros_disponibles` en
  `Data/Refinery/custom_calculations.py`): el retorno total de cada acción a 1, 3, 6 y 12 meses
  desde el cierre del día de operación, con los días erróneos de la base anulados como en la señal
  y, si la acción deja de cotizar, hasta su último precio. Una ventana que pasa del último día de
  la base queda vacía. Salen en un archivo aparte que ningún experimento lee: son información del
  futuro por construcción.
- **Analyzer, sección 4**: IC de Spearman por fecha y promediado, su desviación, su cociente, la
  fracción de fechas con el signo esperado y el traslape de ventanas, en la población con puntaje
  (la que decide) y en todas las vivas (contexto); a 6 meses, el IC de cada mitad de la ventana y
  la correlación en el tiempo entre el IC de Quality y el de Momentum. Escribe
  `Data/Analyzer/information_coefficient.csv`. Los horizontes y las poblaciones se fijaron antes de
  medir.
- **Analyzer, sección 7 (Verify)**: lee de vuelta la tabla del IC y falla si le falta una fila o
  trae un valor imposible.

## 0.11.1 (2026-10-07)

**PATCH** — el entorno se construye con `uv sync`, y el código deja de usar formas de fecha que
numpy 2.5 va a rechazar. Ningún resultado cambia: la Refinery da el mismo panel, los mismos
puntajes y los mismos pesos.

**Qué hacer distinto:** nada, salvo construir el entorno con `uv sync` (paso 2 de `SETUP.md`).

### Fixed

- **`pyproject.toml`**: `pyarrow>=25.0.1` chocaba con el Data Curator, que exige `pyarrow<24`, y
  `uv sync` no encontraba solución. Ahora `pyarrow>=18.0`; el lock resuelve 23.0.1, la versión
  con que Sharadar escribió los archivos.
- **Fechas**: sumar un entero suelto a una fecha `datetime64` y construir `pandas.Timedelta` con
  `days=`/`weeks=` disparan en numpy 2.5 un aviso que dice que dejará de funcionar. El código usa
  ahora un día con su unidad (`numpy.timedelta64(1, "D")`) y `pandas.Timedelta(n, unit=...)`.
  Queda un aviso que sale de adentro de pandas 2.3.3 (`resample("W-FRI")`), que el Data Curator
  obliga a usar; se va con la versión de pandas que el Curator permita.

### Added

- **`uv.lock`**, que `uv sync` escribe y `SETUP.md` dice que se commitea.

## 0.11.0 (2026-10-07)

**MINOR** — el primer modelo de la estrategia, la versión anual (MSCI) de la primera prueba, ya
corre por las etapas de la plantilla. No hay ningún resultado: nada ha pasado por el motor.

**Qué hacer distinto:** correr las etapas en orden —`Data/curator.py`, `Universe/universe.ipynb`,
`Data/refinery.py`, `Data/analyzer.ipynb`, `Experiments/Experiment_1/experiment_1.ipynb`— y
escribir el benchmark en `JOURNAL_1.md` y el `BLUEPRINT_1.md` antes de poner
`BLUEPRINT_ESCRITO = True` en el experimento.

### Added

- **La semilla**: `Universe/Investable_Universe.csv` lista las 17,029 acciones comunes de EE. UU.
  de la tabla SEP de Sharadar, vivas y dadas de baja, tengan o no series. Así el hueco de
  supervivencia queda a la vista: 9,286 no tienen archivo, casi todas micro y nano dadas de baja,
  porque la base se eligió con la etiqueta `scalemarketcap`, fijada al final de la historia de
  cada empresa.
- **Universo**: `universe.ipynb` arma el maestro (`current_sector`, `clase_secundaria`) y el
  registro de problemas de datos.
- **Curator**: `curator.py` valida la carpeta Sharadar existente contra la semilla, en lugar de
  descargar otra vez 9.4 GB.
- **Refinery**: los cinco descriptores (ROE, D/E del año fiscal, variabilidad de utilidades de cinco
  años fiscales, RA 12-1 y RA 6-1 sobre volatilidad semanal de tres años), los z-scores (Quality
  winsorizado en 5–95 y además en ±3, dentro de sector), los pesos HRP de las señales y tres
  puntajes. La pasada por archivo trata un estado financiero fechado antes de su publicación como
  error (D1 como puerta) y anula 3,429 días con errores de precio en vez de excluir acciones.
- **Analyzer**: diagnósticos D1–D6, diversificación, revisión de los z-scores, persistencia de las
  señales y rotación del top 20. La sección 4 (coeficiente de información) sigue pendiente.
- **Experimento 1**: cuatro libros (Q+M, Quality solo, Momentum solo y mercado ponderado por
  capitalización), a peso igual, operados el día hábil siguiente a la decisión, reconciliados por
  nombre (14 posiciones sin precio el día de operación, casi todas empresas adquiridas). El motor
  queda protegido por la licencia y por `BLUEPRINT_ESCRITO`.
- `pyarrow` y `scipy` como dependencias, y los módulos locales declarados para el orden de imports.

### Changed

- **La Refinery se aparta del contrato de la plantilla a propósito**: escribe un panel por fecha de
  decisión, no un archivo diario por acción, porque 7,743 acciones por 28 años no caben en memoria.
  El resultado es idéntico al del prototipo `Prototipo p. 0.002`: el mismo panel, el mismo top 20
  en las 45 fechas y los mismos pesos HRP.

## 0.10.1 (2026-09-22)

**PATCH** — three generated files no longer carry the worked example's own state. No
result changes.

**What to do differently:** nothing.

### Fixed

- **`Experiments/Experiment_1/experiment_1.ipynb`**: section 6 no longer says "each
  counterfactual below", pointing at cells this template does not have, and the first open item
  states its condition — no result without the licensed engines — rather than the example's
  "the book is real".
- **`Experiments/Experiment_1/BLUEPRINT_1.md`**: the open questions get a placeholder table to
  fill in, as the predictions already had.
- **`Paper_Trading/BITACORA.md`**: one line is re-wrapped at 100 columns.

## 0.10.0 (2026-09-22)

**MINOR** — the template ships every file its README's *What is in here* table names, each as a
description of what belongs in it. No result changes.

**What to do differently:** a new strategy brings nothing across from the example. Fill in the
files that are already here — a `.py` file is its docstring, a notebook its markdown cells, a
document its prose. A strategy made from an earlier template can take a file it lacks with
`init-example <path>`, and delete what is between the example markers.

### Added

- **Eighteen files inside the folders**: `Universe/universe.ipynb`; `Data/curator.py`,
  `refinery.py`, `analyzer.ipynb` and the two `custom_calculations.py`; the four shared modules in
  `Experiments/`; `Experiment_1/`'s four documents and notebook; `Paper_Trading/BITACORA.md`,
  `daily_update.py` and `Paper_Trading_1/paper_trading_1.py`. Each is generated from the worked
  example with the worked strategy's own lines removed, by
  `tools/sync_investment_lab_references.py` in the KaxaNuk Researcher, and `tools/check_repo.py`
  there fails when one differs.

### Changed

- **`README.md`, `AGENTS.md` and `SETUP.md` no longer send a new strategy to
  `init-example <path>`** for a file: it is already here. `init-example` copies the example whole,
  to read or run. `AGENTS.md` says the example markers are what the sync tool strips.

### Removed

- **The `.gitkeep` files in `Universe/`, `Data/`, `Experiments/` and `Paper_Trading/`**, which held
  the folders open while they had no file.

## 0.9.0 (2026-09-22)

**MINOR** — a new strategy takes its own name and version at setup, `SETUP.md` no longer describes
an install a strategy never runs, and the Data Curator floor is 0.50.0. No result changes.

**What to do differently:** in a strategy you made from this template, give `pyproject.toml` its
own name and version as step 5 of `SETUP.md` now says, and once a licensed engine is installed by
hand, use `uv sync --inexact` and `uv run`, never a bare `uv sync`.

### Added

- **Step 2 of `SETUP.md` warns that `uv sync` is exact.** It removes every package `uv.lock` does
  not name, so a bare `uv sync` uninstalls the Backtest Engine, Attribution Analysis or Portfolio
  Construction once any of them is installed by hand; `uv sync --inexact` and `uv run` keep them.

### Changed

- **Step 5 of `SETUP.md` gives a new strategy its own identity**: `pyproject.toml`'s name, both
  versions set to `0.1.0`, the template's changelog entries replaced by the strategy's first, and
  `uv lock` run before the commit.
- **`SETUP.md`'s Windows short-path advice gives the real reason**: deep paths inside the folder,
  such as `.venv/`, can pass Windows' path limit and fail with misleading errors. The old reason
  was an APM install a strategy no longer runs.
- **The code-style summary in `AGENTS.md` matches the Bloom Code instruction**: one item per line
  from three items, or from two on a line over the length limit, and the error message goes in
  `message`, not `msg`. It names `bloom-code-lint`, with `--max-line-length 100`, as the check.
- **`apm.yml`'s comment names one package** for every KaxaNuk skill, installed once for the user
  with `apm install -g KaxaNuk/KaxaNuk-Researcher --target <agent>`.
- **`SETUP.md` step 4 gives the install command with `--target claude`**, your assistant in place
  of `claude`, as `apm.yml` and the researcher package's `SETUP.md` do; it gave it bare, and so
  did the README.
- **`pyproject.toml` asks for `kaxanuk-data-curator>=0.50.0`**, the first version whose `main()`
  takes `data_block_providers`, which the `data-curator-custom-calculations` skill now uses.

### Fixed

- **`AGENTS.md` and the README no longer say to delete the seed after `init-example`.** The
  template ships it header-only, so `init-example Universe` and `init-example Bibliotheca` are
  refused; bring `Universe/universe.ipynb` by its path. The `main` row of the branch table is now
  simply the strategy's finished work.
- **Template only: the `AGENTS.md` status banner says what the template ships**:
  `Config/.env.template`, the header-only seed, and the `Bibliotheca/` index and log. It said every
  folder but `Config/` held only a `.gitkeep`.
- **Template only: the README no longer says the example has no `Bibliotheca/Books/`.** The
  example ships Paleologo (2021)'s `INDEX.md` and its chapter note; only `Bibliotheca/Notes/`
  appears with its first note.

### Removed

- **`SETUP.md`'s wrapper-folder check and its paragraph**, since a strategy installs nothing. It
  lists only `.venv/`, `Config/.env` and per-machine assistant files as ignored, and `AGENTS.md` no
  longer points at the removed text.

## 0.8.1 (2026-09-21)

**PATCH** — the KaxaNuk skills are one package. No result changes.

**What to do differently:** nothing; `apm update -g` brings them.

### Changed

- **`README.md` names one package for the skills**, `KaxaNuk/KaxaNuk-Researcher`, which now carries
  every Investment Lab skill itself instead of bringing them from `KaxaNuk/KaxaNuk-Agent-Skills`.

## 0.8.0 (2026-09-21)

**MINOR** — the template and the worked example now ship inside the KaxaNuk Researcher,
`KaxaNuk/KaxaNuk-Researcher`, and a strategy is made with `init-strategy`. No result changes.

**What to do differently:** install the KaxaNuk skills once for your user —
`apm install -g KaxaNuk/KaxaNuk-Researcher` —
then start a strategy with `init-strategy <name>`, and bring a file of the example across with
`init-example <path>`, never with `git fetch`.

### Changed

- **The template and the example moved into the researcher package.**
  `KaxaNuk/KaxaNuk-Strategy-Template`, with its `main` and `example` branches, and
  `KaxaNuk/KaxaNuk-Researcher-Template` are retired. What `main` held is now
  `templates/strategy/` in `KaxaNuk/KaxaNuk-Researcher`, what `example` held is
  `examples/liquid-golden-cross/`, and the researcher's home is
  `templates/researcher/`. One repository now versions the process, the worked strategy
  and the skills that read them, so the three cannot drift apart between releases.
- **A strategy is made by `init-strategy`, not by *Use this template* or a clone.** The skill copies
  the template by a script, byte for byte, makes the folder a git repository and commits it once;
  publishing it to GitHub is the owner's, one repository per strategy. Step 1 of `SETUP.md` now says
  only that, and keeps the short-path warning for Windows and the git-identity fallback; the button,
  `gh repo create --template` and the plain clone with a fresh history are gone, with the two
  failure notes they needed.
- **A file of the example comes with `init-example <path>`**, which copies one path of the example
  into the strategy and never overwrites a file already there; the marked lines are deleted
  afterwards, as before. It replaces the README's `git fetch ... example` and `FETCH_HEAD` block.
  `init-example` with no path copies the whole example into a folder of its own. The README's branch
  table becomes a description of the two folders, and `AGENTS.md` says where they live instead of
  naming the two branches.
- **The skills are installed once for the user**, with `apm install -g`, and `apm update -g` keeps
  every strategy current; a strategy installs nothing, and step 4 of `SETUP.md` no longer keeps an
  in-repository install for a user with no researcher. A researcher is made once with
  `init-researcher`. Every link to the retired repositories — in the README, `SETUP.md`, `AGENTS.md`
  and `Bibliotheca/BIBLIOGRAPHY.md` — now points at the package on GitHub.

## 0.7.15 (2026-09-21)

**PATCH** — `main` carries an empty bibliography and log, and installs no agent skills. No result
changes.

**What to do differently:** in a new strategy, do not install skills — invite your researcher, and
they come with it. Step 1 needs nothing from `example`: `Bibliotheca/BIBLIOGRAPHY.md` and `LOG.md`
are already here.

### Added

- **`Bibliotheca/BIBLIOGRAPHY.md` and `Bibliotheca/LOG.md`, empty, on `main`.** A strategy made
  from `main` had to fetch both from `example` and then delete what was the worked strategy's — the
  rows between the example markers, each `[note](...)` link left outside them, every log entry
  below the rule. Every strategy did that by hand, the first time it read a paper. The two files are
  now `example`'s with exactly that removed: Parts 0 to 5 and their leads, *No note yet.* on every
  row, and the log's header and rule.

### Changed

- **The agent skills come with the researcher, and this repository installs none.** `apm.yml` no
  longer names the `kaxanuk` package, `apm-cli` leaves the `dev` dependency group, and step 4 of
  `SETUP.md` says where the skills come from instead of installing them. A researcher made from
  `KaxaNuk/KaxaNuk-Researcher-Template` installs every KaxaNuk package once, in its own home, and
  brings them into any strategy it is invited to — so a new version reaches every strategy with one
  `apm update` in that home, and a strategy never goes stale. `AGENTS.md` and the README say the
  same. For a user with no researcher, step 4 keeps the one command that installs them here.
- **The KaxaNuk Strategy Template, on `main` too.** 0.7.14 renamed the process on `example`
  only; `SETUP.md`'s first commit, the README it has a strategy write, and `apm.yml` still said *KN
  Research Process* here.

### Removed

- **`Bibliotheca/.gitkeep`**, now that the folder has files.

## 0.7.13 (2026-09-21)

**PATCH** — the researcher's repository is `KaxaNuk/KaxaNuk-Researcher-Template`. No result
changes.

**What to do differently:** nothing. GitHub redirects the old name.

### Changed

- **The researcher's repository was renamed `KaxaNuk/KaxaNuk-Researcher-Template`**, and the README
  and `AGENTS.md` link it by that name. Like this repository, it is a template: what reads the notes
  and drafts the claims is a researcher made from it, which is how both files now put it.

## 0.7.12 (2026-09-21)

**PATCH** — on `example`, the blueprint and the findings keep the template's headings outside the
example markers again. Nothing on `main` changes but the version. No result changes.

**What to do differently:** nothing.

### Fixed

- **Ten of the template's headings sat inside the worked strategy's example markers** on `example`:
  *Thesis*, *Rules* and *What this experiment should show* in `BLUEPRINT_1.md`, and seven sections of
  `FINDINGS_1.md`, whose *Status* had also lost its guidance. Regenerating the references in
  `experiment-lifecycle` stripped them as strategy content, 82 lines in all, so two references could
  not be regenerated. Each heading is back outside the markers with the template's guidance beneath
  it, and the strategy's own text follows in its own block, as *Key risks* always had it. The change
  only adds lines; not one line of the strategy's text changed, and stripping the fixed files
  reproduces the current references exactly.

## 0.7.11 (2026-09-21)

**PATCH** — the Python project is named `kn-strategy-template`, like the repository and its `apm.yml`.
No result changes.

**What to do differently:** nothing. The project is virtual — `uv` never installs it as a package —
so the rename moves no file in `.venv`.

### Fixed

- **`pyproject.toml` still named the project `kn-research-process`** after the repository became
  `KaxaNuk-Strategy-Template` and `apm.yml` became `kn-strategy-template`. It now matches both.
  Found by `tools/check_release.py` in KaxaNuk-Agent-Skills, which treats the old name as retired
  everywhere but the changelog and the journals.


## 0.7.10 (2026-09-20)

**PATCH** — the two version fields agree again, and the notebooks on `example` name a kernel that
exists. No result changes.

**What to do differently:** nothing. If you copied a notebook across from `example` and were asked
to pick a kernel, bring it across again.

### Fixed

- **`pyproject.toml` kept version 0.7.8 while `apm.yml` moved to 0.7.9.** The two have always moved
  together and 0.7.9 bumped only one of them. Both read 0.7.10 here.
- **The notebooks on `example` declared a kernel named `kn-research-process`.** Nothing in this
  template registers that name and `SETUP.md` never mentions it, so a new clone could not execute
  them — the name resolved to whatever that machine happened to have, or to nothing. They now name
  `python3`, which the `.venv` this repository builds registers, and record Python 3.13.15 rather
  than 3.14.5, a version `pyproject.toml` forbids under `>=3.12,<3.14`.

### Changed

- **`example`'s pipeline was re-run end to end on the supported interpreter** and every published
  number reproduced: the universe files byte-identical, the refinery's 787 files over the same
  4,252,848 rows, all nine analyzer measurements, all eleven weight files, and every engine figure.
  Nothing in its `RESULTS.md` moved.

## 0.7.9 (2026-09-20)

**PATCH** — the repository is now `KaxaNuk/KaxaNuk-Strategy-Template` and the skills come from
`KaxaNuk/KaxaNuk-Agent-Skills`. No result changes.

**What to do differently:** nothing, if you already cloned. GitHub redirects both old paths, so an
existing repository keeps installing and `git pull` keeps working; run
`git remote set-url origin https://github.com/KaxaNuk/KaxaNuk-Strategy-Template.git` when you want
the remote to say what it is. New pins should use the new paths.

### Changed

- **`apm.yml` fetches from `KaxaNuk/KaxaNuk-Agent-Skills/kaxanuk`.** "APM" read as Application
  Performance Monitoring and named the delivery mechanism rather than what the packages hold. The
  package names stay `kaxanuk-apm-*` — they are APM packages, and every published tag embeds that
  name. The project's own name here is `kn-strategy-template`.
- **The README, `AGENTS.md` and `SETUP.md` name both new repositories**, in prose, in the install
  instruction and in the `git fetch` that copies a file across from `example`. The old name said
  *process* where the artifact is a repository you copy, and collided with `KaxaNuk-Researcher`.
  The **KN Research Process** keeps its name: the process is not the repository.
- **The example strategy is `liquid-golden-cross`.** `example` was restarted under that name and
  three documents still said `liquid-momentum`, sending a reader to a strategy no longer there.

## 0.7.8 (2026-09-17)

**PATCH** — step 6 compares the book with the whole benchmark, not the part of it the book holds. No
result changes.

**What to do differently:** before handing the book to the attribution library, add every benchmark
constituent it does not hold at zero weight, each with a price series. The engine's daily weights
name only what was held.

### Changed

* **`Experiments/attribution_analysis.py`, on [`example`](../../tree/example), widens the book to the
  benchmark.** The library prices only the securities named in the book's weight file, and the first
  cut computes the benchmark's return from those prices alone; the index's own return series never
  enters it. A book of 8 names inside a 788-name index was compared with the 7% of the index it
  overlapped: the benchmark return came out at 6% of the index's, and alpha about five times too
  large, most of the excess filed under interaction. With the other 780 names added at zero weight the
  benchmark return reached 98.9% of the index's, the rest being the held names' own returns. The run is
  recorded in `JOURNAL_1.md` on that branch.
* **The same module drops the engine's benchmark column** from the daily weights, which the engine
  returns at zero, and keeps the cash position.
* **The README's four shared modules** say that `attribution_analysis.py` widens the book to every
  benchmark constituent.

## 0.7.7 (2026-09-17)

**PATCH** — step 6's module says what the attribution library's loader actually accepts, checked by
running it against a strategy's own files. No result changes.

**What to do differently:** give every weight file a first header of `Ticker` or `date_column` —
nothing else loads, whatever the library's documentation says — and check that the four reserved
factor names are in lower case before an attribution run.

### Changed

* **`Experiments/attribution_analysis.py`, on [`example`](../../tree/example), names the one cell that
  decides whether a file loads**: the first header. `Ticker` means securities down and dates across,
  `date_column` means dates down and securities across, and any other name — `date`, `m_date`,
  whatever a provider used — raises before a number is read. The module said the hand-supplied files
  were both horizontal, and that a wrong orientation produced a transposed number rather than an
  error. Both were wrong.
* **The same module says what the factor directory has to look like**: every entry in it is read as a
  factor file, the factor's name is the file name up to the first dot, the date column comes first and
  its header may be empty, and the four reserved names — `f_market`, `f_total_factor_returns`,
  `f_total_excess_returns`, `f_idyo_returns` — are matched exactly and in lower case, so a file
  capitalised differently is attributed as an ordinary factor.
* **`JOURNAL_1.md` on that branch records the run** that settled all of it: both engines installed, a
  synthetic book priced, and the attribution run over a strategy's real benchmark and factor files. It
  also records a backtest that reported success while valuing 522 of 1305 days, because a book summing
  to one with no cash reserve cannot pay commission at a rebalance.

## 0.7.6 (2026-09-17)

**PATCH** — the tools are three jobs with a choice for each, not a fixed list. No result changes.

**What to do differently:** nothing, if you use GitHub Desktop, PyCharm and Claude. Otherwise pick
one tool per job — the git command line for GitHub Desktop, VS Code for PyCharm, Codex for Claude —
and follow the same steps.

### Changed

* **`README.md`'s *The tools* is three jobs, one tool for each, either option doing the job**:
  versions, in GitHub Desktop or the git command line; code and debug, in Claude or Codex; read and
  run, in PyCharm or VS Code, whose free editions are enough. It named GitHub Desktop and PyCharm as
  though there were no alternative. The APM packages leave the table for the paragraph below it:
  they come on top of whichever assistant is picked, not as a pick of their own.
* **`SETUP.md` offers the same choice wherever it names a tool**: step 1 clones with GitHub Desktop or
  `git clone`; *What "done" looks like* publishes a plain clone from GitHub Desktop or from the git
  command line, and opens the folder in PyCharm or VS Code and in Claude or Codex.

## 0.7.5 (2026-09-17)

**PATCH** — steps 4 and 6 describe the libraries as they now are: Portfolio Construction exists and is
called inside step 4's one signature, and Attribution Analysis, whose documentation is now public,
reads a daily book. No result changes.

**What to do differently:** in step 6, hand the attribution library the book's daily weights from the
backtest, never `Portfolio/portfolio_weights.csv`. In step 4, build a Portfolio Construction method one
rebalance date at a time, on a history cut before that date. If you trimmed `apm.yml` to some
packages, `universe` and `portfolio-construction` can now be named.

### Changed

* **`portfolio_construction.py` calls the Portfolio Construction library inside its one signature**
  where the library is installed, instead of being the seam a future library would replace. The
  library is KaxaNuk's own and not distributed publicly yet, so it stays out of `pyproject.toml` like
  the engines, installed by hand and imported behind a guard. Its methods that estimate from a returns
  history use whatever history they are built with, so the module builds one per rebalance date on
  the history before it.
* **The attribution reads the book's daily weights.** Attribution Analysis 0.2.0 rejects a weight file
  that is not a daily series once it spans a year, so `backtest_engine.py` reads the book's daily
  weights back from the engine and `attribution_analysis.py` shapes them. The README's four shared
  modules say so; on [`example`](../../tree/example) the module descriptions and the notebook's
  handoff table do too.
* **`SETUP.md` step 4 and `apm.yml` list the published packages** — `common`, `universe`,
  `data-curator`, `portfolio-construction`, `backtest-engine`, `attribution-analysis` and
  `investment-lab` — in the order of the steps they serve.

## 0.7.4 (2026-09-17)

**PATCH** — the template reads in the order a newcomer needs it, and a repository made from it says
what comes after setup and stays true about itself. No result changes.

**What to do differently:** after setup, start at `OBJECTIVE.md`; the order after it is *Starting
your own strategy* in the template's README, which now follows *Setup* directly. In step 5, put the
README's status line in `AGENTS.md`'s banner and rename `name` and `author` in `apm.yml`, and commit
all four files together.

### Changed

* **`README.md` puts the newcomer's path first**: what the template is for and what it needs, the
  install line, the eight steps, *The tools*, *Setup*, *Starting your own strategy* and *The
  documents*; *What is in here*, *The six Lab modules* and *The conventions worth keeping* follow as
  reference for when the work reaches the universe and the data. The paragraph on `main` and
  `example` moves below the install line, and the first lines say that building the data needs a
  provider key and that steps 5 and 6 need the licensed engines.
* **The order of work says what it is before it starts.** Its eight items are named as the order of
  work, not the eight steps; the files it names are said to be on `example` before the list, not
  after; item 3 requires delisted names in the seed; item 5 is headed by the benchmark choice it
  asks for first.
* **`AGENTS.md` holds inside a strategy repository.** It pointed at a local `README.md` that step 5
  replaces, said `main` holds no strategy, and put issues on KaxaNuk's project. It now points at the
  template's README, says what `main` and `example` are on the template and in a strategy
  repository, states that `main` is never merged into `example`, and marks example content only on
  `example`. Its banner no longer says every file is a description on a branch whose folders hold
  `.gitkeep`.
* **Setup step 5 hands over a next step.** The strategy README it writes links to the order of work
  and names `OBJECTIVE.md` as next, and so does the agent's hand-over; step 5 also carries the
  status line into `AGENTS.md` and the owner's name into `apm.yml`, whose comment asking for that
  is gone.
* **`SETUP.md` is shorter before its first command**: the folder rule is two paragraphs, the skills
  step says what APM and a skill are, the keys step names each key, and the paragraph for somebody
  who needs no research process is one sentence.
* **`OBJECTIVE.md` marks all its guidance in italics** and has the fifth part its closing table
  lists, *Where each half is named*, which is where the `c_*` and `r_*` columns are now asked for.
* **`RESULTS.md`'s comparison rule says what to compare**: a winner's Sharpe with its own
  experiment's control, and `vs control` across experiments.
* **The six Lab modules are numbered by the step they belong to**, 3 to 6, not 1 to 6 beside a step
  table where step 1 is the Bibliotheca, and the licensed engines point at the skills that install
  them.

### Fixed

* **The two-command lines in `SETUP.md` step 5 and `README.md`'s fetch are split in two**: `&&` is a
  parse error in Windows PowerShell 5.1, which step 1 names as the shell the Claude app and Codex
  drive on Windows.
* **`SETUP.md` says `uv` uses Python 3.12 if it finds it**, and downloads 3.13 only if neither is
  there; `pyproject.toml` allows both.
* **`AGENTS.md` puts the benchmark in `JOURNAL_1.md` once `BRAINSTORMING_1.md` has chosen it**, and
  lets that entry come before `BLUEPRINT_1.md`, which is otherwise still the first commit on an
  experiment's branch; it named the journal as where the benchmark is chosen.
* **`RESULTS.md` says *Known limitations* is not empty**, and `.gitignore` and `AGENTS.md` point at
  files a strategy repository still has.

## 0.7.3 (2026-09-16)

**PATCH** — the public `example` is the worked strategy, and the documents stop contradicting each
other about it and about the order of work. No result changes.

**What to do differently:** read `example` as `liquid-momentum` worked through the process, its own
lines between example markers; copy the shape from it and delete what is the strategy's — the
fenced content, the seed, the notes under `Bibliotheca/Papers/` and the entries in
`Bibliotheca/LOG.md`. Set nothing up twice: a repository with `.venv/` is set up, with or without
`apm_modules/`.

### Changed

* **`example` holds `liquid-momentum`.** 0.7.0 said it held no strategy; it now carries one, worked
  through the process step by step, public beside `main`, so the shape can be read rather than
  imagined. `README.md`, `SETUP.md` and `AGENTS.md` describe the branch that way, name the example
  markers, and say what to strip when a file is brought across.
* **`OBJECTIVE.md`'s header says before any paper is read**, where it said before the backtest —
  the later deadline let the reading come before the claims — and its guidance names what a claim's
  evidence is at each step: the question that would settle it, then the notes, then `RESULTS.md`.
* **The researcher paragraph in `README.md` follows the order of work**: the claims are drafted from
  the owner's words before any paper, and their evidence rewritten from the notes afterwards. It
  said the claims were drafted from the notes.
* **The eight steps say which numbering they use.** Item 4 runs *process* steps 2 and 3 — Universe
  and Data — and item 5 cites a note from the reading in item 2, so the two numberings no longer
  read as one. Item 5 names the one entry that comes early: `BRAINSTORMING_1.md`'s benchmark
  choice, before `BLUEPRINT_1.md`, because Experiment 1 is the benchmark.
* **`experiment-lifecycle` is named with the package that carries it**, `investment-lab`, in
  `README.md` and `SETUP.md`; a reader who trims `kaxanuk` to a subset can now keep it. `apm.yml`,
  `README.md` and `SETUP.md` promise one skill package per Lab library *as each is written* — three
  of the six libraries have one today.
* **A column with a setting an experiment will sweep lives in the Refinery**, whether it is fitted
  or a window. `README.md`'s prefix table and its rule admitted only a rank, a breadth reading or a
  fitted model to `r_*`, and sent every other per-security quantity to the Curator — where a sweep
  costs a download.
* **Graduation criterion 3 demands what the process produces**: the trial count published beside
  the winner, and the sign-off saying whether the deflated figure was also computed. It demanded a
  deflated count no stage computes, and `FINDINGS_N.md` gains the section `RESULTS.md` compiles the
  count from. The step descriptions on `example` stop contradicting the README: the universe
  notebook talks to the provider too, a window to sweep lives in the Refinery, the null VWAP is one
  provider's habit rather than every provider's, `Universe/Charts/` is gone, and step 8 is funding,
  wherever the desk is.
* [`example`](../../tree/example) takes the same text, and its notes, notebooks and journal stop
  saying the branch is private or that a filled-in copy is elsewhere.

### Fixed

* **The first-run test in `AGENTS.md` is `.venv/` alone.** It also named `apm_modules/`, so a
  repository whose owner answered *no* to the skills — which `SETUP.md` calls a working repository —
  was reported as not set up in every session. The same block says *the commands in it*, not *four
  commands*: the count depends on whether the clone and the README step are included.
* **`.gitignore` names `CLAUDE.local.md`** — the per-machine fallback KaxaNuk-Researcher's
  invitation describes, which holds an absolute path to one machine — and the folders the other
  APM targets write: `.gemini/`, `.opencode/`, `.windsurf/`. `SETUP.md` invites those targets and
  then says anything else in `git status` is a mistake.
* **`SETUP.md`'s example for a project that is not built from this template** no longer prefixes
  `apm` with `uv run`, which only works inside this repository's `.venv/`.
* **`SETUP.md`'s last paragraph points at the template's README** for the order of work, since
  step 5 replaces the strategy's README with one that links there.
* **`apm.yml` and `pyproject.toml` carry the changelog's number.** 0.7.1 and 0.7.2 left them at
  0.7.0.

---

## 0.7.2 (2026-09-16)

**PATCH** — the order a strategy is built in starts with the objective, before any paper. No result
changes.

**What to do differently:** start a strategy with `OBJECTIVE.md` — the idea and its claims — and
read for those claims before choosing the investable universe, which is now step 3 of the order
rather than the first thing done.

### Changed

* **`README.md`'s *Starting your own strategy* is the order of work, in eight steps.** The objective
  before any paper; the objective fine-tuned by reading for each claim, the sources that argue
  against it included; the investable universe; the data, in the order the Data stage already gave;
  `BLUEPRINT_1.md` before the rule, every prediction citing a note or an analyzer measurement; the
  broad reading and brainstorming; the cycle of portfolio construction, backtest and attribution
  until it is finished; and every finished cycle into `RESULTS.md`, kept or rejected. It listed the
  universe first, but the claims decide what the universe has to contain, and reading with no claim
  to read for has no stopping condition.
* **Step 1 of the eight is the idea and its claims first, then the literature that argues with
  them**, where it read *a literature review with a thesis at the end of it* — the order this change
  reverses. Its row names `OBJECTIVE.md` beside `Bibliotheca/`.
* **`SETUP.md`'s last paragraph** names the objective as the first thing to do, where it named the
  universe.
* [`example`](../../tree/example) takes the same text, and its `BIBLIOGRAPHY.md` plain-words line
  to match.

---

## 0.7.1 (2026-09-11)

**PATCH** — what a `Bibliotheca/` holds, now that a researcher writes its notes a chapter at a
time. No result changes.

**What to do differently:** keep the PDFs beside their notes and let git ignore them, along with
`Bibliotheca/Extracts/`, where the researcher's script leaves a book's chapters as text. A book is
a folder — `Books/Author_Year_Title/INDEX.md` for the chapter table, one file per chapter read —
and `Bibliotheca/Knowledge/` is gone: the notes beside the sources are the library, `BIBLIOGRAPHY.md`
is its index and `Bibliotheca/LOG.md` its record. The files themselves are on
[`example`](../../tree/example).

### Added

* **`AGENTS.md` says who writes a note:** a person, or a researcher with `read`, after a plan and a
  go; whoever writes a note adds its row to `BIBLIOGRAPHY.md`. It was the one step-1 document the
  table did not name.
* **`.gitignore` keeps the PDFs and the extracts out**, as step 1's own section. Licensed material
  is not redistributed by a clone, and the extracts regenerate with one command.

### Changed

* **`README.md`'s `Bibliotheca/` row describes the folder as it is now** — notes beside their PDFs,
  a book as a folder of chapters, `LOG.md` — and its researcher section says what the companion
  actually does here rather than that it is being built. `KaxaNuk/KaxaNuk-Researcher` 0.3.0 is the
  version that writes these notes.

---

## 0.7.0 (2026-09-10)

**MINOR** — `main` is the shape and nothing else: six folders and the documents at the root. Every
file the process expects inside those folders moved to the public `example` branch, unchanged.

**What to do differently:** `main` no longer ships `Experiment_1`, the drivers, the notebooks or the
shared modules. Bring a file across from `example` when you need it — `README.md` gives the one
command — or let the `experiment-lifecycle` skill scaffold an experiment.

### Removed

* **Everything below the six folders**, moved to `example` as it was: `Bibliotheca/`'s index,
  `Knowledge/`, `Notes/`, `Papers/` and `Books/`; `Universe/`'s seed and notebook; `Data/`'s three
  drivers, the two `custom_calculations.py` and the data directories; `Experiments/`' four shared
  modules and `Experiment_1/`; `Paper_Trading/`'s gate and scripts. `Config/.env.template` stays,
  because setup needs it. A reader opening `main` now sees the shape in one screen, and a reader
  who wants the files finds all of them on one branch rather than half here and half there.

### Changed

* **`README.md`'s *What is in here* is the one place the folder contents are written down** — a
  table per folder saying which step owns it, what belongs in it and what is committed. The old
  tree listed files that are no longer on `main`.
* **`README.md`'s Setup section is a pointer to `SETUP.md`**, with no commands of its own. Two
  copies of the same commands had already started to differ.
* **`example` is public, in this repository, beside `main`.** `README.md`, `SETUP.md` and
  `AGENTS.md` said it was private; it holds no strategy, so there was nothing to keep private. A
  strategy worked end to end still stays in KaxaNuk's own repositories.

---

## 0.6.0 (2026-09-06)

**MINOR** — one prompt sets a strategy up from nothing. *Please help install
`https://github.com/KaxaNuk/KaxaNuk-Research-Process`* is now enough for an agent with no other
context, and the manifest names one package so the template cannot go stale.

**What to do differently:** the skills command is `uv run apm install --target claude` (or `codex`),
not a bare `apm install`, and there is nothing to install by hand before `uv sync` — not even Python.

### Changed

* **`SETUP.md` was run as an agent would run it, and rewritten where it broke.** Handed only the
  URL, an agent does not know the strategy's name — it now asks, and decides the root from what the
  current folder holds. `apm` lives inside `.venv/` and is not on a fresh terminal's path, so every
  skills command is `uv run apm …`. The fresh-history sequence is given in PowerShell as well as
  bash, because that is what the Claude app and Codex drive on Windows. A first commit on a machine
  that has never committed fails for want of a git identity; the agent asks for one and sets it for
  the repository only. Prerequisites shrink to git and uv, each with its one-line installer — `uv`
  downloads Python 3.13 itself. A hand-over paragraph says what the agent reports and where it stops.
* **`apm.yml` names one package, `kaxanuk`.** It is every KaxaNuk package under one name, and it
  resolves transitively — verified. The template listed four packages by hand and was already stale:
  `attribution-analysis` had shipped and a fresh install missed it. Replace the line with the packages
  you want if you want fewer.
* **The skills question has an answer when the request already gave one.** *Install it and the
  skills* is consent and the agent runs it; a bare *set this up* still gets asked. `AGENTS.md` and
  `SETUP.md` say the same rule.
* **A plain clone ends with no remote, and `SETUP.md` now says so** — GitHub Desktop, *Add existing
  repository*, *Publish*. The user's to do, not the agent's.

---

## 0.5.1 (2026-09-06)

**PATCH** — documentation. `SETUP.md` says what a finished setup actually leaves behind.

**What to do differently:** commit `uv.lock`. `uv sync` writes it, the template ships without one on
purpose, and your repository keeps it — it pins the versions a result came from.

### Fixed

* **The "what done looks like" check said `git status` would be clean; a real run leaves `uv.lock`
  untracked.** Running the file end to end from a fresh clone is what caught it, which is the reason
  the check is in `SETUP.md` at all.

---

## 0.5.0 (2026-09-06)

**MINOR** — the repository now carries its own setup instructions and declares which agent skills it
wants. No result changes; nothing in the pipeline moved.

**What to do differently:** set a strategy up from [`SETUP.md`](SETUP.md) rather than from a prompt
held in another repository. `apm install` needs no arguments, and it is a question you get asked
rather than a step you have to run.

### Added

* **`SETUP.md` — the whole of setup in one file**, written so an agent can follow it end to end:
  getting the repository (the template button, `gh repo create`, or a plain clone with a fresh
  history), the one-folder rule, `uv sync`, the credential copy, and — last, and as a question — the
  agent skills. It replaces the `start-a-strategy` prompt that lived in `KaxaNuk/KaxaNuk-APM`, on the
  rule that **the instruction to install a thing belongs with that thing**. A bootstrap you can only
  reach after installing the tool it bootstraps is a bootstrap that gets pasted from a URL.
* **`apm.yml`, committed.** It names the KaxaNuk packages this repository wants, so `apm install`
  takes no arguments and nobody types a package name. It carries no `targets` key on purpose: the
  template serves Claude Code, the Claude app, Codex and Cursor alike, so the target is set on the
  machine or passed per command.

### Changed

* **`.gitignore` stops ignoring `apm.yml`**, and says why: the manifest is a declaration, like
  `pyproject.toml`, while everything APM downloads and writes — `apm_modules/`, `.claude/`,
  `apm.lock.yaml` — is build output, ignored the way `.venv/` is. **A clean `git status` after a full
  setup is the test** that the split is right.
* **`AGENTS.md` opens with a *First run* block**, before anything about branches. An agent that finds
  no `.venv/` or `apm_modules/` offers `SETUP.md` instead of starting work in a repository that has
  not been set up, and the two rules it must not get wrong are restated there: never print a value
  from `Config/.env`, and ask before installing the skills.
* **`README.md`'s Setup section is three commands and a link.** One source, so the two cannot drift.
* **Python is `>=3.12,<3.14`, and 3.13 is the one to install.** The ceiling is the Backtest
  Engine's: it is documented for 3.12 or 3.13, and every performance figure here comes from that
  engine, so a version it cannot be installed beside is a version that cannot finish the pipeline.
  The Data Curator allows 3.12 to 3.14, which leaves 3.13 as the version that satisfies both. Ruff
  targets `py313` to match. Widen it when the engine supports 3.14.
* **`SETUP.md` says to clone somewhere short on Windows.** APM stages downloads several directories
  below the root, so a deep synced path fails part-way through with `WinError 3: The system cannot
  find the path specified`. The same install from a short path succeeds, which is why the message is
  worth naming: it reads like a missing file, not like a path-length limit.

---

## 0.4.1 (2026-09-05)

**PATCH** — documentation. `README.md` now states the setup order and the layout it has to produce.
No result and no file in the pipeline changed.

**What to do differently:** set a strategy up in **one** folder. The clone is the root; `uv sync`,
`apm init` and `apm install` all run in it, and the agent tooling lands beside the process folders
rather than in a directory above them.

### Changed

* **`README.md` gains an ordered Setup** — the repository named after the strategy, cloned, then
  `uv sync`, `apm init -y --target claude`, `apm install KaxaNuk/KaxaNuk-APM/common`, then the
  credential file. The order is a dependency: `apm-cli` arrives with the `dev` group, so the
  environment has to exist before APM can be initialised.
* **The setup section shows the root it should produce**, and names the failure it is there to
  prevent: a wrapper folder holding the clone. Initialising APM in an empty wrapper writes a second
  `apm.yml`, a second `.claude/` and a `requirements-dev.txt` that only exists because the wrapper
  has no `pyproject.toml` — and Claude opened at the wrapper reads that empty setup and never sees
  the research tree.
* **"The tools" moved above "Setup"**, so the README reads install-once, then set-one-strategy-up,
  then start it. The APM paragraph says where the packages land rather than only how the CLI
  arrives.

---

## 0.4.0 (2026-09-04)

**MINOR** — `main` becomes a description-only template. **There is no code on it any more:** every
file is a short statement of what is expected in it.

**What to do differently:** nothing on `main` runs. Read it to learn the shape, fill it in with your
own idea, or read the `example` branch KaxaNuk keeps beside `main` for one strategy worked end to
end.

### Added

* **`LICENSE` — MIT**, the Data Curator's licence, so the template can be public, forked and
  contributed to without friction. `main` lives at `KaxaNuk/KaxaNuk-Research-Process`.
* **The tools, and a researcher beside the process.** `README.md` names the four tools — GitHub
  Desktop, PyCharm, Claude, and the APM packages through which Claude learns the six modules — and
  points at `KaxaNuk/KaxaNuk-Researcher`, a companion that reads a strategy's `Bibliotheca/` and
  drafts the hypothesis in each blueprint from it.
* **Attribution in two layers and a third pass.** `AGENTS.md` now says what each layer answers:
  Brinson-Fachler names the lever that moved, the factor model separates compensated tilts from
  idiosyncratic alpha, and Brinson-Fachler on the residual says whether the Sharpe survives once
  the factor turns. The notebook, the module and the gate say the same.

### Removed

* **All executable code.** The Curator and Refinery drivers, the four shared experiment modules,
  the two calculation modules and every notebook code cell are now docstrings and markdown. A template whose example code has to be
  deleted before you can start is a template that gets started by deleting things.
* **The nine Bibliotheca notes and the lockfile** — they belong to a filled-in repository, and they
  are on `example`.
* **The dev container** and its Docker build context. Setting the environment up is two commands,
  and a container that has to be rebuilt whenever the process changes is a second thing to maintain.

### Changed

* **Every remaining file describes what is expected in it**, in the same shape: what the stage is in
  plain words, what it produces, what it prevents, and the sections it owes. Learn the shape once.
* **`README.md` rewritten around the eight steps**, each with its plain-words sentence, its output
  and the failure it prevents, plus the six Lab modules mapped one per stage and the conventions
  worth keeping when two people share a tool.
* **`AGENTS.md` cut roughly in half.** The five ways a backtest lies are one table — the lie, what
  the process does, what it still does not do. Everything the README covers was removed rather than
  restated.
* **The source-note convention moved to `Bibliotheca/BIBLIOGRAPHY.md`**, next to the notes it
  governs. Its Part 0 keeps the lineage the process descends from, as provenance rather than notes.
* **`Universe/Investable_Universe.csv` requires only `main_identifier`** — the name the Data Curator
  asks a provider for. Every other column is yours, so an equity, ETF, FX, crypto or futures seed
  runs the same process.
* **`Config/.env.template` carries the Data Curator's provider keys**, not one.
* **Joined classification columns are prefixed `current_`**, not suffixed `_current`, so every column
  family is a prefix, and the prefix alone says which stage owns a column and whether it is
  point-in-time.
* **Bibliotheca notes carry their four fields as frontmatter**, so a tool can index what cites
  what, and **blueprint predictions cite a note or a measurement** — never nothing.

## 0.3.0 (2026-09-04)

**MINOR** — the template stops being US-equity-shaped, gains a fourth shared module, and splits into
two branches: `main` is the process with nothing in it, `example` is one strategy worked end to end.

**What to do differently:** the universe is now a CSV whose only required columns are `ticker` and
`name`, so the repository is multi-asset by default. Name your signal in two places —
`ELIGIBILITY_COLUMN` in `Data/analyzer.ipynb` and `SIGNAL_COLUMN` in the experiment notebook — and
the benchmark rule runs without being written.

### Added

* **`Experiments/portfolio_construction.py`** — step 4, behind one swappable signature: given the
  securities eligible today and a returns history already cut off before today, return weights
  summing to **at most** one. `equal_weight` and `inverse_volatility` ship; a minimum-variance
  optimiser, hierarchical risk parity, or a call into the KaxaNuk Portfolio Construction library are
  the same shape, so swapping one is one line in the rule cell.
* **`Experiments/attribution_analysis.py`** — step 6, split out of the engine so the two KaxaNuk
  libraries live in one module each. It owns the shaping of hand-supplied index data into the tables
  the library auto-detects, and reports which of its four inputs are missing before it tries. Getting
  that layout wrong makes the loader read the attribution transposed rather than fail, which is why
  the shaping is not left in a notebook.
* **A benchmark rule that works out of the box.** Section 2 of the experiment notebook holds
  everything the signal calls eligible, equally weighted, cash for the rest — event-driven, one day
  of lag. It runs as soon as `SIGNAL_COLUMN` is set, because a benchmark you have to write before you
  can measure anything is a benchmark that never gets written.
* **A run order that is stated in seven places.** `README.md` numbers the six commands, and every
  file in the pipeline says where it sits in that order in its first paragraph, so wherever you land
  you know what must have run before it.
* **The branching model, written down.** `main` (the template), `example` (one strategy, for reading)
  and `issues/<number>` cut from `main` and merged back into it — one per issue on the GitHub
  Project, opened before the branch because the issue is where the reasoning lives.
* **Example markers.** `# --- example: begin ---`, `<!-- example: begin -->` and
  `# EXAMPLE-ONLY CELL` mark any line that belongs to a worked example rather than to the process, so
  the two branches can be told apart by reading rather than by diffing.
* **A step-3 findings section in `RESULTS.md`.** Notebook outputs are stripped before committing, so
  a measurement that lived only in a cell output did not survive the commit. Findings from the Data
  stage now have a durable home.

### Changed

* **`Universe/Investable_Universe.csv` requires only `ticker` and `name`.** Every stage reads it
  without knowing what is in it, so a crypto, FX or futures seed runs the same pipeline. The 787-row
  US-equity seed is gone.
* **`Data/curator.py` rewritten** — 851 lines to 652, and the reduction is the smaller half of it.
  Work is handed out one identifier at a time through a plain thread pool with thread-local
  providers, replacing a chunked worker scheme, a shared mutable tally object and a lock-guarded
  progress counter; `download_identifier` now returns an outcome string instead of mutating shared
  state. An empty universe file is reported as a sentence rather than a traceback.
* **`Data/refinery.py` deletes refined files for securities no longer in the universe.** Leaving
  them was the worst kind of bug this stage can have: every cross-sectional column is computed over
  the securities present, so a stale file carries ranks taken against a universe that no longer
  exists, and anything reading the directory silently averages two incompatible cross-sections. It
  produced a plausible number and no error.
* **The daily return moved from the Refinery to the Curator**, as `c_return_1d`. It is a function of
  one security's own history, so it was in the wrong stage.
* **`Data/refinery.py` joins whatever the security master classifies by**, reporting and skipping a
  column the master does not carry instead of joining it in as nulls. The `sector`/`industry`
  hard-coding is gone; the `_current` suffix rule that made it safe stays.
* **The shared modules are renamed for what they hold**: `panel.py` is now `securities_panel.py` and
  `engine.py` is now `backtest_engine.py`, joined by the two new modules — so `Experiments/` reads as
  panel in, weights, engine out, attribution.
* **`securities_panel.py` names no classification column in `BASE_PANEL_COLUMNS`.** Classification is
  optional and discovered from the files, and a missing column raises a readable error naming it
  rather than failing inside `read_csv`.
* **`Universe/universe.ipynb` rewritten**, from 49 cells to 20, and no longer equity-shaped. It now
  answers the question everybody forgets: **when does each security become usable?** A five-year
  warm-up moves the honest start of a backtest by five years, and nothing else in the pipeline says
  so.
* **`Data/analyzer.ipynb` rewritten** around the information-coefficient table, with the two
  questions any signal owes an answer to written into its header: does it separate anything, and if
  it is fitted, what is look-ahead worth?
* **`AGENTS.md` cut from 624 lines to about 380.** Everything the README covers — the eight steps,
  the column convention, setup, credentials, the shared modules — was removed rather than restated.
  Versioning moved here, to the file that already explained it.
* **`README.md` rewritten as the entry point**: six numbered steps that run the pipeline, a
  walkthrough of the eight process steps in the order to do them, and one table saying where each
  kind of logic goes. **The run order is stated as a dependency**, because the universe notebook sits
  between two Data commands and running the refinery early does not fail — it silently drops columns.
* **The invariant that weights sum to 1.0 is now "at most 1.0".** A strategy that can go to cash
  cannot satisfy the stricter form, and the engine already parks the residual in a real, priced
  instrument.
* **The bar in `AGENTS.md` gains a clause:** never choose a parameter on the metric it will be judged
  by. Choose it on a property of the signal — persistence, coverage, turnover — and publish the
  sweep.

### Removed

* `stage_supplied_price_series` and its engine-column fallbacks from the Curator. It staged a
  hand-supplied index price series into the market-data directory; machinery kept for a file that
  does not exist teaches the reader to keep machinery for files that do not exist. The drop-zone
  directories and the *what is missing* report stay.
* The `sector_sample` download mode, and the 787-row US-equity universe with it.

## 0.2.0 (2026-09-03)

**MINOR** — additive. The Bibliotheca gains the two books whose method the process runs, and the
lineage the process descends from.

### Added

* **Part 0 of `Bibliotheca/BIBLIOGRAPHY.md` — where the process comes from.** Fifteen questions the
  field asked in order, who answered each, what it settled, and which step or rule of this process
  descends from it. Provenance, not notes.
* **Two book notes**: Paleologo (2021) — total PnL as an idiosyncratic series plus a factor series,
  selection, sizing and timing by counterfactual books, and why a factor model built on relative
  factors is blind to an absolute rule; and Grinold & Kahn (2000) — the information coefficient, the
  fundamental law, and the information horizon behind the analyzer's decay chart.
* Part 5 states the one control with no paper behind it — look-ahead — rather than citing a weak fit.

---

## 0.1.0 (2026-09-03)

**MINOR** — the template instantiated. No strategy, no data, no result: the KN Research Process with
nothing in it yet.

### Added

* The eight-step **KN Research Process** as a folder structure, steps 1-7 inside the repository and
  step 8 outside it. Each stage owns its outputs and reads only from the stages above it.
* **Four control documents at the root** — `OBJECTIVE.md`, `RESULTS.md`, `CHANGELOG.md`, `AGENTS.md`
  — with stated contracts, plus `README.md` and a one-line `CLAUDE.md`.
* **`Experiments/Experiment_1/`**, the benchmark slot, with its four per-experiment files and a
  notebook whose section contract leaves exactly one cell — the rule — to the strategy.
* The two shared modules, `Experiments/securities_panel.py` and `Experiments/backtest_engine.py`, and the Data stage's
  three blocks.
* `Universe/universe.ipynb` and the 787-row `Universe/Investable_Universe.csv` seed.
* `Bibliotheca/` with the note convention and **seven research-integrity notes**, one per control
  `AGENTS.md` claims.
* `Paper_Trading/BITACORA.md` with the five-criterion graduation gate, and two skeleton scripts
  carrying their contracts as docstrings.
* Dev container, `Config/.env.template`, Ruff configuration and `.gitignore`.

### Provenance

Extracted from **Golden-Flow 0.9.0** (commit `10a0d6b`), the KaxaNuk Investment Lab's reference
implementation, on 2026-09-03. Everything specific to that strategy was removed; everything the
process itself needs was kept.
