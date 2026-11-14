# Blueprint — Experiment 2

> **The hypothesis, fixed once written.** Thesis, the claim it moves, rules, predictions, success
> criteria, what would falsify it and key risks, recorded *before* any code runs.
>
> **This file does not change when results arrive.** A hypothesis edited after its test is no longer
> a hypothesis — that is the whole reason it is kept apart from the result. What the experiment
> actually produced is in [`FINDINGS_2.md`](FINDINGS_2.md); the running log, the thinking
> before this blueprint included, in [`JOURNAL_2.md`](JOURNAL_2.md).
>
> Record the date it was written, and delete this blockquote.

---

## Experiment 2 — cómo pesar las mismas 20

**Written 2026-10-15, after the analyzer measured inside the top (section 4.2), before any rule of
this experiment was coded.** Drafted with KaxaNuk-Researcher 0.33.0, commit 308ce8f.

**Lo que se vio antes de escribirlo**, registrado en `JOURNAL_2.md`:

- la sección 4.2 del analyzer, el orden del puntaje y del volumen dentro de las 20 acciones, en
  `RESULTS.md`;
- la concentración de cada forma de pesar: peso máximo y acciones efectivas en las 45 fechas;
- los resultados del Experimento 1 en el motor, que es el benchmark declarado y contexto compartido.
  El control de este experimento es su libro `quality_momentum`.

**Lo que no se vio.** Ningún retorno, Sharpe ni caída de un libro pesado como las variantes de
este experimento.

**El visto bueno.** El dueño vio este borrador en el chat del 2026-10-15 y pidió correr el backtest.
No contestó sobre el kill switch, así que la condición de *What would falsify it* es la propuesta
de este borrador, pendiente de que la confirme, la cambie o la rechace.

### Thesis

El libro del Experimento 1 le da 5 % a cada una de sus 20 acciones. Así ignora dos cosas: el orden
del puntaje *dentro* de las 20 y la liquidez de cada acción. **El escalonado** apuesta a que las de
mejor puntaje rinden más. **El peso por volumen** pone más dinero donde operar es más barato y cabe
más capital, y de paso se inclina hacia empresas grandes. La sección 4.2 del analyzer dice que la
primera apuesta va en contra y que la segunda apenas va a favor, casi solo desde 2015. El motor
cobra el mismo deslizamiento a todas las acciones, así que, si el peso por volumen gana aquí, gana
por rendimiento y no por operar más barato. Este experimento no busca la mejor forma de pesar:
pregunta si alguna de las cuatro mejora el rendimiento ajustado por riesgo frente al peso igual.

### The claim this moves

**Claim 1**, solo como construcción: `OBJECTIVE.md` dice que el tamaño es un parámetro, no un
claim.

- **Si ninguna variante gana**, el claim 1 se sigue evaluando con el libro de peso igual del
  Experimento 1.
- **Si una variante gana en todas las ventanas**, el claim 1 también se evalúa con ella, con la regla
  de estado del Experimento 1 (IR contra `mercado`), cuando el IR del motor sea válido.
- **Este experimento no cambia por sí solo ningún estado.**

### Rules

- **Selection:** idéntica a la del Experimento 1. Son las 20 de mayor `r_puntaje_quality_momentum`
  en cada fecha de decisión (`portfolio_construction.seleccionar_top`, buffer 0), con la misma
  reconciliación de precios (tolerancia de 5 días) y las mismas exclusiones por nombre.
