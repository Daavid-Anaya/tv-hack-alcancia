# Journal — Experiment 2

> **Append-only, dated, oldest first.** Every iteration of this experiment, in the order it
> happened. Maintained by the AI as work proceeds.
>
> **Earlier entries are never edited.** The one exception is correcting an error, and the correction
> is written as a new entry saying what was wrong — not by rewriting the original.
>
> The hypothesis is in [`BLUEPRINT_2.md`](BLUEPRINT_2.md); the results that survive are in
> [`FINDINGS_2.md`](FINDINGS_2.md); what to try next is in each entry's open threads.

**Paths and figures inside entries are as they were written.** Where a path has since moved the
entry is left alone — it was correct on its date.

**Repository-level history lives in [`JOURNAL_1.md`](../Experiment_1/JOURNAL_1.md)**: the
benchmark, the data step, the engine and its calibration. Experiment 1 is the declared benchmark and
the shared context; this journal points there rather than copying it.

**Entry format:**

```
## YYYY-MM-DD — short topic

- Idea / question:
- What we tried / considered:
- Outcome / decision:
- Open threads:
```

---

## 2026-10-15 — la pregunta: cómo pesar las 20 acciones

- **Idea / question.** El dueño pidió experimentar con la asignación de pesos: una por cuantiles y
  otra por volumen. `BLUEPRINT_1.md`, en *Lo que no puede rescatarlo*, dice que cambiar "la forma de
  ponderar las acciones" es otro experimento, con su propio conteo de pruebas, y que tiene que
  ganarle al Experimento 1. Por eso es el Experimento 2, y no un cambio al 1.
- **What we tried / considered.** Las decisiones del dueño, en el chat del 2026-10-15:
  - **Cuantiles:** escalonado dentro de las mismas 20. Por su lugar en el puntaje, 4 grupos de 5,
    con 8 %, 6 %, 4 % y 2 % por acción. Se descartó "todo el quintil superior a peso igual",
    porque cambia también cuántas acciones hay.
  - **Volumen:** las tres formas, sobre `volumen_63d`, el valor operado promedio de 63 días que ya
    usa el filtro de liquidez: proporcional con tope de 10 % por acción, proporcional sin tope, y
    proporcional a la raíz cuadrada.
  - **Proceso:** blueprint primero, commiteado antes de la regla.
- **Outcome / decision.**
  - **Cuatro variantes, cuatro pruebas.** El conteo se publica en `RESULTS.md`.
  - **El control es el libro `quality_momentum` del Experimento 1**: las mismas 20 acciones, en las
    mismas fechas, con peso igual. Se vuelve a correr aquí con el mismo código, así que la única
    diferencia con cada variante es la forma de pesar.
  - **Lo que se lee del Experimento 1.** Sus reglas y su benchmark, `MERCADO`, que `AGENTS.md`
    declara contexto compartido. No se toma ninguna decisión de este experimento por sus números.
- **Open threads.** Medir dentro de la punta antes del blueprint (siguiente entrada).

## 2026-10-15 — lo que dicen los datos dentro de la punta, antes del blueprint

- **Idea / question.** El IC de la sección 4 del analyzer mide el orden de toda la población con
  puntaje. Pesar distinto a las 20 elegidas solo puede ayudar si algo ordena los retornos dentro de
  ellas, y eso no se había medido.
- **What we tried / considered.** Se agregó la sección 4.2 a `Data/analyzer.ipynb`: el Spearman,
  dentro de las 20 y por fecha, del puntaje y de `volumen_63d` con el retorno futuro. Lo que se
  esperaba quedó escrito en la celda antes de medir.
- **Outcome / decision.** Las cifras están en `RESULTS.md`, sección 4.2. En corto, a 6 meses:
  - **El puntaje ordena en contra:** −0.068, positivo en 39.5 % de las fechas, negativo en las dos
    mitades. El grupo de mayor puntaje rindió en promedio 1.82 puntos menos que el de menor.
  - **El volumen ordena un poco a favor:** 0.054, positivo en 58.1 % de las fechas, y casi solo
    desde 2015 (0.011 antes, 0.095 después).
  - **Volumen es casi tamaño:** su Spearman con la capitalización dentro de la punta es 0.827.
- **Open threads.** Medir cuánto concentra cada variante (siguiente entrada).

## 2026-10-15 — la construcción, medida antes del blueprint

- **Idea / question.** Cuánto concentra cada forma de pesar. Es una propiedad de la construcción,
  no del desempeño, y decide qué tan lejos queda cada variante del control.
- **What we tried / considered.** Para las 45 fechas de decisión, con las 20 acciones de mayor
  puntaje (siempre 20) y su `volumen_63d`: el peso máximo y el número efectivo de acciones (uno
  entre la suma de los pesos al cuadrado). El tope de 10 % se aplica repartiendo el exceso entre las
  demás, en proporción a su peso, hasta que ninguna pasa. Se midió con un script de trabajo; la
  regla se escribe en el notebook después del blueprint.

  | Variante | Peso máximo, mediana | Peso máximo, el mayor | Acciones efectivas, mediana | Acciones efectivas, mínimo |
  | --- | ---: | ---: | ---: | ---: |
  | peso igual (control) | 5.0 % | 5.0 % | 20.0 | 20.0 |
  | escalonado | 8.0 % | 8.0 % | 16.7 | 16.7 |
  | volumen con tope de 10 % | 10.0 % | 10.0 % | 14.3 | 12.8 |
  | raíz del volumen | 16.7 % | 29.5 % | 13.7 | 7.4 |
  | volumen sin tope | 35.7 % | 72.3 % | 5.5 | 1.9 |

- **Outcome / decision.**
  - **Volumen sin tope casi no es un libro de 20 acciones.** Pasa de 10 % en las 45 fechas. La
    acción más pesada llega a 72.3 % (AAPL, 2012-05-31) y a 69.6 % (NVDA, 2024-05-31).
  - **En la última decisión, 2026-05-29, la más pesada es MU, con 35.7 %.** Es una de las acciones
    con saltos en 2026 que no se han verificado con otra fuente (`JOURNAL_1.md`, entrada del
    2026-10-15). Esa variante es la más expuesta a ese problema de datos.
  - **El tope de 10 % se activa en todas las fechas**, así que esa variante siempre tiene al menos
    una acción en 10 %.
- **Open threads.** El borrador del blueprint, para el visto bueno del dueño.

## 2026-10-15 — el blueprint, escrito antes de la regla

- **Idea / question.** Fijar la hipótesis antes de escribir la regla.
- **What we tried / considered.** El borrador se mostró al dueño en el chat. Su respuesta fue
  pedir el backtest para compararlo en el reporte; se toma como el visto bueno al borrador tal como
  se mostró. No contestó sobre el kill switch, así que queda como propuesta del borrador.
- **Outcome / decision.**
  - **`BLUEPRINT_2.md` quedó escrito el 2026-10-15 a las 12:22**, sin commit todavía, porque el
    dueño no ha pedido commits en este paso. Su huella SHA-256 antes de escribir ninguna regla es
    `e7fa26bbdc895669efac99d213db5d0dd0398bfbf2c4265519123ec1784dfd96`. Si el archivo cambia
    después, la huella deja de coincidir.
  - **Lo que se toma del Experimento 1, y por qué.** El control tiene que ser idéntico al libro
    `quality_momentum`, así que este experimento reutiliza el código de `experiment_1.ipynb` para
    cargar el panel, elegir las 20, reconciliar precios y correr el motor. Se lee ese código, no sus
    decisiones: las de este experimento ya están en el blueprint.
- **Open threads.** Escribir la regla, correr el motor y evaluar las predicciones.

## 2026-10-15 — la corrida: 25 libros válidos, y lo que dicen contra el blueprint

- **Idea / question.** Correr las cinco formas de pesar en las cinco ventanas del blueprint y
  evaluar el kill switch, las predicciones y los criterios de éxito.
- **What we tried / considered.**
  - **La huella del blueprint no cambió.** Antes de leer cualquier resultado, el SHA-256 de
    `BLUEPRINT_2.md` seguía siendo `e7fa26bb…dfd96`, el de la entrada anterior.
  - **Las 25 corridas** pasaron `verificar_corrida`: 5,587 días en la ventana completa, 2,769 y
    2,819 en las mitades, 5,432 y 2,664 en las que terminan el 2025-12-31, todos valuados.
  - **Una posición excluida** por la reconciliación, PHLY en la decisión del 2008-11-28, sin
    precio en los 5 días siguientes. Ninguna posición de D5 y ningún hueco.
  - **El control reproduce el Experimento 1** a todos los decimales que da el motor: valor final
    12,930,005.19 USD, CAGR 11.7778 %, volatilidad 23.2293 %, Sharpe 0.507022 y caída máxima
    −63.9635 %.

  | Libro, ventana completa | CAGR | Volatilidad | Sharpe (tasa 0) | Sortino | Caída máxima | Valor final (millones de USD) |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | `control` | 11.78 % | 23.23 % | 0.507 | 0.679 | −63.96 % | 12.93 |
  | `escalonado` | 10.35 % | 24.47 % | 0.423 | 0.568 | −69.86 % | 9.62 |
  | `volumen_tope_10` | 12.89 % | 24.82 % | 0.519 | 0.695 | −66.35 % | 16.24 |
  | `volumen_raiz` | 13.95 % | 25.09 % | 0.556 | 0.745 | −66.00 % | 20.13 |
  | `volumen_sin_tope` | 16.39 % | 28.85 % | 0.568 | 0.764 | −67.57 % | 32.76 |
  | `mercado` (Experimento 1) | 11.10 % | 18.52 % | 0.599 | — | −52.85 % | 11.23 |

  | Sharpe | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | `control` | 0.507 | 0.320 | 0.708 | 0.442 | 0.594 |
  | `escalonado` | 0.423 | 0.218 | 0.642 | 0.345 | 0.505 |
  | `volumen_tope_10` | 0.519 | 0.280 | 0.775 | 0.445 | 0.654 |
  | `volumen_raiz` | 0.556 | 0.316 | 0.801 | 0.493 | 0.699 |
  | `volumen_sin_tope` | 0.568 | 0.322 | 0.802 | 0.525 | 0.738 |

  | Diferencia de Sharpe contra el control | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | `escalonado` | −0.084 | −0.102 | −0.066 | −0.097 | −0.090 |
  | `volumen_tope_10` | +0.012 | −0.040 | +0.067 | +0.003 | +0.060 |
  | `volumen_raiz` | +0.049 | −0.004 | +0.093 | +0.051 | +0.105 |
  | `volumen_sin_tope` | +0.061 | +0.002 | +0.094 | +0.083 | +0.144 |

  Las cifras son del motor. Las de `mercado` son de su corrida del 2026-10-12; el Experimento 1 la
  corrió solo en la ventana completa, así que no hay un Sharpe de `mercado` por mitad.
