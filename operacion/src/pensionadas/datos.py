"""Lectura de datos con roles explícitos: precios por instrumento, calendario, tasa DFF y benchmark KN.

Esquema de precios admitido: `data_curator_sharadar` (Data Curator 0.51 con proveedor Sharadar, 176 columnas).
Semántica verificada en `docs/AUDITORIA_DATOS.md` contra la documentación del Data Curator y casos conocidos
(AAPL: split 4:1 el 2020-08-31; dividendo de 0.82 USD previo al split publicado como 0.205):

- `m_close` es el único precio bruto exacto. Los precios ajustados vienen redondeados a 3 decimales.
- Apertura, máximo, mínimo y volumen solo existen ajustados por split (`m_*_split_adjusted`); las columnas
  brutas (`m_open`, `m_high`, `m_low`, `m_volume`) están vacías y nunca se leen.
- Razón bruto/ajustado del día: q[t] = m_close[t] / m_close_split_adjusted[t].
- Apertura bruta = m_open_split_adjusted[t] · q[t] (método de la documentación: razón de cierres del día).
- Dividendo bruto en la fecha ex = d_ex_dividend_date_dividend[t] · q[t] (la columna está en acciones de hoy).
- Split en t: factor = s_split_date_numerator / s_split_date_denominator (acciones nuevas por antigua),
  contrastado con q[t-1] / q[t].
- Escisiones (spin-offs): no están en la columna de dividendos. Solo se acreditan las documentadas en
  `config/escisiones.csv`, como efectivo equivalente por acción en la fecha ex.
- Rendimiento total propio: TR[t] = TR[t-1] · split[t] · (m_close[t] + dividendo[t] + escision[t]) / m_close[t-1].
  Se compara con `m_close_dividend_and_split_adjusted` (closeadj de Sharadar); los días con diferencia mayor
  a 0.5% quedan en `Mercado.calidad` y bloquean la corrida si caen en una tenencia.
- Monto operado = m_close_split_adjusted · m_volume_split_adjusted. Sharadar ajusta dos veces el volumen en
  algunos splits (documentación del Data Curator): el control de participación queda "no verificado".
"""

from __future__ import annotations

import csv
import dataclasses
import datetime
import hashlib
import pathlib

import numpy as np
import polars as pl

from pensionadas.calendario import cargar_calendario

__all__ = [
    "COLUMNAS",
    "ESQUEMA_PRECIOS",
    "ErrorDatos",
    "Mercado",
    "UMBRAL_DISCREPANCIA_TR",
    "calidad_instrumento",
    "cargar_benchmark",
    "cargar_escisiones",
    "cargar_mercado",
    "COLUMNAS_CSV",
    "ESQUEMA_CSV",
    "fechas_serie",
    "leer_instrumento",
    "leer_instrumento_csv",
    "leer_serie",
    "ruta_serie",
    "md5_archivo",
    "sha256_archivo",
]

ESQUEMA_PRECIOS = "data_curator_sharadar"

COLUMNAS = [
    "m_date",
    "m_close",
    "m_close_split_adjusted",
    "m_close_dividend_and_split_adjusted",
    "m_open_split_adjusted",
    "m_high_split_adjusted",
    "m_low_split_adjusted",
    "m_volume_split_adjusted",
    "d_ex_dividend_date_dividend",
    "s_split_date_numerator",
    "s_split_date_denominator",
]

UMBRAL_DISCREPANCIA_TR = 0.005
TOLERANCIA_SPLIT = 0.02


class ErrorDatos(RuntimeError):
    """Problema de integridad o disponibilidad de datos que impide la corrida."""


