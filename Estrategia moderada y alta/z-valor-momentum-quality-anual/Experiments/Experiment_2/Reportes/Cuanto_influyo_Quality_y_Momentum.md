# Cuánto influyó Quality y cuánto Momentum

El HRP le da a Quality, en promedio, el 66 % del peso del puntaje. Pero las 20 acciones que compra `quality_momentum` deben a Momentum el 56 % de su puntaje: solo 8 de las 20 están ahí más por su Quality que por su Momentum. En 17 de los 45 rebalanceos, Momentum manda casi solo. Y ese peso no apuntó al factor que después ganó: el que llevó la selección ganó solo 18 de 45 semestres. Hasta la operación del 2025-12-01, elegir solo Quality habría dejado más dinero. Ni el desempleo ni las tasas del Tesoro dicen de antemano qué factor va a ganar.

## Cómo se arma el puntaje

El puntaje de cada acción suma cinco z-scores, cada uno con un peso que un HRP calcula de nuevo en cada fecha:

- **Quality, tres señales:** ROE, apalancamiento (en contra) y variabilidad de utilidades (en contra), estandarizadas dentro de cada sector.
- **Momentum, dos señales:** rendimiento de 12 meses sin el último, y de 6 meses sin el último.

El puntaje se parte exacto en una parte de Quality (sus tres términos) y una de Momentum (sus dos). Con eso se mide la influencia de tres formas: el peso que el HRP da a cada bloque, cuánto de la diferencia de puntaje entre las acciones elegibles viene de cada uno, y cuánto del puntaje de las 20 elegidas viene de cada uno.

## En promedio

| Promedio de los rebalanceos | Los 45 | Antes de 2015 (22) | Desde 2015 (23) |
| --- | --: | --: | --: |
| Peso HRP de Quality | 66 % | 65 % | 67 % |
| Parte de la dispersión del puntaje que viene de Quality | 59 % | 60 % | 58 % |
| Parte del puntaje de las 20 que viene de Quality | 44 % | 44 % | 45 % |
| De las 20, llevadas por Quality | 8.0 | 8.0 | 8.0 |
| De las 20, también en el top 20 de Quality solo | 7.0 | 6.5 | 7.4 |
| De las 20, también en el top 20 de Momentum solo | 10.2 | 9.7 | 10.6 |
| Correlación de Spearman entre Quality y Momentum | 0.02 | 0.00 | 0.04 |

- **Momentum pesa más de lo que dice su peso.** Con un tercio del peso, explica 41 % de la dispersión del puntaje y 56 % del puntaje de las elegidas. El top 20 es la cola del puntaje, y ahí llegan las acciones con momentum extremo.
- **Una razón probable, que este informe no mide:** los z de Quality se recortan por percentil y se estandarizan dentro de cada sector; los de Momentum, no. Las colas de Momentum quedan más largas.
- **No cambió con el tiempo:** antes y desde 2015 los promedios casi no se mueven.
- **Los dos factores casi no se correlacionan** (0.02), así que se reparten el top 20 en lugar de coincidir en él. Eso cuadra con lo que mostró el tracking error: el libro se mueve más como MTUM que como QUAL.

## Por rebalanceo

[Gráfica: peso HRP de Quality y parte del puntaje de las 20 que viene de Quality, por rebalanceo · Data/Refinery/pesos_senales.parquet y panel_puntajes.parquet · 45 rebalanceos, 2004-06 a 2026-06]

Los puntos nunca bajan de 56 %: el HRP siempre le da a Quality más de la mitad del peso. Las barras quedan debajo de la mitad en 25 de los 45 rebalanceos. Donde los puntos caen al reparto bajo, cerca de 58 %, las barras se hunden.

## Los dos repartos del HRP

El HRP no reparte el peso de forma gradual: cae en uno de dos repartos, sin nada entre 59 % y 62 % para Quality.