- **Outcome / decision.**
  - **Predicción 1, confirmada.** El escalonado pierde contra el control en las cinco ventanas.
  - **Predicción 2, confirmada.** En las tres variantes de volumen, la diferencia contra el control
    es mayor en la segunda mitad que en la primera, hasta 2026-08-14 y hasta 2025-12-31.
  - **El kill switch no se dispara, por un margen que no es información.** `volumen_sin_tope`
    supera al control en las tres ventanas y en las dos que terminan en 2025. En la primera mitad
    lo supera por 0.002 de Sharpe (0.322 contra 0.320): la vara de `AGENTS.md` dice que una ventaja
    así no es información. Las otras tres variantes pierden en la primera mitad.
  - **Ninguna variante cumple el criterio de éxito 1.** El mejor Sharpe en la ventana completa es
    0.568, de `volumen_sin_tope`, menor que el 0.599 de `mercado`. Se queda el peso igual como
    construcción del claim 1, y el estado del claim no cambia.
  - **Se lee como curva.** Mientras más pesa el volumen, mayor la diferencia en la ventana
    completa: +0.012 con tope, +0.049 con raíz y +0.061 sin tope. También sube la concentración,
    así que esta corrida no separa el volumen del tamaño ni de la concentración (pista L2).
  - **2026 no explica la ventaja del volumen.** Sin 2026, la de `volumen_sin_tope` es mayor:
    +0.083 en la completa y +0.144 en la segunda mitad.
  - **Lo que se observa:** la volatilidad y la caída máxima suben con la concentración. Sin tope,
    28.85 % y −67.57 %, contra 23.23 % y −63.96 % del control.
- **Open threads.**
  - Que el dueño confirme, cambie o rechace el kill switch propuesto.
  - La pista L2: la atribución, o un libro de las mismas 20 pesadas por capitalización, para saber
    si el volumen es solo tamaño. Sería otro experimento.
  - Las pistas L1, L3 y L4 siguen abiertas.

## 2026-10-19 — SPY, MTUM y QUAL como referencias externas, sesgadas y agregadas después

- **Idea / question.** El dueño pidió comparar las formas de pesar contra MTUM (momentum), QUAL
  (calidad) y SPY con las herramientas de KaxaNuk, sin rehacer el backtest de los libros, y con un
  aviso de que la comparación está sesgada.
- **What we tried / considered.**
  - **SPY se descargó de FMP** con el visto bueno de ese mensaje: 5,735 días desde 2004-01-02,
    pedidos en dos tramos porque FMP corta cada respuesta en 5,000 filas. Cubre los 5,587 días de la
    ventana. Sus dos huecos de más de 4 días son cierres reales de la bolsa: 2007-01-02 y el
    huracán Sandy, en octubre de 2012. MTUM y QUAL son los archivos del 2026-10-15.
  - **Once corridas del motor, de un solo activo**, con los costos del experimento y en sus fechas
    de operación: SPY en las cinco ventanas del blueprint, y SPY, MTUM y QUAL desde la operación del
    2013-12-02, hasta 2026-08-14 y hasta 2025-12-31. Todas pasaron `verificar_corrida`. Pesos en
    `Portfolio/referencias/`, resultados en `Backtest/referencias/`, ignorados por git.
  - **Los libros del experimento no se corrieron otra vez.** Desde 2013, sus cifras son el cociente
    de su valor diario, de la corrida de 2004 a 2026; son derivadas, no cifras del motor.

  | Sharpe, motor | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | SPY | 0.574 | 0.398 | 0.770 | 0.552 | 0.731 |
  | `control` | 0.507 | 0.320 | 0.708 | 0.442 | 0.594 |
  | `volumen_sin_tope` | 0.568 | 0.322 | 0.802 | 0.525 | 0.738 |

  SPY en la ventana completa: CAGR 10.52 %, volatilidad 18.33 %, caída máxima −54.31 %.

  | Desde 2013-12-02, valor final entre valor inicial | Hasta 2025-12-31 | Hasta 2026-08-14 |
  | --- | ---: | ---: |
  | `volumen_sin_tope` | 8.91 | 14.14 |
  | `volumen_raiz` | 5.82 | 9.74 |
  | `volumen_tope_10` | 4.83 | 8.48 |
  | `control` | 4.10 | 6.50 |
  | `escalonado` | 3.50 | 5.97 |
  | `mercado` | 4.96 | 5.63 |
  | MTUM | 4.82 | 6.10 |
  | SPY | 4.53 | 5.17 |
  | QUAL | 4.23 | 4.81 |

  Cifras del motor para los ETFs desde 2013-12-02 hasta 2026-08-14: SPY, CAGR 13.29 % y Sharpe
  0.792; MTUM, 14.72 % y 0.733; QUAL, 12.64 % y 0.748.
- **Outcome / decision.**
  - **Son referencias descriptivas y no deciden nada.** No estaban en el blueprint, se agregaron
    después de ver los resultados y no cambian el kill switch ni los criterios de éxito.
  - **En la ventana completa, ningún libro supera el Sharpe de SPY**: el mejor, `volumen_sin_tope`,
    tiene 0.568 contra 0.574. En la segunda mitad, las tres variantes de volumen lo superan.
  - **Por qué la comparación está sesgada**, y en qué dirección:
    - se agregó después de ver los resultados;
    - desde 2013 deja fuera la crisis de 2008, donde los libros cayeron más que SPY;
    - los libros no se volvieron a correr desde 2013: sus cifras salen de la corrida que empezó en
      2004;
    - el universo de los libros tiene sesgo de supervivencia, que los favorece; los ETFs no;
    - los precios de 2026 de MU y WDC no están verificados, y solo tocan a los libros;
    - los ETFs son un solo activo, casi sin rotación, mientras los libros rotan 73 % por rebalanceo;
    - SPY, MTUM y QUAL siguen sus propias reglas de índice, no las de esta estrategia;
    - el mejor libro es el mejor de cuatro, sin deflactar.
- **Open threads.** Ninguno nuevo. Las referencias entran al reporte con su aviso.

## 2026-10-19 — exploración fuera del blueprint: raíz del volumen entre 1 % y 20 %

- **Idea / question.** El dueño se queda por ahora con la raíz del volumen y pide verla con un
  máximo de 20 % y un mínimo de 1 % por acción, como experimentación.
- **What we tried / considered.**
  - **Es una exploración, no parte del Experimento 2.** `BLUEPRINT_2.md`, en *Lo que no puede
    rescatarlo*, dice que cambiar el tope o el exponente es otro experimento. Esta variante se
    eligió después de ver los resultados, así que lo que dé es una observación, no evidencia, y
    **suma una prueba: el conteo pasa a 5**. Si el dueño la adopta, se vuelve el Experimento 3, con
    su blueprint.
  - **La regla:** los pesos de `volumen_raiz`, y luego cada acción entre 1 % y 20 %: se fija en el
    límite a las que lo pasan y el resto se reparte entre las demás en proporción a su peso, hasta
    que ninguna se sale. Misma selección, reconciliación, costos y ventanas que el experimento. El
    código está en un script de trabajo, fuera del repositorio; antes de un Experimento 3 tiene que
    pasar al notebook.
  - **Cuánto actúan los límites**, medido antes de correr: el máximo de 20 % corta en 18 de 45
    fechas (19 de 899 posiciones) y el mínimo de 1 % en 3 posiciones. Acciones efectivas: 13.6 en la
    mediana y 8.7 como mínimo, contra 13.7 y 7.4 de `volumen_raiz`.
  - **Lo que se espera, escrito antes de correr:** un resultado cercano al de `volumen_raiz`,
    porque los límites tocan muy pocas posiciones.
- **Outcome / decision.** Pendiente de la corrida.
- **Open threads.** Las cinco corridas, en `Backtest/exploracion/`.

## 2026-10-19 — la exploración: raíz entre 1 % y 20 % da lo mismo que la raíz

