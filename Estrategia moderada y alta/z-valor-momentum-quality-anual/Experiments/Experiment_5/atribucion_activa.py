# ruff: noqa
"""
Exploración del Experimento 5, paso 6, contra KN US Equity Core: la atribución activa de las dos
variantes que el dueño eligió el 2026-11-14, con el pipeline `attribute()` de KaxaNuk Attribution
Analysis 0.7.0, como lo usa el ejemplo trabajado del paquete Researcher.

- **Brinson-Fachler textbook por sector KN** (asignación, selección, interacción), enlazado con
  Carino; la reserva de efectivo es un segmento propio que rinde 0.
- **El modelo de factores, del libro y activo** (sobre los pesos del índice también), con los 16
  factores del KN US Equity Factor Model; los archivos de totales del Factory no se pasan.

Las entradas:
- el libro como lo tuvo el motor cada día, **ensanchado** a todos los miembros del índice con peso
  0 donde no los tiene: la librería calcula el rendimiento del benchmark solo con los precios de
  los nombres del libro;
- los pesos diarios del índice (`KN_US_Equity_Core_Holdings_Daily.csv`), con peso 0 el día en que
  un miembro no tiene precio y el resto renormalizado; la parte que se pierde se reporta;
- los dos cuadros de pesos **movidos un día**: los dos se fijan al cierre;
- rendimientos totales del cierre ajustado por dividendos y splits: de `Data/Curator/Time_Series/`
  para lo que el motor tiene, y de los parquet de Sharadar (solo lectura) para el resto de los
  miembros. Un precio de cero o menos no es precio.

Antes de leer una cifra se reconcilia el benchmark: el rendimiento del benchmark de Brinson-Fachler,
media diaria por 252, contra el archivo de rendimientos del índice en los mismos días. Escribe en
`Attribution/` (ignorada por git). Ventanas: completa y las dos mitades.
"""
import logging
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import pandas
import pyarrow

RAIZ = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(RAIZ / "Data"))
import curator  # noqa: E402

CARPETA = RAIZ / "Experiments" / "Experiment_5"
BACKTEST = CARPETA / "Backtest"
SALIDA = CARPETA / "Attribution"
SALIDA.mkdir(parents=True, exist_ok=True)
SERIES = RAIZ / "Data" / "Curator" / "Time_Series"
FACTORES = RAIZ / "Data" / "Curator" / "Factors" / "KN_US_Equity_Factor_Model" / "KN_US_Equity_Factor_Model_2026-11-06"
INDICE = RAIZ / "Data" / "Curator" / "Benchmarks" / "KN_US_Equity_Core"
LIBROS = {
    "max_diversification_stop_20_recompra_126": "Máx. diversificación, stop 20 %",
    "volumen_63d_stop_25_recompra_63": "Volumen 63 d, stop 25 %",
}
NOMBRES_FACTOR = {
    "Market": "f_market",
    "Size": "f_size",
    "Value": "f_value",
    "Momentum": "f_momentum",
    "Beta": "f_beta",
    "Residual_Volatility": "f_residual volatility",
}
SECTORES = [
    "Energy",
    "Materials",
    "Industrials",
    "Consumer_Discretionary",
    "Consumer_Staples",
    "Health_Care",
    "Financials",
    "Technology",
    "Communication",
    "Utilities",
    "Real_Estate",
]
EFECTIVO = "CASH"
VENTANAS = {
    "completa": (pandas.Timestamp("2004-06-01"), pandas.Timestamp("2026-08-14")),
    "mitad_1": (pandas.Timestamp("2004-06-01"), pandas.Timestamp("2015-05-29")),
    "mitad_2": (pandas.Timestamp("2015-06-01"), pandas.Timestamp("2026-08-14")),
}


def tabla(cuadro: pandas.DataFrame) -> pyarrow.Table:
    salida = cuadro.astype("float64").rename_axis("date").reset_index()
    salida["date"] = pandas.to_datetime(salida["date"]).astype("datetime64[ns]")

    return pyarrow.Table.from_pandas(salida, preserve_index=False)


def ultima(tabla_arrow: pyarrow.Table) -> pandas.Series:
    cuadro = tabla_arrow.to_pandas()

    return cuadro.select_dtypes("number").iloc[-1]


def leer_factor(nombre: str) -> pandas.DataFrame:
    cuadro = pandas.read_csv(FACTORES / f"KN_US_Equity_Factor_{nombre}_Daily.csv", index_col=0)
    cuadro.index = pandas.to_datetime(cuadro.index)

    return cuadro


