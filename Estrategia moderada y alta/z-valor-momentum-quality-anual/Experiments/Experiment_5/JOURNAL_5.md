# Journal — Experiment 5

> **Append-only, dated, oldest first.** Maintained by the AI as work proceeds. Earlier entries are
> never edited; a correction is a new entry.
>
> **Este experimento no tiene blueprint, a propósito**: es una exploración pedida por el dueño
> después de ver la medición de las salidas dentro del semestre (`Data/medir_banderas.py`, en
> `RESULTS.md`, *Before any experiment*). Nada aquí es evidencia; cuenta en el conteo de pruebas.
> Experiment 1 is the shared context: the benchmark and its control are in
> [`JOURNAL_1.md`](../Experiment_1/JOURNAL_1.md).

---

## 2026-11-13 — el golden cross como stop loss, fijado antes de correr el motor

- Idea / question: el dueño pidió implementar un golden cross como stop loss sobre el libro.
  ¿Mejora `quality_momentum` si cada acción se vende cuando su media de 50 días cruza por debajo de
  la de 200?
- What we tried / considered: la regla, fijada antes de la primera corrida:
  - **El libro base** es `quality_momentum` del Experimento 1, tal cual
    (`Experiments/Experiment_1/Portfolio/quality_momentum.csv`, solo leído): las mismas 20, peso
    igual, las mismas fechas, costos y benchmark `MERCADO`.
  - **La salida:** al cierre de un día, la media de 50 días del cierre ajustado de una acción del
    libro cruza por debajo de su media de 200 (evento: el día anterior estaba arriba). La acción se
    vende al VWAP del día hábil siguiente y su peso queda en efectivo hasta el siguiente rebalanceo
    semestral. Sin veto: en el rebalanceo, la selección es la normal.
  - **Lo que no se cambia:** las otras 19 se dejan como estén. Cada salida es una fecha extra del
    archivo de pesos con los pesos que ya tenían al cierre anterior (el motor invierte 98 % de lo
    que pesan las columnas, como muestran sus pesos diarios), y la acción vendida en cero.
  - **El control** es `quality_momentum`, el mismo libro sin la salida.
  - **Se corre** en la ventana completa, las dos mitades del Experimento 1 y hasta 2025-12-31.
  - **Lo que dice la medición, antes de correr:** después de un cruce, la acción rinde lo mismo que
    el mercado (−0.3 % de exceso); vender le resta al libro cerca de 1 pp por semestre, bruto, y en
    las dos mitades. Se espera que el libro con stop quede debajo de su control.
  - La versión por estado (vender si la media de 50 ya está debajo de la de 200, también al entrar)
    no se corre: sería además un filtro de entrada, un segundo ingrediente.
- Outcome / decision: se corre como exploración.
- Open threads: el golden cross del mercado (vender el libro entero) queda medido y sin correr.

## 2026-11-13 — primera corrida, excluida: el motor ajustó las otras acciones

- Idea / question: correr la regla de la entrada anterior.
- What we tried / considered: 318 salidas en 297 fechas extra, ninguna saltada por falta de precio.
  Las cuatro corridas pasaron `verificar_corrida`. Al leer las órdenes, en cada fecha de salida el
  motor también compró y vendió un poco de las otras acciones: 2.3 % del valor del libro por fecha,
  en mediana (6.3 % en el percentil 90). La causa: sus pesos se calcularon con el cierre del día
  anterior y el motor opera al VWAP del día de la venta, así que el movimiento de un día se volvió
  una orden.
- Outcome / decision: **la corrida se excluye por nombre**: operó más de lo que dice la regla. Sus
  cifras, solo para el registro (Sharpe completa 0.580, primera mitad 0.527, segunda 0.630, hasta
  2025 0.519), están en `Backtest/resumen_experimento_5_primera_corrida.csv`. Los pesos de las otras
  se calculan ahora al VWAP del día de la venta, la única forma de decirle al motor que no las toque;
  qué acción sale sigue decidiéndose al cierre anterior, así que nada mira adelante.
- Open threads: ninguno.

## 2026-11-13 — el golden cross como stop: mejora el Sharpe, pero por 2008

- Idea / question: el libro con la salida corregida, y un contraste que separe el momento de la
  venta del simple hecho de tener efectivo.