| Promedio | Reparto alto (28 rebalanceos) | Reparto bajo (17 rebalanceos) |
| --- | --: | --: |
| Peso HRP de Quality | 71 % (de 62 % a 77 %) | 58 % (de 56 % a 59 %) |
| Parte de la dispersión que viene de Quality | 70 % | 41 % |
| Parte del puntaje de las 20 que viene de Quality | 54 % | 28 % |
| De las 20, llevadas por Quality | 11 | 3 |
| De las 20, también en el top 20 de Momentum solo | 8.4 | 13.1 |

- **En el reparto alto, los dos factores se reparten el libro:** Quality lleva 11 de las 20.
- **En el reparto bajo, el libro es casi un libro de Momentum:** 72 % del puntaje y 17 de las 20 acciones. Son los rebalanceos de 2005-06, 2006-12, 2008-12, 2010-12, 2011-06, 2011-12, 2012-06, 2012-12, 2018-06, 2019-06, 2019-12, 2020-12, 2021-12, 2023-06, 2023-12, 2025-12 y 2026-06.
- **Los dos últimos libros caen en el reparto bajo.** El del 2026-06-01 es el más cargado a Momentum de los 45 (85 % de su puntaje), y 2026 es el año de los saltos de Micron y WDC sin verificar.
- **Este informe no explica por qué el HRP alterna.** No es que las dos señales de Momentum se muevan más juntas: su correlación es casi la misma en los dos repartos (0.66 y 0.67).

## Rebalanceo por rebalanceo

| Operación | Llevadas por Quality | También en el top 20 de Quality | También en el top 20 de Momentum | Correlación Quality–Momentum |
| --- | --: | --: | --: | --: |
| 2004-06-01 | 9 de 20 | 5 | 9 | 0.00 |
| 2004-12-01 | 11 de 20 | 8 | 8 | +0.05 |
| 2005-06-01 | 4 de 20 | 5 | 11 | −0.05 |
| 2005-12-01 | 13 de 20 | 7 | 8 | −0.02 |
| 2006-06-01 | 12 de 20 | 10 | 7 | −0.07 |
| 2006-12-01 | 2 de 20 | 4 | 13 | −0.03 |
| 2007-06-01 | 12 de 20 | 10 | 6 | −0.04 |
| 2007-12-03 | 14 de 20 | 11 | 9 | 0.00 |
| 2008-06-02 | 14 de 20 | 9 | 7 | +0.07 |
| 2008-12-01 | 2 de 19 | 4 | 12 | +0.04 |
| 2009-06-01 | 7 de 20 | 5 | 11 | −0.05 |
| 2009-12-01 | 7 de 20 | 4 | 9 | −0.03 |
| 2010-06-01 | 10 de 20 | 6 | 7 | −0.03 |
| 2010-12-01 | 7 de 20 | 7 | 10 | +0.09 |
| 2011-06-01 | 4 de 20 | 4 | 13 | +0.17 |
| 2011-12-01 | 3 de 20 | 5 | 13 | +0.18 |
| 2012-06-01 | 2 de 20 | 8 | 14 | +0.13 |
| 2012-12-03 | 4 de 20 | 5 | 11 | −0.13 |
| 2013-06-03 | 10 de 20 | 4 | 10 | −0.15 |
| 2013-12-02 | 12 de 20 | 7 | 7 | −0.06 |
| 2014-06-02 | 5 de 20 | 6 | 10 | −0.07 |
| 2014-12-01 | 12 de 20 | 9 | 9 | +0.01 |
| 2015-06-01 | 15 de 20 | 10 | 8 | 0.00 |
| 2015-12-01 | 14 de 20 | 10 | 8 | +0.02 |
| 2016-06-01 | 13 de 20 | 10 | 6 | +0.16 |
| 2016-12-01 | 9 de 20 | 7 | 10 | −0.07 |
| 2017-06-01 | 8 de 20 | 6 | 10 | −0.01 |
| 2017-12-01 | 13 de 20 | 13 | 8 | +0.08 |
| 2018-06-01 | 1 de 20 | 5 | 14 | +0.12 |
| 2018-12-03 | 16 de 20 | 9 | 7 | +0.15 |
| 2019-06-03 | 5 de 20 | 7 | 11 | +0.09 |
| 2019-12-02 | 2 de 20 | 4 | 15 | +0.06 |
| 2020-06-01 | 9 de 20 | 6 | 12 | +0.08 |
| 2020-12-01 | 1 de 20 | 3 | 15 | +0.18 |
| 2021-06-01 | 13 de 20 | 10 | 7 | −0.04 |
| 2021-12-01 | 4 de 20 | 5 | 12 | +0.15 |
| 2022-06-01 | 8 de 20 | 8 | 10 | −0.03 |
| 2022-12-01 | 8 de 20 | 6 | 9 | −0.01 |
| 2023-06-01 | 2 de 20 | 5 | 15 | +0.10 |
| 2023-12-01 | 3 de 20 | 6 | 13 | +0.06 |
| 2024-06-03 | 9 de 20 | 9 | 10 | −0.04 |
| 2024-12-02 | 15 de 20 | 10 | 6 | −0.04 |
| 2025-06-02 | 10 de 20 | 9 | 7 | −0.05 |
| 2025-12-01 | 3 de 20 | 8 | 15 | −0.09 |
| 2026-06-01 | 2 de 20 | 4 | 16 | −0.09 |

