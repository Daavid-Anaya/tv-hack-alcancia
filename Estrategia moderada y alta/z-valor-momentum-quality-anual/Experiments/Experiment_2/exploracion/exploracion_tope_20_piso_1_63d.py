# ruff: noqa
"""
Exploración fuera del blueprint del Experimento 2: volumen proporcional entre 1 % y 20 % por acción, con
las acciones elegidas cada semestre y los pesos recalculados 63 días de bolsa después de cada
operación semestral, con el volumen de 63 días de esa fecha. Las acciones no cambian entre semestres. Repite la selección y la reconciliación de experiment_2.ipynb con el mismo
código, y corre el motor en las cinco ventanas del blueprint. Con `--solo-pesos` no corre el motor.
"""
import datetime
import math
import pathlib
import sys

import numpy
import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
SOLO_PESOS = "--solo-pesos" in sys.argv
# Con --desde-2013 corre solo la ventana del reporte de MTUM y QUAL, que empieza cuando ya existe QUAL.
DESDE_2013 = "--desde-2013" in sys.argv
sys.path.insert(0, str(RAIZ / "Experiments"))
sys.path.insert(0, str(RAIZ / "Data"))
import backtest_engine  # noqa: E402
import curator  # noqa: E402
import portfolio_construction  # noqa: E402
import securities_panel  # noqa: E402

EXPERIMENTO = RAIZ / "Experiments" / "Experiment_2"
CARPETA_PESOS = EXPERIMENTO / "Portfolio" / "exploracion"
CARPETA_SALIDA = EXPERIMENTO / "Backtest" / "exploracion"
NOMBRE = "volumen_tope_20_piso_1_63d"
DIAS_INTERMEDIOS = 63
TOPE = 0.20
PISO = 0.01
TOLERANCIA = 1e-12
COSTOS = {
    "cash_reserve_percentage": 0.02,
    "commission_model": "per_share",
    "commission_cents": 0.005,
    "slippage_model": "basis_points",
    "slippage_basis_points": 5.0,
}


def con_limites(pesos: pandas.Series) -> pandas.Series:
    """Los pesos de una fecha entre PISO y TOPE: fija en el límite a las que lo pasan y reparte el
    resto entre las demás en proporción a su peso, hasta que ninguna se sale."""
    if TOPE * len(pesos) < 1 - TOLERANCIA or PISO * len(pesos) > 1 + TOLERANCIA:
        raise ValueError(f"{len(pesos)} acciones no caben entre {PISO} y {TOPE}")
    fuera = (pesos > TOPE + TOLERANCIA) | (pesos < PISO - TOLERANCIA)
    if not fuera.any():
        return pesos
    en_tope = pesos >= TOPE - TOLERANCIA
    en_piso = pesos <= PISO + TOLERANCIA
    fijados = pandas.concat(
        [pandas.Series(TOPE, index=pesos.index[en_tope]), pandas.Series(PISO, index=pesos.index[en_piso])]
    )
    libres = pesos[~en_tope & ~en_piso]
    repartidos = libres / libres.sum() * (1.0 - fijados.sum())
    return con_limites(pandas.concat([fijados, repartidos]).reindex(pesos.index))


puntajes = securities_panel.cargar_panel("puntajes", ["r_puntaje_quality_momentum", "volumen_63d"])
maestro = pandas.read_csv(RAIZ / "Universe" / "Security_Master.csv")
elegidas = portfolio_construction.seleccionar_top(puntajes, "r_puntaje_quality_momentum", 20, 0.0)
seleccion = elegidas.merge(
    puntajes[["fecha", "main_identifier", "volumen_63d"]], on=["fecha", "main_identifier"], how="left"
)
REBALANCE_DATES = pandas.DatetimeIndex(sorted(seleccion["fecha"].unique()))
identificadores = sorted(seleccion["main_identifier"].unique())
archivo_de = maestro.set_index("main_identifier")["archivo"].dropna()
archivos = {i: archivo_de[i] for i in identificadores if i in archivo_de}
fechas_por_identificador = backtest_engine.escribir_datos_de_mercado(
    archivos, curator.CARPETA_SHARADAR, REBALANCE_DATES[0] - pandas.Timedelta(10, unit="D")
)
fin_de_precios = max(pandas.Timestamp(dias[-1]) for dias in fechas_por_identificador.values())
control = portfolio_construction.pesos_iguales(seleccion)
reconciliado = backtest_engine.reconciliar(control, fechas_por_identificador, 5)
conservadas = reconciliado["limpio"][["fecha", "main_identifier"]]
seleccion_limpia = seleccion.merge(conservadas, on=["fecha", "main_identifier"], how="inner")

