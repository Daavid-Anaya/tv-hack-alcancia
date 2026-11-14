---
source: https://doi.org/10.1007/s11573-021-01035-y
citation: "Bartram, S. M., Lohre, H., Pope, P. F., & Ranganathan, A. (2021). Navigating the factor zoo around the world: an institutional investor perspective. Journal of Business Economics. Open access, CC BY 4.0. DOI from the paper's first page, checked 2026-09-23: it resolves to the Springer article page. Volume and pages are not printed in the copy read."
local_copy: "Sources/Papers/WRAP-Navigating-factor-zoo-around-world-institutional-investor-perspective-2021.pdf"
read: 2026-09-23, the whole paper (49 pages)
tags: [factor-investing, data-mining, quality, momentum, transaction-costs]
---

# Bartram, Lohre, Pope & Ranganathan (2021) — Navigating the factor zoo around the world

*El paper completo, 49 páginas del PDF, desde el extracto.*

## Why it is here

Claim 1 de `OBJECTIVE.md` — *un libro long-only de acciones US elegidas por calidad y momentum
juntos rinde más que el mercado US, ajustado por riesgo* — y claim 2 — *ese libro rinde más,
ajustado por riesgo, que uno de solo calidad y uno de solo momentum*. Leído entero: José tomó la
propuesta de leerlo para esos dos claims, incluido lo que va en contra.

## De más de 450 factores publicados, pocos sobreviven a una prueba rigurosa

- La literatura documenta más de 450 factores; Hou et al. (2020b) replican 452 (pp. 1–2, 4).
- Un factor «verdadero» añade poder explicativo sobre los ya conocidos, persiste en el tiempo,
  aparece en otras muestras, resiste cambios de definición, sobrevive a los costos y tiene una razón
  teórica sólida (p. 5).
- El modelo de tres factores de Fama y French no explica el momentum —comprar lo que subió en los
  últimos tres a doce meses—; Carhart (1997) lo agrega. Rentabilidad e inversión, «factores de
  calidad», entran con el modelo de cinco factores (2015), que deja fuera al momentum como «anomalía
  principal» (p. 6).
- El momentum funciona en casi todos los mercados, salvo Japón (pp. 3, 10).
- El paper trata a value, size, momentum, calidad y baja volatilidad como los factores salientes de
  acciones (p. 11). Solo un número pequeño de factores sobrevive al control de data-mining y a las
  restricciones reales (p. 36).

> **For claim 1:** El claim 1 no parte de factores dudosos: calidad y momentum están entre los que el
> paper usa como referencia. Eso no dice nada de juntarlos, y la vara que pone —sobrevivir a costos, a
> ponderar como se opera y al data-mining— es la que el libro tendrá que pasar neto.

## En índices long-only de EE. UU., 2001–2020, momentum y calidad le ganaron al mercado ajustados por riesgo

- Los autores usan índices de factores de MSCI porque ponderan de forma realista y se limitan a
  universos invertibles (p. 11).
- Tabla 2, panel B, EE. UU. —grandes y medianas, cerca de 85% del mercado—, diciembre de 2001 a julio
  de 2020 (p. 12):

| | Retorno anual | Volatilidad | Sharpe | Caída máxima | Retorno activo | Tracking error | Information ratio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mercado | 8.37% | 14.38% | 0.46 | 48.04% | — | — | — |
| Momentum | 11.62% | 14.45% | 0.69 | 50.21% | 3.25% | 7.38% | 0.44 |
| Calidad | 9.81% | 13.04% | 0.62 | 37.98% | 1.44% | 3.63% | 0.40 |

- En la muestra global, momentum tuvo el mayor retorno (11.1% anual) y un information ratio de 0.59;
  calidad, uno parecido (0.62) con un perfil más defensivo: volatilidad de 13.6% y caída máxima de
  45.4% frente a 54.5% del mercado (pp. 11, 13).
- Definiciones de MSCI (apéndice). Calidad: ROE alto, crecimiento de utilidades estable y poco
  apalancamiento, promediados como puntajes z; el peso es el puntaje por el peso de capitalización,
  con tope de 5% por emisor y rebalanceo semestral. Momentum: desempeño de precio ajustado por riesgo
  a 12 y a 6 meses, por el peso de capitalización (pp. 37–38).
- El paper no dice si los retornos de la Tabla 2 son netos de costos.