- **Idea / question.** Leer las cinco corridas de la entrada anterior.
- **What we tried / considered.** Las cinco pasaron `verificar_corrida`, con los mismos días que
  el experimento. Cifras del motor:

  | Sharpe | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | raíz entre 1 % y 20 % | 0.557 | 0.317 | 0.805 | 0.493 | 0.702 |
  | `volumen_raiz` | 0.556 | 0.316 | 0.801 | 0.493 | 0.699 |
  | `control` | 0.507 | 0.320 | 0.708 | 0.442 | 0.594 |
  | SPY | 0.574 | 0.398 | 0.770 | 0.552 | 0.731 |

  En la ventana completa: CAGR 13.86 %, volatilidad 24.87 %, Sortino 0.746, caída máxima
  −66.07 % y valor final 19.75 millones de USD, contra 13.95 %, 25.09 %, 0.745, −66.00 % y 20.13
  millones de `volumen_raiz`.
- **Outcome / decision.**
  - **Se cumplió lo que se esperaba.** Los límites cambian el Sharpe en 0.004 o menos en cada
    ventana: no es información.
  - **Sigue sin ganarle al control antes de 2015** (0.317 contra 0.320) ni a SPY o a `mercado` en
    la ventana completa (0.557 contra 0.574 y 0.599).
  - **Lo que sí cambia es el riesgo de concentración.** Ninguna acción pasa de 20 %, y el libro
    nunca equivale a menos de 8.7 acciones. Es un argumento de prudencia, no de rendimiento.
  - **Conteo de pruebas: 5**, contando esta exploración.
- **Open threads.** Si el dueño adopta la regla, escribir el blueprint del Experimento 3 y pasar el
  código al notebook antes de volver a correrla.

## 2026-10-19 — la exploración, semestre por semestre

- **Idea / question.** El dueño pidió gráficas y una comparación por semestre de la raíz del
  volumen entre 1 % y 20 %.
- **What we tried / considered.** Los 45 semestres van del cierre de un día de operación al cierre
  del siguiente; el último termina el 2026-08-14. Los rendimientos salen del valor diario del motor
  en la ventana completa: son derivados, no cifras del motor. SPY es su corrida completa del
  2026-10-19 y `mercado` la del Experimento 1.

  | Raíz entre 1 % y 20 % contra | Semestres que gana | Antes de 2015 | Desde 2015 | Diferencia mediana | Peor semestre | Mejor semestre |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | `control` | 25 de 45 | 11 de 22 | 14 de 23 | +1.06 puntos | −6.4 (desde 2012-12-03) | +20.0 (desde 2023-12-01) |
  | SPY | 27 de 45 | 12 de 22 | 15 de 23 | +1.81 puntos | −15.7 (desde 2008-06-02) | +65.5 (desde 2025-12-01) |
  | `mercado` | 24 de 45 | 11 de 22 | 13 de 23 | +0.96 puntos | −15.1 (desde 2008-06-02) | +66.6 (desde 2025-12-01) |

- **Outcome / decision.**
  - **Contra el control, la ventaja por semestre es pequeña y casi pareja**: gana 25 de 45, y antes
    de 2015 exactamente la mitad.
  - **Su peor semestre es el de la crisis**, −55.2 % desde 2008-06-02, contra −39.5 % de SPY. Su
    mejor, +77.4 % desde 2025-12-01, cae en los precios de 2026 sin verificar.
  - **Semestres negativos:** 10, igual que el control; SPY tuvo 9.
- **Open threads.** Ninguno nuevo.

## 2026-10-19 — exploración fuera del blueprint: logaritmo del volumen

- **Idea / question.** El dueño pidió otra exploración temporal: pesar por el logaritmo del volumen
  en lugar de la raíz, una versión sin límites y otra con un máximo de 20 % y un mínimo de 0.5 %.
- **What we tried / considered.**
  - **El logaritmo depende de la unidad del volumen.** Dentro de las 20, `volumen_63d` va de 3.4
    millones a 44,570 millones de USD. Pesando por su logaritmo natural, en dólares los pesos van de
    4.1 % a 6.1 % (19.9 acciones efectivas en la mediana); en millones de dólares, de 1.3 % a 9.1 %
    (19.2). Se usa la unidad de la columna, dólares, sin reescalar.
  - **Los límites de 20 % y 0.5 % no actúan en ninguna fecha ni en ninguna unidad**, así que las dos
    versiones pedidas son el mismo libro: se corre una vez.
  - **Es una exploración, no evidencia**, como la anterior: el conteo pasa a 6 libros.
  - **Lo que se espera, escrito antes de correr:** un resultado muy cercano al del control, porque el
    libro es casi de peso igual.
- **Outcome / decision.** Pendiente de la corrida, en `Backtest/exploracion/volumen_log*`.
- **Open threads.** Si se quiere una inclinación más fuerte con logaritmo, hay que fijar la unidad
  antes de correr, y sería otra prueba.

## 2026-10-19 — la exploración del logaritmo: casi el control

- **Idea / question.** Leer las cinco corridas de `volumen_log`.
- **What we tried / considered.** Las cinco pasaron `verificar_corrida`. Cifras del motor:

  | Sharpe | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | logaritmo del volumen | 0.512 | 0.319 | 0.719 | 0.446 | 0.605 |
  | `control` | 0.507 | 0.320 | 0.708 | 0.442 | 0.594 |
  | raíz entre 1 % y 20 % | 0.557 | 0.317 | 0.805 | 0.493 | 0.702 |

  En la ventana completa: CAGR 11.94 %, volatilidad 23.34 %, caída máxima −63.99 % y valor final
  13.38 millones de USD, contra 11.78 %, 23.23 %, −63.96 % y 12.93 millones del control. Por
  semestre, del valor diario del motor: le gana al control en 27 de 45, con una diferencia mediana
  de +0.06 puntos y nunca mayor a 1.4 puntos.
- **Outcome / decision.**
  - **Se cumplió lo que se esperaba:** es el control con otra etiqueta. La diferencia de Sharpe es
    de 0.011 o menos en cada ventana, y antes de 2015 pierde por 0.001.
  - **Las dos versiones pedidas son el mismo libro**, porque los límites nunca actúan.
  - **Conteo de pruebas: 6 libros.**
- **Open threads.** Ninguno nuevo. De las exploraciones, la raíz entre 1 % y 20 % sigue siendo la
  que el dueño eligió por ahora.

## 2026-10-19 — exploración fuera del blueprint: el logaritmo en otras unidades, y el Sortino

- **Idea / question.** El dueño pidió probar el logaritmo del volumen cambiando la unidad, medir el
  exceso de retorno y agregar el Sortino a todas las comparaciones.
- **What we tried / considered.**
  - **Dos libros más:** el logaritmo del volumen en miles y en millones de dólares, sin límites.
    Con el de dólares forman una curva de tres puntos: mientras mayor la unidad, más se inclina el
    libro hacia el volumen. Acciones efectivas en la mediana: 19.9 en dólares, 19.8 en miles y 19.1
    en millones; peso máximo en la mediana: 5.7 %, 6.1 % y 7.6 %.
  - **Exploración, no evidencia:** el conteo pasa a 8 libros.
  - **Lo que se espera, escrito antes de correr:** los tres siguen muy cerca del control, y la
    diferencia con él crece de dólares a millones, en la dirección de la raíz del volumen.
  - **El exceso de retorno** se mide de dos formas: la diferencia de CAGR del motor contra el
    control, contra `mercado` (el `Alpha` del motor) y contra SPY, y por semestre, del valor diario.
  - **El Sortino** es el `Portfolio Sortino Ratio` del motor, que ya está en cada reporte.
- **Outcome / decision.** Pendiente de las corridas, en `Backtest/exploracion/volumen_log_miles*` y
  `volumen_log_millones*`.
- **Open threads.** Leer las corridas y compilar Sharpe, Sortino y exceso de todos los libros.

## 2026-10-19 — el logaritmo por unidades: la curva sube poco, y solo desde 2015

- **Idea / question.** Leer las diez corridas del logaritmo en miles y en millones de dólares.
- **What we tried / considered.** Las diez pasaron `verificar_corrida`. Cifras del motor; el exceso
  contra el control y contra SPY es la resta de dos CAGR del motor, y contra `mercado` es su `Alpha`.

  | Ventana completa | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima | Exceso vs `control` | vs `mercado` | vs SPY |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | logaritmo en dólares | 11.94 % | 23.34 % | 0.512 | 0.686 | −63.99 % | +0.17 | +0.85 | +1.42 |
  | logaritmo en miles | 12.03 % | 23.41 % | 0.514 | 0.688 | −64.02 % | +0.25 | +0.94 | +1.51 |
  | logaritmo en millones | 12.30 % | 23.65 % | 0.520 | 0.695 | −64.42 % | +0.52 | +1.21 | +1.78 |
  | `control` | 11.78 % | 23.23 % | 0.507 | 0.679 | −63.96 % | — | +0.69 | +1.26 |

  | Sharpe / Sortino | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | logaritmo en dólares | 0.512 / 0.686 | 0.319 / 0.429 | 0.719 / 0.956 | 0.446 / 0.600 | 0.605 / 0.811 |
  | logaritmo en miles | 0.514 / 0.688 | 0.318 / 0.428 | 0.724 / 0.963 | 0.448 / 0.602 | 0.610 / 0.818 |
  | logaritmo en millones | 0.520 / 0.695 | 0.315 / 0.424 | 0.740 / 0.984 | 0.453 / 0.608 | 0.627 / 0.840 |
  | `control` | 0.507 / 0.679 | 0.320 / 0.432 | 0.708 / 0.942 | 0.442 / 0.594 | 0.594 / 0.797 |

  Por semestre, del valor diario del motor, los tres le ganan al control en 27 de 45, con una
  diferencia mediana de +0.06, +0.10 y +0.26 puntos.
