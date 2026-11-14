# ruff: noqa
"""
Medición del paso 3, antes de cualquier blueprint de salida dentro del semestre: dos señales de
salida aplicadas a las posiciones del libro `quality_momentum` (Experimento 1), sin construir ningún
libro ni correr el motor.

1. **La bandera de volatilidad bajista**: al cierre de un día, la acción tiene a la vez una
   volatilidad de rango de 10 días (Parkinson, con máximo y mínimo ajustados por splits: su cociente no
   cambia con el ajuste por dividendos, que en esta base viene vacío) con z robusto ≥ k, un
   Sortino de 10 días negativo y un rendimiento de 5 días con z robusto ≤ −k. Los z robustos son
   (x − mediana) / (1.4826 · MAD) dentro de la población con puntaje de la fecha de decisión del
   semestre, de la que elige la regla. k = 1.5, 2.0 y 2.5, leída como curva.
2. **El golden cross como stop**: la media de 50 días del cierre ajustado cruza por debajo de la de
   200 días (evento), o está por debajo (estado). Por acción y, aparte, para el mercado (el índice
   KN US Equity Core), que vendería el libro entero.

Cada disparo al cierre de un día vende al VWAP ajustado del día hábil siguiente, así que nada mira
adelante. Se mide lo que la acción hizo después, hasta el VWAP del siguiente día de operación (el
último semestre, hasta el último cierre). Los precios salen de la base de Sharadar, solo leída; son
los mismos que el motor usa. El mercado es el índice KN US Equity Core. Todo es derivado y
bruto de costos.
"""
import pathlib
import sys

import numpy
import pandas
import pyarrow.parquet

RAIZ = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(RAIZ / "Data"))
import curator  # noqa: E402

SHARADAR = pathlib.Path(curator.CARPETA_SHARADAR)
SALIDA = RAIZ / "Data" / "Analyzer"
SALIDA.mkdir(parents=True, exist_ok=True)
COLUMNAS = {
    "m_date": "fecha",
    "m_high_split_adjusted": "maximo",
    "m_low_split_adjusted": "minimo",
    "m_close_dividend_and_split_adjusted": "cierre",
    "c_vwap_dividend_and_split_adjusted": "vwap",
}
DESDE = pandas.Timestamp("2003-01-01")
CORTE_MITADES = pandas.Timestamp("2015-06-01")
NIVELES = [1.5, 2.0, 2.5]


def leer(archivo: str) -> pandas.DataFrame:
    tabla = pyarrow.parquet.read_table(SHARADAR / f"{archivo}.parquet", columns=list(COLUMNAS)).to_pandas()
    tabla = tabla.rename(columns=COLUMNAS)
    tabla["fecha"] = pandas.to_datetime(tabla["fecha"])
    for columna in ["maximo", "minimo", "cierre", "vwap"]:
        tabla[columna] = pandas.to_numeric(tabla[columna], errors="coerce").astype(float)
    tabla = tabla[tabla["fecha"] >= DESDE].dropna(subset=["cierre", "vwap"])
    return tabla.set_index("fecha").sort_index()


def z_robusto(tabla: pandas.DataFrame) -> pandas.DataFrame:
    mediana = tabla.median(axis=1)
    mad = tabla.sub(mediana, axis=0).abs().median(axis=1) * 1.4826
    return tabla.sub(mediana, axis=0).div(mad.replace(0, numpy.nan), axis=0)


# --- Datos -------------------------------------------------------------------------------------
pesos = pandas.read_csv(RAIZ / "Experiments" / "Experiment_1" / "Portfolio" / "quality_momentum.csv").set_index("Ticker")
pesos.columns = pandas.to_datetime(pesos.columns)
operaciones = list(pesos.columns)
puntajes = pandas.read_parquet(RAIZ / "Data" / "Refinery" / "panel_puntajes.parquet", columns=["fecha", "main_identifier"])
fechas_decision = sorted(puntajes["fecha"].unique())
maestro = pandas.read_csv(RAIZ / "Universe" / "Security_Master.csv")
archivo_de = maestro.set_index("main_identifier")["archivo"].dropna()
necesarios = sorted(set(puntajes["main_identifier"]) | set(pesos.index))
datos = {}
for ticker in necesarios:
    if ticker in archivo_de and (SHARADAR / f"{archivo_de[ticker]}.parquet").exists():
        tabla = leer(archivo_de[ticker])
        if not tabla.empty:
            datos[ticker] = tabla