Una acción es *llevada por Quality* cuando su parte de Quality del puntaje es mayor que su parte de Momentum. El 2008-12-01 el libro tuvo 19 acciones.

## ¿Qué factor convenía cada semestre?

Para ver si el peso de cada factor ayudó, se compara `quality_momentum` con los dos libros de un solo factor del Experimento 1. Los tres tienen 20 acciones a peso igual, en las mismas fechas: `quality_solo` elige por el puntaje de Quality y `momentum_solo` por el de Momentum.

| Ventana completa, cifras del motor | Valor de 1 USD | CAGR | Volatilidad | Sharpe | Caída máxima |
| --- | --: | --: | --: | --: | --: |
| `quality_momentum` | 12.93 | 11.8 % | 23.2 % | 0.507 | −64.0 % |
| `quality_solo` | 11.05 | 11.0 % | 20.5 % | 0.537 | −61.1 % |
| `momentum_solo` | 10.73 | 10.9 % | 24.5 % | 0.445 | −65.3 % |

Combinar los dos factores dio más dinero al final, pero `quality_solo` tuvo mejor Sharpe y menos caída.

[Gráfica: el factor que llevó la selección ganó menos de la mitad de los semestres; barra = rendimiento de momentum_solo menos el de quality_solo, por semestre · Experiments/Experiment_1/Backtest/resumen_experimento_1.xlsx, hoja por_rebalanceo · 45 semestres, 2004-06 a 2026-08]

| La selección la llevó | Ganó Quality | Ganó Momentum | Acertó |
| --- | --: | --: | --: |
| Momentum (25 semestres) | 15 | 10 | 10 de 25 |
| Quality (20 semestres) | 8 | 12 | 8 de 20 |
| Total | 23 | 22 | 18 de 45 |

