# Quality solo y Momentum solo, pesados por volumen y por máxima diversificación

Fijado el 2026-11-14, antes de correr. Exploración sin blueprint, pedida por el dueño: "agregamos
la experimentación de pesos con solo los factores, es decir Quality y Momentum por separado, con
ellos también aplicamos un allocation de volumen y un allocation de máxima diversificación".

## Regla

- **Selección:** la de los controles del claim 2 del Experimento 1, congelada: las 20 de mayor
  `r_puntaje_quality` (Quality solo) o de mayor `r_puntaje_momentum` (Momentum solo) en cada
  decisión semestral, con `seleccionar_top(…, 20, 0.0)` y la misma reconciliación de precios que
  `Experiments/Experiment_2/exploracion/`.
- **Pesos, dos métodos, sin cambiar nada de su versión sobre quality-momentum:**
  - volumen proporcional entre 1 % y 20 % por acción, reajustado 63 días de bolsa después de cada
    operación semestral (`exploracion_tope_20_piso_1_63d.py`);
  - máxima diversificación del KaxaNuk Portfolio Construction 2.0.0, long-only, con un año de
    rendimientos que termina el día de la decisión (`exploracion_metodos_lab.py`).
- **Después, el stop que el dueño eligió para cada método** (`Experiment_5/exploracion_stop_recompra.py`,
  sin recompra antes del rebalanceo): 20 % sobre máxima diversificación, 25 % sobre volumen.
- Costos: 0.005 USD por acción, 5 pb, 2 % de reserva. Benchmark del motor: `KN_CORE`.
- Ventanas: completa, las dos mitades cortadas en la operación de 2015-06, y hasta 2025-12-31.

## Lo que se compara

Cada libro contra el mismo método sobre quality-momentum (Experimentos 2 y 5) y contra KN Core,
en la misma base derivada que el reporte del 2026-11-14.

## Conteo

4 libros sin stop y 4 con stop, en cuatro ventanas: 8 variantes, 32 corridas. Se suman al conteo
de pruebas de la estrategia (unas 57 antes de esta).