print(f"acciones leídas: {len(datos)} de {len(necesarios)}", flush=True)
cierre = pandas.DataFrame({ticker: tabla["cierre"] for ticker, tabla in datos.items()}).sort_index()
vwap = pandas.DataFrame({ticker: tabla["vwap"] for ticker, tabla in datos.items()}).reindex(cierre.index)
maximo = pandas.DataFrame({ticker: tabla["maximo"] for ticker, tabla in datos.items()}).reindex(cierre.index)
minimo = pandas.DataFrame({ticker: tabla["minimo"] for ticker, tabla in datos.items()}).reindex(cierre.index)
kn_core = pandas.read_csv(
    RAIZ / "Data" / "Curator" / "Benchmarks" / "KN_US_Equity_Core" / "KN_US_Equity_Core_Returns_Daily.csv",
    parse_dates=["m_date"],
).set_index("m_date")["return"].astype(float)
nivel_kn = (1 + kn_core.fillna(0.0)).cumprod()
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
fin_de_datos = FIN_DE_DATOS
calendario = cierre.index[(cierre.index >= pandas.Timestamp("2004-05-01")) & (cierre.index <= FIN_DE_DATOS)]
_en_calendario = _nivel.reindex(calendario).ffill()
mercado = pandas.DataFrame(
    {"c_vwap_dividend_and_split_adjusted": _en_calendario, "m_close_dividend_and_split_adjusted": _en_calendario}
)

# --- Señales -----------------------------------------------------------------------------------
rendimiento = cierre.pct_change(fill_method=None)
rango = numpy.log(maximo / minimo) ** 2
volatilidad_rango = numpy.sqrt(rango.rolling(10).mean() / (4 * numpy.log(2)))
media_10 = rendimiento.rolling(10).mean()
abajo_10 = numpy.sqrt((rendimiento.clip(upper=0) ** 2).rolling(10).mean())
sortino_10 = media_10 / abajo_10.replace(0, numpy.nan)
rendimiento_5 = cierre / cierre.shift(5) - 1
lleno = cierre.ffill(limit=5)
media_50 = lleno.rolling(50).mean()
media_200 = lleno.rolling(200).mean()
debajo = media_50 < media_200
definido = media_50.notna() & media_200.notna()
cruce_abajo = debajo & definido & ~debajo.shift(1, fill_value=False) & definido.shift(1, fill_value=False)
kn_50 = nivel_kn.rolling(50).mean()
kn_200 = nivel_kn.rolling(200).mean()
kn_debajo = kn_50 < kn_200
kn_cruce = kn_debajo & ~kn_debajo.shift(1, fill_value=False) & kn_200.notna()


def precio_de_salida(ticker: str, salida: pandas.Timestamp, ultimo: bool) -> float:
    serie = vwap[ticker].loc[:salida].dropna()
    if not ultimo and serie.index[-1] == salida:
        return float(serie.iloc[-1])
    return float(cierre[ticker].loc[:salida].dropna().iloc[-1])