- What we tried / considered:
  - **La corrida corregida:** los ajustes a las otras acciones bajan a 0.006 % del valor por fecha
    de salida (mediana; 0.074 % en el percentil 90). Efectivo medio del libro: 16.6 %, contra 3.0 %
    del control.
  - **El contraste, `quality_momentum_efectivo_fijo`:** el control sin stop, con 86 % de cada
    rebalanceo invertido, que da 16.3 % de efectivo medio. El Sharpe del motor usa tasa 0, así que
    el interés del efectivo cuenta como rendimiento sin volatilidad; este libro lo cobra igual.
    `exploracion_control_efectivo.py`.
  - Cifras del motor, las doce corridas válidas (el control es `quality_momentum` del Experimento 1;
    hasta 2025, el control del Experimento 2, el mismo libro):

  | Ventana | Sharpe control | Sharpe stop | Sharpe efectivo fijo | Sortino stop | CAGR control | CAGR stop | Caída máx. control | Caída máx. stop | Caída máx. efectivo fijo |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | completa | 0.507 | 0.585 | 0.537 | 0.789 | 11.78 % | 10.87 % | −63.96 % | −39.25 % | −56.01 % |
  | primera mitad | 0.320 | 0.531 | 0.360 | 0.725 | 7.64 % | 9.02 % | −63.96 % | −39.25 % | −56.01 % |
  | segunda mitad | 0.708 | 0.634 | 0.719 | 0.848 | 15.98 % | 12.71 % | −35.64 % | −32.68 % | −30.97 % |
  | hasta 2025 | 0.442 | 0.522 | 0.471 | 0.705 | 9.85 % | 9.00 % | −63.96 % | −39.25 % | −56.01 % |

  - **Lo que se separa:** en la ventana completa, de los +0.078 de Sharpe sobre el control, +0.030
    son del efectivo y +0.048 del momento de la venta. Ese momento vale +0.171 en la primera mitad y
    **−0.085 en la segunda**; hasta 2025, +0.051.
  - **Dónde paga:** en el segundo semestre de 2008 el libro tuvo 44 % de efectivo en promedio y
    llegó a 100 %. En febrero a mayo de 2020 tuvo 35 % en promedio y hasta 80 %: vendió cerca del
    fondo de marzo y se perdió el rebote hasta el rebalanceo de junio.
  - **Costos:** casi iguales al control (comisiones 16,743 USD contra 16,138; deslizamiento 102,956
    contra 104,314): muchas acciones vendidas habrían salido en el rebalanceo de todos modos.
- Outcome / decision:
  - **Lo que se esperaba antes de correr** (el libro con stop debajo de su control) **falló en
    Sharpe** en la ventana completa, la primera mitad y hasta 2025; se cumplió en la segunda mitad y
    en el CAGR (10.87 % contra 11.78 %). La medición promediaba por posición y no veía que las
    salidas se juntan en el tiempo: en una caída de todo el mercado, muchas acciones cruzan a la vez
    y el libro queda en efectivo justo entonces.
  - **No es evidencia, y no se adopta.** El momento de la venta cambia de signo entre mitades y su
    ventaja es casi toda 2008, el mismo único evento que encontró la medición del filtro de mercado.
    Una regla que gana en una mitad y pierde en la otra no pasaría el criterio de un blueprint.
    Lo que sí deja: la caída máxima baja de −64 % a −39 % sin cambiar los costos.
  - Conteo: dos libros (el stop y su contraste) en cuatro ventanas, más la corrida excluida.
- Open threads: si una regla de mercado, con menos parámetros, protege igual en 2008 sin vender
  en el fondo de 2020; eso necesita un blueprint escrito antes, con estas cifras ya vistas.

## 2026-11-13 — el mismo stop sobre máxima diversificación, fijado antes de correr

- Idea / question: el dueño preguntó cómo queda el golden cross como stop junto con la
  experimentación de pesos. Se toma el mejor libro de esa exploración, máxima diversificación
  (Experimento 3, Sharpe 0.643), con su archivo de pesos tal cual
  (`Experiments/Experiment_2/Portfolio/metodos_lab/max_diversification.csv`, solo leído).
- What we tried / considered: la misma regla de salida, sin cambios. Tres libros, cuatro ventanas
  cada uno: máxima diversificación sin stop (sus mitades y su corrida hasta 2025 no existían), con
  stop, y sin stop con el efectivo medio del libro con stop. Los scripts aceptan ahora `--base=` y
  `--nombre=`.
- Outcome / decision: se corre como exploración; suma tres libros al conteo.
- Open threads: ninguno todavía.

## 2026-11-13 — sobre máxima diversificación, el stop no suma nada al efectivo

- Idea / question: la prueba de la entrada anterior.
- What we tried / considered: doce corridas válidas. 236 salidas en 44 semestres; efectivo medio
  18.1 % con stop, 3.9 % sin stop y 17.6 % en el contraste (85.5 % invertido). Cifras del motor:

  | Ventana | Sharpe sin stop | Sharpe con stop | Sharpe efectivo fijo | Caída máx. sin stop | con stop | efectivo fijo |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | completa | 0.643 | 0.659 | 0.662 | −54.69 % | −38.98 % | −47.54 % |
  | primera mitad | 0.443 | 0.539 | 0.469 | −54.69 % | −38.98 % | −47.54 % |
  | segunda mitad | 0.852 | 0.770 | 0.859 | −32.76 % | −27.90 % | −28.20 % |
  | hasta 2025 | 0.613 | 0.636 | 0.633 | −54.69 % | −38.98 % | −47.54 % |

  CAGR en la completa: 13.03 % sin stop, 10.91 % con stop, 11.32 % con efectivo fijo.
