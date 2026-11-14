# Journal — Experiment 1

> **Append-only, dated, oldest first.** Every iteration of this experiment, in the order it
> happened. Maintained by the AI as work proceeds.
>
> **Earlier entries are never edited.** The one exception is correcting an error, and the correction
> is written as a new entry saying what was wrong — not by rewriting the original.
>
> The hypothesis is in [`BLUEPRINT_1.md`](BLUEPRINT_1.md); what to try next is in
> [`BRAINSTORMING_1.md`](BRAINSTORMING_1.md); the results that survive are in
> [`FINDINGS_1.md`](FINDINGS_1.md).

**Paths and figures inside entries are as they were written.** Where a path has since moved the
entry is left alone — it was correct on its date.

**Repository-level history belongs here** — choosing the benchmark, the data step, the architecture.
Experiment 1 is the declared benchmark and therefore the shared context; later experiments' journals
point here rather than copying it.

**Entry format:**

```
## YYYY-MM-DD — short topic

- Idea / question:
- What we tried / considered:
- Outcome / decision:
- Open threads:
```

---

## 2026-10-07 — el repositorio, instanciado como copia: la variante anual (MSCI)

- **Idea / question.** Correr la primera prueba de `Quality_Momentum_Primera_Prueba.pptx` dentro de
  las etapas de la plantilla, con fundamentales anuales como pide la metodología MSCI Quality de
  mayo de 2025.
- **What we tried / considered.**
  - **El origen.** Este repositorio es una copia de `z-valor-momentum-quality`, tomada en su commit
    5c56196. Esa estrategia se creó desde la plantilla en dbc351c, y la copia trae su
    `OBJECTIVE.md`, sus dos notas de `Bibliotheca/` y su semilla.
  - **Lo que se trajo.** El modelo del prototipo p. 0.002 se trajo a las etapas en 8fc72e7: el
    Curator, la Refinery, el analyzer y las secciones 0 a 4 de `experiment_1.ipynb`.
  - **El entorno.** Se construyó en 1370ba3, con `uv sync` y Python 3.13.2.
  - **La comprobación.** La Refinery reproduce el prototipo exacto: el mismo panel de 181,324 filas,
    el mismo top 20 en las 45 fechas y una diferencia de 0.0 en los pesos HRP.
- **Outcome / decision.** La regla de la sección 2 quedó escrita antes del blueprint. El blueprint
  lo declara en vez de rehacer el orden, por decisión del dueño, y el motor no ha corrido nunca.
- **Open threads.** `OBJECTIVE.md` sigue sin el porqué de la combinación y sin la medida de calidad
  en palabras del dueño.

## 2026-10-07 — la etapa de datos: solo la base descargada

- **Idea / question.** ¿Con qué base se corre la primera prueba?
- **What we tried / considered.**
  - **La base.** Los parquet de Sharadar en
    `<LOCAL_DATA_PATH>`,
    con 7,747 archivos y 9.4 GB, más `tickers_bulk.csv`.
  - **El hueco frente a la semilla.** La semilla tiene 17,029 acciones comunes domésticas, y a la
    base le faltan 9,286.
  - **La alternativa.** Completar el hueco con una descarga de FMP.
- **Outcome / decision.** El dueño eligió correr únicamente con la base descargada («correla
  unicamente con la base descargada»).
  - **El hueco se acepta y se nombra.** Faltan las acciones cuya etiqueta `scalemarketcap`, fijada
    al final de su historia, es micro o nano. Eso incluye a las que fueron grandes o medianas y se
    encogieron antes de caer, que el universo del 85 % habría tenido en sus fechas buenas.
  - **Lo que no se sabe.** Con esta base no se puede medir el efecto, ni su signo.
  - **Lo que midió la Refinery** (analyzer, sección 1): 0 archivos con error, 0 filas de estado
    financiero antes de su publicación (D1) y una mediana de rezago de publicación de 40.5 días.
  - **Lo que se anula y lo que no.** Los 3,429 días con errores de precio (D5) se anulan como días,
    no como acciones, en la señal. Los archivos de precios del motor no se limpian.
- **Open threads.**
  - **La versión de los estados.** D2 da 0.2 % de trimestres con más de una versión, y no se sabe si
    la única versión es la original.
  - **El sector de hoy.** D6 da 0 %: el sector es el de hoy.
  - **Los saltos en los precios del motor.** Falta tratar los saltos de D5 en esos precios; el
    blueprint fija la regla.