@dataclasses.dataclass
class Mercado:
    """Datos alineados al calendario: matrices (sesiones x activos) con NaN donde no hay fila."""

    adj_apertura: np.ndarray
    adj_cierre: np.ndarray
    alto: np.ndarray
    apertura: np.ndarray
    bajo: np.ndarray
    cierre: np.ndarray
    cierre_split: np.ndarray
    control: np.ndarray
    dias: np.ndarray
    dividendo: np.ndarray
    fechas: np.ndarray
    hashes: dict
    monto_operado: np.ndarray
    split: np.ndarray
    tasa_efectivo: np.ndarray
    tickers: list
    calidad: list = dataclasses.field(default_factory=list)
    rutas: dict = dataclasses.field(default_factory=dict)

    @property
    def tiene_fila(self) -> np.ndarray:
        """Verdadero donde el activo tiene observación en la sesión."""
        return ~np.isnan(self.cierre)

    def indice(self, fecha: datetime.date, lado: str = "desde") -> int:
        """Índice de la primera sesión >= fecha (desde) o la última <= fecha (hasta)."""
        objetivo = np.datetime64(fecha, "D")
        if lado == "desde":
            return int(np.searchsorted(self.fechas, objetivo, side="left"))
        return int(np.searchsorted(self.fechas, objetivo, side="right") - 1)

    def ultima_fila(self) -> np.ndarray:
        """Índice de la última sesión con datos por activo (-1 si nunca)."""
        filas = self.tiene_fila
        invertido = filas[::-1]
        ultimo = filas.shape[0] - 1 - np.argmax(invertido, axis=0)
        return np.where(filas.any(axis=0), ultimo, -1)

    def primera_fila(self) -> np.ndarray:
        """Índice de la primera sesión con datos por activo."""
        filas = self.tiene_fila
        return np.where(filas.any(axis=0), np.argmax(filas, axis=0), -1)

    def truncar(self, ultima_sesion: int) -> "Mercado":
        """Copia sin ninguna sesión posterior a `ultima_sesion`: el futuro no existe para quien la usa."""
        campos = {}
        for campo in dataclasses.fields(self):
            valor = getattr(self, campo.name)
            if isinstance(valor, np.ndarray):
                campos[campo.name] = valor[: ultima_sesion + 1].copy()
            else:
                campos[campo.name] = valor
        return Mercado(**campos)

    def max_sesiones_sin_cotizacion(self, inicio: int, fin: int) -> np.ndarray:
        """Mayor racha de sesiones seguidas sin dato por activo entre inicio y fin (inclusive)."""
        faltantes = ~self.tiene_fila[inicio: fin + 1]
        maximo = np.zeros(faltantes.shape[1], dtype=int)
        racha = np.zeros(faltantes.shape[1], dtype=int)
        for fila in faltantes:
            racha = np.where(fila, racha + 1, 0)
            maximo = np.maximum(maximo, racha)
        return maximo

    def subconjunto(self, tickers: list) -> "Mercado":
        """Devuelve una vista con solo los activos indicados (mismo calendario)."""
        columnas = [self.tickers.index(t) for t in tickers]
        campos = {}
        for campo in dataclasses.fields(self):
            valor = getattr(self, campo.name)
            if isinstance(valor, np.ndarray) and valor.ndim == 2:
                campos[campo.name] = valor[:, columnas]
            else:
                campos[campo.name] = valor
        campos["tickers"] = list(tickers)
        return Mercado(**campos)


def md5_archivo(ruta: pathlib.Path) -> str:
    """Hash md5 de un archivo (solo para comparar con manifiestos anteriores)."""
    digest = hashlib.md5()
    with open(ruta, "rb") as archivo:
        for bloque in iter(lambda: archivo.read(1 << 20), b""):
            digest.update(bloque)
    return digest.hexdigest()


def sha256_archivo(ruta: pathlib.Path) -> str:
    """Hash SHA-256 de un archivo leído por bloques."""
    digest = hashlib.sha256()
    with open(ruta, "rb") as archivo:
        for bloque in iter(lambda: archivo.read(1 << 20), b""):
            digest.update(bloque)
    return digest.hexdigest()


