# ruff: noqa
"""
Exploración fijada en `PLAN.md` (2026-11-14): Quality solo y Momentum solo, las 20 de mayor
puntaje de cada factor por semestre, pesadas por volumen entre 1 % y 20 % con reajuste a 63 días y
por máxima diversificación. La selección, la reconciliación y los dos métodos son el mismo código
de `Experiments/Experiment_2/exploracion/` (`exploracion_tope_20_piso_1_63d.py` y
`exploracion_metodos_lab.py`), con la columna del puntaje cambiada; el benchmark del motor es
`KN_CORE`. Escribe los pesos en `Portfolio/` y los resultados en `Backtest/`, los dos ignorados por
git. Con `--solo-pesos` no corre el motor. El stop lo aplica después
`Experiments/Experiment_5/exploracion_stop_recompra.py` sobre el archivo de la ventana completa.
"""
import datetime
import pathlib
import sys

import numpy
import pandas
import pyarrow

RAIZ = pathlib.Path(sys.argv[1]).resolve()
SOLO_PESOS = "--solo-pesos" in sys.argv
sys.path.insert(0, str(RAIZ / "Experiments"))
sys.path.insert(0, str(RAIZ / "Data"))
import backtest_engine  # noqa: E402
import curator  # noqa: E402
import portfolio_construction  # noqa: E402
import securities_panel  # noqa: E402
from kaxanuk.portfolio_construction import entities, sizing  # noqa: E402

CARPETA = RAIZ / "Experiments" / "Exploracion_factores_solos"
CARPETA_PESOS = CARPETA / "Portfolio"
CARPETA_SALIDA = CARPETA / "Backtest"
BENCHMARK = "KN_CORE"
FACTORES = {"quality": "r_puntaje_quality", "momentum": "r_puntaje_momentum"}
DIAS_INTERMEDIOS = 63
TOPE = 0.20
PISO = 0.01
TOLERANCIA = 1e-12
DIAS_DE_HISTORIA = 252
MINIMO_DE_RENGLONES = 126
COSTOS = {
    "cash_reserve_percentage": 0.02,
    "commission_model": "per_share",
    "commission_cents": 0.005,
    "slippage_model": "basis_points",
    "slippage_basis_points": 5.0,
}


def con_limites(pesos: pandas.Series) -> pandas.Series:
    """Los pesos entre PISO y TOPE, como en `exploracion_tope_20_piso_1_63d.py`."""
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