## 2026-10-07 — el benchmark: el libro de mercado y SPY

- **Idea / question.** ¿Contra qué se mide el Experimento 1?
- **What we tried / considered.** Las candidatas están en `BRAINSTORMING_1.md`, en la entrada del
  mismo día.
- **Outcome / decision.** El dueño eligió los dos.
  - **El principal es `mercado`.** Pondera por capitalización todo el universo elegible de cada
    fecha, con las mismas fechas, los mismos costos y el mismo motor que el libro.
  - **La referencia externa es SPY con dividendos.**
  - **El Experimento 1 queda como el benchmark declarado** de los experimentos que vengan.
- **Open threads.** Bajar SPY de FMP necesita su propio visto bueno. Hasta entonces, cada cifra del
  Experimento 1 se reporta solo contra `mercado`.

## 2026-10-12 — la construcción, medida antes del blueprint

- **Idea / question.** ¿Qué libros produce la regla, antes de pasar por el motor? Es la sección 3
  de `experiment_1.ipynb`, sobre pesos objetivo, sin ningún retorno.
- **What we tried / considered.**

  | Libro | Acciones por fecha | Acciones distintas | Rotación por rebalanceo | Mayor peso de un sector: mediana | Mayor peso de un sector: máximo |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | `quality_momentum` | 20 | 346 | 0.727 | 0.300 | 0.700 |
  | `quality_solo` | 20 | 192 | 0.364 | 0.250 | 0.350 |
  | `momentum_solo` | 20 | 482 | 0.835 | 0.350 | 0.650 |
  | `mercado` | 466 | 1,268 | 0.089 | 0.214 | 0.456 |

  - **La población compartida.** Los tres puntajes existen en las mismas 16,869 filas (acción y
    fecha).
  - **Las 14 exclusiones.** La reconciliación excluye 14 posiciones por nombre, por no tener precio
    en los 5 días siguientes a la operación: 1 de `quality_momentum`, 2 de `momentum_solo` y 11 de
    `mercado`, casi todas empresas adquiridas.
  - **Los precios.** Las 1,268 acciones que pasan por algún libro tienen precios para el motor.
- **Outcome / decision.** Quedan registradas para que el blueprint las cite. No son predicciones:
  son propiedades de la regla.
- **Open threads.** Ninguno.

## 2026-10-12 — las decisiones del dueño antes del blueprint, y el IC

- **Idea / question.** El crítico del primer borrador hizo 18 objeciones. Algunas pedían una
  decisión del dueño.
- **What we tried / considered.** Las respuestas del dueño:
  - **La razón económica:** «La prima pagaría un riesgo ya que no se tiene el corto cuando el
    mercado va a la baja».
  - **La razón de la combinación:** «Rinde más ya que de acuerdo con el paper quality solo long no
    es eficiente a comparación de long-short, por eso se agregó Momentum, ya que quality es la única
    excepción», apoyada en la nota de Blitz et al. (2020).
  - **El sector de hoy:** se mantiene el z de Quality dentro de `current_sector`, como en el código
    original y el deck, con su advertencia.
  - **Los pesos:** las 20 acciones a peso igual, y HRP entre las señales, como en el deck.
  - **Los controles del claim 1:** el dueño pidió las dos versiones de peso igual.
    - `mercado_igual`: todo el universo elegible a peso igual.
    - `poblacion_igual`: solo la población con puntaje, a peso igual.

    Con `mercado` y el libro forman una escalera en la que cada peldaño cambia una sola cosa: la forma
    de pesar, el filtro de los cinco descriptores y la señal. `poblacion_igual` es el control que
    decide el claim, porque difiere del libro solo en elegir 20 por puntaje, como señaló el crítico.
  - **El orden:** primero el IC (sección 4 del analyzer) y después el blueprint.
  - **El kill switch:** «el combinado no le gana al mejor factor solo», medido con el IR frente a
    `mercado`.
- **Outcome / decision.**
  - **El IC se midió en 07cc9fd** (versión 0.12.0), con la regla ya fija.
  - **Lo que dijo.** A 6 meses, dentro de la población de la que elige la regla, ningún puntaje
    ordena los retornos: el combinado 0.004, Quality 0.004 y Momentum 0.005. Sobre todas las
    acciones vivas, las señales sí ordenan.
  - **La regla no cambió.** Lo que mide el IC pasa al blueprint como predicciones en contra.
- **Open threads.** El porqué de la combinación sigue abierto (*Open questions*, 1, del blueprint).