# --- El índice y los precios de todos sus miembros ---
tenencias = pandas.read_csv(INDICE / "KN_US_Equity_Core_Holdings_Daily.csv", index_col=0)
tenencias.index = pandas.to_datetime(tenencias.index)
rendimiento_indice = pandas.read_csv(INDICE / "KN_US_Equity_Core_Returns_Daily.csv", parse_dates=["m_date"]).set_index("m_date")["return"].astype(float)
maestro = pandas.read_csv(RAIZ / "Universe" / "Security_Master.csv").set_index("main_identifier")
calendario = pandas.DatetimeIndex(pandas.read_csv(SERIES / "KN_CORE.csv", parse_dates=["m_date"])["m_date"])
libros_pesos = {}
for nombre in LIBROS:
    pesos = pandas.read_parquet(BACKTEST / nombre / "daily_weights.parquet")
    pesos.index = pandas.to_datetime(pesos.index)
    libros_pesos[nombre] = pesos
nombres = sorted(set(tenencias.columns) | {c for p in libros_pesos.values() for c in p.columns if c not in ("KN_CORE", "MERCADO", "CASH_RESERVE")})
precios = {}
sin_precio = []
for ticker in nombres:
    if (SERIES / f"{ticker}.csv").exists():
        serie = pandas.read_csv(SERIES / f"{ticker}.csv", parse_dates=["m_date"]).set_index("m_date")["m_close_dividend_and_split_adjusted"]
    elif ticker in maestro.index and pandas.notna(maestro.at[ticker, "archivo"]):
        datos = pandas.read_parquet(pathlib.Path(curator.CARPETA_SHARADAR) / f"{maestro.at[ticker, 'archivo']}.parquet", columns=["m_date", "m_close_dividend_and_split_adjusted"])
        serie = datos.set_index(pandas.to_datetime(datos["m_date"]))["m_close_dividend_and_split_adjusted"].sort_index()
    else:
        sin_precio.append(ticker)
        continue
    serie = serie.astype(float)
    precios[ticker] = serie.where(serie > 0).reindex(calendario)
precios = pandas.DataFrame(precios)
print(f"precios: {precios.shape[1]} valores; sin archivo: {len(sin_precio)} ({sin_precio[:12]})", flush=True)
rendimientos = precios.pct_change(fill_method=None)
# Peso del índice: 0 donde el miembro no tiene precio, el resto renormalizado; la parte perdida se reporta.
indice_en_dias = tenencias.reindex(calendario).ffill().reindex(columns=precios.columns).fillna(0.0)
con_precio = indice_en_dias.where(precios.notna() & rendimientos.notna(), 0.0)
cubierta = con_precio.sum(axis=1) / indice_en_dias.sum(axis=1)
indice_pesos = con_precio.div(con_precio.sum(axis=1).where(lambda serie: serie > 0), axis=0).fillna(0.0)

factores = {NOMBRES_FACTOR.get(nombre, f"f_{nombre.lower()}"): leer_factor(nombre) for nombre in [*NOMBRES_FACTOR, *SECTORES]}
dias_en_sector = pandas.DataFrame({f"f_{s.lower()}": factores[f"f_{s.lower()}"].fillna(0.0).ne(0.0).sum() for s in SECTORES}).fillna(0.0)
sector_de = dias_en_sector[dias_en_sector.max(axis=1) > 0].idxmax(axis=1).str.replace("f_", "", regex=False).to_dict()

import kaxanuk.attribution_analysis.entities.attribution_inputs as attribution_inputs
import kaxanuk.attribution_analysis.entities.attribution_options as attribution_options
import kaxanuk.attribution_analysis.entities.factor_returns as factor_returns
import kaxanuk.attribution_analysis.entities.portfolio_weights_arrow as portfolio_weights_arrow
import kaxanuk.attribution_analysis.entities.returns_table as returns_table
import kaxanuk.attribution_analysis.performance_attribution as performance_attribution
from kaxanuk.attribution_analysis.services.configuration_logger import configure_logger
from kaxanuk.attribution_analysis.services.env_loader import load_config_env

load_config_env()
configure_logger(logger_name="kaxanuk.attribution_analysis", logger_level=logging.INFO, logger_format="[%(levelname)s] %(message)s", logger_file=None)

