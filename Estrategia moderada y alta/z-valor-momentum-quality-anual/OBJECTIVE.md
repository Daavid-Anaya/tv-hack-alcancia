# Objective

> **Step 1 of 8, with `Bibliotheca/`.** One idea, one objective, and the claims inside it with
> their status. The first thing a CIO reads and the last thing that changes: a change here means a
> *different* strategy, not a better version of this one.
>
> **Write it before any paper is read, and before anything is measured.** The claims table is a set
> of predictions; a claim written after the reading, or added after a result, is an observation
> wearing a hypothesis's clothes.
>
> Everything in italics below is guidance: replace it, keep the plain text, then delete this
> blockquote.

## The main idea

> Un portafolio long-only que combina Quality y Momentum le gana al mercado US ajustado por riesgo,
> y lo hace mejor que cualquiera de los dos factores por separado.

La señal junta dos características de cada acción US: su calidad —*la medida, por decidir*— y su
momentum, el retorno pasado de la acción frente al de sus pares. *Cómo se juntan, por decidir*: las
dos a la vez como filtro, un puntaje compuesto o dos mitades de 50/50, y eso es lo que pone a prueba
el claim 2. *El tamaño, por decidir*; mientras no lo digas es un parámetro, no un claim. *Falta el
porqué, en tus palabras: qué riesgo o qué error de otros paga esta combinación, y por qué juntas
rinden más que por separado.*

## The objective

Una regla long-only sobre acciones US lo bastante simple para que, cuando funcione, se pueda decir
si el retorno vino de la calidad, del momentum o de juntarlos, y cuando falle, cuál de las tres
partes falló. The deliverable is not a Sharpe; it is a rule simple enough that when it works we can
say *why*, and when it fails we can say *which part* failed.

Simplicidad radical: se empieza por cada característica sola y por la combinación más simple, y
cada ajuste (un filtro, una ventana, una forma de ponderar) entra de uno en uno y tiene que ganarle
a la versión más simple para quedarse.

## The claims inside that sentence

They are tested separately and **their status is not the same.** This table is the only place a
reader sees which parts of the idea have survived contact with the data, so keep it honest.

| | Claim | Status |
| --- | --- | --- |
| **1. La señal combinada** | un libro long-only de acciones US elegidas por calidad y momentum juntos rinde más que el mercado US, ajustado por riesgo | **untested** |
| **2. La combinación** | ese libro rinde más, ajustado por riesgo, que uno de solo calidad y uno de solo momentum, construidos con las mismas reglas | **untested** |
| **3. La construcción** | long-only: el libro nunca tiene posiciones cortas | **true by construction, untested as a source of return** |

Status vocabulary, so it means the same across strategies: **untested** · **measured** (the analyzer
says something; no book has been run) · **falsified** · **confirmed as a book** (it beats its
benchmarks through the engine) · **confirmed as a factor** (attribution assigns it the return) ·
**unexplained** (confirmed as a book, not as a factor — the usual state, and the interesting one) ·
**true by construction**.

### 1. La señal combinada

**Evidencia: ninguna nota todavía; es un lead.** La pregunta que lo resolvería: *¿el libro rinde
más que el mercado US, neto de costos, en un universo que conserva las acciones deslistadas y con la
medida de riesgo fijada antes de la prueba?*

- **Para leer:** Jegadeesh & Titman (1993), *Returns to Buying Winners and Selling Losers*, y
  Carhart (1997), *On Persistence in Mutual Fund Performance*, para el momentum en acciones y como
  factor. Para la calidad no hay todavía ninguna fuente, ni en la biblioteca del investigador ni en
  su mapa de lecturas. En `Sources/` de esta estrategia hay dos papers candidatos, sin leer:
  `ssrn-3493305.pdf` y
  `WRAP-Navigating-factor-zoo-around-world-institutional-investor-perspective-2021.pdf`.
- **En contra:** McLean & Pontiff (2016), *Does Academic Research Destroy Stock Return
  Predictability?*: las anomalías se encogen una vez publicadas, y calidad y momentum lo están.
  Harvey, Liu & Zhu (2016), *… and the Cross-Section of Expected Returns*, sube la vara para
  cualquier factor. Son leads, sin nota.