## 2026-10-12 — el motor instalado, y la comisión calibrada antes de congelarla

- **Idea / question.** ¿Cuánto cobra `commission_cents = 0.005` en dólares? El código pide medirlo
  antes de congelarlo en el blueprint (`backtest_engine.configuracion_del_motor`).
- **What we tried / considered.**
  - **El motor.** El dueño instaló el KaxaNuk Backtest Engine **0.67.0** en el `.venv` del
    repositorio. El código se escribió para la 0.66.0.
  - **La calibración.** Dos libros de prueba de una sola acción, AAPL y F, comprados al 100 % el
    2015-01-02 y valuados hasta el 2015-01-30, con los costos del experimento: reserva de 2 %,
    comisión por acción de 0.005 y 5 pb de deslizamiento.
  - **Lo que se leyó.** Corrieron fuera del repositorio, en una carpeta temporal. De ellos solo se
    leyeron `orders_df`, `Commission_df`, `Total_commissions` y `Total_slippage_costs`; ninguna cifra
    de desempeño. No son libros de la estrategia.
- **Outcome / decision.**

  | Libro de prueba | `c_vwap` sin ajustar | Acciones en `orders_df` (ajustadas) | Acciones reales (980,000 / `c_vwap`) | Comisión | Por acción real | Sobre lo operado |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | AAPL | 109.37 | 40,526 | ≈ 8,960 | 44.80 USD | 0.0050 USD | 0.46 pb |
  | F | 15.40 | 118,353 | ≈ 63,646 | 318.23 USD | 0.0050 USD | 3.25 pb |

  - **La comisión.** En la 0.67.0, `commission_cents = 0.005` cobra 0.0050 USD por acción real. Las
    acciones de `orders_df` están en la base ajustada, y la comisión se calcula sobre el precio sin
    ajustar.
  - **El deslizamiento** fue de 489.99 y 490.00 USD: los 5 pb de 980,000.
  - **El valor queda congelado así en el blueprint.**
  - **Dos diferencias con la 0.66.0:**
    - `benchmark_file_name` es obligatorio;
    - el archivo de pesos vertical pide como primera columna `date_column`, aunque la documentación
      del motor dice `date`, y el formato horizontal (`Ticker` y una columna por fecha) funciona.

    `Experiments/backtest_engine.py` tiene que absorber las dos antes de correr la estrategia.
- **Open threads.** Ajustar `configuracion_del_motor` y `escribir_archivo_de_pesos` a la 0.67.0.

## 2026-10-12 — el código del motor, ajustado a la 0.67.0, y un error en la verificación

- **Idea / question.** Las dos diferencias de la 0.67.0 que encontró la calibración tienen que
  entrar al código antes de correr la estrategia.
- **What we tried / considered.**
  - **Los cambios.** `configuracion_del_motor` pasa siempre el benchmark, y
    `escribir_archivo_de_pesos` escribe el formato horizontal.
  - **La prueba.** Un libro de prueba de dos acciones (AAPL y F, 50/50 el 2015-01-02 y 30/70 el
    2015-06-01, valuado todo 2015, con BAC como benchmark) que no es de la estrategia. De él se
    leyeron las llaves de la salida, `orders_df` y la verificación.
- **Outcome / decision.**
  - **Lo que funciona.** El motor leyó el archivo horizontal y rebalanceó en las dos fechas. Con
    benchmark, `portfolio_stats` trae `Information Ratio` y `Tracking Error`, que el kill switch
    necesita.
  - **El error.** La prueba destapó un error de `verificar_corrida`: comparaba los días valuados
    con los días hábiles de lunes a viernes. Un año completo daba 252 de 260 (96.9 %) y salía
    «truncada», así que cualquier corrida de la estrategia habría quedado excluida.
  - **La corrección.** Ahora compara contra los días que cotiza el benchmark: 252 de 252. Es un
    error de código encontrado antes de correr ningún libro de la estrategia, así que no suma al
    conteo de pruebas. La regla del blueprint (99 % de los días y a lo más 5 sin valuar al final)
    no cambia: ahora se mide sobre días de bolsa.
- **Open threads.** El siguiente cambio construye `MERCADO.csv`, `mercado_igual`, `poblacion_igual`,
  las corridas por mitad y la regla de D5.

## 2026-10-12 — lo que declaró el blueprint, construido: controles, D5, mitades y MERCADO

