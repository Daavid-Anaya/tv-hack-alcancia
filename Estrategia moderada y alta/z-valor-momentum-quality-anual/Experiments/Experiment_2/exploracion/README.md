# Exploraciones del Experimento 2

Los scripts con que se corrieron las exploraciones fuera del blueprint (`JOURNAL_2.md`, desde el
2026-10-15). Se guardan **tal como corrieron**, para que cada cifra de `FINDINGS_2.md` tenga su
código; por eso llevan `# ruff: noqa` y no siguen el estilo de la casa. No son parte de la regla
del Experimento 2, que está en `experiment_2.ipynb`. Si una exploración se adopta, se vuelve otro
experimento, con su blueprint y su código en el notebook.

Todos se corren desde la raíz del repositorio, con la raíz como primer argumento.

| Script | Qué hace |
| --- | --- |
| `descargar_referencias.py` | baja de FMP los precios de SPY (y otros símbolos) en el formato del motor; lee la llave de `Config/.env` sin imprimirla |
| `correr_referencias.py` | SPY, MTUM y QUAL como libros de un solo activo en el motor |
| `exploracion_raiz_20_1.py` | raíz del volumen entre 1 % y 20 % por acción; `--solo-pesos` mide sin correr el motor |
| `exploracion_log.py` | logaritmo del volumen en dólares |
| `exploracion_log_unidad.py` | logaritmo del volumen en `miles` o `millones` (segundo argumento) |
| `exploracion_tope_20.py` | volumen proporcional con tope de 20 % |
| `exploracion_tope_20_piso_1.py` | volumen proporcional entre 1 % y 20 %, rebalanceado cada semestre; con `--desde-2013`, este libro y el de 63 días corren solo en la ventana de MTUM y QUAL |
| `exploracion_tope_20_piso_1_63d.py` | la misma regla con los pesos recalculados 63 días de bolsa después de cada operación semestral, con `c_daily_traded_value_sma_63d` de esa fecha y sin cambiar las acciones |
| `exploracion_escalonado_20.py` | escalonados con máximo de 20 %, `grupos` o `lugar` (segundo argumento) |
| `comparar_etf_desde_2013.py` | los libros pesados por volumen frente a MTUM, QUAL y SPY de 2013-12-02 a 2026-08-14: valor de 1 USD, 2026 y periodos ganados, del valor diario del motor |
| `tracking_error_etf.py` | tracking error, exceso medio e IR de los libros contra MTUM, QUAL y un compuesto 50/50, del valor diario del motor (derivados) |
| `influencia_quality_momentum.py` | por rebalanceo, el peso HRP de Quality y de Momentum en el puntaje, cuánto de la dispersión y del puntaje de las 20 elegidas viene de cada uno, y la coincidencia con el top 20 de cada factor; no corre el motor |
| `factor_ganador_por_semestre.py` | por semestre, el rendimiento de `quality_momentum`, `quality_solo` y `momentum_solo`, qué factor ganó y si el que llevó la selección acertó; derivado del valor diario del motor |
| `macro_y_factor_ganador.py` | baja de FRED (sin llave) el desempleo y las tasas del Tesoro a `Data/Macro/` y mide seis indicadores contra el factor que gana el semestre siguiente; `--sin-bajar` usa lo ya bajado |
| `comparar_con_kn_core.py` | los libros ya corridos frente al índice KN US Equity Core (`Data/Curator/Benchmarks/`), sin correr el motor: CAGR, Sharpe, Sortino, caída, tracking error, IR y beta, derivados del valor diario |
| `metodos_lab_por_semestre.py` | los 13 métodos del Lab, el control, `mercado` y KN US Equity Core semestre por semestre, sin correr el motor: rendimiento y Sortino de cada semestre (derivados) junto al CAGR, Sharpe, Sortino y caída del motor |
| `exploracion_metodos_lab.py` | los métodos de asignación del KaxaNuk Lab sobre las mismas 20 acciones; `--metodos=a,b` elige cuáles y `--solo-completa` corre una sola ventana |
| `compilar.py` | junta CAGR, Sharpe, Sortino, caída y exceso de todas las corridas en `Backtest/resumen_completo.xlsx` |

**No los corras al mismo tiempo:** cada uno vuelve a escribir los precios de
`Data/Curator/Time_Series/`, y una corrida que los lee mientras se escriben no es confiable.

Los reportes que se hicieron con estos resultados están en `../Reportes/`, exportados de Claude Docs
sin sus gráficas.
