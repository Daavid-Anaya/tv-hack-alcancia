# Blueprint — Experiment 1

> **The hypothesis, fixed once written.** Thesis, rules, predictions, success criteria and key
> risks, recorded *before* any code runs.
>
> **This file does not change when results arrive.** A hypothesis edited after its test is no longer
> a hypothesis — that is the whole reason it is kept apart from the result. What the experiment
> actually produced is in [`FINDINGS_1.md`](FINDINGS_1.md); planning lives in
> [`BRAINSTORMING_1.md`](BRAINSTORMING_1.md), the running log in [`JOURNAL_1.md`](JOURNAL_1.md).
>
> Record the date it was written, and delete this blockquote.

---

## Experiment 1 — the declared benchmark

**Written 2026-10-12, after the rule was ported (commit 8fc72e7) and the information coefficient
measured (commit 07cc9fd), before the engine ran any book of the strategy.** Drafted with KaxaNuk-Researcher 0.33.0,
commit 308ce8f.

**El orden, tal como fue.** El proceso pide escribir el blueprint antes que la regla. Aquí pasó al
revés, y este párrafo lo deja escrito en vez de esconderlo.

1. **La regla.** La de la sección 2 de `experiment_1.ipynb` se trajo del prototipo p. 0.002 en el
   commit 8fc72e7, antes de este blueprint.
2. **Lo que se vio antes de escribirlo:**
   - las secciones 1 a 5 del analyzer, incluida la 4, el coeficiente de información (IC), medida en
     07cc9fd con la regla ya fija; la regla no cambió por lo que dijo;
   - la sección 3 del experimento: la rotación de objetivo a objetivo, la concentración por sector
     y las 14 posiciones excluidas por nombre, registradas en `JOURNAL_1.md`;
   - una calibración de la comisión en el motor, con dos libros de prueba de una sola acción que no
     son de la estrategia, registrada en `JOURNAL_1.md`.
3. **Lo que no se vio.** Ningún retorno, Sharpe, IR ni caída de un libro de esta regla:
   - el KaxaNuk Backtest Engine (0.67.0) no ha corrido ningún libro de la estrategia;
   - los prototipos p. 0.002 a p. 0.004 no valuaron ningún libro.

   Que ningún otro archivo de la carpeta de prácticas haya mostrado retornos de esta regla lo
   confirma el dueño, no este texto.
4. **De dónde viene el diseño.**
   - **La idea central** es `Quality_Momentum_Primera_Prueba.pptx`.
   - **El banco técnico**, `banco-pruebas-multifactor-tecnica_1.pptx`, es una revisión de diseño
     marcada «pre-backtest». No tiene resultados propios, y de él salen el piso de precio y de
     liquidez y el kill switch.

### Thesis

**Qué hace el libro.** Cada fin de mayo y de noviembre elige las 20 acciones US grandes y medianas
con mayor puntaje combinado de cinco descriptores, y les da el mismo peso.

- **Los descriptores:** tres de calidad (ROE, deuda entre capital y variabilidad de las utilidades),
  con las definiciones de MSCI, y dos de momentum ajustado por riesgo (12-1 y 6-1), en la
  construcción de la primera prueba, que sigue la idea de MSCI.
- **Lo que no viene de MSCI**, sino del deck, de la primera prueba o de la base:
  - el z de calidad dentro de cada sector (el índice estándar de MSCI no lo hace);
  - los pesos entre las señales por HRP;
  - el ±3 sobre el z;
  - las 20 acciones a peso igual, sin buffer;
  - la tasa libre en 0.

**La razón económica, en palabras del dueño.** Son dos frases, y cada una cubre algo distinto.

> La prima pagaría un riesgo ya que no se tiene el corto cuando el mercado va a la baja.

Esa es una prima de riesgo. Explica por qué un libro long-only gana la prima del mercado: carga su
caída entera. Las pruebas de aquí son relativas a `mercado`, que ya carga esa prima, así que esta
frase no es la que se pone a prueba.

> Rinde más ya que de acuerdo con el paper quality solo long no es eficiente a comparación de
> long-short, por eso se agregó Momentum, ya que quality es la única excepción.

Esta es la razón del claim 2. Sale de
[Blitz et al. (2020)](../../Bibliotheca/Papers/Blitz_Baltussen_van_Vliet_2020_When_equity_factors_drop_their_shorts.md):

- **La calidad sola rinde poco en long-only.** De los cinco factores, rentabilidad es donde el lado
  corto pesa un poco más que el largo (Sharpe de 0.31 en la pierna larga frente a 0.43 en la corta).
- **El momentum es lo contrario.** Su pierna larga es la de mayor alfa sobre la corta (Sharpe 0.61).
- **Juntos diversifican.** Las piernas largas de los dos son las que menos se correlacionan con las
  demás. En la cartera de Sharpe máximo que el paper arma solo con piernas largas, pesan 23.7 % y
  20.6 %, juntas 44.3 %.