- **Ningún factor domina.** Quality ganó 23 semestres y Momentum 22: antes de 2015, 10 y 12; desde 2015, 13 y 10. La diferencia típica entre los dos fue de 5.7 puntos por semestre.
- **El peso no apuntó al ganador.** El factor que llevó la selección ganó solo 18 de 45 semestres, menos que una moneda. La correlación entre la parte de Quality del puntaje y la ventaja de Quality ese semestre es −0.04. Es lo esperable: el HRP reparte por riesgo, no pronostica.
- **Pero el peso sí decide cómo se mueve el libro.** Cuando Momentum lleva la selección, `quality_momentum` se mueve como `momentum_solo` (correlación de 0.98 entre semestres) y poco como `quality_solo` (0.41). Gana y pierde lo que Momentum: −21.4 % en 2021-12, contra −1.9 % de Quality, y +67.7 % en 2025-12, contra +13.1 %.
- **Combinar solo ganó por el final.** Hasta la operación del 2025-12-01, `quality_solo` iba arriba: 9.12 por dólar, contra 7.82 de `quality_momentum`, 6.44 de `momentum_solo` y 7.98 de repartir el dinero 50/50 entre los dos libros cada semestre. Toda la ventaja de combinar llega en el semestre de 2025-12, con los precios de Micron y WDC sin verificar.
- **El ganador no se repite.** El factor que gana un semestre gana el siguiente en 24 de 44, casi una moneda. Elegir por el ganador anterior no tiene base en estos datos; probarlo sería un experimento con su blueprint.
- **Lo que valía acertar, solo como tamaño.** Quien hubiera elegido siempre el factor ganador tendría 57.5 por dólar, y quien siempre el perdedor, 2.1. Es retrospectivo: nadie podía saberlo el día de la operación, y no es un libro.

| Operación | Llevó la selección | `quality_momentum` | `quality_solo` | `momentum_solo` | Ganó |
| --- | --- | --: | --: | --: | --- |
| 2004-06-01 | Momentum | +14.7 % | +13.6 % | +10.1 % | Quality |
| 2004-12-01 | Quality | +8.5 % | +2.2 % | +19.0 % | Momentum |
| 2005-06-01 | Momentum | +13.0 % | +4.4 % | +18.7 % | Momentum |
| 2005-12-01 | Quality | +6.6 % | +0.8 % | +6.9 % | Momentum |
| 2006-06-01 | Quality | +8.5 % | +9.3 % | +0.4 % | Quality |
| 2006-12-01 | Momentum | +7.9 % | +10.9 % | +8.3 % | Quality |
| 2007-06-01 | Quality | −3.5 % | −3.4 % | −4.6 % | Quality |
| 2007-12-03 | Quality | −2.6 % | −2.9 % | +3.7 % | Momentum |
| 2008-06-02 | Quality | −56.3 % | −51.9 % | −58.9 % | Quality |
| 2008-12-01 | Momentum | +10.5 % | +36.6 % | +5.4 % | Quality |
| 2009-06-01 | Momentum | +13.0 % | +17.0 % | +13.4 % | Quality |
| 2009-12-01 | Momentum | +7.7 % | −1.6 % | +5.9 % | Momentum |
| 2010-06-01 | Quality | +21.5 % | +13.7 % | +17.7 % | Momentum |
| 2010-12-01 | Momentum | +13.9 % | +9.5 % | +10.1 % | Momentum |
| 2011-06-01 | Momentum | −9.0 % | +0.8 % | −10.5 % | Quality |
| 2011-12-01 | Momentum | +8.7 % | −0.5 % | +3.0 % | Momentum |
| 2012-06-01 | Momentum | +7.3 % | +8.1 % | +13.8 % | Momentum |
| 2012-12-03 | Momentum | +18.1 % | +11.7 % | +21.5 % | Momentum |
| 2013-06-03 | Momentum | +18.3 % | +13.6 % | +16.8 % | Momentum |
| 2013-12-02 | Quality | +0.1 % | +6.7 % | +1.2 % | Quality |
| 2014-06-02 | Momentum | +8.1 % | +7.2 % | +5.9 % | Quality |
| 2014-12-01 | Quality | +7.5 % | +5.1 % | +7.1 % | Momentum |
| 2015-06-01 | Quality | +4.4 % | +2.2 % | +0.2 % | Quality |
| 2015-12-01 | Quality | +3.3 % | +1.5 % | +2.6 % | Momentum |
| 2016-06-01 | Quality | −1.4 % | +6.0 % | −3.4 % | Quality |
| 2016-12-01 | Quality | +13.7 % | +9.2 % | +14.4 % | Momentum |
| 2017-06-01 | Momentum | +20.0 % | +13.2 % | +12.8 % | Quality |
| 2017-12-01 | Quality | +12.4 % | +16.1 % | +7.6 % | Quality |
| 2018-06-01 | Momentum | −0.5 % | −1.4 % | −4.6 % | Quality |
| 2018-12-03 | Quality | +6.0 % | +3.4 % | −1.6 % | Quality |
| 2019-06-03 | Momentum | +13.9 % | +16.5 % | +11.8 % | Quality |
| 2019-12-02 | Momentum | +2.0 % | −5.3 % | +1.3 % | Momentum |
| 2020-06-01 | Quality | +17.1 % | +20.1 % | +25.4 % | Momentum |
| 2020-12-01 | Momentum | +14.3 % | +22.5 % | +15.2 % | Quality |
| 2021-06-01 | Quality | +8.2 % | +3.9 % | +6.2 % | Momentum |
| 2021-12-01 | Momentum | −21.4 % | −1.9 % | −23.2 % | Quality |
| 2022-06-01 | Momentum | +7.2 % | +4.2 % | +4.0 % | Quality |
| 2022-12-01 | Momentum | −12.5 % | +4.0 % | −9.3 % | Quality |
| 2023-06-01 | Momentum | +11.5 % | +10.3 % | +5.6 % | Quality |
| 2023-12-01 | Momentum | +24.7 % | +10.5 % | +22.3 % | Momentum |
| 2024-06-03 | Quality | +15.4 % | +19.4 % | +29.0 % | Momentum |
| 2024-12-02 | Quality | −1.8 % | −0.5 % | +7.3 % | Momentum |
| 2025-06-02 | Quality | +0.8 % | +0.9 % | +7.2 % | Momentum |
| 2025-12-01 | Momentum | +67.7 % | +13.1 % | +70.8 % | Momentum |
| 2026-06-01 | Momentum | −1.7 % | +7.1 % | −2.8 % | Quality |