raiz = portfolio_construction.pesos_proporcionales(seleccion_limpia, "volumen_63d", 1.0, None)
libro = raiz.assign(peso=raiz.groupby("fecha")["peso"].transform(con_limites))
libro = libro.assign(operacion=portfolio_construction.fecha_de_operacion(libro["fecha"]))
sumas = libro.groupby("fecha")["peso"].sum()
assert ((sumas - 1).abs() < 1e-9).all() and libro["peso"].between(PISO - 1e-9, TOPE + 1e-9).all()

antes = raiz.groupby("fecha")["peso"]
print("fechas con alguna acción arriba de 20 % antes del límite:", int((antes.max() > TOPE).sum()), "de", raiz["fecha"].nunique())
print("fechas con alguna acción debajo de 1 % antes del límite:", int((antes.min() < PISO).sum()))
print("acciones-fecha en el tope:", int((libro["peso"] > TOPE - 1e-9).sum()), "· en el piso:", int((libro["peso"] < PISO + 1e-9).sum()), "de", len(libro))
ancho = libro.pivot_table(index="fecha", columns="main_identifier", values="peso").fillna(0.0)
efectivas = 1.0 / (ancho**2).sum(axis=1)
print("peso máximo, mediana:", round(ancho.max(axis=1).median(), 4), "· acciones efectivas, mediana:", round(efectivas.median(), 2), "· mínimo:", round(efectivas.min(), 2))
print("rotación de objetivo a objetivo:", round((0.5 * ancho.diff().abs().sum(axis=1).iloc[1:]).mean(), 3))

# --- Reajuste de pesos a los 63 días de bolsa, sin cambiar las acciones del semestre ---
calendario = pandas.to_datetime(pandas.read_csv(RAIZ / "Data" / "Curator" / "Time_Series" / "MERCADO.csv", usecols=["m_date"])["m_date"]).sort_values().reset_index(drop=True)
volumenes = {}
for ident in libro["main_identifier"].unique():
    if ident in archivos:
        serie = pandas.read_parquet(pathlib.Path(curator.CARPETA_SHARADAR) / f"{archivos[ident]}.parquet", columns=["m_date", "c_daily_traded_value_sma_63d"])
        serie["m_date"] = pandas.to_datetime(serie["m_date"])
        volumenes[ident] = serie.dropna().set_index("m_date")["c_daily_traded_value_sma_63d"].sort_index()
operaciones = sorted(libro["operacion"].unique())
intermedios = []
sin_dato = 0
for k, op in enumerate(operaciones):
    siguiente = operaciones[k + 1] if k + 1 < len(operaciones) else fin_de_precios
    pos = int(calendario.searchsorted(op))
    if pos + DIAS_INTERMEDIOS >= len(calendario):
        continue
    decision = calendario[pos + DIAS_INTERMEDIOS]
    op_int = portfolio_construction.fecha_de_operacion(pandas.Series([decision])).iloc[0]
    if op_int >= siguiente:
        continue
    vols = {}
    for nombre in libro.loc[libro["operacion"] == op, "main_identifier"]:
        dias = fechas_por_identificador.get(nombre)
        con_precio = dias is not None and ((dias >= numpy.datetime64(op_int.date())) & (dias <= numpy.datetime64((op_int + pandas.Timedelta(days=5)).date()))).any()
        hasta = volumenes.get(nombre, pandas.Series(dtype=float)).loc[:decision]
        if con_precio and len(hasta) and hasta.index[-1] >= decision - pandas.Timedelta(days=10) and hasta.iloc[-1] > 0:
            vols[nombre] = float(hasta.iloc[-1])
        else:
            sin_dato += 1
    serie_vol = pandas.Series(vols)
    pesos_int = con_limites(serie_vol / serie_vol.sum())
    intermedios.append(pandas.DataFrame({"fecha": decision, "main_identifier": pesos_int.index, "peso": pesos_int.to_numpy(), "operacion": op_int}))
