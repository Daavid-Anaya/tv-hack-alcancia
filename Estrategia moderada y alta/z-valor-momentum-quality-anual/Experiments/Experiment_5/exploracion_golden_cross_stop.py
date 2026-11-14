# ruff: noqa
"""
Exploración del Experimento 5, sin blueprint: el golden cross como stop loss sobre el libro
`quality_momentum` del Experimento 1 (la regla está fijada en `JOURNAL_5.md` antes de correr).

Cada acción del libro se vende al VWAP del día hábil siguiente al cierre en que su media de 50 días
del cierre ajustado cruza por debajo de la de 200; su peso queda en efectivo hasta el siguiente
rebalanceo semestral. Cada salida es una fecha extra del archivo de pesos: las otras acciones llevan
el peso que ya tenían al VWAP del día de la venta, para que la venta no rebalancee el resto del libro. El
motor invierte (1 − reserva) de lo que suman los pesos de una columna, como muestran sus pesos
diarios; por eso cada peso se divide entre 0.98.

Las medias se calculan con el cierre ajustado de la base de Sharadar, solo leída, desde 2003 para que
la de 200 exista en junio de 2004. Las fechas con precio son las de `Data/Curator/Time_Series/`, que
es lo que el motor lee. `--base=` y `--nombre=` cambian el libro base (por omisión,
`quality_momentum`) y el nombre de las corridas. Con `--solo-armar` escribe los archivos de pesos y no corre el motor.
"""
import pathlib
import sys

import numpy
import pandas
import pyarrow.parquet

RAIZ = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(RAIZ / "Experiments"))
sys.path.insert(0, str(RAIZ / "Data"))
import backtest_engine  # noqa: E402
import curator  # noqa: E402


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
BASE = RAIZ / opcion("base", "Experiments/Experiment_1/Portfolio/quality_momentum.csv")
SERIES = RAIZ / "Data" / "Curator" / "Time_Series"
SHARADAR = pathlib.Path(curator.CARPETA_SHARADAR)
# El benchmark del motor es el índice KN US Equity Core (`Data/escribir_benchmark_kn_core.py`).
BENCHMARK = opcion("benchmark", "KN_CORE")
NOMBRE = opcion("nombre", "quality_momentum_golden_cross")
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

# --- El libro base y los precios -----------------------------------------------------------------
base = pandas.read_csv(BASE).set_index("Ticker")
base.columns = pandas.to_datetime(base.columns)
operaciones = list(base.columns)
tickers = list(base.index[(base > 0).any(axis=1)])
maestro = pandas.read_csv(RAIZ / "Universe" / "Security_Master.csv")
archivo_de = maestro.set_index("main_identifier")["archivo"].dropna()
mercado = pandas.read_csv(SERIES / "MERCADO.csv", parse_dates=["m_date"]).set_index("m_date")
calendario = mercado.index
vwap = {}
cierre_motor = {}
cierre_largo = {}
for ticker in tickers:
    serie = pandas.read_csv(SERIES / f"{ticker}.csv", parse_dates=["m_date"]).set_index("m_date")
    vwap[ticker] = serie["c_vwap_dividend_and_split_adjusted"].astype(float)
    cierre_motor[ticker] = serie["m_close_dividend_and_split_adjusted"].astype(float)
    tabla = pyarrow.parquet.read_table(
        SHARADAR / f"{archivo_de[ticker]}.parquet",
        columns=["m_date", "m_close_dividend_and_split_adjusted"],
    ).to_pandas()
    tabla["m_date"] = pandas.to_datetime(tabla["m_date"])
    tabla = tabla[tabla["m_date"] >= pandas.Timestamp("2003-01-01")].dropna()
    cierre_largo[ticker] = tabla.set_index("m_date")["m_close_dividend_and_split_adjusted"].astype(float)
vwap = pandas.DataFrame(vwap).reindex(calendario)
cierre_motor = pandas.DataFrame(cierre_motor).reindex(calendario)
cierre_largo = pandas.DataFrame(cierre_largo).sort_index()
lleno = cierre_largo.ffill(limit=5)
media_50 = lleno.rolling(50).mean()
media_200 = lleno.rolling(200).mean()
definido = media_50.notna() & media_200.notna()
debajo = (media_50 < media_200) & definido
cruce = (debajo & ~debajo.shift(1, fill_value=False) & definido.shift(1, fill_value=False)).reindex(calendario).fillna(False)
ultimo_dia = {ticker: vwap[ticker].dropna().index[-1] for ticker in tickers}

