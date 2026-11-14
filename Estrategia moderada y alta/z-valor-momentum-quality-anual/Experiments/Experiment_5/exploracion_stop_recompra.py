# ruff: noqa
"""
Exploración del Experimento 5, sin blueprint: un stop de caída con recompra (la regla está fijada en
`JOURNAL_5.md` antes de correr). Si al cierre una acción vale `--umbral` (20 % por omisión) menos
que su precio de compra, se vende al VWAP del día hábil siguiente; `--espera` días hábiles después
(63 por omisión, el veto de la regla de golden flow) se recompra al VWAP de ese día con el mismo
dinero, si el siguiente rebalanceo no llegó antes. Desde la recompra, la caída se cuenta desde el
nuevo precio.

Cada venta y cada recompra es una fecha extra del archivo de pesos. Las demás acciones llevan su
peso al VWAP de ese día, para que el motor no las toque; el motor invierte (1 − reserva) de lo que
suman los pesos, así que cada peso se divide entre 0.98. Las fechas y los precios son los de
`Data/Curator/Time_Series/`, que es lo que el motor lee; el benchmark es `KN_CORE`.
`--base=`, `--nombre=` y `--solo-armar` como en `exploracion_golden_cross_stop.py`.
"""
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(RAIZ / "Experiments"))
import backtest_engine  # noqa: E402


def opcion(nombre: str, omision: str) -> str:
    """Una opción `--nombre=valor` de la línea de comandos, o su valor por omisión."""
    prefijo = f"--{nombre}="
    valores = [argumento.split("=", 1)[1] for argumento in sys.argv if argumento.startswith(prefijo)]

    return valores[0] if valores else omision


