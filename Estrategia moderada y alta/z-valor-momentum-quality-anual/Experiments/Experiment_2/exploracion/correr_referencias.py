# ruff: noqa
"""
SPY, MTUM y QUAL como libros de un solo activo en el motor, con los costos del experimento y en
sus fechas de operación. No vuelve a correr ningún libro del Experimento 2: a esos solo se les lee el
valor diario que el motor ya escribió.
"""
import datetime
import glob
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(RAIZ / "Experiments"))
import backtest_engine  # noqa: E402

EXPERIMENTO = RAIZ / "Experiments" / "Experiment_2"
CARPETA_PESOS = EXPERIMENTO / "Portfolio" / "referencias"
CARPETA_SALIDA = EXPERIMENTO / "Backtest" / "referencias"
COSTOS = {
    "cash_reserve_percentage": 0.02,
    "commission_model": "per_share",
    "commission_cents": 0.005,
    "slippage_model": "basis_points",
    "slippage_basis_points": 5.0,
}
INICIO = datetime.date(2004, 6, 1)
CORTE = datetime.date(2015, 6, 1)
DESDE_ETF = datetime.date(2013, 12, 2)
FIN = datetime.date(2026, 8, 14)
SIN_2026 = datetime.date(2025, 12, 31)
CORRIDAS = {
    "spy": ("SPY", INICIO, FIN),
    "spy_mitad_1": ("SPY", INICIO, CORTE),
    "spy_mitad_2": ("SPY", CORTE, FIN),
    "spy_hasta_2025": ("SPY", INICIO, SIN_2026),
    "spy_mitad_2_hasta_2025": ("SPY", CORTE, SIN_2026),
    "spy_desde_2013": ("SPY", DESDE_ETF, FIN),
    "spy_desde_2013_hasta_2025": ("SPY", DESDE_ETF, SIN_2026),
    "mtum_desde_2013": ("MTUM", DESDE_ETF, FIN),
    "mtum_desde_2013_hasta_2025": ("MTUM", DESDE_ETF, SIN_2026),
    "qual_desde_2013": ("QUAL", DESDE_ETF, FIN),
    "qual_desde_2013_hasta_2025": ("QUAL", DESDE_ETF, SIN_2026),
}

fechas = pandas.read_csv(EXPERIMENTO / "Portfolio" / "control.csv", index_col=0).columns
assert len(fechas) == 45, len(fechas)
CARPETA_PESOS.mkdir(parents=True, exist_ok=True)

filas = {}
for nombre, (simbolo, inicio, fin) in CORRIDAS.items():
    # La operación del día de inicio entra; la del día de fin no, como en los archivos por mitad.
    en_ventana = [
        fecha
        for fecha in fechas
        if inicio <= pandas.Timestamp(fecha).date() and (pandas.Timestamp(fecha).date() < fin or fin == FIN)
    ]
    if fin == CORTE:
        en_ventana = [fecha for fecha in en_ventana if pandas.Timestamp(fecha).date() < CORTE]
    pesos = pandas.DataFrame([[1.0] * len(en_ventana)], index=pandas.Index([simbolo], name="Ticker"), columns=en_ventana)
    pesos.to_csv(CARPETA_PESOS / f"{nombre}.csv")
    salida = CARPETA_SALIDA / nombre
    salida.mkdir(parents=True, exist_ok=True)
    configuracion = backtest_engine.configuracion_del_motor(nombre, CARPETA_PESOS, salida, (inicio, fin), COSTOS, "MERCADO")
    resultado = backtest_engine.correr_motor(configuracion, CARPETA_PESOS, RAIZ / "Config" / ".env")
    verificacion = backtest_engine.verificar_corrida(resultado, (inicio, fin), "MERCADO")
    estadisticas = resultado.data["portfolio_stats"] if resultado.success else {}
    filas[nombre] = {
        "valida": verificacion["valida"],
        "operaciones": len(en_ventana),
        "dias": verificacion.get("dias_valuados"),
        "cagr": estadisticas.get("Annualized Return (CAGR)"),
        "volatilidad": estadisticas.get("Annualized Volatility"),
        "sharpe": estadisticas.get("Portfolio Sharpe Ratio"),
        "caida_maxima": estadisticas.get("Max Drawdown"),
    }
    print(nombre, filas[nombre]["valida"], len(en_ventana), "operaciones")

tabla = pandas.DataFrame(filas).T
pandas.set_option("display.width", 220)
print(tabla.to_string())
tabla.to_csv(CARPETA_SALIDA / "resumen_referencias.csv")