- **Outcome / decision.**
  - **Se cumplió lo que se esperaba.** Mientras mayor la unidad, más se inclina el libro hacia el
    volumen y más exceso da: +0.17, +0.25 y +0.52 puntos de CAGR contra el control. Es la misma
    dirección que la raíz (+2.17), en pequeño.
  - **Antes de 2015 la curva va al revés**: el Sharpe baja de 0.319 a 0.315 y el Sortino de 0.429 a
    0.424, todos debajo del control. Como en el experimento, lo que gana el volumen lo gana desde 2015.
  - **Contra SPY:** más CAGR, pero menos Sharpe y Sortino en la ventana completa (0.574 y 0.785).
  - **La unidad es un parámetro escondido.** Al cambiarla cambia el resultado, aunque la regla se
    llame igual. Por eso cualquier regla con logaritmo tiene que fijar su unidad en el blueprint.
  - **Conteo de pruebas: 8 libros.**
- **Open threads.** Ninguno nuevo.

## 2026-10-19 — exploración fuera del blueprint: volumen con tope de 20 %

- **Idea / question.** El dueño pidió cambiar el tope de `volumen_tope_10` a 20 % por acción, y un
  escalonado cuyo máximo sea 20 %, que se define aparte.
- **What we tried / considered.**
  - **La regla:** peso proporcional a `volumen_63d` con un máximo de 20 %, con la misma función de
    tope del módulo (`pesos_proporcionales`) que `volumen_tope_10`.
  - **Cuánto actúa el tope**, medido antes de correr: corta en 38 de 45 fechas (58 de 899
    posiciones). Acciones efectivas: 9.8 en la mediana y 7.1 como mínimo, contra 14.3 y 12.8 con
    tope de 10 % y 5.5 y 1.9 sin tope.
  - **Exploración, no evidencia:** el conteo pasa a 9 libros.
  - **Lo que se espera, escrito antes de correr:** un resultado entre `volumen_tope_10` y
    `volumen_sin_tope`, porque su concentración queda entre las dos.
- **Outcome / decision.** Pendiente de la corrida, en `Backtest/exploracion/volumen_tope_20*`.
- **Open threads.** Definir con el dueño el escalonado con máximo de 20 %: con 4 grupos de 5, cinco
  acciones de 20 % suman 100 %, así que no cabe como está escrito.

## 2026-10-19 — corrección: la corrida del tope de 20 % se repite

- **Idea / question.** Una corrida puede haber leído precios a medio escribir.
- **What we tried / considered.** Mientras corría `volumen_tope_20`, una medición de pesos de los
  escalonados volvió a escribir los archivos de precios de `Data/Curator/Time_Series/`. La ventana
  completa de `volumen_tope_20` cargó sus precios en esos minutos.
- **Outcome / decision.** La corrida se detuvo, su resultado parcial se borró sin leerse, y las tres
  variantes (`volumen_tope_20`, `escalonado_grupos` y `escalonado_lugar`) se corren una tras otra.
  Ninguna corrida escribe precios mientras otra corre. Como el resultado no se leyó, no suma una
  prueba al conteo.
- **Open threads.** Las tres corridas, en fila.

## 2026-10-19 — exploración fuera del blueprint: dos escalonados con máximo de 20 %

- **Idea / question.** El dueño eligió probar dos escalonados con máximo de 20 % por acción y pidió
  un reporte nuevo, "Experimentos con pesos", con esta experimentación.
- **What we tried / considered.**
  - **`escalonado_grupos`:** por el lugar en el puntaje, 20 % la #1, 10 % cada una de la #2 a la #5,
    5 % de la #6 a la #10 y 1.5 % de la #11 a la #20. Acciones efectivas: 10.6.
  - **`escalonado_lugar`:** proporcional a (21 − lugar) elevado a 3.459, el exponente que da 20 % a
    la #1 con 20 acciones; la #2 pesa 16.7 %, la #10 2.5 % y la #20 casi nada. Las cinco primeras
    suman 71 %. Acciones efectivas: 8.2 en la mediana.
  - **En los dos,** si la reconciliación saca una acción, las demás se re-normalizan y el tope de
    20 % se vuelve a aplicar.
  - **Exploración, no evidencia:** con `volumen_tope_20`, el conteo pasa a 11 libros.
  - **Lo que se espera, escrito antes de correr:** los dos pierden contra el control, y más el de
    lugar, que es más empinado. La sección 4.2 del analyzer dice que dentro de las 20 el puntaje ordena
    en contra (−0.068 a 6 meses), y el escalonado del blueprint ya perdió en todas las ventanas.
- **Outcome / decision.** Pendiente de las corridas.
- **Open threads.** El reporte "Experimentos con pesos".

## 2026-10-19 — el escalonado por lugar no corrió: pesos en notación científica

- **Idea / question.** Las cinco corridas de `escalonado_lugar` fallaron al cargar.
- **What we tried / considered.** El motor 0.67.0 rechazó el archivo de pesos: "Rescaling Decimal
  value would cause data loss". En esa regla, la #19 y la #20 pesan 0.007 % y 0.0006 %, y pandas
  las escribe en notación científica (`6.3e-06`), que el motor no lee. Ninguna otra corrida tiene
  pesos tan chicos: sus archivos no tienen notación científica.
- **Outcome / decision.**
  - **Para esta exploración**, el archivo se vuelve a escribir con 12 decimales fijos antes de
    correr. El redondeo cambia cada peso en menos de 0.0000000000005.
  - **Las corridas fallidas no dieron ninguna cifra**, así que no suman una prueba.
  - **`backtest_engine.escribir_archivo_de_pesos` tiene el mismo problema** con cualquier peso menor
    a 0.0001. No se cambia ahora, para no tocar cómo se escribieron las corridas que ya están; es un
    arreglo pendiente.
- **Open threads.** Arreglar `escribir_archivo_de_pesos` con un formato decimal fijo, con su entrada
  en el `CHANGELOG`.

## 2026-10-19 — tope de 20 % y escalonados con máximo de 20 %: lo que dieron

- **Idea / question.** Leer las quince corridas de `volumen_tope_20`, `escalonado_grupos` y
  `escalonado_lugar`.
- **What we tried / considered.** Las quince pasaron `verificar_corrida`; las de
  `escalonado_lugar`, con el archivo de pesos en decimales fijos (entrada anterior). Cifras del
  motor; el exceso contra el control y contra SPY es la resta de dos CAGR del motor, y contra
  `mercado` su `Alpha`.

  | Ventana completa | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima | Exceso vs `control` | vs `mercado` | vs SPY |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | `volumen_tope_20` | 14.74 % | 25.76 % | 0.572 | 0.767 | −67.13 % | +2.96 | +3.65 | +4.22 |
  | `escalonado_grupos` | 10.06 % | 26.18 % | 0.384 | 0.515 | −73.13 % | −1.72 | −1.03 | −0.47 |
  | `escalonado_lugar` | 8.68 % | 27.41 % | 0.317 | 0.426 | −77.42 % | −3.10 | −2.41 | −1.84 |

  | Sharpe / Sortino | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | `volumen_tope_20` | 0.572 / 0.767 | 0.306 / 0.415 | 0.841 / 1.114 | 0.500 / 0.672 | 0.728 / 0.972 |
  | `escalonado_grupos` | 0.384 / 0.515 | 0.222 / 0.299 | 0.555 / 0.743 | 0.320 / 0.431 | 0.441 / 0.596 |
  | `escalonado_lugar` | 0.317 / 0.426 | 0.145 / 0.194 | 0.498 / 0.671 | 0.248 / 0.334 | 0.376 / 0.510 |

  Por semestre, del valor diario del motor, contra el control: `volumen_tope_20` gana 26 de 45 (12
  antes de 2015), `escalonado_grupos` 22 y `escalonado_lugar` 18.
- **Outcome / decision.**
  - **Los escalonados se cumplieron como se esperaba.** Pierden en las cinco ventanas, y más
    mientras más empinada la escalera: Sharpe 0.423 con 8-6-4-2 %, 0.384 por grupos y 0.317 por
    lugar. Es la curva que anticipaba la sección 4.2 del analyzer: dentro de las 20, el puntaje
    ordena en contra.
  - **El tope de 20 % se cumplió a medias.** Su CAGR quedó entre el tope de 10 % y el sin tope, como
    se esperaba, pero su Sharpe (0.572) y su Sortino (0.767) quedaron un poco arriba de los dos: son
    los mejores de los libros de las 20 acciones. La diferencia con el sin tope (0.004 y 0.003) no
    es información. Sin 2026 el sin tope es mejor (0.525 contra 0.500), y antes de 2015 pierde contra
    el control (0.306 contra 0.320).
  - **Ningún libro supera a `mercado`** (Sharpe 0.599, Sortino 0.815) **ni a SPY** (0.574, 0.785) en
    la ventana completa.
  - **Conteo de pruebas: 11 libros.**
- **Open threads.** El reporte "Experimentos con pesos" y el arreglo de `escribir_archivo_de_pesos`.

## 2026-10-20 — exploración fuera del blueprint: volumen entre 1 % y 20 %

- **Idea / question.** El dueño pidió el volumen proporcional con un máximo de 20 % y un mínimo de
  1 % por acción.