> **For claim 1:** Es lo más cercano que esta estrategia tiene a las dos mitades del claim 1 por
> separado: índices long-only, ponderados por capitalización, en grandes y medianas de EE. UU. Los dos
> le ganaron al mercado en Sharpe durante esos 19 años, y calidad con menos caída. Es una sola muestra
> corta, de índices que no son nuestra regla, y no dice nada de juntarlos.

> **For claim 2:** La tabla muestra los dos controles que el claim 2 necesita —calidad sola y
> momentum solo—, pero en forma de índice. Los nuestros se construyen con las mismas reglas que la
> combinación, no se toman de MSCI.

## Rinden en momentos distintos: momentum y value en mercados alcistas, calidad y mínima volatilidad en bajistas

- Momentum y value tienden a rendir mejor en mercados alcistas; calidad y mínima volatilidad, en
  bajistas (p. 36).
- Los componentes de los factores no se mueven juntos, y eso da diversificación y protección a la
  baja (p. 37).
- Pero el timing de factores es difícil de explotar después de costos; el consenso de muchos
  practicantes es que la rotación extra se come la ganancia (p. 36).

> **For claim 2:** Es un candidato para el porqué que le falta a la idea principal: si calidad y
> momentum fallan en momentos distintos, juntos deberían caer menos que cada uno. El paper lo afirma
> en una línea, sin datos propios; es una pista para leer, no evidencia. Y habla de combinarlos en
> pesos fijos, no de moverse entre ellos.

## Una calidad compuesta es una combinación diversificada de señales ruidosas

- En la práctica, la calidad junta varias medidas: apalancamiento, calidad de utilidades, ROE,
  accruals, rotación de activos, incluso ESG (p. 29).
- Cada proveedor de índices define calidad a su manera (Hsu et al., 2019). De los siete atributos más
  usados, rentabilidad, calidad contable, pago/dilución e inversión son fuentes más confiables de la
  prima que estructura de capital, estabilidad de utilidades y crecimiento de la rentabilidad
  (pp. 29–30).
- Un factor compuesto funciona mejor si cada señal informa por sí sola y se combinan de modo que se
  elimine el ruido (p. 30).
- Combinar más características reduce costos, porque las operaciones de una señal cancelan las de
  otra (DeMiguel et al., 2020a) (p. 33).

> **For claim 2:** Dos cosas para el hueco *qué es calidad*: la calidad de MSCI (ROE, estabilidad de
> utilidades, poca deuda) incluye dos atributos que Hsu et al. ponen entre los menos confiables. Y el
> argumento de DeMiguel et al. favorece combinar a nivel de acción sobre dos mangas que rotan por
> separado; es un argumento de costos, no de retorno.

## Buena parte de la evidencia académica viene de micro caps y portafolios en pesos iguales

- Entre 64% y 85% de 452 anomalías dejan de ser significativas con portafolios ponderados por
  capitalización y fricciones realistas (Hou et al., 2020b) (p. 31).
- Green et al. (2017): de 94 características, solo 25% son significativas, y menos sin micro caps
  (p. 31).
- Los inversionistas deberían exigir desempeño significativo en portafolios ponderados por
  capitalización, después de costos y de las restricciones de su mandato (p. 4).

> **For claim 1:** El universo del paso 2 tiene que ser invertible, y el libro se juzga ponderado
> como se podría operar. El paper advierte que la prima que sobrevive así es menor que la de los
> estudios académicos.

## Las anomalías se encogen después de publicarse, y muchas pueden ser data-mining

- McLean y Pontiff (2016): los retornos de las anomalías caen 58% después de publicarse, más en las
  que cuestan menos arbitrar; Jacobs y Müller (2020) no encuentran esa caída fuera de EE. UU.
  (p. 25).
- Linnainmaa y Roberts (2018): rentabilidad e inversión son significativas en 1970–2004 pero no en
  1926–1969; Wahal (2019) sí encuentra la de rentabilidad antes de 1963, no la de inversión (p. 25).
- Harvey et al. (2016): de 316 factores, entre 80 y 158 son falsos descubrimientos; proponen
  umbrales de t de 3.0 o más (p. 28). Chordia et al. (2020): solo 17 de 2.1 millones de estrategias
  sobreviven (p. 28).
- Hay data-snooping también cuando un investigador prueba varias definiciones de un mismo concepto,
  como distintas definiciones de value o de momentum (p. 28).
- Leippold y Lohre (2012) encuentran que los factores de momentum resisten las pruebas de hipótesis
  múltiples, y los de accruals no (p. 28).