- Outcome / decision: frente al contraste, el momento de la venta da −0.003 de Sharpe en la ventana
  completa, +0.070 en la primera mitad, −0.089 en la segunda y +0.003 hasta 2025. Lo que el stop
  mejora en Sharpe es el efectivo, no la salida; solo la caída máxima es menor (−39 % contra −48 %).
  Combinar los dos no da una regla nueva; no se adopta.
- Open threads: los mismos de la entrada anterior.

## 2026-11-13 — frente al índice KN US Equity Core, en las cuatro ventanas

- Idea / question: el dueño preguntó si los libros le ganan al mercado, que para él es el índice
  KN US Equity Core, y pidió evaluar también el Sortino.
- What we tried / considered: `comparar_con_kn_core_ventanas.py`, sin correr el motor: Sharpe y
  Sortino con la fórmula del motor (tasa 0), calculados igual para el índice y para los libros
  desde el valor diario. Son cifras derivadas; anualizan por días hábiles y no coinciden al decimal
  con las del motor. Se detuvo una corrida del libro `mercado` en las cuatro ventanas que el dueño
  no necesitaba; no se lee.
- Outcome / decision:
  - **Máxima diversificación, sin stop, le gana al índice en Sharpe y en Sortino en las cuatro
    ventanas** (completa 0.668 y 0.944 contra 0.602 y 0.846; primera mitad 0.458 y 0.644 contra
    0.440 y 0.618; segunda mitad 0.887 y 1.260 contra 0.780 y 1.096; hasta 2025 0.637 y 0.898
    contra 0.580 y 0.813). También sus versiones con stop y con el mismo efectivo. En la primera
    mitad, el margen sin stop es de 0.018 de Sharpe.
  - Peso igual con stop le gana solo en la completa (0.607 contra 0.602) y en la primera mitad;
    pierde en la segunda y hasta 2025. El control no le gana en ninguna.
  - No es evidencia: máxima diversificación salió de una lista de catorce métodos, y los libros con
    17 % a 18 % de efectivo cobran su interés, que el Sharpe con tasa 0 cuenta como rendimiento y el
    índice no tiene.
- Open threads: el blueprint de máxima diversificación, que ya tiene a quién ganarle en cada ventana.

## 2026-11-13 — los libros por volumen frente al índice KN US Equity Core

- Idea / question: el dueño preguntó lo mismo para la experimentación por volumen del
  Experimento 2.
- What we tried / considered: diez libros por volumen ya corridos en las cuatro ventanas, leídos
  con `comparar_con_kn_core_ventanas.py` (busca sus carpetas dentro de
  `Experiments/Experiment_2/Backtest/`). Cifras derivadas, misma fórmula que el índice.
- Outcome / decision: **ningún libro por volumen le gana al índice en las cuatro ventanas.** Todos
  pierden en la primera mitad (Sharpe 0.290 a 0.367 contra 0.440) y hasta 2025 (0.462 a 0.545
  contra 0.580). En la segunda mitad ganan casi todos (el tope de 20 %, 0.877 y 1.268 de Sortino,
  contra 0.780 y 1.096). En la ventana completa solo el reajuste a 63 días queda arriba (0.613 y
  0.879 contra 0.602 y 0.846). Sus caídas máximas, de −64 % a −68 %, contra −54 % del índice.
  Máxima diversificación sigue siendo el único libro de las 20 acciones que gana en todas.
- Open threads: ninguno nuevo.

## 2026-11-13 — el mismo stop sobre el libro por volumen con reajuste a 63 días, antes de correr

- Idea / question: el dueño pidió aplicar el stop al libro por volumen entre 1 % y 20 % con
  reajuste a 63 días (`Experiments/Experiment_2/Portfolio/exploracion/volumen_tope_20_piso_1_63d.csv`,
  solo leído), el único por volumen arriba del índice en la ventana completa.
- What we tried / considered: la misma regla de salida. Una diferencia que viene del libro: sus
  pesos se reajustan cada 63 días, así que el efectivo de una salida espera al siguiente reajuste,
  no al semestre, y una acción vendida puede volver en ese reajuste si sigue entre las 20. Tres
  libros en cuatro ventanas: el de 63 días tal cual (ya corrido en el Experimento 2), con stop, y
  sin stop con el efectivo medio del libro con stop.
- Outcome / decision: se corre como exploración; suma dos libros al conteo.
- Open threads: ninguno todavía.

## 2026-11-13 — el stop sobre el libro por volumen a 63 días: el mismo patrón

