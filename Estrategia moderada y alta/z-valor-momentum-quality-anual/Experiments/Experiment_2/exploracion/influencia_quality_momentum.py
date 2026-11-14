# ruff: noqa
"""
Cuánto influyó Quality y cuánto Momentum en cada rebalanceo de `quality_momentum` (el libro del
Experimento 1, que el control del 2 reproduce). El puntaje compuesto es la suma de los cinco z-scores
con pesos HRP calculados en cada fecha, así que se parte exacto en una parte de Quality y una de
Momentum. Por fecha se mide: el peso HRP de cada bloque; qué parte de la dispersión del puntaje entre
las elegibles viene de cada uno (cov(parte, puntaje) / var(puntaje), que suma uno); cuánto del
puntaje de las 20 elegidas viene de cada uno; cuántas de las 20 tienen más puntaje de Quality que de
Momentum; y cuántas estarían también en el top 20 de cada factor solo. Lee archivos del refinador y
del libro; no corre el motor.
"""
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
REFINERY = RAIZ / "Data" / "Refinery"
QUALITY = ["r_z_roe", "r_z_apalancamiento", "r_z_variabilidad"]
MOMENTUM = ["r_z_ra_12_1", "r_z_ra_6_1"]
COMPUESTO = "r_puntaje_quality_momentum"
CORTE = pandas.Timestamp("2015-06-01")

pesos = pandas.read_parquet(REFINERY / "pesos_senales.parquet").sort_values("fecha").reset_index(drop=True)
panel = pandas.read_parquet(REFINERY / "panel_puntajes.parquet")
libro = pandas.read_csv(RAIZ / "Experiments" / "Experiment_2" / "Portfolio" / "control.csv", index_col=0)
operaciones = list(libro.columns)
assert len(operaciones) == len(pesos)

filas = []
for posicion, registro in pesos.iterrows():
    fecha = registro["fecha"]
    grupo = panel[panel["fecha"] == fecha].dropna(subset=[COMPUESTO]).set_index("main_identifier")
    w = {senal: registro[f"{COMPUESTO}|{senal}"] for senal in QUALITY + MOMENTUM}
    presentes = grupo[QUALITY + MOMENTUM].notna()
    peso_presente = sum(presentes[senal] * w[senal] for senal in w)
    parte_quality = sum(grupo[senal].fillna(0.0) * w[senal] for senal in QUALITY) / peso_presente
    parte_momentum = sum(grupo[senal].fillna(0.0) * w[senal] for senal in MOMENTUM) / peso_presente
    assert ((parte_quality + parte_momentum - grupo[COMPUESTO]).abs() < 1e-9).all()
    varianza = grupo[COMPUESTO].var()
    tenidas = libro.index[libro[operaciones[posicion]] > 0]
    elegidas = grupo.loc[grupo.index.intersection(tenidas)]
    top_quality = set(grupo["r_puntaje_quality"].nlargest(20).index)
    top_momentum = set(grupo["r_puntaje_momentum"].nlargest(20).index)
    media_quality = parte_quality.loc[elegidas.index].mean()
    media_momentum = parte_momentum.loc[elegidas.index].mean()
    filas.append({
        "operacion": operaciones[posicion],
        "elegibles": len(grupo),
        "peso_hrp_quality": sum(w[senal] for senal in QUALITY),
        "peso_hrp_momentum": sum(w[senal] for senal in MOMENTUM),
        "dispersion_quality": parte_quality.cov(grupo[COMPUESTO]) / varianza,
        "dispersion_momentum": parte_momentum.cov(grupo[COMPUESTO]) / varianza,
        "puntaje_20_quality": media_quality,
        "puntaje_20_momentum": media_momentum,
        "parte_quality_del_puntaje_20": media_quality / (media_quality + media_momentum),
        "elegidas": len(elegidas),
        "llevadas_por_quality": int((parte_quality.loc[elegidas.index] > parte_momentum.loc[elegidas.index]).sum()),
        "en_top_20_quality": len(top_quality & set(elegidas.index)),
        "en_top_20_momentum": len(top_momentum & set(elegidas.index)),
        "rho_quality_momentum": registro["rho_quality_momentum"],
    })
tabla = pandas.DataFrame(filas)
tabla["mitad"] = pandas.to_datetime(tabla["operacion"]).map(lambda fecha: "antes de 2015" if fecha < CORTE else "desde 2015")
pandas.set_option("display.width", 250)
print(tabla.round(3).to_string(index=False))
columnas = [columna for columna in tabla.columns if columna not in ("operacion", "mitad")]
print(tabla[columnas].mean().round(3).to_string())
print(tabla.groupby("mitad")[columnas].mean().round(3).T.to_string())
tabla.to_csv(RAIZ / "Experiments" / "Experiment_2" / "Backtest" / "influencia_quality_momentum.csv", index=False)
