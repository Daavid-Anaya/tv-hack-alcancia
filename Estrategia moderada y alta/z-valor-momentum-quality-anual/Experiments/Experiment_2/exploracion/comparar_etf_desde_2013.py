# ruff: noqa
"""
Los libros del Experimento 2 frente a MTUM y QUAL en la ventana del reporte de ETFs, 2013-12-02 a
2026-08-14: valor de 1 USD, multiplicador de 2026, periodos semestrales y años completos ganados.
Todo sale del valor diario que calculó el motor, así que son cifras derivadas.
"""
import glob
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
B2 = RAIZ / "Experiments" / "Experiment_2" / "Backtest"
INICIO = pandas.Timestamp("2013-12-02")
LIBROS = {
    "control": B2 / "control",
    "volumen_tope_20": B2 / "exploracion" / "volumen_tope_20",
    "volumen_tope_20_piso_1": B2 / "exploracion" / "volumen_tope_20_piso_1",
    "volumen_tope_20_piso_1_63d": B2 / "exploracion" / "volumen_tope_20_piso_1_63d",
    "mercado": RAIZ / "Experiments" / "Experiment_1" / "Backtest" / "mercado",
    "MTUM": B2 / "referencias" / "mtum_desde_2013",
    "QUAL": B2 / "referencias" / "qual_desde_2013",
    "SPY": B2 / "referencias" / "spy_desde_2013",
}


def valor(carpeta: pathlib.Path) -> pandas.Series:
    archivo = sorted(glob.glob(str(carpeta / "*_backtest_results.xlsx")))[-1]
    hoja = pandas.read_excel(archivo, sheet_name="portfolio_bench_total_value", header=2)
    return hoja.set_index(pandas.to_datetime(hoja["date"]))["Total_Portfolio_Value"].astype(float)


panel = pandas.DataFrame({libro: valor(carpeta) for libro, carpeta in LIBROS.items()})
panel = panel[panel.index >= INICIO].dropna()
base = panel / panel.iloc[0]
cierre_2025 = base[base.index <= "2025-12-31"].iloc[-1]
tabla = pandas.DataFrame({
    "valor_final": base.iloc[-1],
    "valor_2025": cierre_2025,
    "multiplicador_2026": base.iloc[-1] / cierre_2025,
})
fechas = pandas.to_datetime(
    pandas.read_csv(RAIZ / "Experiments" / "Experiment_2" / "Portfolio" / "control.csv", index_col=0).columns
)
fechas = [fecha for fecha in fechas if fecha >= INICIO]
cortes = [panel.index[panel.index.searchsorted(fecha)] for fecha in fechas] + [panel.index[-1]]
periodos = pandas.DataFrame(
    [panel.loc[hasta] / panel.loc[desde] - 1 for desde, hasta in zip(cortes[:-1], cortes[1:])]
)
anuales = panel.groupby(panel.index.year).last()
anuales = anuales.pct_change().loc[2014:2025]
for etf in ["MTUM", "QUAL", "SPY"]:
    tabla[f"periodos_gana_{etf}"] = (periodos.gt(periodos[etf], axis=0)).sum()
    tabla[f"anios_gana_{etf}"] = (anuales.gt(anuales[etf], axis=0)).sum()
print("periodos:", len(periodos), "· años completos:", len(anuales), "· de", panel.index[0].date(), "a", panel.index[-1].date())
print(tabla.round(2).to_string())