- **Idea / question.** Construir lo que `BLUEPRINT_1.md` declaró en *Rules*, antes de correr
  ningún libro de la estrategia.
- **What we tried / considered.**
  - **Los controles.** `mercado_igual` (`pesos_iguales` sobre el universo elegible) y
    `poblacion_igual` (`pesos_iguales` sobre la población con puntaje), en la sección 2.
  - **La regla de D5.** La Refinery escribe `Data/Refinery/dias_sospechosos.parquet`:
    `custom_calculations.dias_sospechosos`, que es lo que anula `saltos_erroneos` más los saltos
    de más de 0.4 con forma de split. Son 5,462 días en 936 acciones: la unión de los 3,429 días
    anulados y los 2,906 saltos con forma de split de D5. La sección 3.1 los cruza con cada
    tenencia (`backtest_engine.posiciones_sospechosas`).
  - **Los huecos.** `backtest_engine.huecos_al_rebalancear` lista las posiciones que el motor
    rechazaría por no tener precio en un rebalanceo y volver a cotizar después.
  - **Las mitades.** Un archivo de pesos por mitad, partido en la operación de la decisión de mayo
    de 2015, el 2015-06-01.
  - **El benchmark.** `backtest_engine.escribir_benchmark` escribe el valor diario neto de
    `mercado`, llevado a 100, como `MERCADO.csv`, y los otros cinco libros corren contra él en las
    tres ventanas. El motor exige benchmark también para `mercado`: se usa AAPL, que cotiza toda la
    ventana, solo para que corra, y de esa corrida no se lee ninguna cifra contra AAPL.
  - **La prueba.** Se probó con libros de prueba que no son de la estrategia: el motor lee el
    benchmark escrito y devuelve `Information Ratio` y `Tracking Error`.
- **Outcome / decision.**
  - **Huecos:** 0. El motor no debería rechazar ninguna corrida.
  - **Exclusiones por falta de precio:** 33, que son las 14 de antes más 11 de `mercado_igual` y 8
    de `poblacion_igual`.
  - **Posiciones con un día sospechoso:** 10, todas fuera del libro y de los controles de factor.

    | Libro | Decisión | Acción | Días | Primer día |
    | --- | --- | --- | ---: | --- |
    | `mercado`, `mercado_igual` | 2008-05-30 | GNW (Genworth Financial) | 2 | 2008-09-29 |
    | `mercado`, `mercado_igual`, `poblacion_igual` | 2008-05-30 | PLD1 (Prologis) | 2 | 2008-11-12 |
    | `mercado`, `mercado_igual`, `poblacion_igual` | 2008-11-28 | HIG (Hartford) | 1 | 2008-12-05 |
    | `mercado`, `mercado_igual` | 2015-11-30 | DATA (Tableau Software) | 1 | 2016-02-05 |

  - **Lo que parecen.** Probablemente son caídas reales, no errores: tres financieras e
    inmobiliarias en el otoño de 2008, y Tableau tras sus resultados de febrero de 2016. Es el caso
    que el blueprint anticipó: la versión `_sin_d5` las quita, y por eso solo puede hacer más
    difícil confirmar.
- **Open threads.** Antes de correr el motor hay que escribir aquí las entradas de la atribución
  (pistas L3 y L6 del blueprint). Si no, ningún claim pasa de *confirmed as a book*.

## 2026-10-12 — correr antes de fijar la atribución, por decisión del dueño

- **Idea / question.** ¿Se corre el motor ya, o se espera a fijar las entradas de la atribución?
- **What we tried / considered.**
  - **Lo que pide el blueprint.** `BLUEPRINT_1.md` (*Success criteria*, la regla de estado) pide
    escribir aquí las entradas del modelo de factores y del Brinson-Fachler antes de correr el
    motor. Si no están escritas para entonces, ningún claim pasa de *confirmed as a book* en este
    experimento.
  - **Lo que decidió el dueño sobre el benchmark de la atribución.** Es el S&P 500: tenencias
    diarias, retornos y modelo de factores de la KaxaNuk Analytics Factory, que se piden a
    lab@kaxanuk.mx. Todavía no están en el repositorio.
  - **El kill switch no cambia.** Sigue siendo el IR contra `mercado`.