def cargar_escisiones(ruta: pathlib.Path | None) -> dict:
    """Escisiones documentadas: {ticker: {fecha_ex: efectivo_equivalente_por_accion_bruta_usd}}."""
    if ruta is None:
        return {}
    lineas = [
        linea for linea in pathlib.Path(ruta).read_text(encoding="utf-8").splitlines()
        if linea.strip() and not linea.startswith("#")
    ]
    salida = {}
    for fila in csv.DictReader(lineas):
        fecha = datetime.date.fromisoformat(fila["fecha_ex"])
        valor = float(fila["efectivo_equivalente_usd"])
        if not np.isfinite(valor) or valor <= 0:
            mensaje = f"escisiones: valor no positivo para {fila['ticker']} {fecha}"
            raise ErrorDatos(mensaje)
        salida.setdefault(fila["ticker"].strip().upper(), {})[fecha] = valor
    return salida


def leer_instrumento(ruta: pathlib.Path, escisiones: dict | None = None) -> pl.DataFrame:
    """Lee un Parquet con el esquema del Data Curator y devuelve los campos contables reconstruidos.

    Columnas de salida: m_date, apertura, cierre, cierre_split, alto, bajo, dividendo, escision, split,
    monto_operado, rt (índice de rendimiento total propio), rt_sharadar (closeadj) y q (bruto/ajustado).
    """
    esquema = pl.read_parquet_schema(ruta)
    faltantes = [c for c in COLUMNAS if c not in esquema]
    if faltantes:
        mensaje = f"{ruta.name}: no tiene el esquema {ESQUEMA_PRECIOS}; faltan columnas {faltantes}"
        raise ErrorDatos(mensaje)
    marco = pl.read_parquet(ruta, columns=COLUMNAS).sort("m_date")
    if marco["m_date"].n_unique() != marco.height:
        raise ErrorDatos(f"{ruta.name}: fechas duplicadas")
    validos = marco.filter(pl.col("m_close").is_not_null() & pl.col("m_close_split_adjusted").is_not_null())
    if validos.height and ((validos["m_close"] <= 0).any() or (validos["m_close_split_adjusted"] <= 0).any()):
        raise ErrorDatos(f"{ruta.name}: cierres no positivos")
    cierre = validos["m_close"].cast(pl.Float64).to_numpy()
    cierre_split = validos["m_close_split_adjusted"].cast(pl.Float64).to_numpy()
    razon = cierre / cierre_split
    numerador = validos["s_split_date_numerator"].cast(pl.Float64).fill_null(np.nan).to_numpy()
    denominador = validos["s_split_date_denominator"].cast(pl.Float64).fill_null(np.nan).to_numpy()
    con_split = np.isfinite(numerador) & np.isfinite(denominador) & (denominador > 0) & (numerador > 0)
    split = np.where(con_split, numerador / np.where(con_split, denominador, 1.0), 1.0)
    dividendo = validos["d_ex_dividend_date_dividend"].cast(pl.Float64).fill_null(0.0).to_numpy() * razon
    fechas = validos["m_date"].to_list()
    posicion = {fecha: indice for indice, fecha in enumerate(fechas)}
    escision = np.zeros(len(fechas))
    for fecha, valor in (escisiones or {}).items():
        if fecha not in posicion:
            mensaje = f"{ruta.name}: la escisión documentada del {fecha} no es una fecha con cotización"
            raise ErrorDatos(mensaje)
        escision[posicion[fecha]] = valor
    factores = split[1:] * (cierre[1:] + dividendo[1:] + escision[1:]) / cierre[:-1]
    rt = np.concatenate([[1.0], np.cumprod(factores)]) if len(fechas) else np.ones(0)
    if len(fechas):
        rt = rt * cierre[-1] / rt[-1]
    return pl.DataFrame({
        "m_date": validos["m_date"],
        "alto": validos["m_high_split_adjusted"].cast(pl.Float64),
        "apertura": validos["m_open_split_adjusted"].cast(pl.Float64) * razon,
        "bajo": validos["m_low_split_adjusted"].cast(pl.Float64),
        "cierre": cierre,
        "cierre_split": cierre_split,
        "dividendo": dividendo,
        "escision": escision,
        "monto_operado": validos["m_close_split_adjusted"].cast(pl.Float64)
        * validos["m_volume_split_adjusted"].cast(pl.Float64),
        "q": razon,
        "rt": rt,
        "rt_sharadar": validos["m_close_dividend_and_split_adjusted"].cast(pl.Float64),
        "split": split,
    })