intermedios = pandas.concat(intermedios, ignore_index=True)
assert intermedios["peso"].between(PISO - 1e-9, TOPE + 1e-9).all()
print("reajustes intermedios:", intermedios["operacion"].nunique(), "· posiciones sin precio o sin volumen en el reajuste (salen):", sin_dato)
libro = pandas.concat([libro, intermedios], ignore_index=True).sort_values(["operacion", "main_identifier"]).reset_index(drop=True)
ancho_t = libro.pivot_table(index="operacion", columns="main_identifier", values="peso").fillna(0.0)
print("operaciones en total:", len(ancho_t), "· rotación de objetivo a objetivo, media:", round((0.5 * ancho_t.diff().abs().sum(axis=1).iloc[1:]).mean(), 3))

if SOLO_PESOS:
    sys.exit(0)

CORTE = portfolio_construction.fecha_de_operacion(pandas.Series([REBALANCE_DATES[22]])).iloc[0]
SIN_2026 = pandas.Timestamp(datetime.date(2025, 12, 31))
inicio = portfolio_construction.fecha_de_operacion(pandas.Series([REBALANCE_DATES[0]])).iloc[0].date()
fin = fin_de_precios.date()
operacion = libro["operacion"]
VENTANAS = {
    "": (libro, (inicio, fin)),
    "_mitad_1": (libro[operacion < CORTE], (inicio, CORTE.date())),
    "_mitad_2": (libro[operacion >= CORTE], (CORTE.date(), fin)),
    "_hasta_2025": (libro[operacion <= SIN_2026], (inicio, SIN_2026.date())),
    "_mitad_2_hasta_2025": (libro[(operacion >= CORTE) & (operacion <= SIN_2026)], (CORTE.date(), SIN_2026.date())),
}
if DESDE_2013:
    DESDE_ETF = pandas.Timestamp(datetime.date(2013, 12, 2))
    VENTANAS = {
        "_desde_2013": (libro[operacion >= DESDE_ETF], (DESDE_ETF.date(), fin)),
        "_desde_2013_hasta_2025": (libro[(operacion >= DESDE_ETF) & (operacion <= SIN_2026)], (DESDE_ETF.date(), SIN_2026.date())),
    }
filas = {}
for sufijo, (pesos, ventana) in VENTANAS.items():
    nombre = NOMBRE + sufijo
    backtest_engine.escribir_archivo_de_pesos(pesos, CARPETA_PESOS, nombre)
    salida = CARPETA_SALIDA / nombre
    salida.mkdir(parents=True, exist_ok=True)
    configuracion = backtest_engine.configuracion_del_motor(nombre, CARPETA_PESOS, salida, ventana, COSTOS, "MERCADO")
    resultado = backtest_engine.correr_motor(configuracion, CARPETA_PESOS, RAIZ / "Config" / ".env")
    verificacion = backtest_engine.verificar_corrida(resultado, ventana, "MERCADO")
    estadisticas = resultado.data["portfolio_stats"] if resultado.success else {}
    filas[nombre] = {
        "valida": verificacion["valida"],
        "dias": verificacion.get("dias_valuados"),
        "cagr": estadisticas.get("Annualized Return (CAGR)"),
        "volatilidad": estadisticas.get("Annualized Volatility"),
        "sharpe": estadisticas.get("Portfolio Sharpe Ratio"),
        "sortino": estadisticas.get("Portfolio Sortino Ratio"),
        "caida_maxima": estadisticas.get("Max Drawdown"),
        "valor_final": estadisticas.get("End Balance"),
    }
    print(nombre, filas[nombre])
tabla = pandas.DataFrame(filas).T
pandas.set_option("display.width", 220)
print(tabla.to_string())
tabla.to_csv(CARPETA_SALIDA / (f"resumen_{NOMBRE}_desde_2013.csv" if DESDE_2013 else "resumen_exploracion.csv"))
print("math ok", math.isfinite(1.0))
