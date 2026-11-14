# ruff: noqa
"""
Exploración del Experimento 5, paso 6: el modelo de factores de KaxaNuk (KN US Equity Factor Model)
sobre las dos variantes que el dueño eligió el 2026-11-14, máxima diversificación con stop de 20 %
y volumen a 63 días con stop de 25 %. Usa la librería KaxaNuk Attribution Analysis instalada
(0.7.0) por su interfaz documentada, con el enlace de Carino por omisión; aquí solo se arman sus entradas y se leen sus tablas.

Las entradas:
- el libro como lo tuvo el motor cada día (`daily_weights.parquet` de la corrida), sin la columna
  del benchmark y sin la reserva de efectivo, que queda como lo que falta para sumar 1 y rinde 0;
  **movido un día** (`shift(1)`): el peso al cierre de t−1 gana el rendimiento de t;
- los rendimientos de cada acción, del cierre ajustado por dividendos y splits de
  `Data/Curator/Time_Series/`, el que marcó el motor, sin rellenar huecos, **menos la tasa de los
  bonos del Tesoro de ese día**: los factores del Factory explican el rendimiento en exceso de esa
  tasa, así que un rendimiento total le dejaría la tasa al residuo (1.7 % al año en promedio). La
  tasa del día es la mediana, entre las acciones del libro, del rendimiento total menos el
  `Total_Excess_Returns` del Factory, que es la misma para todas;
- los 16 factores del modelo (mercado, cinco estilos, once sectores KN), cada uno como la
  contribución diaria de cada acción, tal como lo entrega el Analytics Factory. El mercado va con
  el nombre `f_mercado`, porque en esta versión el nombre reservado `f_market` se deja fuera de la
  descomposición. Los archivos de totales y el idiosincrático del Factory no se pasan: la librería
  calcula el residuo;
- los rendimientos diarios de KN US Equity Core como benchmark.

Ventanas: completa, las dos mitades cortadas en 2015-06-01. Escribe en `Attribution/` (ignorada
por git) una tabla por libro y ventana, y `atribucion_factores.csv` con los totales.
`--libro=<nombre de corrida>` repite solo uno.
"""
import logging
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import pandas
import pyarrow