puntajes = securities_panel.cargar_panel("puntajes", [*FACTORES.values(), "volumen_63d"])
maestro = pandas.read_csv(RAIZ / "Universe" / "Security_Master.csv")
archivo_de = maestro.set_index("main_identifier")["archivo"].dropna()
calendario = pandas.to_datetime(
    pandas.read_csv(RAIZ / "Data" / "Curator" / "Time_Series" / "MERCADO.csv", usecols=["m_date"])["m_date"]
).sort_values().reset_index(drop=True)
libros = {}
for factor, columna in FACTORES.items():
    elegidas = portfolio_construction.seleccionar_top(puntajes, columna, 20, 0.0)
    seleccion = elegidas.merge(puntajes[["fecha", "main_identifier", "volumen_63d"]], on=["fecha", "main_identifier"], how="left")
    fechas_de_decision = pandas.DatetimeIndex(sorted(seleccion["fecha"].unique()))
    identificadores = sorted(seleccion["main_identifier"].unique())
    archivos = {i: archivo_de[i] for i in identificadores if i in archivo_de}
    fechas_por_identificador = backtest_engine.escribir_datos_de_mercado(
        archivos, curator.CARPETA_SHARADAR, fechas_de_decision[0] - pandas.Timedelta(10, unit="D")
    )
    fin_de_precios = max(pandas.Timestamp(dias[-1]) for dias in fechas_por_identificador.values())
    control = portfolio_construction.pesos_iguales(seleccion)
    reconciliado = backtest_engine.reconciliar(control, fechas_por_identificador, 5)
    conservadas = reconciliado["limpio"][["fecha", "main_identifier"]]
    seleccion_limpia = seleccion.merge(conservadas, on=["fecha", "main_identifier"], how="inner")
    print(factor, "acciones-fecha:", len(seleccion), "· conservadas:", len(seleccion_limpia), flush=True)

    # --- Volumen entre 1 % y 20 %, con reajuste a los 63 días de bolsa ---
    proporcional = portfolio_construction.pesos_proporcionales(seleccion_limpia, "volumen_63d", 1.0, None)
    libro = proporcional.assign(peso=proporcional.groupby("fecha")["peso"].transform(con_limites))
    libro = libro.assign(operacion=portfolio_construction.fecha_de_operacion(libro["fecha"]))
    volumenes = {}
    for ident in libro["main_identifier"].unique():
        if ident in archivos:
            serie = pandas.read_parquet(pathlib.Path(curator.CARPETA_SHARADAR) / f"{archivos[ident]}.parquet", columns=["m_date", "c_daily_traded_value_sma_63d"])
            serie["m_date"] = pandas.to_datetime(serie["m_date"])
            volumenes[ident] = serie.dropna().set_index("m_date")["c_daily_traded_value_sma_63d"].sort_index()
    operaciones = sorted(libro["operacion"].unique())
    intermedios = []
    for posicion_op, operacion_semestral in enumerate(operaciones):
        siguiente = operaciones[posicion_op + 1] if posicion_op + 1 < len(operaciones) else fin_de_precios
        posicion = int(calendario.searchsorted(operacion_semestral))
        if posicion + DIAS_INTERMEDIOS >= len(calendario):
            continue
        decision = calendario[posicion + DIAS_INTERMEDIOS]
        operacion_intermedia = portfolio_construction.fecha_de_operacion(pandas.Series([decision])).iloc[0]
        if operacion_intermedia >= siguiente:
            continue
        vols = {}
        for nombre in libro.loc[libro["operacion"] == operacion_semestral, "main_identifier"]:
            dias = fechas_por_identificador.get(nombre)
            con_precio = dias is not None and ((dias >= numpy.datetime64(operacion_intermedia.date())) & (dias <= numpy.datetime64((operacion_intermedia + pandas.Timedelta(days=5)).date()))).any()
            hasta = volumenes.get(nombre, pandas.Series(dtype=float)).loc[:decision]
            if con_precio and len(hasta) and hasta.index[-1] >= decision - pandas.Timedelta(days=10) and hasta.iloc[-1] > 0:
                vols[nombre] = float(hasta.iloc[-1])
        serie_vol = pandas.Series(vols)
        pesos_intermedios = con_limites(serie_vol / serie_vol.sum())
        intermedios.append(pandas.DataFrame({"fecha": decision, "main_identifier": pesos_intermedios.index, "peso": pesos_intermedios.to_numpy(), "operacion": operacion_intermedia}))
    volumen = pandas.concat([libro, pandas.concat(intermedios, ignore_index=True)], ignore_index=True)
    libros[f"{factor}_volumen_63d"] = (volumen.sort_values(["operacion", "main_identifier"]).reset_index(drop=True), fechas_de_decision, fin_de_precios)

    # --- Máxima diversificación, con un año de rendimientos hasta la decisión ---
    rendimientos = {}
    for identificador, archivo in archivos.items():
        datos = pandas.read_parquet(pathlib.Path(curator.CARPETA_SHARADAR) / f"{archivo}.parquet", columns=["m_date", "m_close_dividend_and_split_adjusted"])
        datos = datos.set_index(pandas.to_datetime(datos["m_date"])).sort_index()
        rendimientos[identificador] = datos["m_close_dividend_and_split_adjusted"].pct_change(fill_method=None)
    rendimientos = pandas.DataFrame(rendimientos)
    filas = []
    for fecha, grupo in seleccion_limpia.groupby("fecha"):
        nombres = list(grupo["main_identifier"])
        historia = rendimientos.loc[rendimientos.index <= fecha, nombres].tail(DIAS_DE_HISTORIA).dropna()
        if len(historia) < MINIMO_DE_RENGLONES:
            raise ValueError(f"{factor} {fecha.date()}: solo {len(historia)} días completos")
        tabla = pyarrow.table({"ticker": nombres, "volumen_63d": grupo["volumen_63d"].astype(float).tolist()})
        retornos = pyarrow.Table.from_pandas(historia.rename_axis("date").reset_index(), preserve_index=False)
        asignador = sizing.build_allocator(name="max_diversification", config=sizing.MaxDiversificationConfig(long_only=True), returns=retornos)
        asignado = asignador.allocate(snapshot=entities.UniverseSnapshot(table=tabla))
        pesos = pandas.Series(entities.Weights.from_allocated(allocated=asignado).as_mapping()).reindex(nombres).fillna(0.0)
        if not numpy.isfinite(pesos).all() or (pesos < -1e-9).any() or abs(pesos.sum() - 1) > 1e-6:
            raise ValueError(f"{factor} {fecha.date()}: pesos inválidos, suma {pesos.sum():.6f}")
        pesos = pesos.clip(lower=0.0) / pesos.clip(lower=0.0).sum()
        filas.append(pandas.DataFrame({"fecha": fecha, "main_identifier": pesos.index, "peso": pesos.to_numpy()}))
    diversificado = pandas.concat(filas, ignore_index=True)
    diversificado = diversificado.assign(operacion=portfolio_construction.fecha_de_operacion(diversificado["fecha"]))
    libros[f"{factor}_max_diversification"] = (diversificado, fechas_de_decision, fin_de_precios)