def calidad_instrumento(ticker: str, tabla: pl.DataFrame) -> list:
    """Discrepancias de split y de rendimiento total frente a closeadj (bloquean si caen en una tenencia)."""
    hallazgos = []
    q = tabla["q"].to_numpy()
    split = tabla["split"].to_numpy()
    cierre_split = tabla["cierre_split"].to_numpy()
    fechas = tabla["m_date"].to_list()
    for paso in range(1, len(fechas)):
        implicito = q[paso - 1] / q[paso]
        preciso = cierre_split[paso] >= 1 and cierre_split[paso - 1] >= 1
        if preciso and abs(implicito / split[paso] - 1) > TOLERANCIA_SPLIT:
            hallazgos.append({
                "ticker": ticker,
                "fecha": str(fechas[paso]),
                "tipo": "split_inconsistente",
                "detalle": f"evento {split[paso]:g}, implícito en precios {implicito:.4f}",
            })
    rt = tabla["rt"].to_numpy()
    rs = tabla["rt_sharadar"].to_numpy()
    r_propio = rt[1:] / rt[:-1] - 1
    r_sharadar = rs[1:] / rs[:-1] - 1
    precisos = (rs[1:] >= 1) & (rs[:-1] >= 1)
    diferencias = np.abs(r_propio - r_sharadar)
    for indice in np.where(precisos & (diferencias > UMBRAL_DISCREPANCIA_TR))[0]:
        hallazgos.append({
            "ticker": ticker,
            "fecha": str(fechas[int(indice) + 1]),
            "tipo": "rendimiento_total_discrepante",
            "detalle": f"propio {r_propio[indice]:.4f} vs closeadj {r_sharadar[indice]:.4f}",
        })
    return hallazgos


def cargar_benchmark(ruta: pathlib.Path, calendario: pl.DataFrame) -> np.ndarray:
    """Nivel del índice KN US Equity Core (base 1 en su primera fecha) desde su serie publicada de rendimientos.

    Rendimiento publicado de t = variación del índice del cierre de t-1 al cierre de t (retorno total, teórico,
    sin costos). Devuelve NaN en sesiones del calendario sin dato publicado.
    """
    publicada = pl.read_csv(ruta, try_parse_dates=True).sort("m_date")
    if set(publicada.columns) != {"m_date", "return"}:
        mensaje = f"{pathlib.Path(ruta).name}: se esperaban columnas m_date, return; hay {publicada.columns}"
        raise ErrorDatos(mensaje)
    nivel = publicada.with_columns((1 + pl.col("return")).cum_prod().alias("nivel"))
    return calendario.join(nivel.select("m_date", "nivel"), on="m_date", how="left")["nivel"].to_numpy()