Cada semestre va de una operación a la siguiente, y el último llega solo al 2026-08-14. Los rendimientos salen del valor diario del motor, así que son derivados. *Llevó la selección* es el factor que aportó más de la mitad del puntaje de las 20 de `quality_momentum`.

## ¿El desempleo o las tasas dicen qué factor conviene?

No. Ninguno de los seis indicadores separa a los ganadores mejor que el ruido, y el que tenía una razón económica salió al revés de lo esperado. No sirven, con estos datos, para decidir cuánto peso darle a Quality o a Momentum.

**Lo que se esperaba, escrito antes de bajar los datos.** Momentum sigue tendencias y se rompe cuando el ciclo da la vuelta, y Quality protege en las caídas. Por eso se esperaba que Quality ganara cuando el desempleo sube y cuando la curva de tasas está invertida, y Momentum cuando el desempleo baja. Para el nivel de las tasas no había razón, y no se esperaba nada.

| Indicador, el día de la decisión | Correlación con la ventaja de Momentum, 45 semestres | Antes de 2015 | Desde 2015 |
| --- | --: | --: | --: |
| Desempleo | 0.07 | 0.07 | −0.01 |
| Cambio del desempleo en 12 meses | 0.18 | −0.05 | 0.50 |
| T-bill a 3 meses | 0.16 | 0.13 | 0.27 |
| Bono a 10 años | 0.10 | −0.16 | 0.27 |
| Pendiente: 10 años menos 3 meses | −0.15 | −0.29 | −0.26 |
| Cambio del T-bill en 6 meses | −0.15 | 0.27 | −0.53 |

Una correlación positiva quiere decir que, con el indicador más alto, ganó más Momentum. Con 45 semestres, una correlación tiene que pasar de unos ±0.30 para no ser ruido; con 22 o 23 semestres por mitad, de unos ±0.42.

