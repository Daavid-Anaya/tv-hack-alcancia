"""Fixture sintético pequeño (sin datos licenciados) para pruebas de extremo a extremo y para integradores.

`crear(destino)` escribe en `destino` una versión de datos completa con los mismos roles y esquemas que la real:
precios de 3 acciones con el esquema del Data Curator (incluye un split 2:1 y dividendos), DFF, rendimientos de un
índice "KN" sintético, calendario NYSE, pesos históricos (2 rebalanceos), registro de elegibilidad, experimento
EMA fijo y la configuración YAML. Los valores son inventados y se marcan como SINTÉTICOS: sirven para verificar el
software, nunca como evidencia financiera.
"""

from __future__ import annotations

import datetime
import pathlib

import numpy as np
import polars as pl

from pensionadas.calendario import sesiones_nyse

__all__ = ["crear"]

TICKERS = ("AAA", "BBB", "CCC")


def _precios(fechas: list, semilla: int, split_en: int | None, dividendos: dict) -> pl.DataFrame:
    """Serie con el esquema del Data Curator: precios brutos, ajustados por split (3 decimales) y total."""
    generador = np.random.default_rng(semilla)
    n = len(fechas)
    # Precio por acción posterior al split; antes de un split 2:1 el precio bruto es el doble (razón q = 2).
    economico = 50 * np.cumprod(1 + generador.normal(0.0004, 0.012, n))
    razon = np.where(np.arange(n) < split_en, 2.0, 1.0) if split_en is not None else np.ones(n)
    cierre = economico * razon
    cierre_split = np.round(economico, 3)
    apertura_split = np.round(cierre_split * (1 + generador.normal(0, 0.003, n)), 3)
    dividendo_ajustado = np.zeros(n)
    for indice, monto_ajustado in dividendos.items():
        dividendo_ajustado[indice] = monto_ajustado
    total = np.ones(n)
    for paso in range(1, n):
        split = 2.0 if split_en == paso else 1.0
        total[paso] = total[paso - 1] * split * (cierre[paso] + dividendo_ajustado[paso] * razon[paso]) / cierre[paso - 1]
    total = np.round(total * cierre[-1] / total[-1], 3)
    numerador = [2 if paso == split_en else None for paso in range(n)]
    denominador = [1 if paso == split_en else None for paso in range(n)]
    return pl.DataFrame({
        "m_date": fechas,
        "m_close": np.round(cierre, 2),
        "m_close_split_adjusted": cierre_split,
        "m_close_dividend_and_split_adjusted": total,
        "m_open_split_adjusted": apertura_split,
        "m_high_split_adjusted": np.round(np.maximum(cierre_split, apertura_split) * 1.004, 3),
        "m_low_split_adjusted": np.round(np.minimum(cierre_split, apertura_split) * 0.996, 3),
        "m_volume_split_adjusted": np.full(n, 5_000_000, dtype=np.int64),
        "d_ex_dividend_date_dividend": [v if v > 0 else None for v in dividendo_ajustado],
        "s_split_date_numerator": pl.Series(numerador, dtype=pl.Int64),
        "s_split_date_denominator": pl.Series(denominador, dtype=pl.Int64),
    })