- Los métodos de machine learning pueden reducir el zoológico, pero son propensos al sobreajuste y
  su ventaja cae mucho sin micro caps (pp. 13–15).
- Separar riesgo de mispricing sigue sin resolverse; hay trabajo reciente que ve las anomalías como
  primas de riesgo que cambian en el tiempo (pp. 25–26, 37).

> **For claim 1:** Es el lado en contra que el objetivo pedía: dos factores publicados pueden rendir
> menos de lo que muestra su historia. Coincide con lo que José escribió como creencia propia: los
> hallazgos publicados son reales, pero se encogen al publicarse. Y probar varias definiciones de
> calidad o de momentum es data-snooping: la definición se fija antes de la prueba y se publica el
> número de variantes.

## El momentum es el factor al que más castigan los costos, la capacidad y el crowding

- Novy-Marx y Velikov (2016): costos de 6, 5 y 48 pb al mes para size, value y momentum. Ponderado
  por capitalización, el retorno anual del momentum cae de 16% a 8% después de costos; el de value,
  de 5.64% a 5.04% (p. 32).
- Lesmond et al. (2004): las estrategias de momentum con más retorno son las de más costo, y no son
  rentables netas. Korajczyk y Sadka (2004): para un fondo de más de 5 mil millones de dólares, el
  impacto supera el retorno anormal del momentum (p. 32).
- Frazzini et al. (2018), con operaciones reales, encuentran costos menores y que momentum
  sobrevive; una ejecución pasiva reduce el impacto (p. 32).
- Capacidad: rentabilidad, cerca de 131 mil millones de dólares; momentum, cerca de 5 mil millones.
  Las estrategias de baja rotación, como rentabilidad, tienen más capacidad (Novy-Marx y Velikov,
  2016) (p. 33).
- El crowding afecta mucho al momentum (Lou y Polk, 2014); Baltas (2019) ve que el bajo desempeño
  del momentum de acciones saturado dura poco, y el paper concluye que el crowding no es razón para
  que un inversionista de largo plazo evite los factores (p. 34).

> **For claim 1:** La mitad momentum del libro es la que más arriesga quedarse en el papel: los
> resultados se aceptan netos, con comisión real, y la frecuencia de rebalanceo decide cuánto de su
> prima sobrevive. La calidad rota poco y tiene mucha capacidad.

## Vender en corto es caro, y en la práctica el inversionista se queda con la pierna larga

- Las restricciones y los costos de vender en corto pueden limitar lo que se cobra de un factor a su
  pierna larga (pp. 3, 35).
- Kim y Lee (2019): vender en corto cuesta 0.10% al mes, cerca de 40% del retorno bruto largo-corto
  de 14 factores (p. 35).

> **For claim 1:** Un libro long-only no renuncia a nada que en la práctica fuera barato de cobrar;
> [Blitz, Baltussen & van Vliet (2020)](Blitz_Baltussen_van_Vliet_2020_When_equity_factors_drop_their_shorts.md)
> mide cuánto queda en la pierna larga.

## Fuera de acciones, los factores de estilo también diversifican

- Value, momentum, carry y calidad aparecen en divisas, bonos y commodities; los factores de estilo
  tienen correlaciones bajas y sus eventos de cola no suelen coincidir (pp. 16–21).

> **For claim 2:** Queda lejos del universo del libro; solo apoya en general que los factores
> combinados diversifican.

## What it changes

- Claim 1 gana su primera evidencia y su primer lado en contra en la misma nota: calidad y momentum,
  como índices long-only en EE. UU. 2001–2020, le ganaron al mercado en Sharpe; y los factores
  publicados se encogen, muchos son data-mining, y el momentum pierde mucho por costos.
- La vara del claim 1 queda más precisa: ponderado como se podría operar, en un universo invertible,
  neto de costos y con la definición fijada antes de probar.
- Claim 2 gana un candidato para su porqué —calidad rinde en bajistas, momentum en alcistas—, dicho
  en una línea, sin datos propios: una pista para leer, no evidencia.
- Para el hueco *qué es calidad*: la definición de MSCI, y la lista de Hsu et al. (2019) de qué
  atributos son más confiables.
- Para el hueco *qué es momentum*: la versión académica mira de tres a doce meses atrás (p. 6); la de
  MSCI, 12 y 6 meses ajustados por riesgo (p. 38).
- No resuelve si la combinación le gana a cada factor solo: el paper no prueba calidad más momentum
  juntos.
