# ruff: noqa
"""
Medición del paso 3, antes de cualquier blueprint de stop loss: cuando una acción del libro
`quality_momentum` (Experimento 1) cae dentro de su semestre, ¿sigue cayendo o se recupera antes del
siguiente rebalanceo? Si en promedio se recupera, un stop loss vende en el fondo y pierde.

No construye ningún libro ni corre el motor. Lee los pesos del Experimento 1, los precios ajustados
que el motor ya usa (`Data/Curator/Time_Series/`) y la volatilidad de 3 años de la Refinery.

Cada posición entra al VWAP ajustado del día de operación y sale al VWAP ajustado del siguiente día
de operación (el último semestre, al cierre del último día). Un disparo es el primer cierre en que
la caída desde la entrada llega al umbral; la venta sería al VWAP del día siguiente, así que nada
mira adelante. Lo que se mide es el rendimiento que el stop dejaría pasar: del precio de venta al de
salida. Los umbrales se leen como curva: fijos (10 % a 30 %) y escalados por la volatilidad de cada
acción (1, 1.5 y 2 desviaciones de un semestre). Todo es derivado y bruto de costos. El mercado es el índice KN US Equity Core.
"""
import pathlib
import sys

import numpy
import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
SERIES = RAIZ / "Data" / "Curator" / "Time_Series"
SALIDA = RAIZ / "Data" / "Analyzer"
SALIDA.mkdir(parents=True, exist_ok=True)
PESOS = RAIZ / "Experiments" / "Experiment_1" / "Portfolio" / "quality_momentum.csv"
FIJOS = [0.10, 0.15, 0.20, 0.25, 0.30]
ESCALADOS = [1.0, 1.5, 2.0]
UMBRALES_LIBRO = [0.10, 0.15, 0.20]
CORTE_MITADES = pandas.Timestamp("2015-06-01")


def leer_precios(ticker: str) -> pandas.DataFrame:
    datos = pandas.read_csv(SERIES / f"{ticker}.csv", parse_dates=["m_date"]).set_index("m_date")
    return datos[["c_vwap_dividend_and_split_adjusted", "m_close_dividend_and_split_adjusted"]].rename(
        columns={"c_vwap_dividend_and_split_adjusted": "vwap", "m_close_dividend_and_split_adjusted": "cierre"}
    )


def primer_disparo(tramo: pandas.DataFrame, entrada: float, umbral: float) -> int | None:
    caida = tramo["cierre"] / entrada - 1
    tocados = numpy.flatnonzero((caida <= -umbral).to_numpy())
    # El disparo del último día no se puede ejecutar dentro del semestre.
    validos = tocados[tocados < len(tramo) - 1]
    return int(validos[0]) if len(validos) else None


pesos = pandas.read_csv(PESOS).set_index("Ticker")
operaciones = pandas.to_datetime(pesos.columns)
pesos.columns = operaciones
# El mercado es el índice KN US Equity Core (regla del dueño, 2026-11-13): su nivel, desde sus
# rendimientos diarios, en cada día hábil (los días sin dato toman el último nivel). El índice no
# tiene VWAP: su nivel hace de precio de entrada y de cierre.
FIN_DE_DATOS = pandas.Timestamp("2026-08-14")
_kn = pandas.read_csv(
    RAIZ / "Data" / "Curator" / "Benchmarks" / "KN_US_Equity_Core" / "KN_US_Equity_Core_Returns_Daily.csv",
    parse_dates=["m_date"],
).set_index("m_date")["return"].astype(float)
_nivel = (1 + _kn.fillna(0.0)).cumprod()
_dias = _nivel.index.union(pandas.bdate_range("2003-01-01", FIN_DE_DATOS))
_nivel = _nivel.reindex(_dias).ffill().loc[:FIN_DE_DATOS]
mercado = pandas.DataFrame({"vwap": _nivel, "cierre": _nivel})
fin_de_datos = FIN_DE_DATOS
puntajes = pandas.read_parquet(RAIZ / "Data" / "Refinery" / "panel_puntajes.parquet")
volatilidad = puntajes.set_index(["fecha", "main_identifier"])["r_volatilidad_semanal_3a"]
fechas_decision = sorted(puntajes["fecha"].unique())