for nombre, (libro, _, _) in libros.items():
    ancho = libro.pivot_table(index="operacion", columns="main_identifier", values="peso").fillna(0.0)
    efectivas = 1.0 / (ancho**2).sum(axis=1)
    print(nombre, "operaciones:", len(ancho), "· acciones efectivas, mediana:", round(efectivas.median(), 2), "· peso máximo, mediana:", round(ancho.max(axis=1).median(), 3), flush=True)

if SOLO_PESOS:
    sys.exit(0)

filas = []
for nombre_libro, (libro, fechas_de_decision, fin_de_precios) in libros.items():
    corte = portfolio_construction.fecha_de_operacion(pandas.Series([fechas_de_decision[22]])).iloc[0]
    sin_2026 = pandas.Timestamp(datetime.date(2025, 12, 31))
    inicio = portfolio_construction.fecha_de_operacion(pandas.Series([fechas_de_decision[0]])).iloc[0].date()
    fin = fin_de_precios.date()
    operacion = libro["operacion"]
    ventanas = {
        "completa": ("", libro, (inicio, fin)),
        "mitad_1": ("_mitad_1", libro[operacion < corte], (inicio, corte.date())),
        "mitad_2": ("_mitad_2", libro[operacion >= corte], (corte.date(), fin)),
        "hasta_2025": ("_hasta_2025", libro[operacion <= sin_2026], (inicio, sin_2026.date())),
    }
    for ventana, (sufijo, pesos, limites) in ventanas.items():
        nombre = nombre_libro + sufijo
        backtest_engine.escribir_archivo_de_pesos(pesos, CARPETA_PESOS, nombre)
        salida = CARPETA_SALIDA / nombre
        salida.mkdir(parents=True, exist_ok=True)
        configuracion = backtest_engine.configuracion_del_motor(nombre, CARPETA_PESOS, salida, limites, COSTOS, BENCHMARK)
        resultado = backtest_engine.correr_motor(configuracion, CARPETA_PESOS, RAIZ / "Config" / ".env")
        verificacion = backtest_engine.verificar_corrida(resultado, limites, BENCHMARK)
        estadisticas = resultado.data["portfolio_stats"] if resultado.success else {}
        fila = {
            "libro": nombre_libro,
            "ventana": ventana,
            "valida": verificacion["valida"],
            "razon": verificacion.get("razon"),
            "CAGR": estadisticas.get("Annualized Return (CAGR)"),
            "volatilidad": estadisticas.get("Annualized Volatility"),
            "Sharpe": estadisticas.get("Portfolio Sharpe Ratio"),
            "Sortino": estadisticas.get("Portfolio Sortino Ratio"),
            "caida_maxima": estadisticas.get("Max Drawdown"),
            "valor_final": estadisticas.get("End Balance"),
        }
        filas.append(fila)
        print("fin", fila, flush=True)
        pandas.DataFrame(filas).to_csv(CARPETA_SALIDA / "resumen.csv", index=False)