- **What we tried / considered.**
  - **La regla:** los pesos de `volumen_sin_tope`, y luego cada acción entre 1 % y 20 %, con la
    misma función de límites que la raíz entre 1 % y 20 %.
  - **Cuánto actúan los límites**, medido antes de correr: el máximo corta en 38 de 45 fechas (58
    posiciones) y el mínimo sube a 1 % a 250 de las 899 posiciones. Acciones efectivas: 9.8 en la
    mediana y 6.5 como mínimo, contra 9.8 y 7.1 de `volumen_tope_20`.
  - **Antes de correr se revisó que no hubiera otra corrida activa**, por lo que pasó con la primera
    corrida de `volumen_tope_20`.
  - **Exploración, no evidencia:** el conteo pasa a 12 libros.
  - **Lo que se espera, escrito antes de correr:** un resultado cercano al de `volumen_tope_20`. El
    mínimo pasa peso de las acciones medianas a las de menos volumen, que con la sección 4.2 del
    analyzer (el volumen ordena a favor) deberían rendir un poco menos.
- **Outcome / decision.** Pendiente de la corrida, en `Backtest/exploracion/volumen_tope_20_piso_1*`.
- **Open threads.** Las cinco corridas.

## 2026-10-20 — la licencia del motor venció: el volumen entre 1 % y 20 % no corrió

- **Idea / question.** Las cinco corridas de `volumen_tope_20_piso_1` terminaron sin cifras.
- **What we tried / considered.** El motor rechazó las cinco al validar la licencia: "License
  rejected: License has expired". El 2026-10-19 la misma licencia funcionó en todas las corridas.
  Las carpetas de resultados quedaron vacías y se borraron. El archivo de pesos y la medición de
  límites de la entrada anterior siguen válidos.
- **Outcome / decision.**
  - **No hay resultado de esta variante**, y no se calcula ninguno fuera del motor: en este
    repositorio no hay un segundo simulador.
  - **El conteo de libros con precio sigue en 11.** Este será el 12 cuando corra.
- **Open threads.** Que el dueño renueve la licencia del KaxaNuk Backtest Engine y ponga la nueva
  clave en `Config/.env` (`KNBE_API_KEY_KAXANUK`); luego volver a correr las cinco ventanas.

## 2026-10-20 — el valor operado en los splits: 250 acciones marcadas, y quedan como aviso

- **Idea / question.** La plantilla 0.17.0 pide revisar el valor operado en cada split y bloquear
  por nombre la acción cuyo volumen se contó dos veces. ¿A cuántas acciones afecta, y cuánto toca a
  los libros de los experimentos 1 y 2?
- **What we tried / considered.**
  - **El chequeo de `Universe/universe.ipynb`, sección 4**, corrido sobre los 7,743 archivos con
    series, en modo de solo lectura: en cada split, la mediana de `c_daily_traded_value` de los 30
    días de bolsa siguientes contra la de los 30 anteriores. Se marca roto cuando la razón queda más
    cerca del factor que de 1 y el valor operado se movió al menos tres veces; solo se evalúan
    splits de 3:1 o más (1:3 los inversos). Una primera regla, sin el piso de tres veces y desde
    1.5:1, marcaba 73 de 210 splits en una muestra de 300 archivos, AAPL 2:1 de 2005 entre ellos, y
    se descartó antes de esta corrida.
  - **Lo que dio:** 4,957 splits; 1,515 evaluados; **279 rotos, en 250 acciones**; 3,334 menores a
    3:1 y 108 con pocos días, sin revisar.
  - **De las 250, 20 entran alguna vez a `panel_elegibles` y 13 tienen puntaje.** Su peso en el
    universo elegible: mediana 0.5 % de la capitalización por fecha, máximo 3.2 %.
  - **En los libros** (archivos de `Portfolio/`, ventana completa):
    - `quality_momentum` y los cinco libros del Experimento 2: **solo PGR**, en 7 de 45 fechas
      (2005-12, 2015-12, 2017-12, 2018-06, 2023-12, 2024-06 y 2024-12), con 5 % del peso en el
      control.
    - `quality_solo`: PGR y SVC (2004-12). `momentum_solo`: PGR, MSTR, ACIIQ, BRK.B, LVLT y NKTR,
      11 posiciones en 10 fechas.
    - `mercado`, `mercado_igual` y `poblacion_igual`: 13 acciones, en las 45 fechas.
  - **PGR, split 3:1 del 2002-04-23:** el valor operado de 63 días pasa de unos 156 M USD diarios a
    fines de 2001 a unos 32 M a fines de 2002. El chequeo no dice de qué lado está el dato malo. De
    los dos lados queda muy por encima del piso de liquidez de 3 M USD, así que su elegibilidad no
    cambia; solo los pesos por volumen del Experimento 2 dependerían de ese lado.
  - **BRK.B, split 50:1 del 2010-01-21:** probable falso positivo. Que su volumen subió de verdad
    por su entrada al S&P 500 en esas semanas es conocimiento general, no una fuente leída en este
    repositorio, y no está verificado.
- **Outcome / decision.**
  - **Decisión del dueño: los splits rotos entran al registro como `aviso`, no como `bloqueante`.**
    Es una desviación de la plantilla, que bloquea por nombre en toda la historia. Una acción se
    bloquea solo nombrándola en `BLOQUEADAS_POR_SPLIT`, con su razón en una entrada de este
    journal. Ningún libro de los experimentos 1 y 2 cambia.
  - **La comparación con los bloqueantes aplicados va en una copia aparte**,
    `z-valor-momentum-quality-anual-bloqueantes`, que parte del commit `6c7182e`, donde todas las
    acciones marcadas bloquean. Sus cifras no entran a `FINDINGS_1.md` ni a `FINDINGS_2.md`.
- **Open threads.** Revisar las 20 acciones que entran al universo, PGR primero: de qué lado del
  split está el dato malo. Leer las cifras de la copia cuando corra; la licencia del motor venció
  hoy (entrada anterior), y sin una clave nueva la copia arma los libros pero no los valúa.

## 2026-10-28 — el volumen en los splits, medido con el criterio de Golden Flow

- **Idea / question.** Cerrar los pendientes de la entrada anterior: cuánto cambian los
  experimentos si las 250 acciones marcadas bloquean, y si el criterio del ejemplo trabajado de
  KaxaNuk, Golden Flow, ve lo mismo que nuestro chequeo.
- **What we tried / considered.**
  - **La copia con bloqueantes**, `z-valor-momentum-quality-anual-bloqueantes` en el commit
    `6c7182e`, corrida completa con el motor el 2026-10-20, todos los Verify bien. Cifras del motor,
    ventana completa, original contra copia: `quality_momentum` Sharpe 0.507 → 0.499, CAGR 11.78 %
    → 11.61 %; `mercado` 0.599 → 0.597; `momentum_solo` 0.445 → 0.427, con 2024 en 41.54 % →
    33.25 % por salir MSTR, cuyo split marcado es de 2002. En el libro principal todo el cambio es
    PGR, fuera en 7 fechas. El criterio de éxito y el kill switch del Experimento 2 no cambian:
    `volumen_sin_tope` supera al control por 0.004 en la primera mitad, contra 0.002.
  - **El criterio de Golden Flow** (skill `data-curator-custom-calculations` del KaxaNuk
    Researcher; *issue* 42 del Data Curator), en modo de solo lectura sobre los 7,743 archivos: en
    un split de 5:4 o más, el valor operado cae a menos de 10 % de 1/factor y las acciones operadas
    se mueven menos de 15 %, con 30 días de bolsa a cada lado. **174 splits en 163 acciones; ninguna
    coincide con las 250 de nuestra regla**, que marcaba saltos con las acciones operadas en
    movimiento. PGR, BRK.B y MSTR no salen con este criterio.
  - **Qué toca a los libros.** 62 de las 163 entran alguna vez al universo elegible; en 80 fechas
    de decisión anteriores a su split, en 24 acciones, ninguna cae bajo el piso de 3 M USD al
    corregir el volumen, así que el universo no cambia. Las 50 posiciones de `quality_momentum` en
    esas acciones son posteriores a su split. Solo la ventana de 63 días de NVDA en la operación de
    2007-12-03 incluye 5 días anteriores a su split 3:2 del 2007-09-11: su `volumen_63d` baja 3.3 %
    al corregirlo, y su peso pasa de 3.46 % a 3.35 % en `volumen_sin_tope` y de 5.71 % a 5.62 % en
    `volumen_raiz`.
  - **El redondeo de Sharadar a tres decimales**, medido sobre 16,869 pares con puntaje: el error
    máximo posible en el retorno 12-1 es el 0.01 % de la dispersión entre acciones en la mediana y
    el 2.3 % en el peor caso (NVDA, 2005); en el 6-1, el 4.7 %; en la volatilidad semanal, 3.8 % en
    el peor caso. Ningún par llega al 5 %.
  - **El valor operado como lo construye Golden Flow**, cierre ajustado por splits por volumen
    ajustado por splits, contra el de los archivos, en el promedio de 63 días: razón mediana 1.0003,
    98 % de los pares dentro de ±0.5 %, ninguna acción elegible bajo 3 M USD.