eventos = []
posiciones = 0
libro_mercado = []
estado_al_entrar = []
semestres_mercado = []
for numero, entrada in enumerate(operaciones):
    ultimo = numero + 1 == len(operaciones)
    salida = fin_de_datos if ultimo else operaciones[numero + 1]
    decision = max(fecha for fecha in fechas_decision if fecha < entrada)
    mitad = "primera" if entrada < CORTE_MITADES else "segunda"
    dias = calendario[(calendario >= entrada) & (calendario < salida)]
    poblacion = [ticker for ticker in puntajes.loc[puntajes["fecha"] == decision, "main_identifier"] if ticker in cierre.columns]
    z_volatilidad = z_robusto(volatilidad_rango.reindex(dias)[poblacion])
    z_rendimiento = z_robusto(rendimiento_5.reindex(dias)[poblacion])
    tenidas = [ticker for ticker in pesos.index[pesos[entrada] > 0] if ticker in cierre.columns]
    valores_en = {}
    for ticker in tenidas:
        if pandas.isna(vwap.at[entrada, ticker]) if entrada in vwap.index else True:
            continue
        posiciones += 1
        precio_entrada = float(vwap.at[entrada, ticker])
        precio_final = precio_de_salida(ticker, salida, ultimo)
        valores_en[ticker] = (precio_entrada, precio_final)
        vivos = cierre[ticker].reindex(dias).dropna().index
        estado_al_entrar.append({"operacion": entrada, "ticker": ticker, "debajo_al_entrar": bool(debajo.at[entrada, ticker] and definido.at[entrada, ticker])})
        reglas = {}
        for nivel in NIVELES:
            bandera = (
                (z_volatilidad[ticker] >= nivel)
                & (sortino_10.reindex(dias)[ticker] < 0)
                & (z_rendimiento[ticker] <= -nivel)
            ) if ticker in z_volatilidad.columns else pandas.Series(False, index=dias)
            reglas[("bandera", nivel)] = bandera
        reglas[("golden_cross_evento", 0)] = cruce_abajo.reindex(dias)[ticker]
        reglas[("golden_cross_estado", 0)] = (debajo & definido).reindex(dias)[ticker]
        for (regla, nivel), serie in reglas.items():
            disparos = serie.reindex(vivos).fillna(False)
            disparos = disparos[disparos]
            for dia in disparos.index:
                posicion = calendario.get_loc(dia)
                if posicion + 1 >= len(calendario):
                    break
                venta_dia = calendario[posicion + 1]
                if venta_dia >= salida or pandas.isna(vwap.at[venta_dia, ticker]):
                    continue
                venta = float(vwap.at[venta_dia, ticker])
                mercado_tramo = mercado.loc[venta_dia:salida, "c_vwap_dividend_and_split_adjusted"]
                caida_mercado = mercado.at[dia, "m_close_dividend_and_split_adjusted"] / mercado.at[entrada, "c_vwap_dividend_and_split_adjusted"] - 1
                eventos.append(
                    {
                        "operacion": entrada,
                        "mitad": mitad,
                        "ticker": ticker,
                        "regla": regla,
                        "nivel": nivel,
                        "fecha_disparo": dia,
                        "dias_desde_entrada": len(calendario[(calendario > entrada) & (calendario <= dia)]),
                        "rendimiento_semestre": precio_final / precio_entrada - 1,
                        "con_stop": venta / precio_entrada - 1,
                        "despues_del_disparo": precio_final / venta - 1,
                        "mercado_despues": mercado_tramo.iloc[-1] / mercado_tramo.iloc[0] - 1,
                        "mercado_cayo_10": caida_mercado <= -0.10,
                    }
                )
                break
    # El golden cross del mercado vende el libro entero al día siguiente del cruce.
    cruces = kn_cruce.reindex(dias).fillna(False)
    cruces = cruces[cruces]
    if len(cruces) and valores_en:
        dia = cruces.index[0]
        posicion = calendario.get_loc(dia)
        venta_dia = calendario[posicion + 1] if posicion + 1 < len(calendario) else None
        if venta_dia is not None and venta_dia < salida:
            valor_venta = []
            valor_final = []
            for ticker, (precio_entrada, precio_final) in valores_en.items():
                serie = vwap[ticker].loc[:venta_dia].dropna()
                valor_venta.append(serie.iloc[-1] / precio_entrada)
                valor_final.append(precio_final / precio_entrada)
            mercado_tramo = mercado.loc[venta_dia:salida, "c_vwap_dividend_and_split_adjusted"]
            libro_mercado.append(
                {
                    "operacion": entrada,
                    "fecha_cruce": dia,
                    "libro_al_vender": numpy.mean(valor_venta) - 1,
                    "libro_semestre": numpy.mean(valor_final) - 1,
                    "libro_despues": numpy.sum(valor_final) / numpy.sum(valor_venta) - 1,
                    "mercado_despues": mercado_tramo.iloc[-1] / mercado_tramo.iloc[0] - 1,
                }
            )
    # El estado del mercado al cierre previo a la operación: un stop por evento no ve un semestre
    # que ya empieza con la media de 50 debajo de la de 200.
    if valores_en:
        previo = nivel_kn.index[nivel_kn.index < entrada][-1]
        mercado_semestre = mercado.loc[entrada:salida, "c_vwap_dividend_and_split_adjusted"]
        semestres_mercado.append(
            {
                "operacion": entrada,
                "kn_debajo_al_entrar": bool(kn_debajo.loc[previo]),
                "libro_semestre": numpy.mean([final / inicio for inicio, final in valores_en.values()]) - 1,
                "mercado_semestre": mercado_semestre.iloc[-1] / mercado_semestre.iloc[0] - 1,
            }
        )