filas = []
for nombre, etiqueta in LIBROS.items():
    pesos = libros_pesos[nombre]
    libro = pesos.drop(columns=["KN_CORE", "MERCADO", "CASH_RESERVE"], errors="ignore").reindex(index=calendario).fillna(0.0)
    libro = libro.reindex(columns=precios.columns).fillna(0.0)
    for ventana, (desde, hasta) in VENTANAS.items():
        dias = calendario[(calendario > desde) & (calendario <= hasta)]
        libro_noche = libro.shift(1).loc[dias]
        indice_noche = indice_pesos.shift(1).loc[dias]
        activos_vivos = (libro_noche.abs().sum() > 0) | (indice_noche.abs().sum() > 0)
        columnas = list(activos_vivos[activos_vivos].index)
        libro_v = libro_noche[columnas]
        indice_v = indice_noche[columnas]
        libro_v = libro_v.assign(**{EFECTIVO: (1.0 - libro_v.sum(axis=1)).clip(lower=0.0)})
        indice_v = indice_v.assign(**{EFECTIVO: (1.0 - indice_v.sum(axis=1)).clip(lower=0.0)})
        activos = rendimientos.loc[dias, columnas].fillna(0.0).assign(**{EFECTIVO: 0.0})
        mapa = {ticker: sector_de.get(ticker, "unclassified") for ticker in columnas}
        mapa[EFECTIVO] = "cash"
        tablas_factor = {}
        for factor, cuadro in factores.items():
            presentes = [ticker for ticker in columnas if ticker in cuadro.columns]
            tablas_factor[factor] = factor_returns.FactorReturns(tabla(cuadro.reindex(index=dias, columns=presentes).fillna(0.0)), factor)
        entradas = attribution_inputs.AttributionInputs(
            asset_returns=returns_table.ReturnsTable(tabla(activos)),
            portfolio_weights=portfolio_weights_arrow.PortfolioWeights(tabla(libro_v)),
            benchmark_weights=portfolio_weights_arrow.PortfolioWeights(tabla(indice_v)),
            factor_returns=tablas_factor,
            segment_map=mapa,
        )
        ajustes = attribution_options.AttributionSettings(
            brinson_fachler_method=True,
            factor_model_method=True,
            brinson_fachler_formula="textbook",
            linking_method="carino",
            cash_ticker=EFECTIVO,
            active_factor_model=True,
        )
        resultado = performance_attribution.attribute(entradas, ajustes)[0]
        bf = resultado.brinson_fachler
        diario = bf.per_period.to_pandas().set_index("date")
        diario.to_csv(SALIDA / f"activa_{nombre}_{ventana}_brinson_diario.csv")
        bf.cumulative.to_pandas().to_csv(SALIDA / f"activa_{nombre}_{ventana}_brinson_acumulado.csv", index=False)
        bf.by_year.to_pandas().to_csv(SALIDA / f"activa_{nombre}_{ventana}_brinson_por_anio.csv", index=False)
        brinson = ultima(bf.cumulative)
        columna_bench = [c for c in diario.columns if "benchmark" in c.lower()][0]
        bench_lib = float(diario[columna_bench].mean() * 252)
        bench_archivo = float(rendimiento_indice.reindex(diario.index).fillna(0.0).mean() * 252)
        fm = resultado.factor_model
        activo = fm.active
        contribucion_activa = ultima(activo.cumulative_contributions)
        totales_activos = ultima(activo.cumulative_totals)
        pandas.concat([contribucion_activa, totales_activos]).to_csv(SALIDA / f"activa_{nombre}_{ventana}_factores_activos.csv")
        fila = {
            "libro": etiqueta,
            "ventana": ventana,
            "dias": len(dias),
            "indice_cubierto_medio": float(cubierta.loc[dias].mean()),
            "benchmark_libreria_anual": bench_lib,
            "benchmark_archivo_anual": bench_archivo,
            **{f"bf_{clave}": float(valor) for clave, valor in brinson.items()},
            **{f"activo_{clave}": float(valor) for clave, valor in totales_activos.items()},
            **{f"activo_{clave}": float(valor) for clave, valor in contribucion_activa.items()},
            **{f"relativo_{clave}": valor for clave, valor in dict(resultado.relative_stats).items()},
            "diagnosticos": [(str(d.code.value), d.count) for d in resultado.diagnostics],
        }
        filas.append(fila)
        print(
            f"{nombre} {ventana}: índice cubierto {fila['indice_cubierto_medio']:.3f}; benchmark {bench_lib:.4f} contra archivo {bench_archivo:.4f}; "
            f"Brinson {brinson.round(4).to_dict()}; activos {totales_activos.round(4).to_dict()}",
            flush=True,
        )
        pandas.DataFrame(filas).to_csv(SALIDA / "atribucion_activa.csv", index=False)