- **Entonces**, en un libro que no puede vender en corto, el momentum aporta lo que a la calidad le
  falta.

**Lo que esa razón no cubre.**

- **Que la calidad sea la misma.** La calidad del paper es la rentabilidad académica, no la de MSCI.
  Su nota advierte que, si la medida es otra, sus números no se trasladan directo.
- **Que la evidencia sea de este tipo de libro.** El paper mide piernas cubiertas, mezcladas como
  mangas, y no acciones elegidas por las dos características a la vez.
- **Quién está del otro lado.** No dice quién pierde ni por qué sigue perdiendo, y eso queda en las
  *Open questions*.

**El mecanismo que se pone a prueba es la diversificación**, y su respaldo es débil:

- **Bartram et al. (2021)** dice, en una línea, que la calidad rinde en mercados bajistas y el
  momentum en alcistas. Su propia nota lo llama «una pista para leer, no evidencia».
- **Blitz et al. (2020)** mide que las piernas largas de los factores casi no se correlacionan. Pero
  son piernas cubiertas contra el mercado y mezcladas como mangas. Su nota dice que es «un
  argumento para la versión de dos mitades», y que elegir acciones por las dos características a la
  vez es «justo el caso que el paper no examina». Eso hace esta regla.
- **El analyzer va en contra:**
  - en la sección transversal, las dos mitades casi no se correlacionan (Spearman medio 0.019,
    sección 2), pero eso describe la señal y ninguna nota lo liga con los retornos;
  - lo que sí mide retornos es el IC, y el de Quality y el de Momentum se mueven juntos en el tiempo
    (correlación 0.272, sección 4.1);
  - dentro de la población de la que elige la regla, los tres puntajes casi no ordenan los
    retornos de los 6 meses siguientes. Su IC es de 0.004 a 0.005, apenas 0.03 de su propia
    desviación entre fechas (sección 4).

**Es modesto a propósito.** No afirma que esta combinación sea la mejor, ni que el retorno sea alfa
propio. Es la idea central tal como está en el deck, sin palancas añadidas, y por eso sirve de vara
para lo que venga después. No es la versión más simple posible: HRP entre las señales y el sector
de hoy son del deck, y los dos se declaran en *Key risks*.

**El claim que mueve: el 2.** El claim 1 se lee de paso, contra `mercado` y sus dos controles de
peso igual, `mercado_igual` y `poblacion_igual`, con la regla de estado de *Success criteria*.

### Rules

**Selection.** Hay dos pasos, el universo y el puntaje.

- **El universo de cada fecha** es `Data/Refinery/panel_elegibles.parquet`, que construye
  `custom_calculations.universo_elegible`. Entran las acciones de la semilla con cotización en
  los 5 días previos a la fecha (`tolerancia_cotizacion_dias`: una semana hábil, para que una
  acción que ya no existía no entre) que cumplen tres condiciones:
  - estar entre las mayores por `capitalizacion` hasta cubrir el 85 % de la capitalización. Es el
    large + mid del índice padre de MSCI, y la base casi no trae micro caps;
  - precio de al menos 5 USD;
  - volumen medio de 63 días de al menos 3 millones de USD.

  El piso de precio y el de liquidez vienen del banco técnico, no de MSCI.
- **Las clases secundarias quedan fuera** con `clase_secundaria`. Es la `category` de hoy de
  Sharadar, una segunda selección con dato de hoy (ver *Key risks*). Nunca se filtra con
  `isdelisted` ni con `lastpricedate`.