eventos = pandas.DataFrame(eventos)
semestres_mercado = pandas.DataFrame(semestres_mercado)
eventos["ganancia_del_stop"] = eventos["con_stop"] - eventos["rendimiento_semestre"]
eventos["exceso_despues"] = eventos["despues_del_disparo"] - eventos["mercado_despues"]
libro_mercado = pandas.DataFrame(libro_mercado)
estado_al_entrar = pandas.DataFrame(estado_al_entrar)


def resumen(grupo: pandas.DataFrame) -> pandas.Series:
    return pandas.Series(
        {
            "disparos": len(grupo),
            "parte_de_posiciones": len(grupo) / posiciones,
            "dias_desde_entrada_mediana": grupo["dias_desde_entrada"].median(),
            "despues_media": grupo["despues_del_disparo"].mean(),
            "despues_mediana": grupo["despues_del_disparo"].median(),
            "despues_positivo": (grupo["despues_del_disparo"] > 0).mean(),
            "exceso_vs_mercado_media": grupo["exceso_despues"].mean(),
            "ganancia_del_stop_media": grupo["ganancia_del_stop"].mean(),
            "ganancia_por_posicion_del_libro": grupo["ganancia_del_stop"].sum() / posiciones,
        }
    )


curva = eventos.groupby(["regla", "nivel"]).apply(resumen, include_groups=False)
por_mitad = eventos.groupby(["regla", "nivel", "mitad"]).apply(resumen, include_groups=False)
por_mercado = eventos.groupby(["regla", "nivel", "mercado_cayo_10"]).apply(resumen, include_groups=False)
pandas.set_option("display.width", 260)
print(f"posiciones: {posiciones} en {len(operaciones)} semestres")
print(f"posiciones compradas con la media de 50 debajo de la de 200: {int(estado_al_entrar['debajo_al_entrar'].sum())}")
print("\n== Curva")
print(curva.round(3).to_string())
print("\n== Por mitad")
print(por_mitad.round(3).to_string())
print("\n== Según si el mercado ya había caído 10 % al disparo")
print(por_mercado.round(3).to_string())
print("\n== Golden cross del mercado (KN US Equity Core): vender el libro entero")
print(libro_mercado.round(3).to_string(index=False))
eventos.to_csv(SALIDA / "banderas_eventos.csv", index=False)
curva.to_csv(SALIDA / "banderas_curva.csv")
por_mitad.to_csv(SALIDA / "banderas_por_mitad.csv")
libro_mercado.to_csv(SALIDA / "golden_cross_mercado.csv", index=False)
print()
print("== Semestres según el estado del mercado al entrar (media de 50 del KN Core debajo de la de 200)")
print(semestres_mercado.groupby("kn_debajo_al_entrar")[["libro_semestre", "mercado_semestre"]].agg(["count", "mean", "median", "min"]).round(3).to_string())
print(semestres_mercado[semestres_mercado["kn_debajo_al_entrar"]].round(3).to_string(index=False))
semestres_mercado.to_csv(SALIDA / "golden_cross_mercado_al_entrar.csv", index=False)
