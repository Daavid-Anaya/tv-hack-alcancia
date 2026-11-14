# ruff: noqa
"""
Descarga de FMP los precios diarios de los símbolos pedidos, desde una fecha, en el formato que lee
el motor. La llave se lee de Config/.env y nunca se imprime: ni ella ni las URLs que la llevan.
Uso: descargar_referencias.py <raiz> <desde YYYY-MM-DD> <símbolo> [<símbolo> ...]
FMP corta cada respuesta en 5,000 filas, así que se pide por tramos de 10 años y se unen.
"""
import pathlib
import sys

import pandas
import requests
from dotenv import dotenv_values

RAIZ = pathlib.Path(sys.argv[1])
DESDE = sys.argv[2]
SIMBOLOS = sys.argv[3:]
llave = dotenv_values(RAIZ / "Config" / ".env").get("KNDC_API_KEY_FMP") or ""
if not llave:
    sys.exit("KNDC_API_KEY_FMP está vacía en Config/.env")

BASE = "https://financialmodelingprep.com/stable/historical-price-eod"


def pedir(ruta: str, simbolo: str) -> pandas.DataFrame:
    inicio = pandas.Timestamp(DESDE)
    tramos = []
    while inicio <= pandas.Timestamp.today():
        fin = inicio + pandas.DateOffset(years=10) - pandas.Timedelta(days=1)
        tramos.append(pedir_tramo(ruta, simbolo, inicio.strftime("%Y-%m-%d"), fin.strftime("%Y-%m-%d")))
        inicio = fin + pandas.Timedelta(days=1)
    if any(tramo.empty for tramo in tramos):
        return pandas.DataFrame()
    return pandas.concat(tramos).drop_duplicates("date")


def pedir_tramo(ruta: str, simbolo: str, desde: str, hasta: str) -> pandas.DataFrame:
    for intento in range(3):
        try:
            respuesta = requests.get(f"{BASE}/{ruta}", params={"symbol": simbolo, "from": desde, "to": hasta, "apikey": llave}, timeout=60)
        except requests.RequestException as error:
            # El mensaje de requests lleva la URL con la llave: solo se dice el tipo de error.
            print(f"  {simbolo} {ruta}: {type(error).__name__} (intento {intento + 1})")
            continue
        if respuesta.status_code != 200:
            print(f"  {simbolo} {ruta}: HTTP {respuesta.status_code}")
            return pandas.DataFrame()
        datos = respuesta.json()
        if not isinstance(datos, list):
            print(f"  {simbolo} {ruta}: respuesta inesperada ({type(datos).__name__})")
            return pandas.DataFrame()
        return pandas.DataFrame(datos)
    return pandas.DataFrame()


for simbolo in SIMBOLOS:
    completo = pedir("full", simbolo)
    ajustado = pedir("dividend-adjusted", simbolo)
    if completo.empty or ajustado.empty:
        print(simbolo, "sin datos; no se escribe nada")
        continue
    tabla = completo[["date", "close", "vwap"]].merge(ajustado[["date", "adjClose"]], on="date", how="inner")
    tabla = tabla.sort_values("date").dropna()
    salida = pandas.DataFrame(
        {
            "m_date": tabla["date"],
            "c_vwap": tabla["vwap"],
            # El VWAP ajustado lleva el mismo factor de ajuste que el cierre de ese día.
            "c_vwap_dividend_and_split_adjusted": (tabla["vwap"] * tabla["adjClose"] / tabla["close"]).round(6),
            "m_close_dividend_and_split_adjusted": tabla["adjClose"],
        }
    )
    ruta = RAIZ / "Data" / "Curator" / "Time_Series" / f"{simbolo}.csv"
    salida.to_csv(ruta, index=False)
    print(simbolo, len(salida), "filas", salida["m_date"].iloc[0], "->", salida["m_date"].iloc[-1])