def cargar_mercado(
    directorio: pathlib.Path,
    tickers: list,
    desde: datetime.date,
    hasta: datetime.date,
    ruta_calendario: pathlib.Path,
    ruta_efectivo: pathlib.Path,
    ruta_benchmark: pathlib.Path,
    escisiones: dict | None = None,
) -> Mercado:
    """Carga instrumentos, calendario NYSE versionado, tasa DFF y benchmark KN, con hashes SHA-256."""
    directorio = pathlib.Path(directorio)
    hashes = {}
    rutas = {}
    try:
        fechas_cal = cargar_calendario(ruta_calendario, desde, hasta)
    except ValueError as error:
        raise ErrorDatos(str(error)) from error
    hashes[pathlib.Path(ruta_calendario).name] = sha256_archivo(ruta_calendario)
    rutas[pathlib.Path(ruta_calendario).name] = pathlib.Path(ruta_calendario)
    calendario_df = pl.DataFrame({"m_date": fechas_cal})
    n_sesiones = calendario_df.height
    if n_sesiones < 2:
        raise ErrorDatos("Calendario vacío para las fechas pedidas")

    matrices = {nombre: np.full((n_sesiones, len(tickers)), np.nan) for nombre in (
        "adj_apertura", "adj_cierre", "alto", "apertura", "bajo", "cierre", "cierre_split",
        "dividendo", "monto_operado", "split",
    )}
    calidad = []
    for columna, ticker in enumerate(tickers):
        ruta = ruta_serie(directorio, ticker)
        if ruta is None:
            mensaje = f"No hay archivo de precios para {ticker} en {directorio.name}"
            raise ErrorDatos(mensaje)
        hashes[ruta.name] = sha256_archivo(ruta)
        rutas[ruta.name] = ruta
        completa = leer_serie(ruta, (escisiones or {}).get(ticker))
        calidad.extend(calidad_instrumento(ticker, completa))
        tabla = completa.filter(pl.col("m_date").is_between(desde, hasta))
        fuera = tabla.join(calendario_df, on="m_date", how="anti")
        if fuera.height:
            mensaje = f"{ticker}: {fuera.height} fechas fuera del calendario de sesiones ({fuera['m_date'][0]}...)"
            raise ErrorDatos(mensaje)
        alineado = calendario_df.join(tabla, on="m_date", how="left")
        matrices["adj_apertura"][:, columna] = (alineado["apertura"] * alineado["rt"] / alineado["cierre"]).to_numpy()
        matrices["adj_cierre"][:, columna] = alineado["rt"].to_numpy()
        matrices["alto"][:, columna] = alineado["alto"].to_numpy()
        matrices["apertura"][:, columna] = alineado["apertura"].to_numpy()
        matrices["bajo"][:, columna] = alineado["bajo"].to_numpy()
        matrices["cierre"][:, columna] = alineado["cierre"].to_numpy()
        matrices["cierre_split"][:, columna] = alineado["cierre_split"].to_numpy()
        matrices["dividendo"][:, columna] = (alineado["dividendo"] + alineado["escision"]).to_numpy()
        matrices["monto_operado"][:, columna] = alineado["monto_operado"].to_numpy()
        matrices["split"][:, columna] = alineado["split"].to_numpy()

    hashes[pathlib.Path(ruta_efectivo).name] = sha256_archivo(ruta_efectivo)
    rutas[pathlib.Path(ruta_efectivo).name] = pathlib.Path(ruta_efectivo)
    tasa = pl.read_parquet(ruta_efectivo)
    if set(tasa.columns) != {"m_date", "rate"}:
        mensaje = f"{pathlib.Path(ruta_efectivo).name}: se esperaban columnas m_date, rate (tasa anual decimal)"
        raise ErrorDatos(mensaje)
    tasa_alineada = calendario_df.join(tasa.rename({"rate": "tasa"}), on="m_date", how="left")["tasa"].to_numpy()
    if np.isnan(tasa_alineada).any():
        primera = calendario_df["m_date"][int(np.argmax(np.isnan(tasa_alineada)))]
        mensaje = f"La tasa DFF no cubre la sesión {primera}"
        raise ErrorDatos(mensaje)

    hashes[pathlib.Path(ruta_benchmark).name] = sha256_archivo(ruta_benchmark)
    rutas[pathlib.Path(ruta_benchmark).name] = pathlib.Path(ruta_benchmark)
    control = cargar_benchmark(pathlib.Path(ruta_benchmark), calendario_df)

    fechas = calendario_df["m_date"].to_numpy().astype("datetime64[D]")
    dias = np.zeros(n_sesiones)
    dias[1:] = (fechas[1:] - fechas[:-1]).astype(int)

    return Mercado(
        calidad=calidad,
        control=control,
        dias=dias,
        fechas=fechas,
        hashes=hashes,
        rutas=rutas,
        tasa_efectivo=tasa_alineada,
        tickers=list(tickers),
        **matrices,
    )