- **Outcome / decision.** El dueño eligió correr ya y agregar el análisis factorial después
  («correr ya, después se agrega el análisis factorial»). Por la regla del blueprint:
  - **En el Experimento 1 ningún claim pasa de *confirmed as a book*.**
  - **La atribución que se agregue después**, con el Brinson-Fachler y el modelo de factores contra
    el S&P 500, se reporta en `FINDINGS_1.md` como descripción. No mueve el estado de ningún claim.
  - **Las pistas L3 y L6 quedan abiertas** para un experimento posterior que fije la atribución
    antes de correr.
  - **`BLUEPRINT_ESCRITO = True`** en `experiment_1.ipynb`: el benchmark y el blueprint ya están
    commiteados.
- **Open threads.** Pedir a KaxaNuk los archivos de la Analytics Factory.

## 2026-10-12 — la corrida: 32 libros válidos, y un error del motor en el IR

- **Idea / question.** Correr la sección 4 completa (`ab64882`): `mercado` primero y cinco libros en
  tres ventanas, tal cual y sin D5.
- **What we tried / considered.**
  - **Las 32 corridas** pasaron `verificar_corrida`: cada una valuó el 100 % de sus días de bolsa
    (5,587 en la ventana completa, 2,769 y 2,819 en las mitades), sin días sin valuar al final.
  - **El error.** Al leer los resultados, el IR no cuadraba con las rentabilidades: el de
    `quality_momentum`, 0.283 con un Tracking Error de 12.85 %, implica una ventaja aritmética de
    3.6 % al año, y el CAGR le gana a `MERCADO` por 0.69 %. El código del motor 0.67.0 lo explica.
    - **Qué hace el motor.** `_prepare_benchmark_data` (en `kaxanuk/backtest_engine/backtest_engine.py`)
      redondea a 2 decimales todas las columnas numéricas del benchmark, `daily_return` incluida, y
      `_generate_metrics` calcula `Information Ratio` y `Tracking Error` con esa serie redondeada.
    - **Cuánto distorsiona.** En el reporte de `quality_momentum`, el retorno diario de `MERCADO`
      toma solo 21 valores (0.00, ±0.01…) y vale cero en 2,764 de 5,587 días. Su media anual queda
      en 10.6 %, frente al 12.6 % de los valores diarios del mismo benchmark. Es un diagnóstico, no
      una cifra que se cite.
- **Outcome / decision.**
  - **Lo que este error invalida.** Todos los `Information Ratio` y `Tracking Error` de esta corrida.
    Los inflan, y más en los libros con menos Tracking Error, así que el orden entre libros, que es
    lo que comparan el kill switch y las reglas de estado, no es confiable.
  - **Lo que no se evalúa todavía.** El kill switch, las reglas de estado y las predicciones 1 y 2.
    No se calcula ningún IR a mano.
  - **Lo que no toca.** Las cifras que no usan los retornos diarios del benchmark: CAGR,
    volatilidad, Sharpe, caída máxima, costos y `Alpha` (la diferencia de CAGR contra `MERCADO`).

  | Libro, ventana completa, tal cual | CAGR | Volatilidad | Sharpe (tasa 0) | Caída máxima | Alpha vs `MERCADO` | Comisiones (USD) | Deslizamiento (USD) |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | `mercado` | 11.10 % | 18.52 % | 0.599 | −52.85 % | — | 1,117 | 5,062 |
  | `quality_momentum` | 11.78 % | 23.23 % | 0.507 | −63.96 % | +0.69 % | 16,138 | 104,314 |
  | `quality_solo` | 11.02 % | 20.53 % | 0.537 | −61.08 % | −0.07 % | 8,883 | 62,014 |
  | `momentum_solo` | 10.87 % | 24.46 % | 0.445 | −65.32 % | −0.22 % | 16,550 | 94,585 |
  | `mercado_igual` | 10.78 % | 18.91 % | 0.570 | −54.56 % | −0.31 % | 4,454 | 20,870 |
  | `poblacion_igual` | 10.49 % | 18.69 % | 0.561 | −54.15 % | −0.60 % | 4,043 | 20,038 |

  - **Los datos de la tabla.** Son del motor, con capital inicial de 1,000,000 USD. El `Alpha` de
    `mercado` es contra AAPL, el benchmark de relleno, y no se lee.
  - **Las versiones sin D5.** Las de los tres libros de factor dan las mismas cifras, porque no
    tenían posiciones marcadas. Las de `mercado`, `mercado_igual` y `poblacion_igual` cambian poco:
    a lo más 0.015 puntos de CAGR y 0.25 puntos de caída máxima (`mercado_igual`, de −54.56 % a
    −54.30 %).
  - **La pista L1.** `quality_solo` tuvo más volatilidad (20.53 % frente a 18.52 %) y más caída
    (−61.08 % frente a −52.85 %) que `mercado`. La dirección que la nota de Bartram daba para el
    índice de calidad no se dio en este libro.
