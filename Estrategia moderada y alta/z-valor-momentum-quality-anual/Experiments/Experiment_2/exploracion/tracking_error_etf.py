# ruff: noqa
"""
Tracking error de los libros frente a MTUM, QUAL y un compuesto 50/50 de los dos, de 2013-12-02 a
2026-08-14 y hasta 2025-12-31. El tracking error del motor no sirve (redondea los rendimientos del
benchmark a 2 decimales), así que se calcula aquí con los rendimientos diarios del valor que dio el
motor: cifras derivadas. El compuesto se rebalancea cada día a 50 % y 50 %. Los ETFs son sus corridas
de un solo activo en el motor, con la misma reserva de efectivo y los mismos costos que los libros.
"""
import glob
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
B1 = RAIZ / "Experiments" / "Experiment_1" / "Backtest"
B2 = RAIZ / "Experiments" / "Experiment_2" / "Backtest"
INICIO = pandas.Timestamp("2013-12-02")
SIN_2026 = pandas.Timestamp("2025-12-31")
DIAS_POR_ANIO = 252
LIBROS = {
    "quality_momentum": B1 / "quality_momentum",
    "quality_solo": B1 / "quality_solo",
    "momentum_solo": B1 / "momentum_solo",
    "mercado": B1 / "mercado",
    "volumen_1_20_semestral": B2 / "exploracion" / "volumen_tope_20_piso_1",
    "volumen_1_20_63d": B2 / "exploracion" / "volumen_tope_20_piso_1_63d",
    "volumen_1_20_semestral_corrida_2013": B2 / "exploracion" / "volumen_tope_20_piso_1_desde_2013",
    "volumen_1_20_63d_corrida_2013": B2 / "exploracion" / "volumen_tope_20_piso_1_63d_desde_2013",
    "SPY": B2 / "referencias" / "spy_desde_2013",
    "MTUM": B2 / "referencias" / "mtum_desde_2013",
    "QUAL": B2 / "referencias" / "qual_desde_2013",
}


def valor(carpeta: pathlib.Path) -> pandas.Series:
    archivo = sorted(glob.glob(str(carpeta / "*_backtest_results.xlsx")))[-1]
    hoja = pandas.read_excel(archivo, sheet_name="portfolio_bench_total_value", header=2)
    return hoja.set_index(pandas.to_datetime(hoja["date"]))["Total_Portfolio_Value"].astype(float)


panel = pandas.DataFrame({libro: valor(carpeta) for libro, carpeta in LIBROS.items()})
panel = panel[panel.index >= INICIO].dropna()
rendimientos = panel.pct_change(fill_method=None).iloc[1:]
rendimientos["compuesto_50_50"] = 0.5 * rendimientos["MTUM"] + 0.5 * rendimientos["QUAL"]
filas = []
for ventana, hasta in [("2013_a_2026", panel.index[-1]), ("2013_a_2025", SIN_2026)]:
    tramo = rendimientos[rendimientos.index <= hasta]
    for referencia in ["MTUM", "QUAL", "compuesto_50_50"]:
        for libro in [columna for columna in tramo.columns if columna not in ("MTUM", "QUAL", "compuesto_50_50")]:
            activo = tramo[libro] - tramo[referencia]
            error = activo.std() * DIAS_POR_ANIO ** 0.5
            exceso = activo.mean() * DIAS_POR_ANIO
            filas.append({
                "ventana": ventana,
                "referencia": referencia,
                "libro": libro,
                "dias": len(activo),
                "tracking_error": error,
                "exceso_anual_medio": exceso,
                "ratio_de_informacion": exceso / error,
                "correlacion": tramo[libro].corr(tramo[referencia]),
            })
tabla = pandas.DataFrame(filas)
pandas.set_option("display.width", 220)
print(tabla.round(4).to_string(index=False))
tabla.to_csv(B2 / "referencias" / "tracking_error_etf.csv", index=False)
