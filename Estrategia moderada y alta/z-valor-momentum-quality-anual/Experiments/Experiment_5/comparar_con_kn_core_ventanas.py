# ruff: noqa
"""
Los libros del Experimento 5 y sus referencias frente al índice KN US Equity Core, en las cuatro
ventanas, sin correr el motor otra vez. El índice no es un libro del motor, así que todo se calcula
igual para todos desde el valor diario (también los libros por volumen del Experimento 2) que el motor ya escribió: Sharpe y Sortino como los da el
motor (el CAGR entre la volatilidad, o entre la de los días que bajan, con tasa 0). Son cifras
derivadas; las del motor de cada libro están en `JOURNAL_5.md`.
"""
import glob
import pathlib
import sys

import numpy
import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
B1 = RAIZ / "Experiments" / "Experiment_1" / "Backtest"
B2 = RAIZ / "Experiments" / "Experiment_2" / "Backtest"
B5 = RAIZ / "Experiments" / "Experiment_5" / "Backtest"
INDICE = RAIZ / "Data" / "Curator" / "Benchmarks" / "KN_US_Equity_Core" / "KN_US_Equity_Core_Returns_Daily.csv"
DIAS = 252
VENTANAS = ["completa", "mitad_1", "mitad_2", "hasta_2025"]


def carpetas(base: pathlib.Path, nombre: str, hasta_2025: pathlib.Path | None = None) -> dict:
    resultado = {
        "completa": base / nombre,
        "mitad_1": base / f"{nombre}_mitad_1",
        "mitad_2": base / f"{nombre}_mitad_2",
        "hasta_2025": hasta_2025 if hasta_2025 is not None else base / f"{nombre}_hasta_2025",
    }
    return resultado


def buscar(nombre: str) -> dict:
    """Las cuatro ventanas de un libro del Experimento 2, donde estén guardadas dentro de Backtest/."""
    resultado = {}
    for ventana in VENTANAS:
        sufijo = "" if ventana == "completa" else f"_{ventana}"
        encontradas = [ruta for ruta in B2.rglob(nombre + sufijo) if ruta.is_dir()]
        resultado[ventana] = encontradas[0]
    return resultado


VOLUMEN = [
    "volumen_tope_10",
    "volumen_sin_tope",
    "volumen_raiz",
    "volumen_tope_20",
    "volumen_raiz_20_1",
    "volumen_tope_20_piso_1",
    "volumen_tope_20_piso_1_63d",
    "volumen_log",
    "volumen_log_miles",
    "volumen_log_millones",
]
LIBROS = {
    "peso igual (control)": carpetas(B1, "quality_momentum", B2 / "control_hasta_2025"),
    "peso igual con stop": carpetas(B5, "quality_momentum_golden_cross"),
    "máxima diversificación": carpetas(B5, "max_diversification_base"),
    "máxima diversificación con stop": carpetas(B5, "max_diversification_golden_cross"),
    "máxima diversificación, mismo efectivo": carpetas(B5, "max_diversification_efectivo_fijo"),
}
LIBROS.update({nombre: buscar(nombre) for nombre in VOLUMEN})
LIBROS["volumen 63 días con stop"] = carpetas(B5, "volumen_63d_golden_cross")
LIBROS["volumen 63 días, mismo efectivo"] = carpetas(B5, "volumen_63d_efectivo_fijo")


def valor(carpeta: pathlib.Path) -> pandas.Series:
    archivo = sorted(glob.glob(str(carpeta / "*_backtest_results.xlsx")))[-1]
    hoja = pandas.read_excel(archivo, sheet_name="portfolio_bench_total_value", header=2)
    return hoja.set_index(pandas.to_datetime(hoja["date"]))["Total_Portfolio_Value"].astype(float)


def medidas(rendimiento: pandas.Series) -> dict:
    crecimiento = (1 + rendimiento).prod()
    cagr = crecimiento ** (DIAS / len(rendimiento)) - 1
    volatilidad = rendimiento.std() * DIAS**0.5
    abajo = numpy.sqrt((rendimiento.clip(upper=0) ** 2).sum() / len(rendimiento)) * DIAS**0.5
    camino = (1 + rendimiento).cumprod()
    return {
        "cagr": cagr,
        "sharpe": cagr / volatilidad,
        "sortino": cagr / abajo,
        "caida_maxima": (camino / camino.cummax() - 1).min(),
    }


indice = pandas.read_csv(INDICE, parse_dates=["m_date"]).set_index("m_date")["return"].astype(float)
filas = []
for ventana in VENTANAS:
    for libro, por_ventana in LIBROS.items():
        rendimiento = valor(por_ventana[ventana]).pct_change(fill_method=None).iloc[1:]
        filas.append({"ventana": ventana, "libro": libro, **medidas(rendimiento)})
        if libro == "peso igual (control)":
            referencia = indice.reindex(rendimiento.index).fillna(0.0)
            filas.append({"ventana": ventana, "libro": "KN US Equity Core", **medidas(referencia)})
tabla = pandas.DataFrame(filas)
pandas.set_option("display.width", 200)
print(tabla.round(3).to_string(index=False))
tabla.to_csv(B5 / "comparacion_kn_core_ventanas.csv", index=False)