- **Outcome / decision.**
  - **Decisión del dueño: el redondeo no se reconstruye, nunca.**
  - **El chequeo de splits pasa al criterio de Golden Flow, como aviso** (0.17.0), y el volumen
    anterior a cada split marcado se corrige en la Refinery (0.18.0).
  - **Los experimentos 1 y 2 no se vuelven a correr.** Con la corrección, el único cambio sería el
    peso de NVDA en 2007-12 en los libros por volumen de este experimento: `FINDINGS_2.md` queda
    como está, con esa limitación aquí.
  - **El bloque de la plantilla 0.20.0 que mueve todas las cifras** — notebooks marimo, costos y
    efectivo dentro del motor, volver a curar con Sharadar — queda para una estrategia nueva.
- **Open threads.** Al escribir `BLUEPRINT_3`: vender antes de que una serie de precios se corte,
  el calendario mensual, la banda de no operar y las señales nuevas como `r_*`, una regla a la vez.

## 2026-10-28 — el volumen corregido en la Refinery: qué movió

- **Idea / question.** Con el volumen contado dos veces corregido en la Refinery (0.18.0), ¿cambia
  algo de lo que este experimento leyó?
- **What we tried / considered.** `Universe/universe.ipynb` corrido de nuevo (Verify bien: 174
  splits en 163 acciones con el volumen contado dos veces, ningún archivo con el valor operado
  vacío), luego `Data/refinery.py`, y cada archivo de la Refinery comparado con el de antes.
- **Outcome / decision.**
  - **Idénticos:** las filas de los tres paneles, todos los descriptores, los z-scores, los
    puntajes, los pesos HRP de las señales, los retornos futuros, los días sospechosos y el top 20
    de las 45 fechas. Ninguna acción elegible cruza el piso de 3 M USD.
  - **Lo que movió:** `volumen_63d` en 30 filas de `panel_puntajes.parquet` (12 acciones), y en el
    top 20 una sola: NVDA el 2007-11-30, de 444.3 M a 429.5 M USD.
  - **Este experimento no se vuelve a correr.** Corrido de nuevo, cambiaría el peso de NVDA en la
    operación de 2007-12-03 en los libros por volumen — `volumen_sin_tope` 3.46 % → 3.35 %,
    `volumen_raiz` 5.71 % → 5.62 % —, una fecha de 45. `FINDINGS_2.md` queda como está, con esta
    limitación.
- **Open threads.** Ninguno de esta corrección: el Experimento 3 lee el volumen ya corregido.

## 2026-10-28 — exploración fuera del blueprint: reajustar los pesos por volumen cada 63 días

- **Idea / question.** El dueño propuso que el volumen, medido en 63 días, marque su propio
  rebalanceo: las acciones se eligen cada semestre como siempre, y solo los pesos se recalculan a
  los 63 días de bolsa, con el volumen de esa fecha.
- **What we tried / considered.**
  - **La licencia del motor funciona otra vez**, comprobado con una corrida de prueba de un mes que
    se borró después.
  - **Dos libros, uno tras otro:**
    - **el control:** `volumen_tope_20_piso_1`, volumen proporcional entre 1 % y 20 %, rebalanceado
      cada semestre (la corrida que no se pudo hacer el 2026-10-20);
    - **la variante:** `volumen_tope_20_piso_1_63d`, la misma regla, más un reajuste de pesos 63
      días de bolsa después de cada operación semestral, con `c_daily_traded_value_sma_63d` de ese
      día, y las mismas acciones. Se opera al día hábil siguiente, como siempre.
  - **Construcción, medida antes de correr:** 44 reajustes intermedios (el último semestre no tiene,
    porque sus 63 días caen después del fin de los datos), 89 operaciones en total y una rotación
    media de objetivo a objetivo de 40 % por operación. En los reajustes salen 11 posiciones, por
    dejar de cotizar o no tener volumen, y las demás se re-normalizan.
  - **Exploración, no evidencia:** el dueño la eligió así. El conteo pasa a 13 libros.
  - **Lo que se espera, escrito antes de correr:** una diferencia pequeña con el control. Los pesos
    por volumen cambian poco en 63 días, y operar el doble de veces cuesta más.
- **Outcome / decision.** Pendiente de las corridas, en `Backtest/exploracion/`.
- **Open threads.** Las diez corridas.

## 2026-10-28 — corridas detenidas a pedido del dueño

- **Idea / question.** El dueño pidió parar por el momento.
- **What we tried / considered.** Se detuvieron las corridas de la entrada anterior antes de que
  terminara la primera. No quedó ningún proceso del motor activo; la única carpeta de resultados
  estaba vacía y se borró.
- **Outcome / decision.** Sin resultados. Los dos libros (`volumen_tope_20_piso_1` y
  `volumen_tope_20_piso_1_63d`) y su medición siguen listos para correr.
- **Open threads.** Volver a lanzar las diez corridas cuando el dueño diga.

## 2026-10-29 — se reanudan las corridas del reajuste a 63 días

- **Idea / question.** El dueño pidió reanudar.
- **What we tried / considered.** Se vuelven a lanzar, uno tras otro, `volumen_tope_20_piso_1` y
  `volumen_tope_20_piso_1_63d`, con la regla y la medición de la entrada del 2026-10-28, sin
  cambios. No hay otra corrida activa.
- **Outcome / decision.** Pendiente de las diez corridas.
- **Open threads.** Leerlas contra lo que se esperaba.

## 2026-10-29 — el reajuste a 63 días: mejora poco en total, y casi todo antes de 2015

- **Idea / question.** Leer las diez corridas de `volumen_tope_20_piso_1` (control semestral) y
  `volumen_tope_20_piso_1_63d` (con el reajuste de pesos a 63 días).
- **What we tried / considered.** Las diez pasaron `verificar_corrida`. Cifras del motor; el exceso
  contra el control de peso igual es la resta de dos CAGR del motor, y contra `mercado` su `Alpha`.

  | Ventana completa | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima | Exceso vs `control` | vs `mercado` |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | volumen entre 1 % y 20 %, semestral | 14.66 % | 25.69 % | 0.570 | 0.765 | −67.34 % | +2.88 | +3.57 |
  | volumen entre 1 % y 20 %, reajuste a 63 días | 15.62 % | 26.49 % | 0.590 | 0.794 | −68.22 % | +3.85 | +4.54 |

  | Sharpe / Sortino | Completa | Mitad 1 | Mitad 2 | Completa hasta 2025 | Mitad 2 hasta 2025 |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | semestral | 0.570 / 0.765 | 0.305 / 0.415 | 0.838 / 1.111 | 0.498 / 0.670 | 0.725 / 0.969 |
  | reajuste a 63 días | 0.590 / 0.794 | 0.355 / 0.485 | 0.839 / 1.114 | 0.521 / 0.705 | 0.728 / 0.976 |
  | `control` (peso igual) | 0.507 / 0.679 | 0.320 / 0.432 | 0.708 / 0.942 | 0.442 / 0.594 | 0.594 / 0.797 |

  Por semestre, del valor diario del motor, el reajuste a 63 días le gana al control de peso igual
  en 29 de 45 (13 antes de 2015 y 16 después), con una diferencia mediana de +1.09 puntos.
- **Outcome / decision.**
  - **El mínimo de 1 % no cambia nada:** el semestral entre 1 % y 20 % da 0.570, contra 0.572 de
    `volumen_tope_20`, como se esperaba.
  - **El reajuste a 63 días sube el Sharpe 0.019 y el Sortino 0.029 en la ventana completa**, con
    0.96 puntos más de CAGR, neto de operar 89 veces en lugar de 45.
  - **Lo que no se esperaba: casi toda la mejora es de antes de 2015** (+0.049 de Sharpe). Desde
    2015 la diferencia es 0.0005, que no es información. Sin 2026 se sostiene (+0.023).
  - **Es el primer libro que le gana al peso igual antes de 2015 por más que ruido** (0.355 contra
    0.320), y el primero de las 20 acciones que supera a SPY en Sharpe y Sortino en la ventana
    completa (0.590 y 0.794 contra 0.574 y 0.785). **Sigue debajo de `mercado`** (0.599 y 0.815).
  - **Es el mejor de 13 libros, elegido después de ver resultados y sin deflactar.** Una ventaja de
    0.019 de Sharpe sobre su control no se distingue del azar con lo que hay hoy.
- **Open threads.** Si el dueño lo quiere como regla, el Experimento 3 con blueprint, con este
  libro como hipótesis y el semestral entre 1 % y 20 % como control.

## 2026-10-29 — los libros por volumen frente a MTUM y QUAL

- **Idea / question.** Poner los dos libros entre 1 % y 20 % en el reporte de MTUM y QUAL, en su
  ventana de 2013-12-02 a 2026-08-14.
- **What we tried / considered.** `exploracion/comparar_etf_desde_2013.py`, del valor diario del
  motor (cifras derivadas). Reproduce las del reporte para `quality_momentum`: 6.50, 4.10, 1.59, 15 y
  16 periodos, 5 y 5 años.
- **Outcome / decision.** Semestral y reajuste a 63 días llegan a 10.87 y 10.82, contra 6.10 de MTUM
  y 4.81 de QUAL, y ya iban adelante al cierre de 2025 (6.04 y 6.05). Le ganan a MTUM en 17 de 26
  periodos y en 6 de 12 años; a QUAL en 16 y 14 periodos, y en 7 de 12 años. En esta ventana el
  reajuste no ayuda, como se espera si su mejora es de antes de 2015.
- **Open threads.** Volatilidad, Sharpe y caída máxima desde 2013 piden correr los libros en el
  motor en esa ventana.

## 2026-10-29 — los dos libros por volumen, en el motor desde 2013