- **El puntaje** es `r_puntaje_quality_momentum` = Σ w·z sobre cinco columnas: `r_z_roe`,
  `r_z_apalancamiento`, `r_z_variabilidad`, `r_z_ra_12_1` y `r_z_ra_6_1`.
  - **Las señales, una por una:**
    - ROE: utilidad de 12 meses entre el patrimonio común actual;
    - D/E: del último año fiscal publicado;
    - variabilidad: la desviación estándar del crecimiento anual del BPA en cinco años fiscales,
      con |BPA anterior| como denominador;
    - momentum: el retorno de precio de 12-1 y de 6-1 meses calendario, dividido entre la
      volatilidad anualizada de los retornos semanales de los viernes de tres años, que necesita
      al menos el 90 % de 156 semanas, o sea 141. La ventana de retorno pide el 90 % de sus días
      hábiles.
  - **La tasa libre es 0**, porque la base no la trae. Eso cambia el orden del momentum ajustado por
    riesgo, no solo su escala (ver *Key risks*).
  - **Los fundamentales.**
    - Se usan desde un día después de su `f_filing_date` (`rezago_publicacion_dias = 1`), porque la
      base no trae la hora de publicación y un reporte puede salir después del cierre.
    - Se cortan al cierre del mes anterior a la decisión: abril para mayo y octubre para noviembre,
      como MSCI.
    - Se descartan si son más viejos que 200 días (trimestre) o 450 días (año fiscal). Esos límites
      venían del prototipo sin razón escrita. La suya: un periodo más su rezago de publicación, con
      holgura. Se fijaron antes de cualquier resultado y no se barren.
  - **Cómo se construye cada z:**
    - los de Quality se winsorizan crudos en los percentiles 5 y 95 (MSCI, sección 2.2.1);
    - después, el z de todos se acota en ±3 y se re-estandariza (primera prueba);
    - Quality se estandariza dentro de `(fecha, current_sector)`, como el código original y el deck,
      y Momentum dentro de la fecha;
    - un grupo con menos de 10 acciones no se estandariza (`minimo_por_grupo`).
  - **La población.** Las cinco señales deben existir en la misma acción. Por eso los tres puntajes
    viven sobre las mismas 16,869 filas (`custom_calculations.puntajes_z`). Una fecha solo se puntúa
    si tiene al menos 20 acciones completas, las que necesita el libro (`puntajes_compuestos`).
  - **La limpieza de la señal.** Un día se anula si su |log-retorno| pasa de 0.4 el día en que cambia
    el ratio de split, o si pasa de 0.4 y se revierte al día siguiente con una suma menor que 0.1
    (`saltos_erroneos`). Los umbrales se fijaron en el prototipo midiendo la base (285 y 1,732
    casos, según su docstring), no por un resultado.
  - **Los pesos w** son HRP entre las señales, estimado con la correlación transversal de esa misma
    fecha (`pesos_hrp_senales`). HRP no mide poder predictivo y le da a Quality 0.658 en promedio
    (analyzer, sección 2).
- **El libro** son las 20 mayores por puntaje, con
  `portfolio_construction.seleccionar_top(puntajes, "r_puntaje_quality_momentum", 20, 0.0)`.

**Sizing.** Peso igual, 1/20, con `portfolio_construction.pesos_iguales`. Están apagados tres
cosas, y cada una es una palanca que un experimento posterior tiene que ganarse:

- el tope por sector;
- el buffer de rotación;
- el peso por capitalización.

**Cash.** El archivo de pesos no tiene fila de efectivo.

- **La reserva.** El 2 % de reserva de efectivo del motor queda sin invertir y rinde 0, porque la
  base no trae una serie de T-bills. La plantilla pide un instrumento real con precio; esto se
  aparta y se nombra.
- **Las posiciones sin precio.** Una posición sin precio en los 5 días siguientes a la operación se
  excluye por nombre. Su peso se reparte entre las demás de esa fecha, en proporción a su peso
  (`backtest_engine.reconciliar`).

**Timing.** Por calendario: el último día hábil de mayo y de noviembre (`fechas_decision`), la
revisión semestral de MSCI. Son 45 decisiones, de 2004-05-31 a 2026-05-29.

- Entre decisiones no se opera nada, y los pesos derivan solos.
- Una acción que deja de cotizar se vende a su último precio (`sell_at_last_price`).
- La ventana termina en el último día con precio de la base, 2026-08-14.

**Lag.**

- **Señal:** se decide al cierre de la fecha de decisión.
- **Operación:** se fecha el día hábil siguiente (`fecha_de_operacion`, `BDay(1)`). El motor la
  mueve al siguiente día con cotización si cae en feriado (`next_trading_day`).
- **Precios:**
  - se ejecuta a `c_vwap_dividend_and_split_adjusted`;
  - la comisión se calcula sobre `c_vwap`, sin ajustar;
  - se valúa a `m_close_dividend_and_split_adjusted`.

**Control.** Son cuatro libros. Todos operan en las mismas 45 fechas, con los mismos costos y en el
mismo motor.

- **Para el claim 2, cambia qué señales entran al puntaje.** Todo lo demás es igual: la misma
  población de 16,869 filas, las mismas 20 acciones y el peso igual. El HRP se re-estima sobre el
  subconjunto con la misma regla.
  - `quality_solo` ordena por `r_puntaje_quality`, las tres de Quality.
  - `momentum_solo` ordena por `r_puntaje_momentum`, las dos de Momentum.
- **Para el claim 1, una escalera de dos controles de peso igual**, que pidió el dueño. Entre
  `mercado` y el libro hay tres diferencias, y cada peldaño cambia solo una. Leídos en fila, separan
  lo que gana cada una:

  | Libro | Qué compra | Peso | Contra el anterior cambia |
  | --- | --- | --- | --- |
  | `mercado` | todo el universo elegible (466 acciones por fecha, `JOURNAL_1.md`) | capitalización | — |
  | `mercado_igual` | todo el universo elegible | igual | la forma de pesar |
  | `poblacion_igual` | solo las acciones con los cinco descriptores (16,869 filas; mediana de 392 por fecha) | igual | el filtro de tener los cinco descriptores, que pide tres años de precios y cinco años fiscales de utilidades |
  | `quality_momentum` | las 20 de mayor puntaje de esa población | igual | elegir 20 por puntaje: la señal |

  - `mercado_igual` es `pesos_iguales` sobre `panel_elegibles`.
  - `poblacion_igual` es `pesos_iguales` sobre `panel_puntajes`.
  - El control limpio de la señal es `poblacion_igual`: difiere del libro solo en elegir por puntaje.
    `mercado_igual` difiere del libro en dos cosas y por eso no decide el claim. Mide la parte del
    peso igual, y con `poblacion_igual` al lado, la parte del filtro.