- Idea / question: la prueba de la entrada anterior sobre el libro de 63 días.
- What we tried / considered: una columna del libro cae en día feriado (2008-09-01); el script
  tomaba el precio de entrada justo ese día y falló. Ahora toma el primer día hábil siguiente, como
  el motor. 323 salidas; efectivo medio 11.6 % con stop y 10.9 % en el contraste (91.2 % invertido).
  Doce corridas válidas; el libro sin stop es el del Experimento 2. Cifras del motor:

  | Ventana | Sharpe sin stop | con stop | mismo efectivo | Sortino con stop | Caída máx. sin stop | con stop | mismo efectivo |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | completa | 0.590 | 0.657 | 0.603 | 0.900 | −68.22 % | −46.62 % | −63.99 % |
  | primera mitad | 0.355 | 0.562 | 0.373 | 0.790 | −68.22 % | −46.62 % | −63.99 % |
  | segunda mitad | 0.839 | 0.746 | 0.843 | 0.999 | −35.95 % | −34.00 % | −33.06 % |
  | hasta 2025 | 0.521 | 0.600 | 0.534 | 0.825 | −68.22 % | −46.62 % | −63.99 % |

- Outcome / decision: el momento de la venta da +0.054 en la completa, +0.189 en la primera mitad,
  −0.097 en la segunda y +0.066 hasta 2025. **En los tres libros probados el patrón es el mismo**:
  la salida paga antes de 2015 (2008) y resta después. Frente al índice KN Core (derivado), el libro
  de 63 días con stop gana en la completa, la primera mitad y hasta 2025, y empata en la segunda
  (Sharpe 0.777 contra 0.780; Sortino 1.116 contra 1.096). No se adopta, por la misma razón.
- Open threads: desde esta entrada el benchmark técnico del motor es `KN_CORE`
  (`Data/escribir_benchmark_kn_core.py`); las corridas anteriores usaron `MERCADO`, que no cambia
  ninguna de estas cifras.

## 2026-11-13 — stop de 20 % con recompra a 63 días, fijado antes de correr

- Idea / question: el dueño describió otra salida: si una acción cae 20 % se vende sola, y se
  vuelve a comprar después de los días que fija la regla de golden flow (el veto de 63 días hábiles
  del documento que compartió). ¿Mejora el libro?
- What we tried / considered: la regla, fijada antes de correr:
  - **La salida:** al cierre, la acción vale 20 % o menos que su precio de compra (el VWAP del día en
    que entró, o el de su recompra). Se vende al VWAP del día hábil siguiente y el dinero queda en
    efectivo.
  - **La recompra:** 63 días hábiles después de la venta, al VWAP de ese día, con el mismo dinero de
    la venta, si el siguiente rebalanceo no llegó antes; si llega, decide la selección normal. Desde
    la recompra, el 20 % se cuenta desde el nuevo precio, y la acción puede volver a salir.
  - Las demás acciones no se tocan: cada venta y cada recompra es una fecha extra del archivo de
    pesos, con los pesos de las demás al VWAP de ese día.
  - **Sobre dos libros:** peso igual (`quality_momentum`) y máxima diversificación, en las cuatro
    ventanas, con el índice KN Core como benchmark del motor. Después, su contraste con el mismo
    efectivo y sin stop.
  - **Lo que dice la medición, antes de correr:** después de caer 20 %, la acción sube +2.3 % en
    promedio hasta el rebalanceo (+0.3 % sobre el índice), y vender sin recomprar le resta al libro
    0.4 pp por semestre. La recompra a los 63 días puede recuperar parte de esa subida.
- Outcome / decision: se corre como exploración; suma dos libros y sus contrastes al conteo.
- Open threads: ninguno todavía.

## 2026-11-14 — stop de 20 % con recompra a 63 días: el mejor stop, y aun así pierde después de 2015

