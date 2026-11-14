# ruff: noqa
"""
Exploración fuera del blueprint: las mismas 20 acciones de cada semestre (la selección del
Experimento 1, reconciliada como en experiment_2.ipynb) pesadas con cada método de asignación del
KaxaNuk Lab. Trece salen de KaxaNuk Portfolio Construction 2.0.0 por su nombre en el registro; el
decimocuarto del Lab, "Metric Weight", es peso proporcional a la capitalización con el módulo del
repositorio; peso igual es el control, ya corrido.

Cada método se construye una vez por fecha, con un año de rendimientos diarios (252 renglones) que
termina el día de la decisión, el día hábil anterior a la operación: la biblioteca no hace ese corte.
Las columnas que leen los métodos (capitalización, volumen) son del día de la decisión. Los métodos
que admiten cortos se piden sin cortos. Con `--solo-pesos` no corre el motor; `--metodos a,b` corre
solo esos.
"""
import dataclasses
import datetime
import math
import pathlib
import sys

import numpy
import pandas
import pyarrow

RAIZ = pathlib.Path(sys.argv[1]).resolve()
SOLO_PESOS = "--solo-pesos" in sys.argv
# Con --solo-completa corre una sola ventana por método, para ahorrar tiempo de motor; el benchmark es
# la serie MERCADO que ya está en Data/Curator/Time_Series, que nunca se recalcula aquí.
SOLO_COMPLETA = "--solo-completa" in sys.argv
sys.path.insert(0, str(RAIZ / "Experiments"))
sys.path.insert(0, str(RAIZ / "Data"))
import backtest_engine  # noqa: E402
import curator  # noqa: E402
import portfolio_construction  # noqa: E402
import securities_panel  # noqa: E402
from kaxanuk.portfolio_construction import entities, enums, sizing  # noqa: E402

EXPERIMENTO = RAIZ / "Experiments" / "Experiment_2"
CARPETA_PESOS = EXPERIMENTO / "Portfolio" / "metodos_lab"
CARPETA_SALIDA = EXPERIMENTO / "Backtest" / "metodos_lab"
DIAS_DE_HISTORIA = 252
MINIMO_DE_RENGLONES = 126
COSTOS = {
    "cash_reserve_percentage": 0.02,
    "commission_model": "per_share",
    "commission_cents": 0.005,
    "slippage_model": "basis_points",
    "slippage_basis_points": 5.0,
}
# Los tres métodos con solver solo son long-only con un mandato: se arma en cada fecha, con todas
# las acciones en un grupo y cada una entre 0 % y 100 % (ver `con_mandato`).
CON_MANDATO = ("constrained_mean_variance", "cvar", "cdar")
SIN_CORTOS = None
METODOS = {
    "metric_weight": None,
    "feature_weighting": entities.FeatureWeightingAllocatorConfig(
        feature_column="r_puntaje_quality_momentum", method=enums.WeightingMethod.PROPORTIONAL
    ),
    "kn_index": entities.KNIndexAllocatorConfig(
        zeta=0.5, min_weight=0.001, col_market_cap="capitalizacion", col_adtv_63d="volumen_63d", col_adtv_252d="volumen_252d"
    ),
    "inverse_volatility": None,
    "risk_parity": None,
    "hrp": None,
    "herc": None,
    "max_diversification": sizing.MaxDiversificationConfig(long_only=True),
    "mean_variance": sizing.MeanVarianceConfig(objective=enums.OptimizationObjective.MIN_VARIANCE, long_only=True),
    "black_litterman": sizing.BlackLittermanConfig(market_cap_column="capitalizacion", long_only=True),
    "nco": sizing.NCOConfig(long_only=True),
    "constrained_mean_variance": sizing.ConstrainedMeanVarianceConfig(
        objective=enums.OptimizationObjective.MIN_VARIANCE, mandate=SIN_CORTOS
    ),
    "cvar": sizing.CVaRConfig(mandate=SIN_CORTOS),
    "cdar": sizing.CDaRConfig(mandate=SIN_CORTOS),
}
elegir = next((argumento.split("=", 1)[1].split(",") for argumento in sys.argv if argumento.startswith("--metodos=")), None)
if elegir:
    METODOS = {nombre: METODOS[nombre] for nombre in elegir}