| El día de la decisión | Ganó Quality | Ganó Momentum | Ventaja media de Momentum |
| --- | --: | --: | --: |
| El desempleo había bajado en 12 meses (31 semestres) | 18 | 13 | −1.0 puntos |
| El desempleo había subido en 12 meses (14 semestres) | 5 | 9 | +4.1 puntos |
| La curva no estaba invertida (38 semestres) | 19 | 19 | +0.6 puntos |
| La curva estaba invertida (7 semestres) | 4 | 3 | +0.6 puntos |

- **El desempleo salió al revés.** Cuando había subido, ganó Momentum 9 de 14 veces, no Quality. La expectativa queda falseada en su dirección.
- **Lo que lo explica no es el ciclo.** Cinco de esos nueve son los semestres de 2023-12 a 2025-12, cuando el desempleo subía unas décimas sin recesión y Momentum ganó cinco veces seguidas. En 2008, con el desempleo subiendo de verdad, ganó Quality, como se esperaba. Son pocas recesiones para sacar una regla.
- **La curva invertida no separa nada:** 4 contra 3, en solo 7 semestres.
- **Las correlaciones cambian de signo entre las dos mitades.** El cambio del desempleo pasa de −0.05 a 0.50, y el cambio del T-bill de 0.27 a −0.53. Una señal que se voltea no es una señal. Ninguna pasa de 0.30 en los 45 semestres.
- **La pendiente es la única con el mismo signo en las dos mitades** (−0.29 y −0.26): curva más empinada, algo más de Quality. Pero queda debajo del umbral en las dos, y es una de seis pruebas.
- **Son seis pruebas, por tres ventanas.** Entre 18 correlaciones, que dos pasen de 0.5 en una mitad es lo que da el azar.

**De dónde salen los datos.** De FRED, sin llave: desempleo (UNRATE), T-bill a 3 meses (DGS3MO) y bono a 10 años (DGS10), guardados en `Data/Macro/`. Se usa lo que se sabía el día de la decisión: el desempleo del mes anterior, que se publica a principios del mes, y las tasas al cierre de ese día. FRED da el desempleo ya revisado, no el que se publicó entonces; las revisiones son de décimas. El script es `Experiments/Experiment_2/exploracion/macro_y_factor_ganador.py`.

## Cómo se hizo y qué no dice

**Cómo se hizo**

- **Datos.** Los pesos HRP de cada fecha (`Data/Refinery/pesos_senales.parquet`), los z-scores (`Data/Refinery/panel_puntajes.parquet`) y las acciones que tuvo el libro de peso igual del Experimento 2, que reproduce `quality_momentum`.
- **La partición.** El puntaje es la suma de cada z por su peso, entre la suma de los pesos de las señales presentes. La parte de Quality son sus tres términos y la de Momentum sus dos; las dos suman el puntaje exacto, y eso se comprueba en cada acción.
- **La dispersión.** La parte de cada bloque es cov(parte, puntaje) entre var(puntaje), sobre las elegibles de esa fecha; las dos suman 100 %.
- **El top 20 de cada factor** sale de `r_puntaje_quality` y `r_puntaje_momentum`, en la misma población.
- **Las fechas** son las de operación. El puntaje es del día hábil anterior, el último de mayo o noviembre.
- **El script** es `Experiments/Experiment_2/exploracion/influencia_quality_momentum.py`. No corre el motor.

**Qué no dice**

- **No es atribución.** La comparación por semestre es entre libros completos. Qué parte del rendimiento de `quality_momentum` dio cada factor dentro del libro lo dice la atribución del paso 6.
- **Es la influencia en la selección.** En el libro de peso igual los factores solo deciden qué acciones entran. En los libros por volumen, el peso de cada acción sale del volumen, no de los z.
- **Quality usa el sector de hoy.** Los z de Quality se estandarizan con el sector actual, un look-ahead con nombre en la base; los periodos antes de una reclasificación quedan mal asignados.
- **No es un experimento.** No se pesó ningún libro nuevo, así que el conteo sigue en 13.