- Idea / question: la prueba de la entrada anterior.
- What we tried / considered: dieciséis corridas válidas, ya con `KN_CORE` como benchmark del motor.
  Peso igual: 191 ventas y 97 recompras, efectivo medio 9.7 %; máxima diversificación: 141 y 76,
  9.5 %. Contrastes sin stop con el mismo efectivo: 93.1 % y 94.3 % invertido. Cifras del motor:

  | Libro | Ventana | Sharpe sin stop | con stop | mismo efectivo | Momento de la venta | Sortino con stop | Caída máx. con stop | mismo efectivo |
  | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | peso igual | completa | 0.507 | 0.652 | 0.522 | +0.130 | 0.874 | −39.77 % | −59.96 % |
  | peso igual | primera mitad | 0.320 | 0.620 | 0.340 | +0.280 | 0.847 | −39.77 % | −59.96 % |
  | peso igual | segunda mitad | 0.708 | 0.682 | 0.714 | −0.032 | 0.900 | −32.51 % | −33.37 % |
  | peso igual | hasta 2025 | 0.442 | 0.598 | 0.457 | +0.141 | 0.804 | −39.77 % | −59.96 % |
  | máxima diversificación | completa | 0.643 | 0.744 | 0.651 | +0.093 | 1.004 | −36.22 % | −51.91 % |
  | máxima diversificación | primera mitad | 0.443 | 0.681 | 0.453 | +0.228 | 0.937 | −36.22 % | −51.91 % |
  | máxima diversificación | segunda mitad | 0.852 | 0.803 | 0.855 | −0.052 | 1.066 | −27.83 % | −30.97 % |
  | máxima diversificación | hasta 2025 | 0.613 | 0.732 | 0.621 | +0.111 | 0.990 | −36.22 % | −51.91 % |

  CAGR en la completa: peso igual 12.14 % con stop (11.78 % sin stop); máxima diversificación
  12.52 % (13.03 %).
- Outcome / decision: es la mejor salida probada: el momento de la venta gana en la completa, la
  primera mitad y hasta 2025, en los dos libros, y el CAGR de peso igual no baja. Pero **sigue
  restando en la segunda mitad** (−0.032 y −0.052), así que no pasaría el criterio de dos mitades de
  un blueprint, y el 20 % y los 63 días se eligieron con resultados ya vistos. Es el primer
  candidato con base para un blueprint propio, con el umbral y la espera fijados por una propiedad
  de la señal y un barrido publicado.
- Open threads: un barrido de umbral (15 %, 20 %, 25 %) y de espera, leído como curva, antes de
  cualquier blueprint.

## 2026-11-14 — barrido del stop con recompra, fijado antes de correr

- Idea / question: el dueño pidió el barrido del stop con recompra sobre máxima diversificación y
  sobre el libro por volumen entre 1 % y 20 % con reajuste a 63 días. ¿El resultado del 20 % y 63
  días es un punto de una curva estable, o una celda suelta?
- What we tried / considered: umbral de caída 15 %, 20 % y 25 %; espera para recomprar 21, 63 y
  126 días hábiles (un mes, un trimestre y un semestre). Nueve combinaciones por libro, cada una en
  las cuatro ventanas, con `exploracion_stop_recompra.py` y `KN_CORE` como benchmark. La de 20 % y
  63 días sobre máxima diversificación ya existe y no se repite. Sin contrastes de efectivo: con
  cerca de 10 % de efectivo, el contraste movió el Sharpe en menos de 0.02 en las dos pruebas
  anteriores. Se leen como curva; no se elige la mejor celda.
- Outcome / decision: se corre como exploración; suma 17 variantes al conteo.
- Open threads: ninguno todavía.

## 2026-11-14 — barrido del stop con recompra: resultado

- Idea / question: la de la entrada anterior. ¿El 20 % y 63 días es un punto de una curva estable?
- What we tried / considered: las 17 combinaciones fijadas, 68 corridas del motor, todas válidas.
  Cifras del motor; ventanas completa / primera mitad / segunda mitad / hasta 2025. Sin stop:
  máxima diversificación CAGR 13.03 / 9.09 / 17.02 / 12.13 %, Sharpe 0.643 / 0.443 / 0.852 / 0.613;
  volumen a 63 días CAGR 15.62 / 9.51 / 21.96 / 13.13 %, Sharpe 0.590 / 0.355 / 0.839 / 0.521.

  Máxima diversificación (CAGR % y Sharpe, cuatro ventanas):

  | Umbral | Espera | CAGR | Sharpe | Caída completa |
  | --- | --- | --- | --- | ---: |
  | 15 % | 21 | 12.1 / 10.0 / 14.1 / 11.2 | 0.700 / 0.586 / 0.811 / 0.669 | −43.4 % |
  | 15 % | 63 | 11.8 / 10.2 / 13.3 / 10.9 | 0.736 / 0.656 / 0.812 / 0.707 | −36.4 % |
  | 15 % | 126 | 11.4 / 10.7 / 12.2 / 10.7 | 0.750 / 0.733 / 0.767 / 0.729 | −32.5 % |
  | 20 % | 21 | 12.6 / 10.2 / 15.0 / 11.9 | 0.705 / 0.578 / 0.830 / 0.688 | −46.3 % |
  | 20 % | 63 | 12.5 / 11.1 / 13.9 / 11.9 | 0.744 / 0.681 / 0.803 / 0.732 | −36.2 % |
  | 20 % | 126 | 12.7 / 11.9 / 13.5 / 12.1 | 0.779 / 0.760 / 0.797 / 0.770 | −32.4 % |
  | 25 % | 21 | 12.3 / 9.5 / 15.2 / 11.5 | 0.670 / 0.521 / 0.816 / 0.645 | −49.5 % |
  | 25 % | 63 | 12.6 / 10.7 / 14.4 / 11.8 | 0.717 / 0.634 / 0.794 / 0.694 | −38.5 % |
  | 25 % | 126 | 12.8 / 11.3 / 14.3 / 12.0 | 0.750 / 0.700 / 0.797 / 0.730 | −35.6 % |

  Volumen a 63 días (63 y 126 días de espera dan cifras idénticas: 0 recompras, el rebalanceo llega
  antes):

  | Umbral | Espera | CAGR | Sharpe | Caída completa |
  | --- | --- | --- | --- | ---: |
  | 15 % | 21 | 13.6 / 10.4 / 16.8 / 12.0 | 0.615 / 0.478 / 0.750 / 0.569 | −52.5 % |
  | 15 % | 63 o 126 | 12.8 / 11.9 / 13.7 / 11.6 | 0.611 / 0.580 / 0.640 / 0.580 | −42.7 % |
  | 20 % | 21 | 14.8 / 10.8 / 18.8 / 12.8 | 0.632 / 0.471 / 0.789 / 0.579 | −59.5 % |
  | 20 % | 63 o 126 | 15.2 / 13.3 / 17.1 / 13.2 | 0.672 / 0.613 / 0.728 / 0.623 | −46.4 % |
  | 25 % | 21 | 15.0 / 10.7 / 19.5 / 12.9 | 0.620 / 0.448 / 0.789 / 0.564 | −60.5 % |
  | 25 % | 63 o 126 | 15.5 / 12.5 / 18.4 / 13.3 | 0.657 / 0.557 / 0.753 / 0.604 | −51.3 % |

