# ruff: noqa
"""
¿El desempleo o las tasas del Tesoro dicen qué factor gana el semestre siguiente? Baja de FRED (sin
llave) el desempleo (UNRATE), el T-bill a 3 meses (DGS3MO) y el bono a 10 años (DGS10) a
Data/Macro/, y mide seis indicadores con lo que se sabía el día de la decisión contra la ventaja de
`momentum_solo` sobre `quality_solo` en el semestre siguiente. La expectativa se escribió en
JOURNAL_2.md antes de bajar los datos. Con --sin-bajar usa los archivos ya bajados.
"""
import pathlib
import sys
import urllib.request

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
MACRO = RAIZ / "Data" / "Macro"
SERIES = ["UNRATE", "DGS3MO", "DGS10"]
CORTE = pandas.Timestamp("2015-06-01")

if "--sin-bajar" not in sys.argv:
    MACRO.mkdir(parents=True, exist_ok=True)
    for serie in SERIES:
        urllib.request.urlretrieve(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={serie}", MACRO / f"{serie}.csv")


def leer(serie: str) -> pandas.Series:
    tabla = pandas.read_csv(MACRO / f"{serie}.csv")
    fechas = pandas.to_datetime(tabla.iloc[:, 0])
    valores = pandas.to_numeric(tabla.iloc[:, 1], errors="coerce")
    return pandas.Series(valores.to_numpy(), index=fechas).dropna()


desempleo = leer("UNRATE")
tbill = leer("DGS3MO")
bono = leer("DGS10")
decisiones = pandas.read_parquet(RAIZ / "Data" / "Refinery" / "pesos_senales.parquet")["fecha"].sort_values().reset_index(drop=True)
semestres = pandas.read_csv(RAIZ / "Experiments" / "Experiment_2" / "Backtest" / "factor_ganador_por_semestre.csv")
assert len(decisiones) == len(semestres)

filas = []
for decision in decisiones:
    # El desempleo de un mes se publica a principios del siguiente: el día de la decisión se conoce
    # el del mes anterior, y no el del mes en curso.
    publicado = desempleo[desempleo.index < decision.replace(day=1)]
    tasa_corta = tbill[tbill.index <= decision]
    hace_seis = tbill[tbill.index <= decision - pandas.DateOffset(months=6)]
    filas.append({
        "decision": decision,
        "desempleo": publicado.iloc[-1],
        "desempleo_cambio_12m": publicado.iloc[-1] - publicado.iloc[-13],
        "tbill_3m": tasa_corta.iloc[-1],
        "bono_10a": bono[bono.index <= decision].iloc[-1],
        "tbill_cambio_6m": tasa_corta.iloc[-1] - hace_seis.iloc[-1],
    })
macro = pandas.DataFrame(filas)
macro["pendiente_10a_3m"] = macro["bono_10a"] - macro["tbill_3m"]
tabla = pandas.concat([semestres.reset_index(drop=True), macro], axis=1)
tabla["momentum_gana"] = tabla["momentum_menos_quality"] > 0
antes = pandas.to_datetime(tabla["desde"]) < CORTE
INDICADORES = ["desempleo", "desempleo_cambio_12m", "tbill_3m", "bono_10a", "pendiente_10a_3m", "tbill_cambio_6m"]
resumen = []
for indicador in INDICADORES:
    resumen.append({
        "indicador": indicador,
        "spearman_todos": tabla[indicador].corr(tabla["momentum_menos_quality"], method="spearman"),
        "spearman_antes_2015": tabla.loc[antes, indicador].corr(tabla.loc[antes, "momentum_menos_quality"], method="spearman"),
        "spearman_desde_2015": tabla.loc[~antes, indicador].corr(tabla.loc[~antes, "momentum_menos_quality"], method="spearman"),
    })
resumen = pandas.DataFrame(resumen)
pandas.set_option("display.width", 250)
print(resumen.round(3).to_string(index=False))
print("umbral de ruido aproximado, 2/raiz(45):", round(2 / 45 ** 0.5, 2))
# Las dos reglas que la expectativa nombra, sin umbral ajustado: el signo del cambio del desempleo y
# la curva invertida o no.
tabla["desempleo_sube"] = tabla["desempleo_cambio_12m"] > 0
tabla["curva_invertida"] = tabla["pendiente_10a_3m"] <= 0
for regla in ["desempleo_sube", "curva_invertida"]:
    print(pandas.crosstab(tabla[regla], tabla["ganador"], margins=True).to_string())
    print(tabla.groupby(regla)["momentum_menos_quality"].agg(["mean", "median", "count"]).round(4).to_string())
columnas = ["desde", "ganador", "momentum_menos_quality"] + INDICADORES
print(tabla[columnas].round(3).to_string(index=False))
tabla.to_csv(RAIZ / "Experiments" / "Experiment_2" / "Backtest" / "macro_y_factor_ganador.csv", index=False)
