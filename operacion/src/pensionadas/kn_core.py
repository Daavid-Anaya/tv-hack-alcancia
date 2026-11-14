"""Verificación del índice KN US Equity Core: reconstrucción con sus pesos diarios y precios locales.

r_reconstruido(t) = Σ_i w_i(t − 1) · r_i(t), con w de `KN_US_Equity_Core_Holdings_Daily.csv` y r_i el rendimiento
total diario propio de `datos.leer_instrumento` (m_close + splits + dividendos). Se compara con la serie publicada.
Los pesos de instrumentos sin precio en la sesión se reportan como peso no cubierto (no se rellenan).
"""

from __future__ import annotations

import datetime
import json
import pathlib

import numpy as np
import polars as pl

from pensionadas.datos import ErrorDatos, leer_instrumento, sha256_archivo

__all__ = ["verificar"]


def verificar(directorio_series: pathlib.Path, directorio_kn: pathlib.Path, destino: pathlib.Path | None,
              desde: datetime.date | None = None, hasta: datetime.date | None = None) -> dict:
    """Reconstruye el índice, lo concilia con la serie publicada y escribe CSV + JSON en `destino`."""
    directorio_series = pathlib.Path(directorio_series)
    directorio_kn = pathlib.Path(directorio_kn)
    ruta_pesos = directorio_kn / "KN_US_Equity_Core_Holdings_Daily.csv"
    ruta_rend = directorio_kn / "KN_US_Equity_Core_Returns_Daily.csv"
    pesos = pl.read_csv(ruta_pesos, try_parse_dates=True, infer_schema_length=2000)
    tickers = [c for c in pesos.columns if c != "m_date"]
    publicada = pl.read_csv(ruta_rend, try_parse_dates=True).rename({"return": "publicado"})
    fechas = pesos["m_date"]
    rend = np.full((fechas.len(), len(tickers)), np.nan)
    calendario = pl.DataFrame({"m_date": fechas})
    sin_archivo = []
    for k, ticker in enumerate(tickers):
        ruta = directorio_series / f"{ticker}.parquet"
        if not ruta.exists():
            sin_archivo.append(ticker)
            continue
        try:
            serie = leer_instrumento(ruta).select("m_date", "rt")
        except ErrorDatos:
            sin_archivo.append(ticker)
            continue
        alineada = calendario.join(serie, on="m_date", how="left")["rt"].to_numpy()
        r = np.full(alineada.size, np.nan)
        r[1:] = alineada[1:] / alineada[:-1] - 1
        rend[:, k] = r
    w = pesos.select(tickers).fill_null(0.0).to_numpy()
    w_previo = np.vstack([np.full((1, len(tickers)), np.nan), w[:-1]])
    cubierto = np.where(np.isfinite(rend), w_previo, 0.0)
    no_cubierto = np.nansum(np.where(~np.isfinite(rend), w_previo, 0.0), axis=1)
    reconstruido = np.nansum(cubierto * np.nan_to_num(rend), axis=1)
    tabla = pl.DataFrame({"m_date": fechas, "reconstruido": reconstruido, "peso_sin_precio": no_cubierto}).join(publicada, on="m_date", how="inner")
    tabla = tabla.filter(pl.col("m_date") > fechas.min())
    if desde:
        tabla = tabla.filter(pl.col("m_date") >= desde)
    if hasta:
        tabla = tabla.filter(pl.col("m_date") <= hasta)
    dif = (tabla["reconstruido"] - tabla["publicado"]).to_numpy()
    rec = tabla["reconstruido"].to_numpy()
    pub = tabla["publicado"].to_numpy()
    anios = (tabla["m_date"].max() - tabla["m_date"].min()).days / 365.25
    resumen = {
        "periodo": f"{tabla['m_date'].min()} a {tabla['m_date'].max()}",
        "sesiones": int(tabla.height),
        "correlacion_diaria": float(np.corrcoef(rec, pub)[0, 1]),
        "diferencia_diaria_media_pb": float(np.mean(dif) * 1e4),
        "diferencia_diaria_abs_media_pb": float(np.mean(np.abs(dif)) * 1e4),
        "diferencia_diaria_max_abs_pb": float(np.max(np.abs(dif)) * 1e4),
        "tracking_error_anual": float(np.std(dif, ddof=1) * np.sqrt(252)),
        "crecimiento_publicado": float(np.prod(1 + pub)),
        "crecimiento_reconstruido": float(np.prod(1 + rec)),
        "cagr_publicado": float(np.prod(1 + pub) ** (1 / anios) - 1),
        "cagr_reconstruido": float(np.prod(1 + rec) ** (1 / anios) - 1),
        "peso_sin_precio_max": float(tabla["peso_sin_precio"].max()),
        "peso_sin_precio_medio": float(tabla["peso_sin_precio"].mean()),
        "tickers_sin_archivo": sin_archivo,
        "suma_pesos_min": float(np.min(w.sum(axis=1))),
        "suma_pesos_max": float(np.max(w.sum(axis=1))),
        "sha256_pesos": sha256_archivo(ruta_pesos),
        "sha256_rendimientos": sha256_archivo(ruta_rend),
        "convencion": "r(t) = Σ w(t-1) · r_i(t); r_i = rendimiento total diario propio (m_close + splits + dividendos)",
        "fecha_verificacion": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    diario = tabla.with_columns((pl.col("reconstruido") - pl.col("publicado")).alias("diferencia"))
    if destino is not None:
        destino = pathlib.Path(destino)
        destino.mkdir(parents=True, exist_ok=True)
        diario.write_csv(destino / "kn_core_diario.csv")
        (destino / "resumen.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    resumen["_diario"] = diario
    return resumen