- Outcome / decision: la curva es estable, no una celda suelta. En los dos libros el Sharpe sube y
  la caída baja al alargar la espera, en los tres umbrales; el umbral mueve poco (cerca de 0.03 a
  0.06) y el 20 % queda arriba en los dos. Pero: (1) 126 días en máxima diversificación y 63 o 126 en
  volumen dan 0 recompras, así que lo que gana es **salir y no volver hasta el rebalanceo**, no la
  recompra; (2) **ninguna combinación iguala la segunda mitad** sin stop (Sharpe 0.767–0.830 contra
  0.852; 0.640–0.789 contra 0.839) y el CAGR baja en la completa y la segunda mitad en todas; la
  mejora es de la primera mitad (2008). Sigue siendo exploración con datos vistos: 17 variantes más
  al conteo.
- Open threads: un blueprint del stop sin recompra (salir hasta el siguiente rebalanceo), con el
  umbral fijado por una propiedad de la señal, y su contraste con el mismo efectivo.

## 2026-11-14 — recompra dentro del mismo periodo, fijado antes de correr

- Idea / question: el dueño pidió que la acción vendida por el stop se recompre dentro del periodo
  del rebalanceo en que se compró, aunque falte mucho para el siguiente. En el barrido, 126 días en
  máxima diversificación (semestral) y 63 o 126 en volumen (reajuste a 63 días) no recompraron
  nunca: la espera no cabía en el periodo, y la acción solo volvía en el rebalanceo, si seguía
  seleccionada.
- What we tried / considered: el stop de 20 % (la regla del dueño), con esperas que caben en el
  periodo de cada libro: volumen a 63 días con 10 y 42 días (21 ya existe); máxima diversificación
  con 42 y 84 días (21 y 63 ya existen). Una venta tan tardía que la espera pase del rebalanceo sigue
  sin recompra: ahí la recompra la hace el rebalanceo. `exploracion_stop_recompra.py`, `KN_CORE`,
  cuatro ventanas, sin contrastes de efectivo.
- Outcome / decision: se corre como exploración; suma 4 variantes al conteo (16 corridas).
- Open threads: ninguno todavía.

## 2026-11-14 — recompra dentro del mismo periodo: resultado

