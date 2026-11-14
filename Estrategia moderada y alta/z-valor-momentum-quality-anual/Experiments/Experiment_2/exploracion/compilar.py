# ruff: noqa
"""
Junta las cifras del motor de todas las corridas del Experimento 2 (y `mercado` del 1): CAGR,
volatilidad, Sharpe, Sortino, caída máxima, Alpha contra MERCADO y valor final. Agrega el exceso de
CAGR contra el control y contra SPY en la misma ventana (resta de dos cifras del motor) y, por
semestre, el exceso derivado del valor diario. Escribe todo en Backtest/resumen_completo.xlsx.
"""
import glob
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
B2 = RAIZ / "Experiments" / "Experiment_2" / "Backtest"
LIBROS = {
    "control": B2,
    "escalonado": B2,
    "volumen_tope_10": B2,
    "volumen_raiz": B2,
    "volumen_sin_tope": B2,
    "volumen_raiz_20_1": B2 / "exploracion",
    "volumen_log": B2 / "exploracion",
    "volumen_log_miles": B2 / "exploracion",
    "volumen_log_millones": B2 / "exploracion",
    "volumen_tope_20": B2 / "exploracion",
    "volumen_tope_20_piso_1": B2 / "exploracion",
    "volumen_tope_20_piso_1_63d": B2 / "exploracion",
    "escalonado_grupos": B2 / "exploracion",
    "escalonado_lugar": B2 / "exploracion",
    "spy": B2 / "referencias",
    "spy_desde_2013": B2 / "referencias",
    "mtum_desde_2013": B2 / "referencias",
    "qual_desde_2013": B2 / "referencias",
}
VENTANAS = ["", "_mitad_1", "_mitad_2", "_hasta_2025", "_mitad_2_hasta_2025"]
CAMPOS = {
    "Annualized Return (CAGR)": "cagr",
    "Annualized Volatility": "volatilidad",
    "Portfolio Sharpe Ratio": "sharpe",
    "Portfolio Sortino Ratio": "sortino",
    "Max Drawdown": "caida_maxima",
    "Alpha": "alpha_vs_mercado",
    "End Balance": "valor_final",
}


def reporte(carpeta: pathlib.Path) -> pathlib.Path | None:
    archivos = sorted(glob.glob(str(carpeta / "*_backtest_results.xlsx")))
    return pathlib.Path(archivos[-1]) if archivos else None


def resumen(archivo: pathlib.Path) -> dict:
    hoja = pandas.read_excel(archivo, sheet_name="summary", header=None)
    cifras = hoja.iloc[2:19, [0, 1]].dropna().set_index(0)[1]
    return {nuevo: float(cifras[viejo]) for viejo, nuevo in CAMPOS.items() if viejo in cifras}


def valor(archivo: pathlib.Path) -> pandas.Series:
    hoja = pandas.read_excel(archivo, sheet_name="portfolio_bench_total_value", header=2)
    return hoja.set_index(pandas.to_datetime(hoja["date"]))["Total_Portfolio_Value"].astype(float)


filas = []
for libro, carpeta in LIBROS.items():
    for ventana in VENTANAS:
        archivo = reporte(carpeta / f"{libro}{ventana}")
        if archivo is None:
            continue
        filas.append({"libro": libro, "ventana": ventana or "_completa", **resumen(archivo)})
mercado = reporte(RAIZ / "Experiments" / "Experiment_1" / "Backtest" / "mercado")
filas.append({"libro": "mercado", "ventana": "_completa", **resumen(mercado)})
tabla = pandas.DataFrame(filas)
control = tabla[tabla["libro"] == "control"].set_index("ventana")["cagr"]
spy = tabla[tabla["libro"] == "spy"].set_index("ventana")["cagr"]
tabla["exceso_cagr_vs_control"] = tabla["cagr"] - tabla["ventana"].map(control)
tabla["exceso_cagr_vs_spy"] = tabla["cagr"] - tabla["ventana"].map(spy)

# Por semestre: del cierre de un día de operación al cierre del siguiente, en la ventana completa.
diarios = {
    libro: valor(reporte(carpeta / libro))
    for libro, carpeta in LIBROS.items()
    if reporte(carpeta / libro) is not None and "desde_2013" not in libro
}
diarios["mercado"] = valor(mercado)
panel = pandas.DataFrame(diarios).dropna()
fechas = pandas.to_datetime(
    pandas.read_csv(RAIZ / "Experiments" / "Experiment_2" / "Portfolio" / "control.csv", index_col=0).columns
)
dias = [panel.index[panel.index.searchsorted(fecha)] for fecha in fechas]
cortes = [*dias, panel.index[-1]]
semestres = pandas.DataFrame(
    [panel.loc[hasta] / panel.loc[desde] - 1 for desde, hasta in zip(cortes[:-1], cortes[1:])],
    index=[desde.date() for desde in cortes[:-1]],
)
antes = semestres.index < pandas.Timestamp("2015-06-01").date()
resumen_semestres = []
for libro in semestres.columns:
    for rival in ["control", "spy", "mercado"]:
        if libro == rival:
            continue
        exceso = (semestres[libro] - semestres[rival]) * 100
        resumen_semestres.append(
            {
                "libro": libro,
                "contra": rival,
                "gana": int((exceso > 0).sum()),
                "gana_antes_2015": int((exceso[antes] > 0).sum()),
                "gana_desde_2015": int((exceso[~antes] > 0).sum()),
                "exceso_mediano_puntos": exceso.median(),
                "exceso_medio_puntos": exceso.mean(),
            }
        )
por_semestre = pandas.DataFrame(resumen_semestres)

with pandas.ExcelWriter(B2 / "resumen_completo.xlsx") as escritor:
    tabla.to_excel(escritor, sheet_name="motor", index=False)
    semestres.to_excel(escritor, sheet_name="semestres")
    por_semestre.to_excel(escritor, sheet_name="exceso_por_semestre", index=False)

pandas.set_option("display.width", 250)
pandas.set_option("display.max_rows", 200)
sys.stdout.reconfigure(encoding="utf-8")
print(tabla.round(4).to_string(index=False))
print()
print(por_semestre.round(2).to_string(index=False))