# --- Series CSV (esquema csv_ohlcv_ajustado) ---------------------------------------------------------------------------

ESQUEMA_CSV = "csv_ohlcv_ajustado"
COLUMNAS_CSV = ["date", "open", "high", "low", "close", "volume", "adjusted_close"]
TOLERANCIA_SPLIT_CSV = 0.01


def ruta_serie(directorio: pathlib.Path, ticker: str) -> pathlib.Path | None:
    """Archivo de precios de un ticker: `<ticker>.parquet` (Data Curator) o `<ticker>.csv` (csv_ohlcv_ajustado).

    Si existen ambos se rechaza: no se mezclan fuentes en silencio.
    """
    parquet = pathlib.Path(directorio) / f"{ticker}.parquet"
    texto = pathlib.Path(directorio) / f"{ticker}.csv"
    if parquet.exists() and texto.exists():
        mensaje = f"{ticker}: hay {parquet.name} y {texto.name}; elija una sola fuente (no se mezclan)"
        raise ErrorDatos(mensaje)
    if parquet.exists():
        return parquet
    if texto.exists():
        return texto
    return None


def leer_serie(ruta: pathlib.Path, escisiones: dict | None = None) -> pl.DataFrame:
    """Lee un archivo de precios según su formato y devuelve los mismos campos contables."""
    if pathlib.Path(ruta).suffix == ".csv":
        return leer_instrumento_csv(ruta, escisiones)
    return leer_instrumento(ruta, escisiones)


def fechas_serie(ruta: pathlib.Path) -> pl.Series:
    """Fechas con precio de un archivo (Parquet o CSV), sin cargar el resto."""
    if pathlib.Path(ruta).suffix == ".csv":
        return pl.read_csv(ruta, columns=["date"], try_parse_dates=True)["date"]
    return pl.scan_parquet(ruta).select("m_date").collect()["m_date"]


def _cotas_ruido(fechas: list, razon: np.ndarray) -> np.ndarray:
    """Cota de ruido de redondeo por año calendario para el cambio del factor de ajuste r[t].

    En una serie ajustada hacia atrás, r[t] = (adj[t]/close[t]) / (adj[t-1]/close[t-1]) solo puede subir (dividendo o
    split); los descensos son ruido de redondeo (precios a 2 decimales). La cota de un año es el mayor descenso de ese
    año; un evento debe superar 1.5 veces esa cota.
    """
    anios = np.array([f.year for f in fechas[1:]])
    cotas = np.zeros(len(razon))
    for anio in np.unique(anios):
        mascara = anios == anio
        descensos = 1 - razon[mascara & (razon < 1)]
        cotas[mascara] = float(descensos.max()) if descensos.size else 0.0
    return 1.5 * cotas + 1e-6