**Comparación con el mercado.** `mercado` no es control.

- **Qué es.** Pondera por capitalización todo el universo elegible de cada fecha
  (`pesos_por_capitalizacion`), en las mismas fechas y con los mismos costos.
- **Cómo se usa como benchmark.** Es un mecanismo que todavía no existe en el código; se construye
  después de este blueprint, en la sección 4 del experimento.
  - `mercado` se corre primero.
  - Su valor diario neto, que es un retorno total porque se valúa con precios ajustados por
    dividendos, se escribe como `Data/Curator/Time_Series/MERCADO.csv`, con las columnas de precio
    que lee el motor.
  - Los otros cinco libros corren con `benchmark_file_name = "MERCADO"`.
- **De dónde sale el IR.** Del motor y de nada más. La referencia del motor (`information_ratio`,
  con `periods_per_year = 252`) lo da anualizado, y está entre sus estadísticas opcionales.
  - **Si el motor no lo reporta**, el kill switch y las reglas de estado no se evalúan, su estado no
    cambia y se escribe por nombre. No se calcula a mano.
  - **Las dos mitades** son corridas propias del motor, con el mismo archivo de pesos recortado a
    sus fechas. La primera va de la operación de 2004-06 al día de operación de mayo de 2015; la
    segunda, de ahí al fin. La segunda empieza en efectivo y compra el libro de esa fecha, como
    cualquier rebalanceo.
- **La referencia externa** es SPY con dividendos, cuando se descargue de FMP con su propio visto
  bueno. Se reporta al lado y no decide ningún estado.

**Costs.** Son los del ejemplo trabajado, en su variante realista:

- comisión por acción con `commission_cents = 0.005`;
- 5 pb de deslizamiento;
- 2 % de reserva de efectivo.

Los resultados se aceptan netos o no se aceptan.

- **Lo que cobra, medido antes de congelarlo.** Se calibró en el motor 0.67.0 con dos libros de
  prueba de una sola acción, comprados el 2015-01-02. No son libros de la estrategia, y de ellos solo
  se leyeron la comisión, las acciones y el deslizamiento (`JOURNAL_1.md`).
  - **La comisión.** `commission_cents = 0.005` cobra 0.0050 USD por acción real, sin ajustar, al
    precio de AAPL (unos 109 USD, 0.46 pb de lo operado) y al de F (unos 15 USD, 3.25 pb).
  - **Qué implica.** Es un cobro por acción, así que pesa más en las acciones de precio bajo.
  - **El deslizamiento** cobró los 5 pb declarados.
- **El valor queda congelado**, y la primera corrida de la estrategia vuelve a publicar el cobro por
  acción junto a cada cifra neta.

**Los saltos de D5 en los precios del motor.** `saltos_erroneos` limpia la señal, no los archivos
que lee el motor, y además no anula todo lo que D5 cuenta: un salto con forma de split que no cae
en día de split ni se revierte no se anula.

- **Antes de correr**, la sección 3.1 del experimento lista por nombre cada posición que tenga,
  dentro de su periodo de tenencia, un día sospechoso. Es sospechoso si `saltos_erroneos` lo
  anularía, o si es un salto con forma de split de D5 (|log r| > 0.4 a menos de 0.02 de ±log 2, 3,
  4, 5 o 10, `refinery._forma_de_split`).
- **Si hay alguna**, cada libro corre dos veces: tal cual, y con esas posiciones excluidas en ese
  rebalanceo y su peso repartido como en `reconciliar`.
- **Qué corrida decide.** La segunda usa información del futuro (un error de datos que todavía no
  pasó) y puede quitar caídas reales, porque una caída de 50 % tiene forma de split. Por eso es
  solo de sensibilidad, y solo puede hacer más difícil confirmar.
  - El kill switch y cada falsificador se disparan si se disparan en cualquiera de las dos.
  - Una confirmación necesita las dos.
  - No se rankea contra la primera ni suma al conteo de pruebas.

**Screens deliberately absent:**

- **Sin excluir Financials ni Real Estate**, que el banco técnico proponía. La calidad se compara
  dentro de cada sector, así que la deuda de un banco no compite con la de una industrial.
- **Sin otro filtro de liquidez.** El 85 % de capitalización y los 3 millones de USD diarios ya dejan
  fuera lo que no se puede operar.
- **Sin residualizar el puntaje ni proteger contra crashes de momentum.** La primera prueba no lo
  pide, y cada cosa sería una palanca.

### What this experiment should show

**Predictions, fixed before the run.** Cada una cita una sección del analyzer que está en
`RESULTS.md`, *Before any experiment*, y se falsea con una cifra que el motor reporta.