puntajes = securities_panel.cargar_panel("puntajes", ["r_puntaje_quality_momentum", "volumen_63d", "capitalizacion"])
maestro = pandas.read_csv(RAIZ / "Universe" / "Security_Master.csv")
elegidas = portfolio_construction.seleccionar_top(puntajes, "r_puntaje_quality_momentum", 20, 0.0)
seleccion = elegidas.merge(
    puntajes[["fecha", "main_identifier", "volumen_63d", "capitalizacion"]], on=["fecha", "main_identifier"], how="left"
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

# Rendimientos diarios y volumen de 252 días, leídos de los parquet originales sin modificarlos.
rendimientos, volumen_252 = {}, {}
for identificador, archivo in archivos.items():
    datos = pandas.read_parquet(
        pathlib.Path(curator.CARPETA_SHARADAR) / f"{archivo}.parquet",
        columns=["m_date", "m_close_dividend_and_split_adjusted", "c_daily_traded_value_sma_252d"],
    )
    datos = datos.set_index(pandas.to_datetime(datos["m_date"])).sort_index()
    rendimientos[identificador] = datos["m_close_dividend_and_split_adjusted"].pct_change(fill_method=None)
    volumen_252[identificador] = datos["c_daily_traded_value_sma_252d"]
rendimientos = pandas.DataFrame(rendimientos)
volumen_252 = pandas.DataFrame(volumen_252)
seleccion_limpia["volumen_252d"] = [
    volumen_252[fila.main_identifier].loc[: fila.fecha].dropna().iloc[-1] for fila in seleccion_limpia.itertuples()
]


def con_mandato(configuracion, nombres: list[str]):
    """La misma configuración con un mandato long-only para las acciones de la fecha."""
    clasificacion = entities.Classification(assignments={nombre: {"grupo": "todas"} for nombre in nombres})
    mandato = entities.Mandate(classification=clasificacion, default_bounds=entities.Bounds(minimum=0.0, maximum=1.0))
    return dataclasses.replace(configuracion, mandate=mandato)


def pesar(metodo: str, configuracion, grupo: pandas.DataFrame, fecha: pandas.Timestamp) -> tuple[pandas.Series, int]:
    """Los pesos de una fecha con un método; el segundo valor es cuántos días completos usó."""
    nombres = list(grupo["main_identifier"])
    if metodo == "metric_weight":
        pesos = grupo.set_index("main_identifier")["capitalizacion"]
        return pesos / pesos.sum(), 0

    historia = rendimientos.loc[rendimientos.index <= fecha, nombres].tail(DIAS_DE_HISTORIA).dropna()
    requisito = sizing.requirements.requirements_for(metodo)
    usa_historia = getattr(requisito, "history_input", None) == "returns"
    if usa_historia and len(historia) < MINIMO_DE_RENGLONES:
        raise ValueError(f"{metodo} {fecha.date()}: solo {len(historia)} días completos")

    tabla = pyarrow.table({
        "ticker": nombres,
        "r_puntaje_quality_momentum": grupo["r_puntaje_quality_momentum"].astype(float).tolist(),
        "capitalizacion": grupo["capitalizacion"].astype(float).tolist(),
        "volumen_63d": grupo["volumen_63d"].astype(float).tolist(),
        "volumen_252d": grupo["volumen_252d"].astype(float).tolist(),
    })
    retornos = pyarrow.Table.from_pandas(historia.rename_axis("date").reset_index(), preserve_index=False) if usa_historia else None
    if metodo in CON_MANDATO:
        configuracion = con_mandato(configuracion, nombres)
    asignador = sizing.build_allocator(name=metodo, config=configuracion, returns=retornos)
    asignado = asignador.allocate(snapshot=entities.UniverseSnapshot(table=tabla))
    pesos = pandas.Series(entities.Weights.from_allocated(allocated=asignado).as_mapping()).reindex(nombres).fillna(0.0)
    return pesos, len(historia)


libros, diagnostico = {}, []
for metodo, configuracion in METODOS.items():
    filas = []
    for fecha, grupo in seleccion_limpia.groupby("fecha"):
        pesos, dias = pesar(metodo, configuracion, grupo, fecha)
        if not numpy.isfinite(pesos).all() or (pesos < -1e-9).any() or abs(pesos.sum() - 1) > 1e-6:
            raise ValueError(f"{metodo} {fecha.date()}: pesos inválidos, suma {pesos.sum():.6f}, mínimo {pesos.min():.6f}")
        pesos = pesos.clip(lower=0.0) / pesos.clip(lower=0.0).sum()
        filas.append(pandas.DataFrame({"fecha": fecha, "main_identifier": pesos.index, "peso": pesos.to_numpy()}))
        diagnostico.append({
            "metodo": metodo,
            "fecha": fecha,
            "dias": dias,
            "efectivas": 1.0 / (pesos**2).sum(),
            "maximo": pesos.max(),
            "con_peso": int((pesos > 1e-6).sum()),
        })
    libro = pandas.concat(filas, ignore_index=True)
    libros[metodo] = libro.assign(operacion=portfolio_construction.fecha_de_operacion(libro["fecha"]))
diagnostico = pandas.DataFrame(diagnostico)
pandas.set_option("display.width", 220)
resumen = diagnostico.groupby("metodo").agg(
    efectivas=("efectivas", "median"),
    maximo=("maximo", "median"),
    maximo_mayor=("maximo", "max"),
    con_peso=("con_peso", "median"),
    dias_minimos=("dias", "min"),
)
print(resumen.round(3).to_string())
CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
diagnostico.to_csv(CARPETA_SALIDA / "diagnostico_pesos.csv", index=False)

if SOLO_PESOS:
    sys.exit(0)

SIN_2026 = pandas.Timestamp(datetime.date(2025, 12, 31))
inicio = portfolio_construction.fecha_de_operacion(pandas.Series([REBALANCE_DATES[0]])).iloc[0].date()
fin = fin_de_precios.date()
filas = {}
for metodo, libro in libros.items():
    operacion = libro["operacion"]
    ventanas = {"": (libro, (inicio, fin)), "_hasta_2025": (libro[operacion <= SIN_2026], (inicio, SIN_2026.date()))}
    if SOLO_COMPLETA:
        ventanas = {"": ventanas[""]}
    for sufijo, (pesos, ventana) in ventanas.items():
        nombre = metodo + sufijo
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
        print("fin:", nombre, filas[nombre], flush=True)
tabla = pandas.DataFrame(filas).T
print(tabla.to_string())
tabla.to_csv(CARPETA_SALIDA / "resumen_metodos_lab.csv")
print("math ok", math.isfinite(1.0))