- **Sizing:** cuatro variantes, implementadas en `Experiments/portfolio_construction.py`.
  - **`escalonado`:** por su lugar en el puntaje, cuatro grupos de cinco, con pesos en proporción
    4:3:2:1 (8 %, 6 %, 4 % y 2 % por acción). Si la reconciliación saca una acción, las demás
    conservan su proporción y se re-normalizan a 100 %.
  - **`volumen_tope_10`:** peso proporcional a `volumen_63d`, el valor operado promedio de 63 días
    que usa el filtro de liquidez, con un máximo de 10 % por acción, el doble del peso igual. El
    exceso se reparte entre las demás, en proporción a su peso, hasta que ninguna pasa del tope.
  - **`volumen_sin_tope`:** peso proporcional a `volumen_63d`.
  - **`volumen_raiz`:** peso proporcional a la raíz cuadrada de `volumen_63d`.
  - El volumen se lee en la fecha de decisión. Entre rebalanceos, los pesos se mueven con los
    precios.
  - **Por qué esos números, sin mirar el resultado:** 4:3:2:1 es la escalera lineal más simple; el
    tope es el doble del peso igual; la raíz es la forma usual de suavizar una proporción; 63 días
    es la columna que ya existe.
- **Cash, timing y lag:** los del Experimento 1. Hay 2 % de reserva de efectivo; se decide el último
  día hábil de mayo y de noviembre, y se opera al VWAP del día hábil siguiente.
- **Control:** `quality_momentum`, el libro de peso igual, corrido de nuevo aquí con el mismo código,
  en las mismas fechas y ventanas. Difiere de cada variante solo en la forma de pesar, y tiene que
  reproducir las cifras del Experimento 1 en la ventana completa.
- **Ventanas:**
  - la completa, de 2004-06-01 a 2026-08-14, y sus dos mitades, partidas en la operación del
    2015-06-01, como en el Experimento 1;
  - **dos corridas de sensibilidad que terminan el 2025-12-31**: la completa y la segunda mitad.
    Los precios de 2026 de MU y WDC no están verificados con otra fuente, y `volumen_sin_tope` pone
    35.7 % en MU en la decisión de mayo de 2026.
- **Costos y benchmark:** los del Experimento 1: 0.005 USD por acción de comisión, 5 pb de
  deslizamiento y 2 % de reserva, contra el archivo `MERCADO`.
- **La medida:** el Sharpe que reporta el motor, con tasa 0. No usa los retornos del benchmark, así
  que no lo toca el error de redondeo del IR (`JOURNAL_1.md`, 2026-10-12).
- **Screens deliberately absent:**
  - **la sensibilidad de D5:** en el Experimento 1, el libro de 20 acciones no tuvo posiciones con
    días sospechosos, y las variantes compran las mismas acciones;
  - **topes por sector:** el Experimento 1 tampoco los tiene.

### What this experiment should show

**Predictions, fixed before the run.** Cada una cita la sección 4.2 del analyzer, en `RESULTS.md`,
y se falsea con un Sharpe que reporta el motor.

| # | Prediction | Where it comes from | What would falsify it |
| --- | --- | --- | --- |
| 1 | **El escalonado no le gana al control.** Su Sharpe es menor que el del control en la ventana completa y en cada mitad | analyzer, sección 4.2: a 6 meses, sin traslape de ventanas, el puntaje dentro de las 20 ordena en contra: −0.068, positivo en 39.5 % de 43 fechas; −0.073 en la primera mitad y −0.063 en la segunda. El grupo de mayor puntaje rindió 1.82 puntos menos que el de menor | que el Sharpe del escalonado supere al del control en alguna de las tres ventanas |
| 2 | **Lo que gana el volumen, lo gana desde 2015.** En cada variante de volumen, la diferencia de Sharpe contra el control es mayor en la segunda mitad que en la primera | analyzer, sección 4.2: a 6 meses, el volumen ordena +0.054, positivo en 58.1 % de 43 fechas; +0.011 antes de mayo de 2015 y +0.095 desde entonces | que en alguna de las tres variantes de volumen la diferencia en la primera mitad sea igual o mayor que en la segunda, en la corrida hasta 2026-08-14 o en la que termina el 2025-12-31 |

**Pistas (leads), que no son predicciones.** Hay cuatro, y se cuentan aparte:

| # | Lo que se querría predecir | Antes de predecirlo |
| --- | --- | --- |
| L1 | que pesar por volumen baje las comisiones por dólar invertido | ninguna medición lo respalda. La comisión es por acción, y depende del precio de cada una |
| L2 | si una ventaja del volumen es solo una inclinación al tamaño: dentro de las 20, el Spearman entre volumen y capitalización es 0.827 (sección 4.2) | la atribución del paso 6, cuyas entradas no existen todavía |
| L3 | si una diferencia de Sharpe es distinguible del azar con cuatro pruebas | la nota de Bailey & López de Prado (2014) o de Harvey & Liu (2015), pistas en `BIBLIOGRAPHY.md` |
| L4 | la fuente en contra: DeMiguel, Garlappi & Uppal (2009) dicen que el peso igual es difícil de superar fuera de muestra | su nota, que no existe: en `BIBLIOGRAPHY.md` está sin leer |

**Lo que se observa y no se puede predecir:** la volatilidad, la caída máxima, las comisiones y el
deslizamiento de cada variante.

### Success criteria

1. **Una variante gana** solo si su Sharpe supera al del control **y** al de `mercado` en la ventana
   completa y en las dos mitades, y lo sostiene en las dos corridas que terminan el 2025-12-31.
2. **El control reproduce el Experimento 1.** Su CAGR, volatilidad y Sharpe en la ventana completa
   son los de `quality_momentum` del 2026-10-12. Si no, nada se lee hasta saber por qué.
3. **Cada corrida pasa `verificar_corrida`.** Una que no pase se excluye por nombre en `RESULTS.md`.
4. **Las dos predicciones y las cuatro pistas** se evalúan en `FINDINGS_2.md`, incluidas las que
   salgan mal.

### What would falsify it

**Una sola condición, propuesta por este borrador y pendiente de que el dueño la confirme:**

> Ninguna de las cuatro variantes supera el Sharpe del control en la ventana completa y en sus dos
> mitades. Entonces la forma de pesar no mejora el libro, y se queda el peso igual.

**Las corridas repetidas** siguen la regla del Experimento 1: un falsificador se dispara si se
dispara en cualquiera de las corridas, incluidas las que terminan el 2025-12-31, y una confirmación
necesita todas.

**Lo que no puede rescatarlo.** Cambiar cualquiera de estas cosas es otro experimento, con su propio
conteo de pruebas:

- la proporción 4:3:2:1 o el número de grupos;
- el tope de 10 %;
- la raíz como exponente;
- la ventana de 63 días del volumen;
- la medida, que es el Sharpe;
- las ventanas, el corte de las mitades o el corte del 2025-12-31;
- todo lo de la lista del Experimento 1: la selección, el número de acciones, el rebalanceo, el
  puntaje, el universo, los costos y el benchmark.

**Trial count: 4.** Las corridas de las mitades y las que terminan el 2025-12-31 no suman. Cada
corrida corregida por un error de código suma una, y el error se escribe en `JOURNAL_2.md` antes
de volver a correr.

### Key risks

- **Los datos de 2026.** `volumen_sin_tope` pone 35.7 % en MU en la última decisión, y sus saltos
  de 2026 no están verificados. Por eso están las corridas que terminan el 2025-12-31.
- **La concentración.** `volumen_sin_tope` equivale a 5.5 acciones en la mediana de las fechas y
  llega a 1.9: 72.3 % en AAPL en mayo de 2012 y 69.6 % en NVDA en mayo de 2024. Su resultado
  depende de dos a cinco nombres, no del volumen como regla.
- **Volumen es casi tamaño.** Pista L2.
- **Elegir la mejor de cuatro sin deflactar.** Pista L3: el conteo se publica junto al ganador.
- **El sesgo de supervivencia y el sector de hoy** son los del Experimento 1.

### Open questions this experiment deliberately does not answer

Each is a later experiment, and each has to beat this one.

| # | Question | Why it is not answered here |
| --- | --- | --- |
| 1 | pesar dentro de las 20 por el puntaje de cada factor por separado | cambia qué se mide, no solo cómo se pesa |
| 2 | pesar por capitalización en lugar de volumen | es otra columna; la sección 4.2 solo midió el volumen |
| 3 | cambiar el número de acciones | es otra regla de selección, no de pesos |