SOLO_ARMAR = "--solo-armar" in sys.argv
CARPETA = RAIZ / "Experiments" / "Experiment_5"
PORTFOLIO = CARPETA / "Portfolio"
BACKTEST = CARPETA / "Backtest"
PORTFOLIO.mkdir(parents=True, exist_ok=True)
BACKTEST.mkdir(parents=True, exist_ok=True)
SERIES = RAIZ / "Data" / "Curator" / "Time_Series"
BASE = RAIZ / opcion("base", "Experiments/Experiment_1/Portfolio/quality_momentum.csv")
NOMBRE = opcion("nombre", "quality_momentum_stop_20_recompra_63")
UMBRAL = float(opcion("umbral", "0.20"))
ESPERA = int(opcion("espera", "63"))
BENCHMARK = opcion("benchmark", "KN_CORE")
RESERVA = 0.02
COSTOS = {
    "cash_reserve_percentage": RESERVA,
    "commission_model": "per_share",
    "commission_cents": 0.005,
    "slippage_model": "basis_points",
    "slippage_basis_points": 5.0,
}
INICIO = pandas.Timestamp("2004-06-01")
CORTE = pandas.Timestamp("2015-06-01")
FIN = pandas.Timestamp("2026-08-14")
HASTA_2025 = pandas.Timestamp("2025-12-31")
VENTANAS = {
    "completa": (INICIO, FIN),
    "mitad_1": (INICIO, CORTE),
    "mitad_2": (CORTE, FIN),
    "hasta_2025": (INICIO, HASTA_2025),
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
base.columns = pandas.to_datetime(base.columns)
operaciones = list(base.columns)
tickers = list(base.index[(base > 0).any(axis=1)])
calendario = pandas.DatetimeIndex(pandas.read_csv(SERIES / f"{BENCHMARK}.csv", parse_dates=["m_date"])["m_date"])
vwap = {}
cierre = {}
for ticker in tickers:
    serie = pandas.read_csv(SERIES / f"{ticker}.csv", parse_dates=["m_date"]).set_index("m_date")
    vwap[ticker] = serie["c_vwap_dividend_and_split_adjusted"].astype(float)
    cierre[ticker] = serie["m_close_dividend_and_split_adjusted"].astype(float)
vwap = pandas.DataFrame(vwap).reindex(calendario)
cierre = pandas.DataFrame(cierre).reindex(calendario)
ultimo_dia = {ticker: vwap[ticker].dropna().index[-1] for ticker in tickers}


def columna_de_pesos(unidades: dict, efectivo: float, dia: pandas.Timestamp) -> pandas.Series:
    """Los pesos que dejan a cada acción con el valor que ya tiene al VWAP del día."""
    valores = {ticker: cantidad * vwap.at[dia, ticker] for ticker, cantidad in unidades.items()}
    total = sum(valores.values()) + efectivo
    columna = pandas.Series(0.0, index=base.index)
    for ticker, valor in valores.items():
        columna[ticker] = valor / ((1 - RESERVA) * total)
    if columna.sum() > 1:
        columna = columna / columna.sum()

    return columna


extras = {}
registro = []
for numero, entrada in enumerate(operaciones):
    siguiente = operaciones[numero + 1] if numero + 1 < len(operaciones) else FIN + pandas.Timedelta(days=1)
    dia_de_entrada = calendario[calendario >= entrada][0]
    pesos_entrada = base[entrada]
    dias = calendario[(calendario >= dia_de_entrada) & (calendario < siguiente)]
    # Unidades: valor de la posición entre su precio, con el libro valiendo 1 al entrar.
    unidades = {
        ticker: (1 - RESERVA) * pesos_entrada[ticker] / vwap.at[dia_de_entrada, ticker]
        for ticker in pesos_entrada.index[pesos_entrada > 0]
    }
    referencia = {ticker: vwap.at[dia_de_entrada, ticker] for ticker in unidades}
    efectivo = RESERVA
    por_vender = set()
    por_comprar = {}
    monto_de = {}
    for posicion, dia in enumerate(dias):
        # Una acción que dejó de cotizar ya la liquidó el motor: su valor está en efectivo.
        for ticker in [ticker for ticker in unidades if ultimo_dia[ticker] < dia]:
            efectivo += unidades.pop(ticker) * cierre[ticker].loc[: ultimo_dia[ticker]].dropna().iloc[-1]
            por_vender.discard(ticker)
        vender = [ticker for ticker in por_vender if ticker in unidades]
        comprar = [ticker for ticker, fecha in por_comprar.items() if fecha == dia and ultimo_dia[ticker] >= dia]
        if vender or comprar:
            con_precio = all(pandas.notna(vwap.at[dia, ticker]) for ticker in [*unidades, *comprar])
            if not con_precio:
                # Sin precio de alguna posición, el motor rechazaría la fecha: se pasa al día siguiente.
                for ticker in comprar:
                    if posicion + 1 < len(dias):
                        por_comprar[ticker] = dias[posicion + 1]
            else:
                for ticker in vender:
                    monto = unidades.pop(ticker) * vwap.at[dia, ticker]
                    efectivo += monto
                    monto_de[ticker] = monto
                    por_vender.discard(ticker)
                    salida = calendario.get_loc(dia) + ESPERA
                    if salida < len(calendario) and calendario[salida] < siguiente:
                        por_comprar[ticker] = calendario[salida]
                    registro.append({"operacion": entrada, "ticker": ticker, "evento": "venta", "fecha": dia})
                for ticker in comprar:
                    monto = min(monto_de[ticker], efectivo)
                    efectivo -= monto
                    unidades[ticker] = monto / vwap.at[dia, ticker]
                    referencia[ticker] = vwap.at[dia, ticker]
                    del por_comprar[ticker]
                    registro.append({"operacion": entrada, "ticker": ticker, "evento": "recompra", "fecha": dia})
                extras[dia] = columna_de_pesos(unidades, efectivo, dia)
        # El disparo, al cierre; el último día del periodo lo resuelve el rebalanceo.
        if posicion + 1 >= len(dias):
            continue
        for ticker, cantidad in unidades.items():
            precio = cierre.at[dia, ticker]
            if pandas.notna(precio) and precio / referencia[ticker] - 1 <= -UMBRAL and ultimo_dia[ticker] > dia:
                por_vender.add(ticker)

registro = pandas.DataFrame(registro)
libro = pandas.concat([base, pandas.DataFrame(extras)], axis=1)
libro = libro[sorted(libro.columns)]
sumas = libro.sum(axis=0)
assert (libro >= 0).all().all(), "pesos negativos"
assert (sumas <= 1 + 1e-9).all(), "una columna invierte más de 100 %"
ventas = int((registro["evento"] == "venta").sum()) if len(registro) else 0
recompras = int((registro["evento"] == "recompra").sum()) if len(registro) else 0
print(f"ventas: {ventas}; recompras: {recompras}; fechas extra: {len(extras)}", flush=True)
registro.to_csv(BACKTEST / f"eventos_{NOMBRE}.csv", index=False)


def escribir(nombre: str, columnas: list) -> None:
    horizontal = libro[columnas].copy()
    horizontal = horizontal.loc[(horizontal > 0).any(axis=1)]
    horizontal.columns = [fecha.strftime("%Y-%m-%d") for fecha in horizontal.columns]
    horizontal.index.name = "Ticker"
    horizontal.to_csv(PORTFOLIO / f"{nombre}.csv", float_format="%.12f")


nombres = {}
for ventana, (desde, hasta) in VENTANAS.items():
    nombre = NOMBRE if ventana == "completa" else f"{NOMBRE}_{ventana}"
    if ventana == "mitad_1":
        columnas = [fecha for fecha in libro.columns if fecha < CORTE]
    elif ventana == "mitad_2":
        columnas = [fecha for fecha in libro.columns if fecha >= CORTE]
    else:
        columnas = [fecha for fecha in libro.columns if fecha <= hasta]
    escribir(nombre, columnas)
    nombres[ventana] = nombre

if SOLO_ARMAR:
    sys.exit(0)
filas = []
for ventana, (desde, hasta) in VENTANAS.items():
    nombre = nombres[ventana]
    carpeta = BACKTEST / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    limites = (desde.date(), hasta.date())
    configuracion = backtest_engine.configuracion_del_motor(nombre, PORTFOLIO, carpeta, limites, COSTOS, BENCHMARK)
    print("inicio", ventana, flush=True)
    resultado = backtest_engine.correr_motor(configuracion, PORTFOLIO, RAIZ / "Config" / ".env")
    verificacion = backtest_engine.verificar_corrida(resultado, limites, BENCHMARK)
    fila = {"ventana": ventana, "valida": verificacion["valida"], "razon": verificacion.get("razon")}
    if verificacion["valida"]:
        estadisticas = resultado.data["portfolio_stats"]
        fila.update({columna: estadisticas[clave] for columna, clave in METRICAS.items()})
        fila["efectivo_medio"] = float(resultado.data["Daily_Weights"]["CASH_RESERVE"].mean())
        resultado.data["Daily_Weights"].to_parquet(carpeta / "daily_weights.parquet")
    filas.append(fila)
    print("fin", fila, flush=True)
    pandas.DataFrame(filas).to_csv(BACKTEST / f"resumen_{NOMBRE}.csv", index=False)