**Las dos van en contra de la idea, y su valor es asimétrico.** La lectura que este blueprint hace
de la sección 4 es esta: un puntaje que no ordena a su población no le da a la punta una ventaja
esperada. La propia sección 4 advierte que el IC no dice si un libro de 20 acciones gana dinero, y
20 acciones tienen mucho ruido.

- **Si una predicción se cumple, apoya poco:** también se cumpliría por azar, sin señal.
- **Si falla, contradice esa lectura**, y la atribución tiene que explicar de dónde salió la
  ventaja.

Por eso valen la pena: lo que se puede aprender de ellas está en que fallen.

| # | Prediction | Where it comes from | What would falsify it |
| --- | --- | --- | --- |
| 1 | **El combinado no le gana al mejor factor solo.** Neto de costos, el IR de `quality_momentum` frente a `mercado` no supera al mayor de los IR de `quality_solo` y `momentum_solo`, en la ventana completa o en alguna de sus dos mitades. Es el kill switch dicho como predicción, así que no es una prueba aparte: es la apuesta de este blueprint sobre cómo va a salir | analyzer, sección 4: a 6 meses, sin traslape de ventanas, el IC del combinado es 0.004, el de Quality 0.004 y el de Momentum 0.005, con signo esperado en 56.8 %, 50.0 % y 61.4 % de 44 fechas. Sección 4.1: el combinado le gana en IC a los dos a la vez solo en 11.4 % de las fechas, y el IC de Quality y el de Momentum se correlacionan 0.272 | que el IR del combinado supere a los dos controles en la ventana completa y en cada mitad |
| 2 | **Elegir 20 por puntaje no le gana a comprar toda la población.** Neto de costos, el IR de `quality_momentum` frente a `mercado` no supera al de `poblacion_igual` en la ventana completa | analyzer, sección 4: IC de 0.004 a 6 meses en la población de la que elige la regla, 0.027 de su desviación entre fechas | que el IR de `quality_momentum` supere al de `poblacion_igual` |

**Pistas (leads), que no son predicciones.** Hay siete, y se cuentan aparte:

| # | Lo que se querría predecir | Antes de predecirlo |
| --- | --- | --- |
| L1 | volatilidad y caída máxima de `quality_solo` menores que las de `mercado` | ninguna medición del analyzer las respalda. La nota de Bartram et al. da 13.04 % de volatilidad frente a 14.38 % y 37.98 % de caída frente a 48.04 %, pero para un índice ponderado por capitalización con tope de 5 % por emisor, no para 20 acciones a peso igual |
| L2 | cómo se porta el libro en los rebotes que castigan al momentum, como 2009 (claim 3) | leer Daniel & Moskowitz (2016), *Momentum Crashes*, y escribir su nota |
| L3 | las cargas del modelo de factores del paso 6 | fijar sus entradas (factores, frecuencia, ventana), que hoy no existen: `Data/Curator/Factors/` está vacía |
| L4 | cuánto cambia el resultado el sesgo de supervivencia | una descarga que traiga las acciones que la base no tiene, con su propio visto bueno |
| L5 | si una ventaja de IR es distinguible del azar, y cuánto la descuenta el número de pruebas | leer Bailey & López de Prado (2014) o Harvey & Liu (2015), que en `BIBLIOGRAPHY.md` son pistas, y escribir su nota. Sin ella, ninguna banda de significancia tiene fuente |
| L6 | si en el Brinson-Fachler pesa más la asignación por sector que la selección: el combinado llega a 70 % en un sector en alguna fecha, con mediana de 30 %, frente a 45.6 % y 21.4 % de `mercado` (`JOURNAL_1.md`) | fijar las entradas de la atribución: las tenencias diarias de `mercado` en `Data/Curator/Benchmarks/`, el agrupamiento (que sería `current_sector`), cómo se suman los efectos en el tiempo, dónde va la interacción y la ventana. Ninguna sección del analyzer separa el orden dentro de los sectores del orden entre ellos |
| L7 | que `momentum_solo` le gane en IR a `quality_solo`, como diría la razón del dueño | la nota de Blitz et al. lo sugiere para piernas largas académicas (Sharpe 0.61 frente a 0.31), pero el analyzer no ve diferencia: IC a 6 meses de 0.005 frente a 0.004 (sección 4). Una nota o una medición que hable de este universo y de estas definiciones |

**Lo que se observa y no se puede predecir:**

- el arrastre del 2 % de efectivo;
- el efecto de las 14 exclusiones y de las posiciones con días sospechosos de D5;
- la rotación realizada, que el motor no reporta como cifra.

### Success criteria

Como benchmark declarado, el Experimento 1 no necesita ganar. Necesita ser una **vara justa y
estable**:

1. **Reproducible** desde un clon limpio, por el pipeline, sin ningún paso a mano.
2. **Una frecuencia de operación que se pueda operar:** dos rebalanceos al año.
3. **Resultados netos de costos** contra `mercado`, con los cuatro controles al lado y SPY cuando se
   descargue.
   - Cada corrida, incluidas las de cada mitad, tiene que pasar `verificar_corrida`: valuada en
     99 % de sus días, y con a lo más 5 días sin valuar en el tramo final.
   - Una que no pase se excluye por nombre en `RESULTS.md`.
   - Si la excluida es un control o `mercado`, el claim que dependía de ella no se evalúa y su
     estado no cambia.
4. **Cada predicción y cada pista** evaluadas explícitamente en `FINDINGS_1.md`, **incluidas las que
   salgan mal.**

**Lo que lo falsea: una sola condición.** Es el criterio de abandono que el dueño escribió en el
banco técnico antes de ver un resultado («IR(integrado) no supera al mejor individual»), confirmado
por él con el IR frente a `mercado`:

> Neto de costos, el IR de `quality_momentum` frente a `mercado` no supera al mayor de los IR de
> `quality_solo` y `momentum_solo`, en la ventana completa o en alguna de sus dos mitades. Las
> mitades se parten en la decisión de mayo de 2015, la 23 de 45.

**Si la condición se cumple, el claim 2 queda falsified para esta regla.** El banco técnico dice qué
sigue: quedarse con un solo factor.

**Qué hacen las mitades.** Obligan a que la ventaja se repita en dos periodos, y eso es lo único que
este blueprint puede pedir hoy contra el punto 2 de la vara de `AGENTS.md`.

- **No fijan un margen mínimo.** Un margen con fuente necesita el error estándar de un IR, y ninguna
  nota lo da todavía (pista L5).
- **Lo que significa *confirmed as a book* aquí:** el combinado ganó en las tres ventanas. No quiere
  decir que la ventaja sea distinguible del azar.
- **Por eso**, `FINDINGS_1.md` publica el tamaño de cada margen, y `RESULTS.md` marca todo estado
  confirmado como no probado contra el azar mientras L5 siga abierta.

**Lo que no puede rescatarlo.** Cambiar cualquiera de estas cosas es otro experimento, con su propio
conteo de pruebas, y tiene que ganarle a este:

- **El tamaño y la forma del libro:**
  - el número de acciones o el buffer;
  - la forma de ponderar las acciones;
  - la frecuencia de rebalanceo;
  - el inicio o el fin de la ventana, o dónde se parten las mitades.
- **Cómo se construye el puntaje:**
  - los pesos de las señales, sea HRP, 50/50 o pesos iguales;
  - los descriptores o sus ventanas;
  - la winsorización en 5/95, el ±3 o la re-estandarización;
  - la neutralidad o los topes por sector;
  - que las tres señales compartan una población.
- **Los datos y la medida:**
  - los umbrales del universo;
  - lo que compran `mercado_igual` y `poblacion_igual`;
  - la tasa libre;
  - los umbrales de limpieza de datos, la regla que lista los días sospechosos de D5 o la
    tolerancia de 5 días de la reconciliación;
  - el modelo de costos;
  - el benchmark del IR;
  - la medida misma, que ya es IR.

**Las corridas repetidas** siguen una sola regla: un falsificador se dispara si se dispara en
cualquiera de las corridas, y una confirmación necesita todas. Hay dos tipos:

- **Las de sensibilidad de D5**, declaradas en *Rules*.
- **Las corregidas por un error de código**, cuando el código no hace lo que dice este blueprint.
  El error se escribe en `JOURNAL_1.md` antes de volver a correr. La corrida corregida se publica
  junto a la primera y suma una prueba al conteo.

**La regla de estado, fijada antes de correr:**

- **Claim 2.**
  - Queda *falsified* si se dispara el kill switch.
  - Queda *confirmed as a book* si no se dispara.
- **Claim 1.** Se evalúa en la ventana completa y en cada mitad, como el claim 2.
  - Queda *confirmed as a book* si en las tres ventanas el IR de `quality_momentum` frente a
    `mercado` es positivo **y** supera al de `poblacion_igual`.
  - Queda *falsified* para esta regla si falla alguna de las dos cosas en alguna ventana: o no le
    gana al mercado, o el margen es del peso igual y del filtro, no de la señal.
  - `mercado_igual` no entra en la regla de estado. `FINDINGS_1.md` reporta la escalera completa,
    para que se vea cuánto del margen sobre `mercado` es del peso igual, cuánto del filtro y cuánto
    de la señal.
  - Perder contra SPY se reporta como advertencia en `FINDINGS_1.md` y en `RESULTS.md` y no cambia
    el estado, porque SPY no paga los mismos costos ni tiene el mismo universo.
- **Más allá de *confirmed as a book*.**
  - **Las entradas.** Las del modelo de factores y las del Brinson-Fachler (pistas L3 y L6) se
    escriben en `JOURNAL_1.md` **antes de correr el motor**. Si no están escritas para entonces,
    ningún claim pasa de *confirmed as a book* en este experimento.
  - ***Confirmed as a factor*** si las cargas en un factor de momentum y en uno de calidad o
    rentabilidad explican más de la mitad del retorno activo del libro en la ventana de atribución.
  - ***Unexplained*** si más de la mitad queda en el residuo.