- **Idea / question.** Medir el riesgo de los dos libros entre 1 % y 20 % en la ventana de MTUM y
  QUAL, con el motor y no con el valor diario.
- **What we tried / considered.** Los dos scripts con `--desde-2013`: de 2013-12-02 a 2026-08-14 y
  hasta 2025-12-31. Las cuatro corridas pasaron `verificar_corrida`, y su valor final coincide con
  el derivado (10.87 y 10.81 millones). No son libros nuevos: las mismas reglas en otra ventana, así
  que el conteo sigue en 13.

  | Sharpe / Sortino (motor) | 2013 a 2026-08-14 | 2013 a 2025 |
  | --- | ---: | ---: |
  | entre 1 % y 20 %, semestral | 0.793 / 1.059 | 0.689 / 0.926 |
  | entre 1 % y 20 %, reajuste a 63 días | 0.788 / 1.053 | 0.685 / 0.923 |
  | SPY | 0.792 / 1.071 | 0.757 / 1.024 |
  | QUAL | 0.748 / 1.026 | 0.712 / 0.977 |
  | MTUM | 0.733 / 0.986 | 0.689 / 0.927 |

- **Outcome / decision.** Con 2026 superan a MTUM y QUAL en Sharpe y Sortino y empatan con SPY en
  Sharpe. Sin 2026 empatan con MTUM y quedan debajo de QUAL y SPY: hasta 2025 rinden 15.5 % al año
  contra 12.2 % a 13.4 %, con 22 % de volatilidad contra 17 % a 19 %. Su caída máxima desde 2013 es
  de −35.5 % y −35.9 %, contra −33 % de los ETFs, todas el 2020-03-23. La ventaja en rendimiento por
  riesgo frente a los ETFs depende de los precios de 2026 sin verificar.
- **Open threads.** Verificar los precios de 2026 de MU y WDC antes de creer cualquier ventaja que
  dependa de ese año.

## 2026-10-29 — tracking error frente a MTUM, QUAL y un compuesto 50/50

- **Idea / question.** El dueño pidió el tracking error de los libros contra los ETFs de quality y
  momentum y contra su compuesto.
- **What we tried / considered.** `exploracion/tracking_error_etf.py`, con los rendimientos
  diarios del valor del motor (cifras derivadas: el tracking error del motor redondea el benchmark).
  El compuesto es 50 % MTUM y 50 % QUAL, rebalanceado cada día. Los libros corridos desde 2013 dan lo
  mismo que los de ventana completa recortados.
- **Outcome / decision.** `quality_momentum` se aparta 8.8 % al año de MTUM, 12.8 % de QUAL y 9.7 %
  del compuesto: se mueve como un libro de momentum. Pesar por volumen sube el tracking error contra
  el compuesto a 12.4 %. Hasta 2025, `quality_momentum` pierde contra el compuesto (IR −0.07) y los
  libros por volumen le ganan con IR 0.35, a unos 1.2 errores estándar de cero; con 2026, 0.21 y
  0.56. `mercado` y SPY se apartan de QUAL solo 3.8 % y 3.2 %.
- **Open threads.** El mismo cálculo serviría para el IR contra `mercado`, el kill switch; adoptarlo
  es un cambio de método que se decide aparte, no aquí.

## 2026-11-03 — cuánto influyó Quality y cuánto Momentum en cada rebalanceo

- **Idea / question.** El dueño pidió un informe de cuánto pesó el z de Quality y cuánto el de
  Momentum en cada rebalanceo. Mira la regla del Experimento 1, que es contexto compartido.
- **What we tried / considered.** `exploracion/influencia_quality_momentum.py` parte el puntaje
  compuesto en sus términos de Quality y de Momentum con los pesos HRP de cada fecha
  (`Data/Refinery/pesos_senales.parquet`). Mide el peso de cada bloque, su parte de la dispersión del
  puntaje entre las elegibles, su parte del puntaje de las 20 que tuvo el libro y la coincidencia con
  el top 20 de cada factor. No corre el motor ni pesa libros: el conteo sigue en 13.
- **Outcome / decision.** El HRP da a Quality 66 % del peso en promedio, pero 56 % del puntaje de
  las 20 elegidas viene de Momentum, y solo 8 de 20 están por su Quality. El HRP cae en dos repartos:
  28 fechas con Quality entre 62 % y 77 % (Quality lleva 11 de 20) y 17 entre 56 % y 59 %, donde
  Momentum lleva 17 de 20. Los libros de 2025-12 y 2026-06 están en el reparto bajo; el de 2026-06
  es el más cargado a Momentum (85 %). Se descartó una hipótesis: la correlación entre las dos
  señales de Momentum es la misma en los dos repartos (0.66 y 0.67), así que no explica la
  alternancia.
- **Open threads.** Por qué el HRP alterna entre dos repartos, y si el libro gana o pierde más en el
  reparto bajo: eso es atribución, no esta medición.

## 2026-11-04 — qué factor convenía cada semestre

- **Idea / question.** El dueño pidió comparar las ganancias de cada factor por separado, para ver
  cómo influyó el peso y qué factor convenía cada semestre.
- **What we tried / considered.** `exploracion/factor_ganador_por_semestre.py`: los rendimientos
  por semestre de `quality_momentum`, `quality_solo` y `momentum_solo` (hoja `por_rebalanceo` del
  resumen del Experimento 1, derivados del valor diario del motor), cruzados con la medición de
  influencia. No se escribió una predicción antes de mirar: es una observación. No pesa libros; el
  conteo sigue en 13.
- **Outcome / decision.** Quality ganó 23 semestres y Momentum 22. El factor que llevó la selección
  ganó solo 18 de 45 (correlación −0.04): el peso del HRP no anticipa al ganador. Sí decide cómo se
  mueve el libro: con Momentum al frente, `quality_momentum` correlaciona 0.98 con `momentum_solo`.
  Hasta la operación del 2025-12-01, `quality_solo` iba arriba (9.12 por dólar, contra 7.82 de
  `quality_momentum` y 7.98 de una mezcla 50/50 de los dos libros); toda la ventaja de combinar
  llega en el semestre de 2025-12, con los precios de MU y WDC sin verificar. El ganador de un
  semestre repite en 24 de 44.
- **Open threads.** Verificar los precios de 2026 sigue siendo lo primero. Si el dueño quiere probar
  `quality_solo` como regla, o elegir el factor por semestre, cada uno es un experimento con
  blueprint.

## 2026-11-04 — ¿el desempleo o las tasas dicen qué factor conviene? (antes de medir)

- **Idea / question.** El dueño pidió ver si la tasa de desempleo y la tasa del Tesoro se relacionan
  con el factor que gana cada semestre, para usarlas al dar más peso a Quality o a Momentum.
- **What we tried / considered.** Escrito antes de bajar los datos. Seis indicadores, solo con lo
  que se sabía el día de la decisión (último día hábil de mayo o noviembre): desempleo del último
  mes publicado y su cambio en 12 meses; T-bill a 3 meses y bono a 10 años al cierre de ese día; la
  pendiente 10 años menos 3 meses; y el cambio del T-bill en 6 meses. Se miden contra la ventaja de
  `momentum_solo` sobre `quality_solo` en el semestre siguiente (45 semestres). Seis indicadores
  son seis pruebas: con 45 semestres, una correlación necesita pasar de unos ±0.30 para no ser
  ruido, y una de seis puede pasar por azar.
- **Expectativa, con su razón.** Momentum sigue tendencias y se rompe en los giros: cuando el ciclo
  se voltea, las ganadoras de los últimos 12 meses son las que pierden. Quality protege en las
  caídas. Por eso se espera que **Quality gane cuando el desempleo sube** (cambio en 12 meses
  positivo) **y cuando la curva está invertida o plana**, y Momentum cuando el desempleo baja. Para
  el nivel de las tasas no hay una razón clara: no se espera nada. Lo que falsea la expectativa: que
  el cambio del desempleo y la pendiente no separen a los ganadores mejor que una moneda.

## 2026-11-04 — el desempleo y las tasas no dicen qué factor conviene (resultado)

- **Idea / question.** Medir lo que la entrada anterior dejó escrito.
- **What we tried / considered.** `exploracion/macro_y_factor_ganador.py` bajó de FRED UNRATE,
  DGS3MO y DGS10 a `Data/Macro/` (ignorada por git) y midió los seis indicadores contra la ventaja de
  `momentum_solo` sobre `quality_solo` del semestre siguiente. Seis pruebas, por tres ventanas.

  | Indicador | Spearman, 45 semestres | Antes de 2015 | Desde 2015 |
  | --- | ---: | ---: | ---: |
  | desempleo | 0.07 | 0.07 | −0.01 |
  | cambio del desempleo en 12 meses | 0.18 | −0.05 | 0.50 |
  | T-bill a 3 meses | 0.16 | 0.13 | 0.27 |
  | bono a 10 años | 0.10 | −0.16 | 0.27 |
  | pendiente 10 años menos 3 meses | −0.15 | −0.29 | −0.26 |
  | cambio del T-bill en 6 meses | −0.15 | 0.27 | −0.53 |

- **Outcome / decision.** **La expectativa queda falseada.** Con el desempleo al alza, ganó
  Momentum 9 de 14 semestres, no Quality; cinco de esos nueve son 2023-12 a 2025-12, subidas de
  décimas sin recesión. La curva invertida no separa (4 contra 3, en 7 semestres). Ninguna
  correlación pasa de ±0.30 en los 45 semestres, y dos cambian de signo entre mitades. Solo la
  pendiente conserva el signo (−0.29 y −0.26), debajo del umbral en las dos. No se usa ningún
  indicador para pesar los factores. FRED da el desempleo revisado, no el publicado entonces.
