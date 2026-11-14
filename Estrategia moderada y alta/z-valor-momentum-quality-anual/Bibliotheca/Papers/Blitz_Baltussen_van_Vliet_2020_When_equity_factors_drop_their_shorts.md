---
source: "SSRN, abstract 3493305 — the address printed in the paper's own footer; link not checked"
citation: "Blitz, D., Baltussen, G., & van Vliet, P. (2020). When equity factors drop their shorts. Working paper, version of May 2020 (PDF metadata), SSRN abstract 3493305. Link not checked: SSRN answered 403 to an automated check on 2026-09-23 — to check by hand. The acknowledgments name an editor and a co-editor, so a published version may exist; not identified here."
local_copy: "Sources/Papers/ssrn-3493305.pdf"
read: 2026-09-23, the whole paper (42 pages), tables included
tags: [momentum, quality, long-only, short-selling, factor-investing]
---

# Blitz, Baltussen & van Vliet (2020) — When equity factors drop their shorts

*El paper completo, 42 páginas del PDF, tablas incluidas, desde el extracto. Versión de trabajo de
mayo de 2020.*

## Why it is here

Claim 3 de `OBJECTIVE.md` — *long-only: el libro nunca tiene posiciones cortas* — y claim 2 — *ese
libro rinde más, ajustado por riesgo, que uno de solo calidad y uno de solo momentum, construidos
con las mismas reglas*. Leído entero: José tomó la propuesta de leerlo para esos dos claims.

## Cada factor se parte en pierna larga menos una cobertura neutral y pierna corta más la misma cobertura

- Portafolios 2x3 de Fama-French, de la biblioteca de Kenneth French: value (HML), momentum (WML),
  rentabilidad (RMW) e inversión (CMA), EE. UU., julio de 1963 a diciembre de 2018, más un factor de
  baja volatilidad (VOL) construido igual (p. 5).
- La pierna larga es la parte «alta» del factor menos un portafolio neutral de cobertura —50%
  acciones grandes y 50% pequeñas—; la corta, la parte «baja» en corto más la misma cobertura. Las
  dos suman el factor original (pp. 5–6).
- En la práctica, la beta de un portafolio long-only de factores se cubre con derivados líquidos de
  índices, como futuros del S&P 500 y del Russell 2000 (pp. 3, 6).
- La métrica es el Sharpe; con alfas los resultados son muy parecidos. Sobre 1963–2018, un Sharpe
  mayor que 0.26 es significativo al 5% (p. 6).
- Los autores llaman a rentabilidad (RMW) e inversión (CMA) «los dos nuevos factores de calidad» del
  modelo de cinco factores de Fama y French (p. 14).

> **For claim 3:** La «pierna larga» del paper no es un libro long-only como el nuestro: está cubierta
> contra el mercado. Nuestro libro es mercado más pierna larga, sin cobertura. El paper mide una mitad
> del claim 3 —cuánta prima se pierde al dejar los cortos—, no la otra: qué hace cargar la beta entera.

> **For claim 2:** La calidad del paper es la versión académica de rentabilidad o de inversión. Si la
> nuestra es otra medida, sus números no se trasladan directo.

## La mayor parte del valor de los factores está en la pierna larga

- Las dos piernas tienen prima positiva y de tamaño parecido, pero las cortas son más volátiles
  (p. 6).
- Tabla 1 (p. 22), retorno anual, volatilidad y Sharpe. Piernas largas: momentum 3.6%, 5.9%, 0.61;
  rentabilidad 1.0%, 3.3%, 0.31. Piernas cortas: momentum 4.4%, 9.5%, 0.46; rentabilidad 2.1%,
  4.8%, 0.43. Largo-corto: momentum 8.0%, 14.5%, 0.55; rentabilidad 3.1%, 7.5%, 0.41.
- **Inconsistencia de la fuente:** el texto dice que los Sharpe de las piernas largas van de 0.40 a
  0.61 (p. 6), pero la Tabla 1 da 0.31 para la de rentabilidad (p. 22), y el propio texto usa el
  1.0% de esa tabla (p. 15). Aquí se cita la tabla.