- Idea / question: la de la entrada anterior.
- What we tried / considered: 4 variantes, 16 corridas del motor, todas válidas. Stop de 20 %, cifras
  del motor, ventanas completa / primera mitad / segunda mitad / hasta 2025, con las esperas que ya
  existían para leer la curva entera:

  | Libro | Espera | Recompras | CAGR % | Sharpe | Caída completa |
  | --- | ---: | ---: | --- | --- | ---: |
  | volumen 63 d | 10 | 207 | 14.9 / 10.1 / 19.9 / 13.0 | 0.614 / 0.416 / 0.815 / 0.564 | −62.8 % |
  | volumen 63 d | 21 | 140 | 14.8 / 10.8 / 18.8 / 12.8 | 0.632 / 0.471 / 0.789 / 0.579 | −59.5 % |
  | volumen 63 d | 42 | 53 | 14.9 / 12.2 / 17.6 / 12.9 | 0.655 / 0.559 / 0.747 / 0.604 | −52.2 % |
  | volumen 63 d | 63 | 0 | 15.2 / 13.3 / 17.1 / 13.2 | 0.672 / 0.613 / 0.728 / 0.623 | −46.4 % |
  | máx. diversificación | 21 | 143 | 12.6 / 10.2 / 15.0 / 11.9 | 0.705 / 0.578 / 0.830 / 0.688 | −46.3 % |
  | máx. diversificación | 42 | 101 | 12.5 / 10.9 / 14.2 / 11.9 | 0.734 / 0.654 / 0.811 / 0.717 | −39.6 % |
  | máx. diversificación | 63 | 122 | 12.5 / 11.1 / 13.9 / 11.9 | 0.744 / 0.681 / 0.803 / 0.732 | −36.2 % |
  | máx. diversificación | 84 | 47 | 12.7 / 11.4 / 14.0 / 12.1 | 0.771 / 0.720 / 0.819 / 0.762 | −35.2 % |
  | máx. diversificación | 126 | 0 | 12.7 / 11.9 / 13.5 / 12.1 | 0.779 / 0.760 / 0.797 / 0.770 | −32.4 % |

- Outcome / decision: la curva es monótona en los dos libros: cuanto antes se recompra, peor el
  Sharpe de la completa y de la primera mitad y más honda la caída; recomprar pronto solo ayuda en
  la segunda mitad, y ni así llega al libro sin stop (0.852 y 0.839). Recomprar dentro del periodo
  no agrega nada frente a esperar el rebalanceo. Exploración con datos vistos: 4 variantes más.
- Open threads: ninguno; la pregunta del stop por acción queda cerrada aquí, y el Experimento 6
  prueba el filtro de régimen.

## 2026-11-14 — el dueño elige dos variantes

- Idea / question: el dueño: "Nos quedamos con esas 2 variantes tanto la mejor por volumen, como la
  maxima diversificacion", después de ver todas las variantes frente a KN US Equity Core en la misma
  base derivada (valor diario del motor e índice con la misma fórmula, tasa 0).
- What we tried / considered: las dos que se quedan, cifras derivadas, completa / primera mitad /
  segunda mitad / hasta 2025, contra KN Core 0.602 / 0.440 / 0.780 / 0.580 de Sharpe y 0.846 /
  0.618 / 1.096 / 0.813 de Sortino:
  - **Máxima diversificación con stop de 20 % y recompra en el rebalanceo** (`..._stop_20_recompra_126`,
    0 recompras): Sharpe 0.809 / 0.788 / 0.829 / 0.800, Sortino 1.134 / 1.118 / 1.150 / 1.121, CAGR
    13.2 / 12.3 / 14.1 / 12.6 %. Sin stop: 0.668 / 0.458 / 0.887 / 0.637.
  - **Volumen a 63 días con stop de 25 % y recompra en el rebalanceo** (`volumen_63d_stop_25_recompra_63`,
    0 recompras): Sharpe 0.683 / 0.577 / 0.784 / 0.627, Sortino 0.975 / 0.835 / 1.107 / 0.890, CAGR
    16.1 / 13.0 / 19.2 / 13.8 %. De las tres por volumen que le ganan a KN Core en Sharpe y Sortino en
    las cuatro ventanas (20 %/21, 25 %/21 y 25 %/63), es la de mayor Sharpe en la completa. La de
    20 %/63 tiene más (0.698) pero pierde en la segunda mitad (0.758).
- Outcome / decision: las dos quedan como candidatas del dueño. **Se eligieron por la métrica con
  que se juzgan, como la mejor de unas 57 variantes con datos ya vistos**: son observaciones, no
  evidencia, y ninguna tiene blueprint. Las dos son el mismo stop sin recompra antes del
  rebalanceo; en las dos el stop le resta a la segunda mitad frente al libro sin stop (0.829
  contra 0.887; 0.784 contra 0.874).
- Open threads: que una de las dos llegue a evidencia pide datos que nadie ha visto (paper trading
  desde hoy) o un blueprint con su control; el Experimento 6 (filtro de régimen) sigue firmado.

## 2026-11-14 — modelo de factores sobre las dos variantes elegidas

- Idea / question: ¿cuánto de las dos variantes elegidas es exposición a factores y cuánto es
  propio?