- **Open threads.** Ninguno que valga un experimento con estos datos: hay pocas recesiones en la
  muestra para probar la idea del ciclo.

## 2026-11-04 — los métodos de asignación del KaxaNuk Lab (exploración, en pausa)

- **Idea / question.** El dueño pidió correr, como exploración rápida, todos los métodos de
  asignación de la página *Method* del Lab sobre las mismas 20 acciones de cada semestre.
- **What we tried / considered.** `exploracion/exploracion_metodos_lab.py`: trece métodos de
  KaxaNuk Portfolio Construction 2.0.0 por su nombre en el registro, más *Metric Weight* como peso
  proporcional a la capitalización. Un año de rendimientos que termina el día de la decisión; el
  KN index con los valores del Lab (participación de liquidez 0.5, peso mínimo 0.1 %); todos sin
  cortos (cuatro los permitían por omisión, y a los tres con solver se les da un mandato de 0 % a
  100 %). Black-Litterman sin vistas da exactamente el peso por capitalización y no se corre aparte.
  El conteo de libros pasa de 13 a 26.
- **Outcome / decision.** Corrieron bien 7 métodos en las dos ventanas (completa y hasta 2025),
  guardados en `Backtest/metodos_lab/resumen_metodos_lab_primeros_6.csv`, más máxima
  diversificación en la ventana completa. Los seis métodos de optimización fallaron la primera vez:
  el motor rechazó sus archivos porque pesos diminutos salieron en notación científica.
  `escribir_archivo_de_pesos` escribe ahora en decimal fijo, con doce cifras. **El dueño pidió
  pausa** con esos seis a medio correr; la corrida de máxima diversificación hasta 2025 se cortó y
  no se lee.
- **Open threads.** Reanudar con
  `--metodos=max_diversification,mean_variance,nco,constrained_mean_variance,cvar,cdar` y comparar
  los catorce contra el control de peso igual, `mercado` y SPY.

## 2026-11-12 — las cifras de los métodos del Lab que ya corrieron (parcial)

- **Idea / question.** Dejar por escrito lo que ya dio el motor antes de guardar la versión, porque
  `Backtest/` no entra a git. La exploración sigue en pausa y nada de esto se compara todavía.
- **What we tried / considered.** Cifras del motor, misma selección, costos y fechas que el control
  de peso igual (Sharpe 0.507 en la completa y 0.442 hasta 2025; `mercado`, 0.599).

  | Método | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima | Sharpe hasta 2025 |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | máxima diversificación | 13.03 % | 20.26 % | 0.643 | 0.869 | −54.69 % | pendiente |
  | KN index | 14.85 % | 26.26 % | 0.565 | 0.763 | −62.11 % | 0.535 |
  | risk parity | 11.70 % | 20.98 % | 0.558 | 0.750 | −57.29 % | 0.511 |
  | HRP | 10.89 % | 19.86 % | 0.548 | 0.739 | −54.23 % | 0.522 |
  | capitalización (= Black-Litterman sin vistas) | 13.30 % | 24.54 % | 0.542 | 0.734 | −57.77 % | 0.522 |
  | HERC | 10.90 % | 20.87 % | 0.522 | 0.707 | −52.85 % | 0.491 |
  | inverse volatility | 11.33 % | 21.76 % | 0.521 | 0.700 | −59.69 % | 0.468 |
  | feature weighting (por puntaje) | 11.20 % | 23.74 % | 0.472 | 0.633 | −66.35 % | 0.405 |

- **Outcome / decision.** Ninguna lectura todavía: faltan cinco métodos y la ventana hasta 2025 de
  máxima diversificación. Lo único que ya se ve: los métodos que reparten riesgo caen menos que el
  control (−53 % a −60 %, contra −64 %), y pesar por el puntaje es el único por debajo del control
  en Sharpe. Máxima diversificación es el primer libro de las 20 acciones arriba de `mercado` en la
  ventana completa (0.643 contra 0.599), pero es uno de 26 libros, elegido de una lista, y sin su
  ventana hasta 2025: es una observación, no un resultado.
- **Open threads.** Reanudar los seis métodos de optimización, como dice la entrada anterior.

## 2026-11-13 — los métodos del Lab frente al índice KN US Equity Core, sin correr el motor

- **Idea / question.** El dueño pidió seguir con los métodos de asignación ahorrando corridas y usar
  como benchmark el índice KN US Equity Core de KaxaNuk (`Data/Curator/Benchmarks/KN_US_Equity_Core`,
  rendimiento diario de 1999 al 2026-11-06), sin volver a correr el de `mercado`.
- **What we tried / considered.** Los cinco métodos pendientes, solo en la ventana completa
  (`--solo-completa`): el motor los rechazó otra vez por la licencia ("Device limit reached, 1 of 1
  seats in use"); ninguno corrió. Mientras tanto, `exploracion/comparar_con_kn_core.py` compara con
  el índice los libros que ya tenían corrida, con el valor diario del motor y la misma fórmula para
  todos (Sharpe = CAGR entre volatilidad, como el motor). Son cifras derivadas: el CAGR anualiza por
  días hábiles y no coincide al decimal con el del motor.

  | 2004-06 a 2026-08-14 | CAGR | Sharpe | Caída máxima | Tracking error | IR | Beta |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | KN US Equity Core | 11.3 % | 0.602 | −54.0 % | — | — | 1.00 |
  | máxima diversificación | 13.5 % | 0.668 | −54.7 % | 11.5 % | 0.20 | 0.90 |
  | `mercado` | 11.5 % | 0.622 | −52.9 % | 1.4 % | 0.13 | 0.99 |
  | volumen 1 %–20 %, 63 días | 16.2 % | 0.613 | −68.2 % | 15.2 % | 0.40 | 1.17 |
  | KN index | 15.4 % | 0.587 | −62.1 % | 15.5 % | 0.35 | 1.14 |
  | risk parity | 12.1 % | 0.579 | −57.3 % | 10.7 % | 0.12 | 0.97 |
  | HRP | 11.3 % | 0.569 | −54.2 % | 10.4 % | 0.02 | 0.91 |
  | capitalización = Black-Litterman | 13.8 % | 0.563 | −57.8 % | 13.8 % | 0.25 | 1.09 |
  | HERC | 11.3 % | 0.542 | −52.9 % | 11.9 % | 0.04 | 0.92 |
  | inverse volatility | 11.8 % | 0.541 | −59.7 % | 11.2 % | 0.09 | 1.00 |
  | peso igual (control) | 12.2 % | 0.526 | −64.0 % | 12.2 % | 0.15 | 1.06 |
  | feature weighting | 11.6 % | 0.490 | −66.3 % | 12.8 % | 0.11 | 1.07 |

- **Outcome / decision.** El índice KN Core y `mercado` casi son lo mismo (correlación 0.997,
  tracking error 1.4 %). Solo máxima diversificación le gana al índice en Sharpe en las dos ventanas
  (0.668 y 0.637, contra 0.602 y 0.580), con la misma caída; es uno de 26 libros, elegido de una
  lista, y su IR de 0.20 en 22 años está a menos de un error estándar de cero. Sin 2026, el control,
  inverse volatility, HRP, HERC y feature weighting tienen IR de cero o negativo contra el índice.
- **Open threads.** Los cinco métodos siguen pendientes hasta que se libere la licencia del motor.

## 2026-11-13 — los catorce métodos completos, frente al índice KN US Equity Core

- **Idea / question.** Terminar la exploración de los métodos del Lab ahora que el motor volvió a
  aceptar la licencia.
- **What we tried / considered.** Los cinco que faltaban, solo en la ventana completa
  (`--solo-completa`), con `MERCADO` del Curator como benchmark del motor, sin recalcularlo. Las
  cinco corridas son válidas. Cifras del motor:

  | Método | CAGR | Volatilidad | Sharpe | Sortino | Caída máxima |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | media-varianza con restricciones | 10.43 % | 17.78 % | 0.587 | 0.800 | −42.72 % |
  | media-varianza | 10.58 % | 18.68 % | 0.567 | 0.771 | −50.40 % |
  | CVaR | 10.01 % | 18.49 % | 0.541 | 0.738 | −42.05 % |
  | NCO | 9.54 % | 18.69 % | 0.510 | 0.692 | −51.37 % |
  | CDaR | 7.27 % | 20.08 % | 0.362 | 0.486 | −52.78 % |

  Frente al índice KN US Equity Core (`comparar_con_kn_core.py`, derivado), los cinco tienen IR
  negativo: −0.03, −0.05, −0.06, −0.11 y −0.21.
- **Outcome / decision.** Los métodos que minimizan riesgo caen mucho menos que el control (−42 % a
  −51 %, contra −64 %) y con menos volatilidad, pero rinden menos: ninguno le gana al índice en
  retorno ni en IR. De los catorce, solo máxima diversificación supera al índice en Sharpe en la
  ventana completa y hasta 2025. Es una de 26 pruebas, elegida de una lista, y su IR de 0.20 no se
  distingue del azar: si se quiere tomar como regla, va como experimento con blueprint. Los cinco
  de hoy no tienen ventana hasta 2025, para ahorrar corridas.
- **Open threads.** Ninguno de esta exploración; queda cerrada.