- Rentabilidad y baja volatilidad son los dos factores donde el lado corto parece un poco más fuerte
  (p. 6); la prima de rentabilidad es «bastante pequeña» del lado largo (p. 15).
- Controlando por la otra pierna, el alfa de la pierna larga es positivo —momentum 2.70% anual,
  t = 6.44; rentabilidad 0.51%, t = 2.21— y el de la corta es cero o negativo —momentum −3.07%,
  t = −4.04; rentabilidad −0.70%, t = −2.07— (p. 8; Tabla 3, p. 24).
- Las pruebas de spanning no rechazan que las piernas cortas estén cubiertas por las largas (p. 8).
  En el portafolio de Sharpe máximo, con pesos no negativos, las cinco piernas largas pesan entre
  11.0% y 31.0% —momentum 23.7%, rentabilidad 20.6%— y solo entra una corta, la de alta volatilidad,
  con 2.6% (p. 8; Tabla 3, p. 24).
- Para un inversionista con límites al apalancamiento, las cortas podrían aportar más, porque dan más
  volatilidad y más retorno (p. 8).

> **For claim 3:** En momentum, quitar los cortos no cuesta prima ajustada por riesgo: su pierna larga
> tiene el mayor alfa sobre la corta de los cinco factores. En rentabilidad, la calidad del paper, la
> pierna larga es la más débil de las cinco. Si nuestra calidad se parece a rentabilidad, la mitad de
> calidad es la que el paper deja con menos respaldo en long-only.

## Las piernas largas diversifican mucho mejor que las cortas

- La correlación promedio entre piernas largas es −0.04; entre cortas, 0.31 (p. 7). Momentum y
  rentabilidad tienen las más bajas del lado largo: −0.16 y −0.09 de correlación promedio con las
  otras piernas largas (Tabla 2, p. 23). El paper no da la correlación entre las dos solas.
- Las cinco piernas largas en pesos iguales dan Sharpe 1.10; las cinco cortas, 0.69; los cinco
  largo-corto, 0.86 (pp. 6–7). Con tres factores, el promedio ya sube a 0.8 del lado largo frente a
  0.6 del corto (p. 7).
- Las dos piernas de un mismo factor se parecen: correlación entre 0.59 y 0.85 por factor, y 0.87
  para la combinación (p. 7).

> **For claim 2:** Es el mecanismo que el claim 2 necesita: piernas largas casi sin correlación se
> suman mejor que cada una sola. Pero el paper combina *piernas* —mangas de factores en pesos
> iguales—, no acciones elegidas por las dos características a la vez. Si la regla de combinación es
> un filtro doble o un puntaje compuesto, este resultado no se traslada tal cual; es un argumento para
> la versión de dos mitades.

## El resultado se sostiene en grandes y pequeñas, década por década, con otra cobertura y fuera de EE. UU.

- Las primas son cerca del doble en acciones pequeñas: la combinación de cinco factores tiene Sharpe
  1.08 en pequeñas y 0.53 en grandes. En grandes, piernas largas 0.72 frente a cortas 0.36; en
  pequeñas, 1.13 frente a 0.94 (p. 9; Tabla 4, p. 25).
- Solo con acciones grandes, el portafolio de Sharpe máximo pone 97.5% en piernas largas; los cortos
  aportan algo solo entre las pequeñas, sobre todo micro caps, donde son más caros y difíciles de
  implementar (pp. 9, 12; Tabla 4, p. 25).
- En cada una de las seis décadas, las largas tienen mejor Sharpe que las cortas (p. 9).
- Con otra cobertura o con factores ponderados por capitalización, los Sharpe bajan, pero la
  conclusión no cambia (pp. 10–11).
- Por regiones, de julio de 1990 a diciembre de 2018, la conclusión se repite salvo en Japón; en la
  muestra global, largas 1.19 frente a cortas 0.66 (p. 13).
- La preferencia del momentum por acciones grandes o pequeñas cambia mucho en el tiempo (p. 11).