- **Open threads.**
  - Reportar el error a KaxaNuk.
  - Decidir con el dueño cómo se obtiene un IR válido antes de evaluar nada.
  - Los resultados de la corrida están en `Experiments/Experiment_1/Backtest/`, que git ignora.

## 2026-10-15 — MTUM y QUAL como referencias externas, agregadas después de ver los resultados

- **Idea / question.** El dueño pidió agregar MTUM (momentum) y QUAL (quality) como benchmarks, y
  eligió *solo descargar*: bajar los datos y ver cómo se comportaron los ETFs, sin volver a correr
  sus libros.
- **What we tried / considered.**
  - **Los datos.** De FMP, precios diarios de MTUM (3,393 días desde 2013-04-18) y QUAL (3,330 desde
    2013-07-18), en `Data/Curator/Time_Series/`, que git ignora. El VWAP ajustado es el VWAP del día
    por el factor de ajuste del cierre (`adjClose / close`). Sin nulos y sin huecos de más de 4 días;
    el mayor movimiento diario es de marzo de 2020 (12.4 % MTUM, 10.4 % QUAL).
  - **Las corridas.** Cada ETF corrió en el motor como libro de un solo activo, con los costos del
    experimento, en las 26 fechas de operación que caben desde 2013-12-02 (la primera después del
    inicio de QUAL) hasta 2026-08-14, contra `MERCADO`. Las dos pasaron `verificar_corrida`. Pesos en
    `Portfolio/referencias_etf/`, resultados en `Backtest/referencias_etf/`, ambos ignorados por git.
  - **Los libros del dueño no se corrieron otra vez.** Sus cifras en esta ventana se leen del valor
    diario que el motor ya escribió el 2026-10-12, así que son derivadas, no cifras del motor.

  | Ventana 2013-12-02 → 2026-08-14 | CAGR (motor) | Volatilidad (motor) | Sharpe, tasa 0 (motor) | Caída máxima (motor) | Múltiplo del valor | Múltiplo hasta 2025-12-31 | Múltiplo de 2026 |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | `etf_mtum` | 14.72 % | 20.07 % | 0.733 | −33.47 % | 6.100 | 4.824 | 1.264 |
  | `etf_qual` | 12.64 % | 16.90 % | 0.748 | −33.43 % | 4.813 | 4.227 | 1.139 |
  | `quality_momentum` | — | — | — | — | 6.500 | 4.098 | 1.586 |
  | `mercado` | — | — | — | — | 5.627 | 4.961 | 1.134 |
  | `quality_solo` | — | — | — | — | 6.123 | 5.091 | 1.203 |
  | `momentum_solo` | — | — | — | — | 5.950 | 3.640 | 1.635 |

  - **Cómo se leen.** Las cuatro primeras columnas son del motor y solo existen para los ETFs; los
    múltiplos son valor final entre valor inicial, leídos del valor diario del motor. El
    `Information Ratio` y el `Tracking Error` de los ETFs no se citan: salen del mismo benchmark
    redondeado (entrada anterior).
  - **Por rebalanceo.** En los 26 periodos, `quality_momentum` le gana a MTUM en 15, a QUAL en 16 y
    a `mercado` en 12.
- **Outcome / decision.**
  - **Son referencias descriptivas.** Se agregaron después de ver los resultados, a pedido del
    dueño. No deciden ninguna afirmación, ningún estado ni el kill switch, que sigue siendo el IR
    contra `MERCADO`. El blueprint no cambia.
  - **Lo que muestran, en voz alta.** Hasta el cierre de 2025, `quality_momentum` multiplicó su
    valor por 4.10, menos que MTUM (4.82), QUAL (4.23) y `mercado` (4.96). Su ventaja en la ventana
    completa viene de los siete meses y medio de 2026 (×1.586), los mismos meses de los saltos de
    Micron y WDC que no se pudieron verificar con una fuente externa.
  - **Los costos son los mismos.** Los ETFs pagan la comisión, el deslizamiento y la reserva de
    efectivo del experimento; su comisión de administración ya viene descontada en el precio.
- **Open threads.**
  - Verificar con otra fuente los precios de 2026 de Micron y WDC antes de leer la ventaja de 2026.
  - Decidir si las referencias entran al reporte y a la presentación.
