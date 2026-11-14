# ruff: noqa
"""
Los 14 métodos de asignación del KaxaNuk Lab semestre por semestre, sin correr el motor otra vez.
El CAGR, el Sharpe, el Sortino y la caída máxima de la ventana completa y hasta 2025 son los del
motor, leídos de la hoja `summary` de cada libro. El rendimiento y el Sortino de cada semestre son
derivados: salen del valor diario que el motor ya calculó, de una fecha de operación a la siguiente,
y el Sortino de un semestre se calcula como lo da el motor, el rendimiento anualizado entre la
volatilidad de los días que bajan.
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
METODOS = [
    "metric_weight",
    "feature_weighting",
    "kn_index",
    "inverse_volatility",
    "risk_parity",
    "hrp",
    "herc",
    "max_diversification",
    "mean_variance",
    "nco",
    "constrained_mean_variance",
    "cvar",
    "cdar",
]
LIBROS = {"control": B2 / "control", "mercado": B1 / "mercado"}
LIBROS.update({metodo: B2 / "metodos_lab" / metodo for metodo in METODOS})
METRICAS = {
    "Annualized Return (CAGR)": "cagr",
    "Annualized Volatility": "volatilidad",
    "Portfolio Sharpe Ratio": "sharpe",
    "Portfolio Sortino Ratio": "sortino",
    "Max Drawdown": "caida_maxima",
}


def libro_del_motor(carpeta: pathlib.Path) -> str:
    return sorted(glob.glob(str(carpeta / "*_backtest_results.xlsx")))[-1]


def valor(carpeta: pathlib.Path) -> pandas.Series:
    hoja = pandas.read_excel(libro_del_motor(carpeta), sheet_name="portfolio_bench_total_value", header=2)
    return hoja.set_index(pandas.to_datetime(hoja["date"]))["Total_Portfolio_Value"].astype(float)


def resumen_del_motor(carpeta: pathlib.Path) -> dict:
    hoja = pandas.read_excel(libro_del_motor(carpeta), sheet_name="summary", header=1, usecols=[0, 1])
    hoja = hoja.dropna().set_index("Metric")["Portfolio"]
    return {nombre: float(hoja[metrica]) for metrica, nombre in METRICAS.items()}


def sortino(rendimiento: pandas.Series) -> float:
    crecimiento = float((1 + rendimiento).prod())
    anualizado = crecimiento ** (DIAS_POR_ANIO / len(rendimiento)) - 1
    abajo = rendimiento[rendimiento < 0]
    volatilidad_abajo = numpy.sqrt((abajo**2).sum() / len(rendimiento)) * DIAS_POR_ANIO**0.5

    return anualizado / volatilidad_abajo if volatilidad_abajo > 0 else numpy.nan


# Las cifras del motor, ventana completa y hasta 2025.
motor = []
for nombre, carpeta in LIBROS.items():
    fila = {"libro": nombre, **resumen_del_motor(carpeta)}
    hasta_2025 = carpeta.parent / (carpeta.name + "_hasta_2025")
    # Los cinco últimos métodos se corrieron solo en la ventana completa: su carpeta hasta 2025 está vacía.
    if glob.glob(str(hasta_2025 / "*_backtest_results.xlsx")):
        fila.update({f"{clave}_hasta_2025": cifra for clave, cifra in resumen_del_motor(hasta_2025).items()})
    motor.append(fila)
motor = pandas.DataFrame(motor).set_index("libro")

# Rendimiento diario de cada libro y del índice KN US Equity Core.
valores = pandas.DataFrame({nombre: valor(carpeta) for nombre, carpeta in LIBROS.items()}).dropna()
rendimientos = valores.pct_change(fill_method=None).iloc[1:]
indice = pandas.read_csv(INDICE, parse_dates=["m_date"]).set_index("m_date")["return"].astype(float)
rendimientos["kn_core"] = indice.reindex(rendimientos.index).fillna(0.0)

# Los semestres van de una fecha de operación a la siguiente; el último termina en el último día.
operaciones = pandas.to_datetime(pandas.read_csv(B2 / "influencia_quality_momentum.csv")["operacion"])
cortes = list(operaciones) + [rendimientos.index[-1] + pandas.Timedelta(days=1)]
filas_rendimiento = []
filas_sortino = []
for desde, hasta in zip(cortes[:-1], cortes[1:]):
    tramo = rendimientos[(rendimientos.index > desde) & (rendimientos.index <= hasta)]
    if len(tramo) == 0:
        continue
    etiqueta = {"operacion": desde.date(), "dias": len(tramo)}
    filas_rendimiento.append({**etiqueta, **((1 + tramo).prod() - 1).to_dict()})
    filas_sortino.append({**etiqueta, **{columna: sortino(tramo[columna]) for columna in tramo.columns}})
por_semestre = pandas.DataFrame(filas_rendimiento).set_index("operacion")
sortino_por_semestre = pandas.DataFrame(filas_sortino).set_index("operacion")

# Estadísticas por método sobre los semestres.
columnas = ["control", "mercado", "kn_core"] + METODOS
semestres = por_semestre[columnas]
ganador = semestres[METODOS].idxmax(axis=1)
perdedor = semestres[METODOS].idxmin(axis=1)
estadisticas = pandas.DataFrame(
    {
        "promedio": semestres.mean(),
        "mediana": semestres.median(),
        "peor": semestres.min(),
        "mejor": semestres.max(),
        "positivos": (semestres > 0).sum(),
        "gana_a_control": semestres.gt(semestres["control"], axis=0).sum(),
        "gana_a_kn_core": semestres.gt(semestres["kn_core"], axis=0).sum(),
        "mejor_metodo_del_semestre": ganador.value_counts().reindex(columnas).fillna(0).astype(int),
        "peor_metodo_del_semestre": perdedor.value_counts().reindex(columnas).fillna(0).astype(int),
        "sortino_semestral_mediano": sortino_por_semestre[columnas].median(),
    }
)
estadisticas = estadisticas.join(motor)
por_semestre["mejor_metodo"] = ganador
por_semestre["peor_metodo"] = perdedor

pandas.set_option("display.width", 300)
print(f"semestres: {len(por_semestre)}, de {por_semestre.index[0]} a {rendimientos.index[-1].date()}")
print(estadisticas.round(3).to_string())
print(por_semestre.round(3).to_string())
print(sortino_por_semestre.round(2).to_string())
estadisticas.to_csv(B2 / "metodos_lab" / "metodos_lab_estadisticas_semestrales.csv")
por_semestre.to_csv(B2 / "metodos_lab" / "metodos_lab_rendimiento_por_semestre.csv")
sortino_por_semestre.to_csv(B2 / "metodos_lab" / "metodos_lab_sortino_por_semestre.csv")