- **Advertencia, sin nota en esta estrategia:** Paleologo (2021), *Advanced Portfolio Management*,
  dice que en acciones el retorno del último mes se revierte y el de uno a doce meses continúa
  (cap. 5, pp. 74–75), así que la columna de momentum tiene que decidir si salta el último mes.
  Hay que escribir la nota de ese capítulo aquí antes de que esto pese.

### 2. La combinación

**Evidencia: ninguna nota todavía; es un lead.** La pregunta que lo resolvería: *¿con el mismo
universo, rebalanceo, tamaño y costos, la combinación le gana a cada factor solo, y la ventaja se
lee como curva a través de los ajustes y no como una celda?*

- **Para leer:** *The Interaction of Value and Momentum Strategies* (1997, que el mapa de lecturas
  atribuye a Asness) y Asness, Moskowitz & Pedersen (2013), *Value and Momentum Everywhere*:
  juntar primas que fallan en momentos distintos. Tratan de value y momentum, no de calidad. Dicen
  por qué una combinación podría ganarle a sus partes, no que ésta lo haga.
- **En contra:** una combinación de dos factores publicados sigue siendo exposición a factores. El
  criterio 2 de `Paper_Trading/BITACORA.md` dice que, si el retorno se descompone entero en factores
  conocidos, el producto honesto es un fondo de factores más barato. Paleologo (2021) va en la misma
  línea: los inversionistas no pagan por montarse en el momentum (cap. 7, pp. 111 y 120). Es un
  lead: la nota está por escribir aquí.

### 3. La construcción

**true by construction**: ningún peso es negativo. **Untested as a source of return**: Paleologo
(2021) dice que las grandes pérdidas del momentum vienen del lado corto, cuando los perdedores
rebotan (cap. 5, p. 77). Un libro long-only no tiene ese lado, pero Paleologo no analiza ese caso.
La pregunta: *¿cuánto del riesgo del libro es beta de mercado, y cómo se porta en los rebotes que
castigan al momentum?* Para leer: Daniel & Moskowitz (2016), *Momentum Crashes*.

## What is not claimed

- **Not that the parameters are right.** La medida de calidad, la ventana del momentum, la regla
  que los junta, el rebalanceo y el número de acciones se fijan antes de la primera prueba, por una
  propiedad de la señal (persistencia, cobertura, rotación) y nunca por la métrica con que se
  juzgan. Eso defiende contra el data-snooping; no prueba que sean los mejores.
- **Not that this is out of sample.** Nothing is, until an experiment reaches step 7.
- **No que el retorno sea alfa propio.** Calidad y momentum son factores publicados; que el libro
  les gane a los dos solos no dice que haya algo fuera de ellos. Eso lo dice la atribución, en el
  paso 6.
- **No que el tamaño agregue algo.** La idea no dice cómo se pondera; hasta que lo diga, cualquier
  forma de ponderar es un parámetro.

## Where each half is named

- **La calidad:** `c_<calidad>`, con nombre por decidir, en `Data/Curator/custom_calculations.py`,
  si es una razón de los estados financieros de cada acción y solo mira su propia historia.
- **El momentum:** `c_<momentum>` en el Curator si su ventana queda fija; `r_<momentum>` en
  `Data/Refinery/custom_calculations.py` si un experimento la va a barrer.
- **La combinación:** `r_<calidad_momentum>` en la Refinery, porque ordenar acciones entre sí en
  cada fecha es trabajo de la Refinery.

---

## The five parts, and the job each does

| Part | Its job | The failure it prevents |
| --- | --- | --- |
| **The main idea** | one sentence somebody outside the team could repeat | a strategy nobody can explain is a strategy nobody can debug |
| **The objective** | the *capability* a finished version gives the desk, not a number | "a Sharpe of 1.2" is not something you can tell whether you have achieved |
| **The claims** | the sentence broken into parts testable separately, each with a status | a strategy that half works reads as working, unless the halves are listed |
| **What is not claimed** | what a reader might assume and would be wrong to | the reader assumes it anyway if you do not say |
| **The named columns** | which `c_*` or `r_*` column carries each half | attribution cannot say which half earned the return unless the halves have names |

---

**Where this stands, with every number and its caveats: [`RESULTS.md`](RESULTS.md).**
How work is done here, and the bar a result has to clear: [`AGENTS.md`](AGENTS.md).