def leer_instrumento_csv(ruta: pathlib.Path, escisiones: dict | None = None) -> pl.DataFrame:
    """Lee `date,open,high,low,close,volume,adjusted_close` y reconstruye los campos contables.

    Verificado en docs/AUDITORIA_DATOS.md §11 (ETF de KHATAR):
    - open/high/low/close son precios BRUTOS (los splits aparecen como saltos del cierre); adjusted_close está
      ajustado por splits y dividendos (hacia atrás) y ambos vienen redondeados a 2 decimales.
    - No hay columnas de dividendos ni splits: se INFIEREN del cambio del factor r[t] por encima de la cota de ruido
      (`_cotas_ruido`). Split: r ≈ entero ≥ 2 (±1%) y cierre ≈ 1/r. Distribución en efectivo:
      D[t] = close[t-1] · (1 − 1/r[t]) (convención multiplicativa del ajuste). Nunca se suman dos veces: el
      dividendo inferido se acredita en efectivo y el precio usado es el bruto.
    - Volumen: se trata como ajustado por splits (continuidad en los splits); monto operado = cierre ajustado por
      split × volumen; control de participación no verificado.
    """
    ruta = pathlib.Path(ruta)
    marco = pl.read_csv(ruta, try_parse_dates=True)
    if marco.columns != COLUMNAS_CSV:
        mensaje = f"{ruta.name}: no tiene el esquema {ESQUEMA_CSV} ({COLUMNAS_CSV}); columnas {marco.columns}"
        raise ErrorDatos(mensaje)
    marco = marco.sort("date")
    if marco["date"].n_unique() != marco.height:
        raise ErrorDatos(f"{ruta.name}: fechas duplicadas")
    if marco.null_count().sum_horizontal()[0] > 0:
        raise ErrorDatos(f"{ruta.name}: valores nulos")
    precios = marco.select(["open", "high", "low", "close", "adjusted_close"]).to_numpy()
    if (precios <= 0).any() or not np.isfinite(precios).all():
        raise ErrorDatos(f"{ruta.name}: precios no positivos o no finitos")
    fechas = marco["date"].to_list()
    cierre = marco["close"].to_numpy().astype(float)
    ajustado = marco["adjusted_close"].to_numpy().astype(float)
    razon = (ajustado[1:] / cierre[1:]) / (ajustado[:-1] / cierre[:-1])
    umbral = _cotas_ruido(fechas, razon)
    split = np.ones(len(fechas))
    dividendo = np.zeros(len(fechas))
    for indice in np.where(razon - 1 > umbral)[0]:
        valor = razon[indice]
        entero = round(valor)
        salto = cierre[indice + 1] / cierre[indice]
        if entero >= 2 and abs(valor - entero) < TOLERANCIA_SPLIT_CSV * entero and abs(salto * entero - 1) < 0.25:
            split[indice + 1] = float(entero)
        else:
            dividendo[indice + 1] = cierre[indice] * (1 - 1 / valor)
    escision = np.zeros(len(fechas))
    posicion = {fecha: indice for indice, fecha in enumerate(fechas)}
    for fecha, valor in (escisiones or {}).items():
        if fecha not in posicion:
            mensaje = f"{ruta.name}: la escisión documentada del {fecha} no es una fecha con cotización"
            raise ErrorDatos(mensaje)
        escision[posicion[fecha]] = valor
    # Factor acumulado de splits posteriores: convierte precios brutos a la base de hoy (para ADX y monto operado).
    posteriores = np.ones(len(fechas))
    for indice in range(len(fechas) - 2, -1, -1):
        posteriores[indice] = posteriores[indice + 1] * split[indice + 1]
    factores = split[1:] * (cierre[1:] + dividendo[1:] + escision[1:]) / cierre[:-1]
    rt = np.concatenate([[1.0], np.cumprod(factores)])
    rt = rt * cierre[-1] / rt[-1]
    volumen = marco["volume"].cast(pl.Float64).to_numpy()
    return pl.DataFrame({
        "m_date": marco["date"],
        "alto": marco["high"].to_numpy() / posteriores,
        "apertura": marco["open"].to_numpy().astype(float),
        "bajo": marco["low"].to_numpy() / posteriores,
        "cierre": cierre,
        "cierre_split": cierre / posteriores,
        "dividendo": dividendo,
        "escision": escision,
        "monto_operado": cierre / posteriores * volumen,
        "q": posteriores,
        "rt": rt,
        "rt_sharadar": ajustado,
        "split": split,
    })