- What we tried / considered: `atribucion_factores.py`, KaxaNuk Attribution Analysis con el KN US
  Equity Factor Model (Analytics Factory, 2026-11-06), 16 factores (mercado con el nombre
  `f_mercado`, cinco estilos, once sectores KN); los archivos de totales del Factory no se pasan.
  Libro: los pesos diarios del motor, movidos un día, sin la reserva de efectivo. Rendimientos:
  cierre ajustado menos la tasa del Tesoro del día (mediana del rendimiento total menos el
  `Total_Excess_Returns` del Factory; 1.73 % al año en promedio).
  - Primera corrida con la 0.3.0: la descomposición acumulada dejaba el idiosincrático en 0
    mientras la tabla diaria no; no se citó. El dueño actualizó a la 0.7.0.
  - Segunda corrida, 0.7.0, con rendimientos totales: el residuo se quedaba con la tasa del
    Tesoro, porque los factores explican el exceso sobre ella. Se descartó por esa razón.
  - Tercera corrida, 0.7.0, en exceso de la tasa, enlace de Carino: la que vale. Cobertura de la
    librería 86–95 %; ASN, EQR y SHPG no están en el modelo.

  Parte del rendimiento en exceso, completa / primera mitad / segunda mitad:

  | Fuente | Máx. diversificación, stop 20 % | Volumen 63 d, stop 25 % |
  | --- | --- | --- |
  | Mercado | 74.2 / 71.4 / 76.6 % | 60.1 / 70.8 / 52.4 % |
  | Momentum | 15.9 / 14.4 / 17.2 % | 17.0 / 18.0 / 16.3 % |
  | Tecnología | 5.0 / −1.2 / 10.7 % | 11.0 / −1.2 / 19.7 % |
  | Tamaño | −1.1 / 11.9 / −13.0 % | 0.3 / 0.1 / 0.5 % |
  | Beta, volatilidad residual, valor | todos negativos | todos negativos |
  | Idiosincrático | 14.3 / 2.8 / 25.2 % | 26.6 / 23.8 / 28.7 % |

- Outcome / decision: las dos son sobre todo mercado y momentum. Lo propio es 14 % en máxima
  diversificación, casi todo desde 2015, y 27 % en volumen, estable entre mitades. Es la
  descomposición del rendimiento del libro, no de su ventaja sobre KN Core.
- Open threads: la versión activa contra los pesos de KN Core (holdings diarios del índice, el
  libro ensanchado al índice) y Brinson-Fachler por sector KN; las dos piden el pipeline
  `attribute()` de la 0.7.0.

## 2026-11-14 — atribución activa contra KN Core de las dos variantes elegidas

- Idea / question: ¿de dónde sale la ventaja de las dos variantes sobre KN US Equity Core?
- What we tried / considered: `atribucion_activa.py`, el pipeline `attribute()` de KaxaNuk
  Attribution Analysis 0.7.0: Brinson-Fachler textbook por sector KN (sectores leídos de los
  archivos de sector del modelo) y el modelo de factores activo, enlazados con Carino. El libro
  ensanchado a los miembros del índice con peso 0; los pesos diarios del índice
  (`KN_US_Equity_Core_Holdings_Daily.csv`); los dos movidos un día. Precios de los miembros que el
  motor no tiene leídos de los parquet de Sharadar, solo lectura. Rendimientos totales, sin
  costos. Reconciliación: benchmark de la librería 12.58 % anual contra 12.44 % del archivo del
  índice (completa); 10.25 % contra 10.09 % y 14.86 % contra 14.74 % por mitad. Aviso de la
  librería: 1,366 a 2,778 sector-fechas con peso y sin rendimiento en ese lado, sin selección
  acreditada.

  | | Máx. div. completa / 1.ª / 2.ª | Volumen completa / 1.ª / 2.ª |
  | --- | --- | --- |
  | Ventaja anual (librería) | 2.1 / 4.0 / 0.3 pp | 5.4 / 5.1 / 5.7 pp |
  | Ratio de información | 0.11 / 0.21 / 0.00 | 0.36 / 0.33 / 0.39 |
  | Beta frente al índice | 0.63 / 0.58 / 0.68 | 0.93 / 0.84 / 1.03 |
  | Ventaja acumulada: factores / idiosincrático | 2.25 / 3.55; 1.26 / −0.03; −1.09 / 1.20 | 6.02 / 14.37; 0.78 / 0.88; 0.40 / 2.74 |
  | Momentum activo (acumulado) | 5.42 / 0.54 / 0.97 | 10.16 / 0.77 / 1.67 |
  | Brinson: asignación / selección / interacción | −0.61 / 6.61 / −0.25 | 5.00 / 7.68 / 7.63 |

- Outcome / decision: volumen gana 5.4 puntos al año, 70 % idiosincrático y estable entre mitades;
  momentum es la mitad de su ventaja acumulada. Máxima diversificación gana 2.1 puntos al año,
  casi todo antes de 2015 y por factores (momentum y tamaño); desde 2015, 0.3 puntos, con la beta
  baja restando lo que el momentum y la selección suman. Exploración con datos vistos.
- Open threads: los libros contrafactuales (`alpha-decomposition`) para separar selección,
  tamaño de posición y momento; la misma atribución sobre Quality solo y Momentum solo cuando
  terminen sus corridas.