> **For claim 3:** En un universo de grandes capitalizaciones de EE. UU. las primas son cerca de la
> mitad, pero también es donde los cortos casi no aportan: ahí dejarlos cuesta menos.

## Las pérdidas extremas del momentum vienen del lado corto

- La pierna corta de momentum es la más volátil, consistente con Barroso y Santa-Clara (2015) y
  Daniel y Moskowitz (2016): los crashes del momentum vienen de los cortos (pp. 2, 6).
- Las piernas cortas tienen caídas acumuladas más profundas, a menudo del doble; en 2009 las pérdidas
  de los cortos (arriesgadas, no rentables, perdedoras) fueron hasta tres veces las de los largos
  (estables, rentables, ganadoras) (p. 12).
- Los cortos tienen asimetría más negativa, más curtosis y más semidesviación (2.4% frente a 1.3%);
  las betas a la baja difieren poco (pp. 12–13).

> **For claim 3:** Es la fuente de riesgo que el claim 3 esquiva, y coincide con lo que Paleologo
> (2021), capítulo 5, dice en la biblioteca del investigador; ese capítulo aún no tiene nota aquí. Pero
> el paper mide piernas cubiertas: cómo se porta un libro long-only con toda su beta en esos
> episodios sigue sin medirse.

## Los costos refuerzan la conclusión, y el momentum es el que más rota

- Novy-Marx y Velikov (2016): momentum cuesta 48.4 pb al mes; value, 5.45 pb, y size, 5.66 pb
  (p. 16). Frazzini, Israel y Moskowitz (2018) estiman 10 pb en grandes y 20 pb en pequeñas por
  operación (p. 16).
- La mayoría de los factores mantiene las acciones más de un año; momentum es la excepción (p. 16).
- Vender en corto cuesta más de 25 pb al año aun en acciones grandes fáciles de pedir prestadas, y
  las de las piernas cortas son más caras y escasas; las fricciones se comen cerca de 40% de la
  ganancia bruta del lado corto en 14 anomalías (Kim y Lee, 2019) (pp. 16–17).
- Solo la pierna larga da cerca de la mitad del retorno bruto del largo-corto; para igualarlo hay que
  apalancar alrededor del doble (pp. 4, 17).

> **For claim 3:** Long-only evita el costo de pedir prestado, no el de rotar: el momentum sigue
> siendo el factor más caro de operar. Los resultados se aceptan netos, y es ahí donde los costos
> pesan más.

## Lo que el paper no generaliza

- Se limita a los factores académicos canónicos y a los q-factors; no examina portafolios optimizados
  acción por acción con restricciones de factores o de riesgo (pp. 4, 18).
- No implica ignorar los factores en acciones grandes: dan primas atractivas y sus piernas largas
  suman valor (p. 18).

> **For claim 2:** Nuestra regla elige acciones, no mezcla índices de factores: es justo el caso que
> el paper no examina.

## What it changes

- Claim 3: la premisa —quitar los cortos no cuesta prima ajustada por riesgo— ya tiene una nota:
  vale para momentum y, más débil, para rentabilidad, en EE. UU. 1963–2018. El claim sigue
  **untested as a source of return** para nuestro libro, porque el paper mide piernas cubiertas y el
  nuestro carga la beta entera.
- Claim 2: el paper da un mecanismo —las piernas largas casi no se correlacionan— y un resultado para
  combinar mangas de factores. No lo da para acciones elegidas por las dos características a la vez;
  la regla de combinación que se elija decide cuánto aplica.
- La calidad del paper (rentabilidad) es la pierna larga más débil de las cinco. Si la calidad se
  define como rentabilidad, esa mitad del libro es la que menos respaldo tiene en long-only.
- Momentum en long-only conserva la mayor parte de su valor ajustado por riesgo y esquiva la fuente
  de sus crashes, pero es el factor con más costo de rotación.
- En grandes capitalizaciones las primas son cerca de la mitad que en pequeñas: el universo del paso
  2 cambia lo que el libro puede esperar.
- No resuelve si el libro le gana al mercado sin cobertura (claim 1), ni el porqué de la
  combinación.
