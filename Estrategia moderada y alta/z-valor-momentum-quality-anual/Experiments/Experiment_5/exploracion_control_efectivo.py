# ruff: noqa
"""
El contraste del Experimento 5: `quality_momentum` sin stop, con una parte fija de cada rebalanceo en
efectivo, la que iguala el efectivo promedio del libro con el golden cross como stop. Si el libro con
stop gana en Sharpe solo por tener efectivo (menos volatilidad, y el interés del efectivo que el
Sharpe con tasa 0 cuenta como rendimiento), este libro gana lo mismo; lo que el stop gane de más es
del momento en que vende.

`sys.argv[2]` es la parte invertida de cada columna (por ejemplo 0.86). Mismos costos, fechas,
ventanas y benchmark que el libro con stop. `--base=` y `--nombre=` como en el script del stop;
con 1.0 corre el libro base tal cual.
"""
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
INVERTIDO = float(sys.argv[2])
sys.path.insert(0, str(RAIZ / "Experiments"))
import backtest_engine  # noqa: E402


def opcion(nombre: str, omision: str) -> str:
    """Una opción `--nombre=valor` de la línea de comandos, o su valor por omisión."""
    prefijo = f"--{nombre}="
    valores = [argumento.split("=", 1)[1] for argumento in sys.argv if argumento.startswith(prefijo)]

    return valores[0] if valores else omision


CARPETA = RAIZ / "Experiments" / "Experiment_5"
PORTFOLIO = CARPETA / "Portfolio"
BACKTEST = CARPETA / "Backtest"
BASE = RAIZ / opcion("base", "Experiments/Experiment_1/Portfolio/quality_momentum.csv")
# El benchmark del motor es el índice KN US Equity Core (`Data/escribir_benchmark_kn_core.py`).
BENCHMARK = opcion("benchmark", "KN_CORE")
NOMBRE = opcion("nombre", "quality_momentum_efectivo_fijo")
COSTOS = {
    "cash_reserve_percentage": 0.02,
    "commission_model": "per_share",
    "commission_cents": 0.005,
    "slippage_model": "basis_points",
    "slippage_basis_points": 5.0,
}
INICIO = pandas.Timestamp("2004-06-01")
CORTE = pandas.Timestamp("2015-06-01")
FIN = pandas.Timestamp("2026-08-14")
VENTANAS = {
    "completa": (INICIO, FIN),
    "mitad_1": (INICIO, CORTE),
    "mitad_2": (CORTE, FIN),
    "hasta_2025": (INICIO, pandas.Timestamp("2025-12-31")),
}
METRICAS = {
    "CAGR": "Annualized Return (CAGR)",
    "volatilidad": "Annualized Volatility",
    "Sharpe": "Portfolio Sharpe Ratio",
    "Sortino": "Portfolio Sortino Ratio",
    "caida_maxima": "Max Drawdown",
    "valor_final": "End Balance",
}
base = pandas.read_csv(BASE).set_index("Ticker")
fechas = pandas.to_datetime(base.columns)
filas = []
for ventana, (desde, hasta) in VENTANAS.items():
    nombre = NOMBRE if ventana == "completa" else f"{NOMBRE}_{ventana}"
    if ventana == "mitad_1":
        columnas = [columna for columna, fecha in zip(base.columns, fechas) if fecha < CORTE]
    elif ventana == "mitad_2":
        columnas = [columna for columna, fecha in zip(base.columns, fechas) if fecha >= CORTE]
    else:
        columnas = [columna for columna, fecha in zip(base.columns, fechas) if fecha <= hasta]
    pesos = base[columnas] * INVERTIDO
    pesos = pesos.loc[(pesos > 0).any(axis=1)]
    pesos.to_csv(PORTFOLIO / f"{nombre}.csv", float_format="%.12f")
    carpeta = BACKTEST / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    limites = (desde.date(), hasta.date())
    configuracion = backtest_engine.configuracion_del_motor(nombre, PORTFOLIO, carpeta, limites, COSTOS, BENCHMARK)
    print("inicio", ventana, flush=True)
    resultado = backtest_engine.correr_motor(configuracion, PORTFOLIO, RAIZ / "Config" / ".env")
    verificacion = backtest_engine.verificar_corrida(resultado, limites, BENCHMARK)
    fila = {"ventana": ventana, "invertido": INVERTIDO, "valida": verificacion["valida"], "razon": verificacion.get("razon")}
    if verificacion["valida"]:
        estadisticas = resultado.data["portfolio_stats"]
        fila.update({columna: estadisticas[clave] for columna, clave in METRICAS.items()})
        fila["efectivo_medio"] = float(resultado.data["Daily_Weights"]["CASH_RESERVE"].mean())
    filas.append(fila)
    print("fin", fila, flush=True)
    pandas.DataFrame(filas).to_csv(BACKTEST / f"resumen_{NOMBRE}.csv", index=False)