def crear(destino: pathlib.Path) -> pathlib.Path:
    """Escribe el fixture y devuelve la ruta de su configuración YAML."""
    destino = pathlib.Path(destino)
    (destino / "series").mkdir(parents=True, exist_ok=True)
    (destino / "config").mkdir(exist_ok=True)
    (destino / "pyproject.toml").write_text("# raíz del fixture sintético\n", encoding="utf-8")
    fechas = sesiones_nyse(datetime.date(2017, 1, 3), datetime.date(2021, 12, 31))
    for semilla, ticker in enumerate(TICKERS):
        split_en = 600 if ticker == "BBB" else None
        dividendos = {300 + 63 * k: 0.25 for k in range(8)} if ticker == "AAA" else {}
        _precios(fechas, semilla + 1, split_en, dividendos).write_parquet(destino / "series" / f"{ticker}.parquet")
    calendario_dff = [datetime.date(2016, 12, 1) + datetime.timedelta(days=k) for k in range(1900)]
    pl.DataFrame({"m_date": calendario_dff, "rate": np.full(len(calendario_dff), 0.02)}).write_parquet(destino / "series" / "DFF.parquet")
    generador = np.random.default_rng(99)
    pl.DataFrame({"m_date": fechas, "return": generador.normal(0.0004, 0.01, len(fechas))}).write_csv(destino / "kn_rendimientos.csv")
    pl.DataFrame({"m_date": sesiones_nyse(datetime.date(2016, 1, 4), datetime.date(2022, 12, 30))}).write_csv(
        destino / "config" / "calendario_sesiones.csv"
    )
    pl.DataFrame({
        "ticker": ["AAA", "BBB", "BBB", "CCC"],
        "fecha_rebalanceo": ["2019-06-03", "2019-06-03", "2020-06-01", "2020-06-01"],
        "peso_objetivo": [0.5, 0.5, 0.5, 0.5],
    }).write_csv(destino / "pesos.csv")
    pl.DataFrame({"ticker": list(TICKERS)}).write_csv(destino / "universo.csv")
    (destino / "config" / "etf.yaml").write_text("etf: {}\n", encoding="utf-8")
    (destino / "config" / "ema.yaml").write_text(
        "modo: fijo\npresupuesto_maximo: 1\nfiltro_regimen: false\nsin_senal_en_efectivo: true\n"
        "candidatos:\n  - id: ema_50_200\n    familia: cruce_ema\n    parametros: {rapida: 50, lenta: 200}\n"
        "resultado_anterior: 'SINTÉTICO: sin resultado anterior.'\n",
        encoding="utf-8",
    )
    configuracion = destino / "config" / "sintetico.yaml"
    configuracion.write_text(
        """# SINTÉTICO: datos inventados para verificar el software (no son evidencia financiera).
producto: tavan
nombre_corrida: "SINTÉTICO: control y EMA 50/200 sobre 3 acciones inventadas"
es_ejemplo: true
moneda: USD
capital_inicial_usd: 100000
cartera:
  modo: historica
  convencion_origen: suma_1_sin_efectivo
  convencion_fechas: sesion_anterior_historica
  archivo: pesos.csv
  suma_objetivo: 0.70
  tolerancia_suma: 0.000001
  peso_maximo_activo: 0.70
efectivo: {objetivo: 0.30, remuneracion: dff, base_dias: 360}
fechas: {inicio: 2019-06-03, fin: 2021-12-31}
particion:
  calibracion: [2019-06-03, 2020-05-29]
  validacion: [2020-06-01, 2020-12-31]
  prueba: [2021-01-04, 2021-12-31]
datos:
  directorio_series: series
  lista_us_equity: universo.csv
  registro_etf: config/etf.yaml
  archivo_efectivo: series/DFF.parquet
  calendario: config/calendario_sesiones.csv
  archivo_benchmark: kn_rendimientos.csv
benchmark: {principal: KN_US_Equity_Core}
ejecucion:
  retraso_sesiones: 1
  fracciones: false
  tolerancia_peso: 0.001
  max_sesiones_sin_cotizacion: 5
  participacion_maxima: 0.05
  ventana_volumen_sesiones: 20
  deslistado: bloquear
costos: {spread_bps_por_lado: 5, comision_por_accion_usd: 0, comision_minima_usd: 0, comision_confirmada: false}
gestion_activa: {habilitada: true, archivo_experimentos: config/ema.yaml}
regimenes: {adx_periodo: 14, adx_umbral: 20, media_ventana: 50, pendiente_ventana: 20, confirmacion_sesiones: 5,
            retro_umbral_giro: 0.15, retro_umbral_lateral_anual: 0.10}
""",
        encoding="utf-8",
    )
    return configuracion
