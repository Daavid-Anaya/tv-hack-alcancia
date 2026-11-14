# Brainstorming — Experiment 1

> **Forward-looking. Ideas, plans and what to try next** — the thinking done *before* a change,
> whether by hand or with the AI. Newest entries at the bottom.
>
> This is not the record of what happened; that is [`JOURNAL_1.md`](JOURNAL_1.md), which is
> append-only and dated. Nor is it the hypothesis — once an idea here is committed to, it is written
> into [`BLUEPRINT_1.md`](BLUEPRINT_1.md) and fixed.
>
> Keeping the two apart is what stops planning being mistaken for history.

**Entry format:**

```
## YYYY-MM-DD — short topic

- Idea / question:
- What we tried / considered:
- Outcome / decision:
- Open threads:
```

---

## 2026-10-07 — elegir el benchmark

- **Idea / question.** Hay dos preguntas.
  - ¿Contra qué se mide el libro de Quality + Momentum?
  - ¿Qué libro es la vara de los experimentos que vengan?
- **What we tried / considered.** Cuatro candidatas.
  - **El libro de mercado en el motor.** Pondera por capitalización el universo elegible de cada
    fecha. Comparte universo, fechas, costos y motor con el libro, así que la diferencia es la regla.
  - **SPY con dividendos.** Es lo que un inversionista podría comprar de verdad. Pero no está en la
    base descargada, cubre otro universo y no paga los costos del motor.
  - **Los índices MSCI USA Quality y Momentum** que usa Bartram et al. (2021). No están en la base, y
    son índices de factores, no el mercado.
  - **El universo elegible en peso igual.** Tiene la misma forma de ponderar que el libro, pero no es
    «el mercado» del claim 1.
- **Outcome / decision.** Los dos primeros.
  - **El principal es el libro de mercado.** Lo decide una propiedad: es transparente, porque solo
    cambia la regla.
  - **SPY con dividendos es la referencia externa.** Se baja cuando haya visto bueno.
  - **La vara de los experimentos posteriores** es el propio libro del Experimento 1: top 20 en
    peso igual, variante anual MSCI.
  - **El peso igual no es benchmark, pero entra como control** del claim 1, en dos versiones que
    pidió el dueño el 2026-10-12:
    - `mercado_igual`, todo el universo elegible a peso igual;
    - `poblacion_igual`, solo las acciones con puntaje a peso igual.

    Separan lo que gana pesar por igual, lo que gana el filtro de los cinco descriptores y lo que
    gana la señal.
- **Open threads.** Descargar SPY. Queda registrado en `JOURNAL_1.md` el mismo día.
