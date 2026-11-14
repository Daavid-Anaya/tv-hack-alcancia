# ruff: noqa
"""
Los libros que ya pasaron por el motor frente al índice KN US Equity Core de KaxaNuk
(Data/Curator/Benchmarks/KN_US_Equity_Core), sin correr el motor otra vez: el valor diario de cada
libro es el que el motor ya calculó, y el índice es su propio rendimiento diario. Todas las cifras
de aquí son derivadas, calculadas con la misma fórmula para el índice y para los libros, en la
ventana 2004-06-01 a 2026-08-14 y hasta 2025-12-31.
"""
import glob
import pathlib
import sys

import numpy
import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
B1 = RAIZ / "Experiments" / "Experiment_1" / "Backtest"
B2 = RAIZ / "Experiments" / "Experiment_2" / "Backtest"
INDICE = RAIZ / "Data" / "Curator" / "Benchmarks" / "KN_US_Equity_Core" / "KN_US_Equity_Core_Returns_Daily.csv"
DIAS_POR_ANIO = 252
LIBROS = {
    "peso igual (control)": B2 / "control",
    "mercado": B1 / "mercado",
    "capitalización = Black-Litterman": B2 / "metodos_lab" / "metric_weight",
    "feature weighting": B2 / "metodos_lab" / "feature_weighting",
    "KN index": B2 / "metodos_lab" / "kn_index",
    "inverse volatility": B2 / "metodos_lab" / "inverse_volatility",
    "risk parity": B2 / "metodos_lab" / "risk_parity",
    "HRP": B2 / "metodos_lab" / "hrp",
    "HERC": B2 / "metodos_lab" / "herc",
    "máxima diversificación": B2 / "metodos_lab" / "max_diversification",
    "media-varianza": B2 / "metodos_lab" / "mean_variance",
    "NCO": B2 / "metodos_lab" / "nco",
    "media-varianza con restricciones": B2 / "metodos_lab" / "constrained_mean_variance",
    "CVaR": B2 / "metodos_lab" / "cvar",
    "CDaR": B2 / "metodos_lab" / "cdar",
    "volumen 1 %–20 %, 63 días": B2 / "exploracion" / "volumen_tope_20_piso_1_63d",
}


def valor(carpeta: pathlib.Path) -> pandas.Series:
    archivo = sorted(glob.glob(str(carpeta / "*_backtest_results.xlsx")))[-1]
    hoja = pandas.read_excel(archivo, sheet_name="portfolio_bench_total_value", header=2)
    return hoja.set_index(pandas.to_datetime(hoja["date"]))["Total_Portfolio_Value"].astype(float)


def medidas(rendimiento: pandas.Series, indice: pandas.Series) -> dict:
    crecimiento = (1 + rendimiento).cumprod()
    anios = len(rendimiento) / DIAS_POR_ANIO
    activo = rendimiento - indice
    error = activo.std() * DIAS_POR_ANIO ** 0.5
    abajo = rendimiento[rendimiento < 0]
    # Sharpe y Sortino como los da el motor: el CAGR entre la volatilidad, o entre la de los días que bajan.
    cagr = crecimiento.iloc[-1] ** (1 / anios) - 1
    volatilidad = rendimiento.std() * DIAS_POR_ANIO ** 0.5
    volatilidad_abajo = numpy.sqrt((abajo**2).sum() / len(rendimiento)) * DIAS_POR_ANIO ** 0.5
    return {
        "cagr": cagr,
        "volatilidad": volatilidad,
        "sharpe": cagr / volatilidad,
        "sortino": cagr / volatilidad_abajo,
        "caida_maxima": (crecimiento / crecimiento.cummax() - 1).min(),
        "tracking_error": error,
        "ir": activo.mean() * DIAS_POR_ANIO / error if error > 0 else numpy.nan,
        "beta": rendimiento.cov(indice) / indice.var(),
        "correlacion": rendimiento.corr(indice),
    }


indice = pandas.read_csv(INDICE, parse_dates=["m_date"]).set_index("m_date")["return"].astype(float)
valores = pandas.DataFrame({nombre: valor(carpeta) for nombre, carpeta in LIBROS.items()}).dropna()
rendimientos = valores.pct_change(fill_method=None).iloc[1:]
indice = indice.reindex(rendimientos.index)
faltan = int(indice.isna().sum())
print(f"días de los libros: {len(rendimientos)}, de {rendimientos.index[0].date()} a {rendimientos.index[-1].date()}; días sin dato del índice: {faltan}")
indice = indice.fillna(0.0)
filas = []
for ventana, hasta in [("2004 a 2026-08-14", rendimientos.index[-1]), ("2004 a 2025", pandas.Timestamp("2025-12-31"))]:
    tramo = rendimientos[rendimientos.index <= hasta]
    referencia = indice[indice.index <= hasta]
    filas.append({"ventana": ventana, "libro": "KN US Equity Core", **medidas(referencia, referencia)})
    for libro in tramo.columns:
        filas.append({"ventana": ventana, "libro": libro, **medidas(tramo[libro], referencia)})
tabla = pandas.DataFrame(filas)
pandas.set_option("display.width", 250)
print(tabla.round(3).to_string(index=False))
tabla.to_csv(B2 / "comparacion_kn_core.csv", index=False)
