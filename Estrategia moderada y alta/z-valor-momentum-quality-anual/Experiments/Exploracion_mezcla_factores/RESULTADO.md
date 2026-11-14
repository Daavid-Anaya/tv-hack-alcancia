# Mezcla de factores: ninguna mezcla fija le gana al HRP original

## Estado

Las 16 corridas del plan (tres mezclas y el control, en cuatro ventanas) pasaron la verificación de
cobertura en el KaxaNuk Backtest Engine 0.67.0, el 2026-11-14. El benchmark del motor fue el
índice KN US Equity Core (`KN_CORE`), por regla del dueño del 2026-11-13; el PLAN.md decía
MERCADO y se cambió antes de correr. El benchmark no cambia ninguna cifra de esta tabla.

**El control reproduce exactamente las cifras publicadas** del Experimento 1 en la ventana completa:
CAGR 11.7778 %, volatilidad 23.2293 %, Sharpe 0.507022, caída máxima −63.9635 %.

## Cifras del motor

| Libro | Ventana | CAGR | Sharpe | Sortino | Caída máxima |
| --- | --- | ---: | ---: | ---: | ---: |
| control (HRP original) | completa | 11.78 % | 0.507 | 0.679 | −63.96 % |
| control (HRP original) | primera mitad | 7.64 % | 0.320 | 0.432 | −63.96 % |
| control (HRP original) | segunda mitad | 15.98 % | 0.708 | 0.942 | −35.64 % |
| control (HRP original) | hasta 2025 | 9.85 % | 0.442 | 0.594 | −63.96 % |
| Quality 70 / Momentum 30 | completa | 10.03 % | 0.454 | 0.614 | −66.81 % |
| Quality 70 / Momentum 30 | primera mitad | 6.59 % | 0.277 | 0.378 | −66.81 % |
| Quality 70 / Momentum 30 | segunda mitad | 13.52 % | 0.665 | 0.894 | −36.93 % |
| Quality 70 / Momentum 30 | hasta 2025 | 8.81 % | 0.406 | 0.549 | −66.81 % |
| Quality 50 / Momentum 50 | completa | 12.02 % | 0.506 | 0.676 | −63.42 % |
| Quality 50 / Momentum 50 | primera mitad | 7.17 % | 0.290 | 0.392 | −63.42 % |
| Quality 50 / Momentum 50 | segunda mitad | 16.99 % | 0.745 | 0.986 | −37.58 % |
| Quality 50 / Momentum 50 | hasta 2025 | 9.93 % | 0.433 | 0.581 | −63.42 % |
| Quality 30 / Momentum 70 | completa | 11.63 % | 0.476 | 0.634 | −63.63 % |
| Quality 30 / Momentum 70 | primera mitad | 7.11 % | 0.282 | 0.378 | −63.63 % |
| Quality 30 / Momentum 70 | segunda mitad | 16.25 % | 0.688 | 0.913 | −40.72 % |
| Quality 30 / Momentum 70 | hasta 2025 | 9.68 % | 0.412 | 0.551 | −63.63 % |

## Lectura, como curva

- **La curva tiene su punto alto en 50/50, y ahí apenas empata con el control** en la ventana
  completa (0.506 contra 0.507). Cargar el libro hacia Quality (70/30) o hacia Momentum (30/70)
  lo empeora en las cuatro ventanas.
- **Ninguna mezcla le gana al control en la primera mitad ni hasta 2025.** Solo la 50/50 le gana en
  la segunda mitad (0.745 contra 0.708): es una ventana de cuatro, y no se adopta.
- **Ninguna reduce la caída máxima**: todas caen de −63 % a −67 %, como el control.
- Junto con el Experimento 4 (Momentum acotado, falsificado), la lectura es que **cambiar el
  equilibrio entre Quality y Momentum no es la palanca**: el HRP original ya está en el mejor punto
  de esta curva. Lo que sí movió la caída máxima fue cómo se pesa el libro (máxima diversificación)
  y salir a tiempo (los stops del Experimento 5).

## Lo que no se debe concluir

- Las mezclas cambian dos cosas a la vez frente al control: la escala de los bloques (estandarizados
  por fecha) y sus pesos (fijos en lugar de HRP). La diferencia no se atribuye a una sola.
- Los datos ya se habían visto; esto es exploración, no evidencia. Los precios de 2026 de MU y WDC
  siguen sin verificar.

## Conteo

Tres variantes nuevas y un control, en cuatro ventanas: 16 corridas, ninguna excluida. Un intento
anterior del control se interrumpió antes de simular (el cliente de la licencia no admitía el proxy
de otra sesión) y no produjo cifras.

## Archivos

- PLAN.md: regla y alcance fijados antes de ejecutar.
- explorar.py: preparación, verificaciones y ejecución secuencial. Al terminar, el candado
  `motor.lock` no se podía borrar en Windows porque seguía abierto; se corrigió y se borró a mano.
  No afectó ninguna corrida.
- Diagnosticos/, Portfolio/ y Backtest/: panel, selecciones, pesos y resultados, ignorados por git;
  `Backtest/resumen.csv` tiene la tabla de arriba.