- **Todo estado lleva la advertencia «sector de hoy»**, porque la selección usa `current_sector`.

**Trial count: 1.** Se corre una regla, con cuatro controles y una comparación, y no se rankean
variantes.

- **No suman al conteo:** las corridas de cada mitad y las de sensibilidad de D5, que tampoco se
  rankean. Cada corrida corregida por un error de código sí suma una.
- **Lo que vino antes no cuenta como prueba**, porque nada se valuó:
  - el menú de descriptores de momentum del deck, que tenía nueve, se redujo a los dos de la
    primera prueba por método;
  - la variante trimestral (p. 0.003) se construyó y nunca se corrió;
  - el IC se midió en 13 señales y 4 horizontes después de fijar la regla. Sus 52 IC medios están en
    `RESULTS.md`, y ninguna señal se eligió por ellas.

**Graduation: not applicable.** El trabajo del benchmark es ser contra lo que se mide todo lo demás,
así que se queda en el Lab aunque salga bien.

### Key risks

- **Supervivencia.**
  - **Qué falta.** A la base le faltan 9,286 de las 17,029 acciones comunes domésticas de la
    semilla. Faltan porque la base se eligió con `scalemarketcap`, la etiqueta de tamaño fijada **al
    final** de la historia de cada empresa (`CHANGELOG.md`, 0.11.0).
  - **Por qué no es poco.** Faltan, entonces, las que terminaron pequeñas, incluidas las que fueron
    grandes o medianas y se encogieron antes de caer. Esas son justo las que el universo del 85 %
    habría tenido en sus fechas buenas.
  - **El efecto no se puede medir con esta base, y su signo no se conoce.** A `mercado` le faltan
    pérdidas que habría cargado. A un libro de momentum le faltan menos, porque una acción que cae
    pierde momentum antes de caerse del todo.
  - **Las salidas por deslistado.** El 12 % de las bajas cae más de 30 % en su último mes (analyzer,
    sección 1, D3). Una salida por deslistado usa un día de retrospectiva.
- **Datos sucios en los precios del motor.**
  - **Qué hay.** D5 encontró 2,906 saltos con forma de split y 285 en el día de un split (analyzer,
    sección 1), y los precios del motor no se limpian.
  - **Qué hace la regla.** La de *Rules* lista las posiciones con un día sospechoso y corre los libros
    con y sin ellas.
  - **Lo que no resuelve.** No distingue un salto falso de una caída real de 50 %. Por eso la segunda
    corrida solo puede hacer más difícil confirmar.
- **Point-in-time.**
  - Ningún estado financiero se usa antes de su publicación (D1: 0 filas), y la mediana de rezago es
    de 40.5 días.
  - Solo el 0.2 % de los trimestres tiene más de una versión (D2), y el código se queda con la
    primera. Si la única versión es la corregida, hay look-ahead que no se ve.
- **El dato de hoy decide la selección**, dos veces.
  - **El sector.** Quality se estandariza dentro de `current_sector`, y ninguna acción cambia de
    sector en la base (D6: 0 %). Una regla que selecciona con una columna `current_*` va contra la
    regla permanente de `AGENTS.md`, y la versión sin sector cambia en promedio 32 % del top 20
    (`custom_calculations.puntajes_z`).
  - **La clase secundaria**, que sale de la `category` de hoy.
  - **Por qué se conservan.** Porque el deck y el código original lo hacen así. Todo estado lleva la
    advertencia, y quitarlo es la pregunta abierta 4.
- **La tasa libre en 0 cambia el orden, no solo la escala.**
  - El momentum ajustado por riesgo es (r − r_f) / σ. Con distinta σ por acción, cambiar r_f
    reordena las acciones.
  - Por eso la medida del kill switch es el IR contra `mercado`, donde la tasa se cancela, y no el
    Sharpe, que el motor calcula con una tasa que no se verificó aquí.
- **Retrospectiva menor**, además del deslistado.
  - `reconciliar` excluye una posición por no tener precio en los 5 días después de operar.
  - `saltos_erroneos` anula un día con el retorno del día siguiente, así que en el borde de la
    ventana de la señal usa un día posterior a la decisión.
- **Concentración.**
  - El top 20 no tiene tope por sector. El mayor peso de un sector en el combinado tiene mediana de
    30 % y llega a 70 % en alguna fecha, frente a 21.4 % y 45.6 % de `mercado` (pesos objetivo, en
    `JOURNAL_1.md`).
  - Un resultado puede ser de un sector y no de la señal; la pista L6 lo mediría.
- **La mitad de momentum envejece dentro del semestre.**
  - La persistencia de `r_z_ra_6_1` de un rebalanceo al siguiente es 0.009 (analyzer, sección 5).
  - Su IC es 0.029 a un mes y 0.010 a seis (sección 4).