eventos = []
posiciones = []
libros = []
for numero, entrada_fecha in enumerate(operaciones):
    salida_fecha = operaciones[numero + 1] if numero + 1 < len(operaciones) else fin_de_datos
    decision = max(fecha for fecha in fechas_decision if fecha < entrada_fecha)
    mitad = "primera" if entrada_fecha < CORTE_MITADES else "segunda"
    tenidas = pesos.index[pesos[entrada_fecha] > 0]
    caminos = {}
    for ticker in tenidas:
        precios = leer_precios(ticker)
        tramo = precios[(precios.index >= entrada_fecha) & (precios.index <= salida_fecha)]
        if tramo.empty or tramo.index[0] != entrada_fecha:
            continue
        entrada = tramo["vwap"].iloc[0]
        # Sale al VWAP del siguiente día de operación, o al último cierre si deja de cotizar antes.
        if tramo.index[-1] == salida_fecha and numero + 1 < len(operaciones):
            salida = tramo["vwap"].iloc[-1]
            camino = tramo.iloc[:-1]
        else:
            salida = tramo["cierre"].iloc[-1]
            camino = tramo
        caminos[ticker] = camino["cierre"] / entrada
        sigma_anual = volatilidad.get((decision, ticker), numpy.nan)
        posiciones.append(
            {"operacion": entrada_fecha, "mitad": mitad, "ticker": ticker, "rendimiento_semestre": salida / entrada - 1}
        )
        umbrales = [("fijo", umbral, umbral) for umbral in FIJOS]
        if numpy.isfinite(sigma_anual):
            umbrales += [("volatilidad", k, k * sigma_anual * numpy.sqrt(0.5)) for k in ESCALADOS]
        for tipo, parametro, umbral in umbrales:
            dia = primer_disparo(camino, entrada, umbral)
            if dia is None:
                continue
            fecha_disparo = camino.index[dia]
            venta = tramo["vwap"].iloc[dia + 1]
            fecha_venta = tramo.index[dia + 1]
            mercado_tramo = mercado[(mercado.index >= fecha_venta) & (mercado.index <= salida_fecha)]
            mercado_desde_entrada = mercado.loc[fecha_disparo, "cierre"] / mercado.loc[entrada_fecha, "vwap"] - 1
            eventos.append(
                {
                    "operacion": entrada_fecha,
                    "mitad": mitad,
                    "ticker": ticker,
                    "tipo": tipo,
                    "parametro": parametro,
                    "umbral": umbral,
                    "fecha_disparo": fecha_disparo,
                    "rendimiento_semestre": salida / entrada - 1,
                    "con_stop": venta / entrada - 1,
                    "despues_del_disparo": salida / venta - 1,
                    "mercado_despues": mercado_tramo["vwap"].iloc[-1] / mercado_tramo["vwap"].iloc[0] - 1,
                    "mercado_cayo_10": mercado_desde_entrada <= -0.10,
                }
            )
    # El libro a peso igual sin rebalancear dentro del semestre, y su caída desde la entrada.
    camino_libro = pandas.DataFrame(caminos).ffill().mean(axis=1)
    mercado_semestre = mercado[(mercado.index >= entrada_fecha) & (mercado.index <= salida_fecha)]
    final_libro = numpy.mean([fila["rendimiento_semestre"] for fila in posiciones if fila["operacion"] == entrada_fecha])
    for umbral in UMBRALES_LIBRO:
        tocados = numpy.flatnonzero((camino_libro - 1 <= -umbral).to_numpy())
        if len(tocados) == 0:
            continue
        fecha_disparo = camino_libro.index[tocados[0]]
        nivel = camino_libro.iloc[tocados[0]]
        libros.append(
            {
                "operacion": entrada_fecha,
                "umbral_libro": umbral,
                "fecha_disparo": fecha_disparo,
                "nivel_al_disparo": nivel - 1,
                "rendimiento_semestre": final_libro,
                "despues_del_disparo": (1 + final_libro) / nivel - 1,
                "mercado_despues": mercado_semestre["vwap"].iloc[-1] / mercado_semestre.loc[fecha_disparo, "cierre"] - 1,
            }
        )

eventos = pandas.DataFrame(eventos)
posiciones = pandas.DataFrame(posiciones)
libros = pandas.DataFrame(libros)
eventos["ganancia_del_stop"] = eventos["con_stop"] - eventos["rendimiento_semestre"]
eventos["exceso_despues"] = eventos["despues_del_disparo"] - eventos["mercado_despues"]


def resumen(grupo: pandas.DataFrame) -> pandas.Series:
    return pandas.Series(
        {
            "disparos": len(grupo),
            "parte_de_posiciones": len(grupo) / len(posiciones),
            "despues_media": grupo["despues_del_disparo"].mean(),
            "despues_mediana": grupo["despues_del_disparo"].median(),
            "despues_positivo": (grupo["despues_del_disparo"] > 0).mean(),
            "exceso_vs_mercado_media": grupo["exceso_despues"].mean(),
            "ganancia_del_stop_media": grupo["ganancia_del_stop"].mean(),
            "ganancia_por_posicion_del_libro": grupo["ganancia_del_stop"].sum() / len(posiciones),
        }
    )


curva = eventos.groupby(["tipo", "parametro"]).apply(resumen, include_groups=False)
por_mitad = eventos.groupby(["tipo", "parametro", "mitad"]).apply(resumen, include_groups=False)
por_mercado = eventos.groupby(["tipo", "parametro", "mercado_cayo_10"]).apply(resumen, include_groups=False)
pandas.set_option("display.width", 250)
print(f"posiciones: {len(posiciones)} en {posiciones['operacion'].nunique()} semestres")
print("\n== Curva de umbrales, todas las posiciones")
print(curva.round(3).to_string())
print("\n== Por mitad")
print(por_mitad.round(3).to_string())
print("\n== Según si el mercado ya había caído 10 % al disparo")
print(por_mercado.round(3).to_string())
print("\n== El libro entero")
print(libros.round(3).to_string(index=False))
eventos.to_csv(SALIDA / "caidas_eventos.csv", index=False)
curva.to_csv(SALIDA / "caidas_curva.csv")
por_mitad.to_csv(SALIDA / "caidas_por_mitad.csv")
libros.to_csv(SALIDA / "caidas_libro.csv", index=False)
