# ruff: noqa
"""
Exploración fuera del blueprint del Experimento 2: escalonados por el lugar en el puntaje con un
máximo de 20 % por acción. `grupos`: 20 % la #1, 10 % las #2-#5, 5 % las #6-#10 y 1.5 % las
#11-#20. `lugar`: proporcional a (21 - lugar) elevado a 3.459, que da 20 % a la #1 con 20 acciones.
Si la reconciliación saca una acción, las demás se re-normalizan y el tope de 20 % se vuelve a aplicar. Repite la selección y la reconciliación de experiment_2.ipynb con el mismo
código, y corre el motor en las cinco ventanas del blueprint. Con `--solo-pesos` no corre el motor.
"""
import datetime
import math
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
SOLO_PESOS = "--solo-pesos" in sys.argv
sys.path.insert(0, str(RAIZ / "Experiments"))
sys.path.insert(0, str(RAIZ / "Data"))
import backtest_engine  # noqa: E402
import curator  # noqa: E402
import portfolio_construction  # noqa: E402
import securities_panel  # noqa: E402

EXPERIMENTO = RAIZ / "Experiments" / "Experiment_2"
CARPETA_PESOS = EXPERIMENTO / "Portfolio" / "exploracion"
CARPETA_SALIDA = EXPERIMENTO / "Backtest" / "exploracion"
VARIANTE = sys.argv[2]
NOMBRE = f"escalonado_{VARIANTE}"
EXPONENTE_LUGAR = 3.459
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

lugar = seleccion_limpia["rango"]
if VARIANTE == "grupos":
    brutos = lugar.map(lambda r: 0.20 if r == 1 else 0.10 if r <= 5 else 0.05 if r <= 10 else 0.015)
else:
    brutos = (21 - lugar) ** EXPONENTE_LUGAR
raiz = seleccion_limpia[["fecha", "main_identifier"]].assign(peso=brutos / brutos.groupby(seleccion_limpia["fecha"]).transform("sum"))
libro = raiz.assign(peso=raiz.groupby("fecha")["peso"].transform(portfolio_construction._con_tope, tope=TOPE))
libro = libro.assign(operacion=portfolio_construction.fecha_de_operacion(libro["fecha"]))
sumas = libro.groupby("fecha")["peso"].sum()
assert ((sumas - 1).abs() < 1e-9).all() and libro["peso"].le(TOPE + 1e-9).all()

antes = raiz.groupby("fecha")["peso"]
print("fechas con alguna acción arriba de 20 % antes del límite:", int((antes.max() > TOPE).sum()), "de", raiz["fecha"].nunique())
print("fechas con alguna acción debajo de 1 % antes del límite:", int((antes.min() < PISO).sum()))
print("acciones-fecha en el tope:", int((libro["peso"] > TOPE - 1e-9).sum()), "· en el piso:", int((libro["peso"] < PISO + 1e-9).sum()), "de", len(libro))
ancho = libro.pivot_table(index="fecha", columns="main_identifier", values="peso").fillna(0.0)
efectivas = 1.0 / (ancho**2).sum(axis=1)
print("peso máximo, mediana:", round(ancho.max(axis=1).median(), 4), "· acciones efectivas, mediana:", round(efectivas.median(), 2), "· mínimo:", round(efectivas.min(), 2))
print("rotación de objetivo a objetivo:", round((0.5 * ancho.diff().abs().sum(axis=1).iloc[1:]).mean(), 3))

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
filas = {}
for sufijo, (pesos, ventana) in VENTANAS.items():
    nombre = NOMBRE + sufijo
    archivo_pesos = backtest_engine.escribir_archivo_de_pesos(pesos, CARPETA_PESOS, nombre)
    # El motor 0.67.0 rechaza la notación científica (6.3e-06) que pandas usa para pesos muy chicos.
    pandas.read_csv(archivo_pesos, index_col=0).to_csv(archivo_pesos, float_format="%.12f")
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
tabla.to_csv(CARPETA_SALIDA / "resumen_exploracion.csv")
print("math ok", math.isfinite(1.0))