- **Lo que argumenta en contra, en las notas:**
  - **Bartram et al. (2021), Hsu et al.** La estructura de capital y la estabilidad de utilidades
    están entre las fuentes menos confiables de la prima de calidad, y son dos de los tres
    descriptores de Quality aquí. El analyzer coincide: su IC a 6 meses es −0.007 y −0.002.
  - **Bartram et al. (2021), sobre ponderación y tamaño.** Entre 64 % y 85 % de las anomalías dejan
    de ser significativas en portafolios ponderados por capitalización, y buena parte de la
    evidencia viene de micro caps y de pesos iguales. Este libro pesa por igual y se juzga contra uno
    ponderado por capitalización. Por eso existe la escalera de `mercado_igual` y
    `poblacion_igual`.
  - **Bartram et al. (2021), sobre la publicación.** Las anomalías se encogen después de publicarse,
    y muchas son data-mining.
  - **Blitz et al. (2020).** En grandes capitalizaciones las primas son cerca de la mitad que en
    pequeñas, y la pierna larga de rentabilidad es la más débil de las cinco (Sharpe 0.31).
  - **El analyzer.** Las mismas señales sí ordenan sobre todas las acciones vivas: ROE 0.069 y
    momentum 0.035 a 0.044 a 6 meses (sección 4). Puede ser que la prima viva fuera del universo de
    la regla, pero la sección 4 no lo separa de otras tres causas:
    - esa medición cubre más fechas, algunas antes de 2004;
    - usa los descriptores crudos, sin sector;
    - incluye acciones de menos de 5 USD.
- **HRP entra sin haberle ganado a algo más simple.** El punto 7 de la vara pide que cada palanca le
  gane a la versión más simple. Aquí HRP está en el benchmark porque es la idea central, y pesos
  fijos son la pregunta abierta 3. Que el orden quede al revés se declara, no se esconde.
- **La señal puede no ser lo que gana el retorno.** Si el libro le gana al mercado por una exposición
  a factores, el producto honesto es un fondo de factores más barato. El paso 6 está para decirlo.
- **La ventana empieza en 2004-06.** Lo pide la historia necesaria: cinco años fiscales de BPA y tres
  años de semanas. Por eso deja fuera el mercado bajista de 2000–2003.
- **El motor.** La versión instalada es la 0.67.0; el código del repositorio se escribió para la
  0.66.0. La calibración encontró dos diferencias, registradas en `JOURNAL_1.md`, que el código
  tiene que absorber antes de correr:
  - `benchmark_file_name` ahora es obligatorio, lo que coincide con el diseño de `MERCADO`;
  - el archivo de pesos vertical pide una primera columna llamada `date_column`, aunque la
    documentación del motor dice `date`. El formato horizontal (`Ticker` y una columna por fecha)
    funciona.

  Cualquier otra diferencia que aparezca se anota igual, y no cambia ninguna regla de aquí.

### Open questions this experiment deliberately does not answer

Cada una es un experimento posterior, y cada uno tiene que ganarle a este.

| # | Question | Why it is not answered here |
| --- | --- | --- |
| 1 | ¿Quién pierde del otro lado, y por qué sigue perdiendo? ¿Es riesgo o error de precio la prima de cada factor? ¿Cuántas apuestas independientes da al año? ¿Se sostendría el libro en su peor racha? | El dueño dio la razón de la combinación (la calidad sola rinde poco en long-only y el momentum lo compensa, según Blitz et al.), pero no estas. Contestarlas aquí sería ponerle palabras ajenas |
| 2 | ¿Rebalancear cada mes o cada trimestre? | El IC del momentum 6-1 se apaga entre uno y seis meses (sección 4). Es una palanca, y se juzga por persistencia y rotación, no por IR |
| 3 | ¿Pesos fijos entre las señales (50/50 por factor o iguales) en lugar de HRP? | HRP es la idea central, pero no le ha ganado a lo más simple. Es un cambio de un solo ingrediente |
| 4 | ¿Quality sin el sector de hoy, con el z sobre todo el universo, como el índice estándar de MSCI? | Quitaría el look-ahead de `current_sector` y cambia en promedio 32 % del top 20. Es un cambio de un solo ingrediente |
| 5 | ¿Un universo con acciones más pequeñas, donde las señales podrían ordenar? | El IC sobre todas las vivas es mayor (sección 4), pero esa medición mezcla tamaño, fechas y construcción. Antes haría falta el IC por tamaño en el analyzer, y ahí pesan los costos, la capacidad y las acciones que la base no trae |
| 6 | ¿Integrar las dos señales o mezclar dos mangas de 10 acciones? | La evidencia de Blitz et al. es para mangas, y la regla de aquí integra |
| 7 | ¿Cuántas acciones? | Las 20 vienen del deck. Un barrido es un experimento con su conteo de pruebas |