RAIZ = pathlib.Path(sys.argv[1]).resolve()
CARPETA = RAIZ / "Experiments" / "Experiment_5"
BACKTEST = CARPETA / "Backtest"
SALIDA = CARPETA / "Attribution"
SALIDA.mkdir(parents=True, exist_ok=True)
SERIES = RAIZ / "Data" / "Curator" / "Time_Series"
FACTORES = RAIZ / "Data" / "Curator" / "Factors" / "KN_US_Equity_Factor_Model" / "KN_US_Equity_Factor_Model_2026-11-06"
INDICE = RAIZ / "Data" / "Curator" / "Benchmarks" / "KN_US_Equity_Core" / "KN_US_Equity_Core_Returns_Daily.csv"
LIBROS = {
    "max_diversification_stop_20_recompra_126": "Máx. diversificación, stop 20 %",
    "volumen_63d_stop_25_recompra_63": "Volumen 63 d, stop 25 %",
}
NOMBRES_FACTOR = {
    "Market": "f_mercado",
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
VENTANAS = {
    "completa": (pandas.Timestamp("2004-06-01"), pandas.Timestamp("2026-08-14")),
    "mitad_1": (pandas.Timestamp("2004-06-01"), pandas.Timestamp("2015-05-29")),
    "mitad_2": (pandas.Timestamp("2015-06-01"), pandas.Timestamp("2026-08-14")),
}


def opcion(nombre: str) -> str | None:
    prefijo = f"--{nombre}="
    valores = [argumento.split("=", 1)[1] for argumento in sys.argv if argumento.startswith(prefijo)]

    return valores[0] if valores else None


def tabla(cuadro: pandas.DataFrame) -> pyarrow.Table:
    """Un cuadro con fechas en el índice como tabla de Arrow: `date` primero, luego un float por columna."""
    salida = cuadro.astype("float64").copy()
    salida.insert(0, "date", pandas.to_datetime(salida.index).astype("datetime64[ns]"))

    return pyarrow.Table.from_pandas(salida.reset_index(drop=True), preserve_index=False)


def leer_factor(nombre: str) -> pandas.DataFrame:
    cuadro = pandas.read_csv(FACTORES / f"KN_US_Equity_Factor_{nombre}_Daily.csv", index_col=0)
    cuadro.index = pandas.to_datetime(cuadro.index)

    return cuadro


elegido = opcion("libro")
libros = {nombre: etiqueta for nombre, etiqueta in LIBROS.items() if elegido in (None, nombre)}
indice = pandas.read_csv(INDICE, parse_dates=["m_date"]).set_index("m_date")["return"].astype(float)
factores_crudos = {NOMBRES_FACTOR.get(nombre, f"f_{nombre.lower()}"): leer_factor(nombre) for nombre in [*NOMBRES_FACTOR, *SECTORES]}

from kaxanuk.attribution_analysis.services.env_loader import load_config_env
from kaxanuk.attribution_analysis.services.configuration_logger import configure_logger
from kaxanuk.attribution_analysis.interfaces.factor_model_arrow_attribution import FactorModelArrowAttribution

load_config_env()
configure_logger(
    logger_name="kaxanuk.attribution_analysis",
    logger_level=logging.INFO,
    logger_format="[%(levelname)s] %(message)s",
    logger_file=None,
)

filas = []
for nombre, etiqueta in libros.items():
    pesos = pandas.read_parquet(BACKTEST / nombre / "daily_weights.parquet")
    pesos.index = pandas.to_datetime(pesos.index)
    tickers = [columna for columna in pesos.columns if (SERIES / f"{columna}.csv").exists() and columna not in ("KN_CORE", "MERCADO", "CASH_RESERVE")]
    pesos = pesos[tickers].fillna(0.0)
    precios = {}
    for ticker in tickers:
        serie = pandas.read_csv(SERIES / f"{ticker}.csv", parse_dates=["m_date"]).set_index("m_date")
        precios[ticker] = serie["m_close_dividend_and_split_adjusted"].astype(float)
    precios = pandas.DataFrame(precios).reindex(pesos.index)
    rendimientos = precios.pct_change(fill_method=None)
    exceso_factory = pandas.read_csv(
        FACTORES / "KN_US_Equity_Factor_Total_Excess_Returns_Daily.csv",
        index_col=0,
        usecols=lambda columna: columna == "Unnamed: 0" or columna in tickers,
    )
    exceso_factory.index = pandas.to_datetime(exceso_factory.index)
    tasa = (rendimientos - exceso_factory.reindex(index=rendimientos.index, columns=rendimientos.columns)).median(axis=1)
    tasa = tasa.ffill().fillna(0.0)
    print(f"{nombre}: tasa del Tesoro implícita, media anual {tasa.mean() * 252:.4f}", flush=True)
    rendimientos = rendimientos.sub(tasa, axis=0)
    pesos_noche = pesos.shift(1)
    for ventana, (desde, hasta) in VENTANAS.items():
        dias = pesos.index[(pesos.index > desde) & (pesos.index <= hasta)]
        libro = pesos_noche.loc[dias].fillna(0.0)
        libro = libro.loc[:, (libro > 0).any()]
        activos = rendimientos.loc[dias, libro.columns].fillna(0.0)
        factores = {}
        cubiertos = {}
        for factor, cuadro in factores_crudos.items():
            presentes = [ticker for ticker in libro.columns if ticker in cuadro.columns]
            factores[factor] = tabla(cuadro.reindex(index=dias, columns=presentes).fillna(0.0))
            cubiertos[factor] = len(presentes)
        benchmark = pandas.DataFrame({"kn_core": indice.reindex(dias).fillna(0.0)})
        modelo = FactorModelArrowAttribution(
            daily_portfolio_weights=tabla(libro),
            by_factor_factor_returns=factores,
            asset_returns=tabla(activos),
            benchmark_returns=tabla(benchmark),
            date_column="date",
        )
        modelo.run()
        modelo.calc_pct_area()
        reparto = modelo.cumulative_pct_decomp()
        totales = modelo.cumulative_totals().to_pandas()
        totales.to_csv(SALIDA / f"{nombre}_{ventana}_totales_acumulados.csv", index=False)
        diario = modelo.portfolio_attribution_ts.to_pandas()
        acumulado = modelo.simulated_rets.to_pandas()
        diario.to_csv(SALIDA / f"{nombre}_{ventana}_contribuciones_diarias.csv", index=False)
        acumulado.to_csv(SALIDA / f"{nombre}_{ventana}_acumulado.csv", index=False)
        modelo.pct_df_returns.to_pandas().to_csv(SALIDA / f"{nombre}_{ventana}_porcentajes_diarios.csv", index=False)
        peso_cubierto = float((libro[[t for t in libro.columns if t in factores_crudos["f_mercado"].columns]].sum(axis=1) / libro.sum(axis=1)).mean())
        ultimo = acumulado.iloc[-1]
        for clave, valor in reparto.items():
            filas.append(
                {
                    "libro": etiqueta,
                    "ventana": ventana,
                    "factor": clave,
                    "parte_del_exceso": float(valor),
                    "acumulado_final": float(ultimo[clave]) if clave in acumulado.columns else None,
                }
            )
        print(
            f"{nombre} {ventana}: {dias[0].date()} a {dias[-1].date()}, {len(dias)} días, "
            f"{libro.shape[1]} acciones, peso cubierto por el modelo {peso_cubierto:.3f}, "
            f"totales al final {totales.iloc[-1].to_dict()}",
            flush=True,
        )
resultado = pandas.DataFrame(filas)
archivo = SALIDA / ("atribucion_factores.csv" if elegido is None else f"atribucion_factores_{elegido}.csv")
resultado.to_csv(archivo, index=False)
pandas.set_option("display.width", 200)
print(resultado.round(4).to_string(index=False))