# --- Las salidas, semestre por semestre ----------------------------------------------------------
extras = {}
salidas = []
saltadas = []
for numero, entrada in enumerate(operaciones):
    siguiente = operaciones[numero + 1] if numero + 1 < len(operaciones) else FIN + pandas.Timedelta(days=1)
    pesos_entrada = base[entrada]
    tenidas = list(pesos_entrada.index[pesos_entrada > 0])
    dias = calendario[(calendario >= entrada) & (calendario < siguiente)]
    eventos = {}
    for ticker in tenidas:
        tocados = cruce[ticker].reindex(dias).fillna(False)
        for dia in tocados.index[tocados.to_numpy()]:
            posicion = calendario.get_loc(dia)
            if posicion + 1 >= len(calendario):
                break
            ejecucion = calendario[posicion + 1]
            if ejecucion >= siguiente or ejecucion > ultimo_dia[ticker]:
                break
            eventos[ticker] = (dia, ejecucion)
            break
    # Una columna en día feriado (el libro de 63 días tiene 2008-09-01) opera el siguiente día hábil.
    dia_de_entrada = calendario[calendario >= entrada][0]
    precio_entrada = {ticker: vwap.at[dia_de_entrada, ticker] for ticker in tenidas}
    vendidas = set()
    efectivo = RESERVA
    for ejecucion in sorted({ejecucion for _, ejecucion in eventos.values()}):
        previo = calendario[calendario.get_loc(ejecucion) - 1]
        valores = {}
        for ticker in tenidas:
            if ticker in vendidas:
                continue
            if ultimo_dia[ticker] < ejecucion:
                # El motor ya la liquidó al dejar de cotizar: su valor está en efectivo.
                ultimo = cierre_motor[ticker].loc[:ultimo_dia[ticker]].dropna().iloc[-1]
                efectivo += (1 - RESERVA) * pesos_entrada[ticker] * ultimo / precio_entrada[ticker]
                vendidas.add(ticker)
                continue
            # Al VWAP del día de la venta: es la única forma de decirle al motor que no toque las
            # demás. No adelanta ninguna decisión: qué acción sale ya se sabía al cierre anterior.
            ultimo = vwap.at[ejecucion, ticker]
            if pandas.isna(ultimo):
                ultimo = cierre_motor[ticker].loc[:previo].dropna().iloc[-1]
            valores[ticker] = (1 - RESERVA) * pesos_entrada[ticker] * ultimo / precio_entrada[ticker]
        salen = [ticker for ticker, (_, fecha) in eventos.items() if fecha == ejecucion and ticker in valores]
        sin_precio = [ticker for ticker in valores if pandas.isna(vwap.at[ejecucion, ticker])]
        if sin_precio or not salen:
            saltadas.append({"ejecucion": ejecucion, "acciones": salen, "sin_precio": sin_precio})
            continue
        valor_total = sum(valores.values()) + efectivo
        columna = pandas.Series(0.0, index=base.index)
        for ticker, valor in valores.items():
            if ticker not in salen:
                columna[ticker] = valor / ((1 - RESERVA) * valor_total)
        if columna.sum() > 1:
            columna = columna / columna.sum()
        extras[ejecucion] = columna
        for ticker in salen:
            dia, _ = eventos[ticker]
            efectivo += valores[ticker]
            vendidas.add(ticker)
            salidas.append(
                {
                    "operacion": entrada,
                    "ticker": ticker,
                    "cruce": dia,
                    "ejecucion": ejecucion,
                    "peso_vendido": valores[ticker] / ((1 - RESERVA) * valor_total),
                }
            )

salidas = pandas.DataFrame(salidas)
libro = pandas.concat([base, pandas.DataFrame(extras)], axis=1)
libro = libro[sorted(libro.columns)]
sumas = libro.sum(axis=0)
assert (libro >= 0).all().all(), "pesos negativos"
assert (sumas <= 1 + 1e-9).all(), "una columna invierte más de 100 %"
print(f"salidas: {len(salidas)} en {salidas['operacion'].nunique()} semestres; fechas extra: {len(extras)}; saltadas: {len(saltadas)}")
print(f"efectivo medio en las fechas extra: {1 - sumas[list(extras)].mean():.3f}")
salidas.to_csv(BACKTEST / f"salidas_{NOMBRE}.csv", index=False)
pandas.DataFrame(saltadas).to_csv(BACKTEST / f"saltadas_{NOMBRE}.csv", index=False)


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

# --- El motor, una corrida a la vez --------------------------------------------------------------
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
        resultado.data["Daily_Weights"].to_parquet(carpeta / "daily_weights.parquet")
    filas.append(fila)
    print("fin", fila, flush=True)
    pandas.DataFrame(filas).to_csv(BACKTEST / f"resumen_{NOMBRE}.csv", index=False)
