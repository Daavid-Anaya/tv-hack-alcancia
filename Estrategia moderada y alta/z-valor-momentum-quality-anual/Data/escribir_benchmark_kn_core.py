# ruff: noqa
"""
El índice KN US Equity Core como benchmark del motor (regla del dueño, 2026-11-13: el mercado es
KN Core). Escribe `Data/Curator/Time_Series/KN_CORE.csv` con las mismas columnas de precio que el
motor lee de cualquier acción, desde los rendimientos diarios del índice
(`Data/Curator/Benchmarks/KN_US_Equity_Core/`, solo leído).

El índice no tiene VWAP ni precio sin ajustar: su nivel (100 el primer día) va en las tres columnas.
Las fechas son las del calendario de bolsa que el motor ya usa (las de `MERCADO.csv`, solo como
calendario); un día sin dato del índice toma el último nivel, y queda contado en la salida. No cambia
ningún archivo existente.
"""
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(sys.argv[1]).resolve()
SERIES = RAIZ / "Data" / "Curator" / "Time_Series"
INDICE = RAIZ / "Data" / "Curator" / "Benchmarks" / "KN_US_Equity_Core" / "KN_US_Equity_Core_Returns_Daily.csv"

calendario = pandas.read_csv(SERIES / "MERCADO.csv", parse_dates=["m_date"])["m_date"]
rendimiento = pandas.read_csv(INDICE, parse_dates=["m_date"]).set_index("m_date")["return"].astype(float)
en_calendario = rendimiento.reindex(calendario)
faltan = int(en_calendario.isna().sum())
en_calendario = en_calendario.fillna(0.0)
en_calendario.iloc[0] = 0.0
nivel = 100 * (1 + en_calendario).cumprod()
salida = pandas.DataFrame(
    {
        "m_date": calendario.dt.strftime("%Y-%m-%d"),
        "c_vwap": nivel.to_numpy(),
        "c_vwap_dividend_and_split_adjusted": nivel.to_numpy(),
        "m_close_dividend_and_split_adjusted": nivel.to_numpy(),
    }
)
salida.to_csv(SERIES / "KN_CORE.csv", index=False)
print(f"KN_CORE.csv: {len(salida)} días, de {salida['m_date'].iloc[0]} a {salida['m_date'].iloc[-1]}; días sin dato del índice: {faltan}")
