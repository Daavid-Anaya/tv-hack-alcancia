# ruff: noqa
"""
Qué factor convenía cada semestre: los rendimientos por rebalanceo de `quality_momentum`,
`quality_solo` y `momentum_solo` (del resumen del Experimento 1, derivados del valor diario del
motor) junto a la influencia de cada factor en la selección (`influencia_quality_momentum.py`).
Responde si el peso del HRP apuntó al factor que después ganó, y cuánto valía acertar. El acierto
perfecto se calcula con lo que pasó después: es retrospectivo y no se puede operar.
"""
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
semestres = pandas.read_excel(
    RAIZ / "Experiments" / "Experiment_1" / "Backtest" / "resumen_experimento_1.xlsx", sheet_name="por_rebalanceo"
)
influencia = pandas.read_csv(RAIZ / "Experiments" / "Experiment_2" / "Backtest" / "influencia_quality_momentum.csv")
semestres["desde"] = pandas.to_datetime(semestres["desde"]).dt.strftime("%Y-%m-%d")
tabla = semestres.merge(influencia, left_on="desde", right_on="operacion", how="inner")
assert len(tabla) == 45
tabla["ganador"] = (tabla["quality_solo"] > tabla["momentum_solo"]).map({True: "Quality", False: "Momentum"})
tabla["guiado_por"] = (tabla["parte_quality_del_puntaje_20"] > 0.5).map({True: "Quality", False: "Momentum"})
tabla["reparto"] = (tabla["peso_hrp_quality"] < 0.6).map({True: "bajo", False: "alto"})
tabla["momentum_menos_quality"] = tabla["momentum_solo"] - tabla["quality_solo"]
mejor = tabla[["quality_solo", "momentum_solo"]].max(axis=1)
peor = tabla[["quality_solo", "momentum_solo"]].min(axis=1)
tabla["posicion"] = "entre los dos"
tabla.loc[tabla["quality_momentum"] > mejor, "posicion"] = "arriba de los dos"
tabla.loc[tabla["quality_momentum"] < peor, "posicion"] = "debajo de los dos"
tabla["acerto"] = tabla["ganador"] == tabla["guiado_por"]

def crecimiento(serie):
    return float((1 + serie).prod())

print("ganador:", tabla["ganador"].value_counts().to_dict())
print(tabla.groupby("mitad")["ganador"].value_counts().unstack().to_string())
print("posición de quality_momentum:", tabla["posicion"].value_counts().to_dict())
print(pandas.crosstab(tabla["guiado_por"], tabla["ganador"], margins=True).to_string())
print("aciertos:", int(tabla["acerto"].sum()), "de", len(tabla))
print(pandas.crosstab(tabla["reparto"], tabla["ganador"], margins=True).to_string())
print(tabla.groupby("reparto")[["quality_momentum", "quality_solo", "momentum_solo", "momentum_menos_quality"]].mean().round(4).to_string())
print(tabla.groupby("reparto")[["quality_momentum", "quality_solo", "momentum_solo", "momentum_menos_quality"]].median().round(4).to_string())
print("spearman parte_quality vs (quality - momentum):", round(tabla["parte_quality_del_puntaje_20"].corr(-tabla["momentum_menos_quality"], method="spearman"), 3))
print("spearman peso_hrp vs (quality - momentum):", round(tabla["peso_hrp_quality"].corr(-tabla["momentum_menos_quality"], method="spearman"), 3))
print("crecimiento: QM", round(crecimiento(tabla["quality_momentum"]), 2), "Q", round(crecimiento(tabla["quality_solo"]), 2), "M", round(crecimiento(tabla["momentum_solo"]), 2), "mejor de los dos (retrospectivo)", round(crecimiento(mejor), 2), "peor", round(crecimiento(peor), 2))
for mitad, grupo in tabla.groupby("mitad"):
    print(mitad, "QM", round(crecimiento(grupo["quality_momentum"]), 2), "Q", round(crecimiento(grupo["quality_solo"]), 2), "M", round(crecimiento(grupo["momentum_solo"]), 2))
# el ganador del semestre anterior: ¿se repite?
tabla["ganador_anterior"] = tabla["ganador"].shift()
repite = (tabla["ganador"] == tabla["ganador_anterior"]).iloc[1:]
print("el ganador se repite el semestre siguiente:", int(repite.sum()), "de", len(repite))
pandas.set_option("display.width", 250)
columnas = ["desde", "reparto", "parte_quality_del_puntaje_20", "quality_momentum", "quality_solo", "momentum_solo", "ganador", "guiado_por", "posicion"]
print(tabla[columnas].round(3).to_string(index=False))
tabla.to_csv(RAIZ / "Experiments" / "Experiment_2" / "Backtest" / "factor_ganador_por_semestre.csv", index=False)
