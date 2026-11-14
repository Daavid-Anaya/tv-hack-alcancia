"""Catálogo de tickers (`Copia de tickers_bulk.csv`, estructura de la tabla TICKERS de Sharadar).

Es una foto ACTUAL (lastupdated máximo 2026-08-18), no point-in-time: sus categorías, sectores y domicilios
describen el estado presente y no se atribuyen al pasado. Se usa para:
- identificar instrumentos (permaticker estable, nombre, bolsa, moneda, domicilio, fechas de precio);
- ampliar el registro de elegibilidad del mandato (US Equity en USD) con una regla explícita;
- mostrar concentración descriptiva por sector actual (etiquetada "no verificada históricamente").

Un mismo ticker aparece en varias tablas (SEP, SF1, SF2, SF3B, SFP); se toman solo las tablas de precios
(SEP acciones, SFP fondos), donde el ticker es único. Cotizar en USD no implica domicilio estadounidense.
"""

from __future__ import annotations

import dataclasses
import pathlib

import polars as pl

__all__ = [
    "BOLSAS_EEUU",
    "Ficha",
    "cargar_catalogo",
    "elegibilidad_mandato",
]

BOLSAS_EEUU = {"NYSE", "NASDAQ", "NYSEMKT", "NYSEARCA", "BATS"}
TABLAS_PRECIOS = {"SEP", "SFP"}
COLUMNAS = {
    "table": pl.String,
    "permaticker": pl.String,
    "ticker": pl.String,
    "name": pl.String,
    "exchange": pl.String,
    "isdelisted": pl.String,
    "category": pl.String,
    "sector": pl.String,
    "industry": pl.String,
    "currency": pl.String,
    "location": pl.String,
    "relatedtickers": pl.String,
    "lastupdated": pl.String,
    "firstpricedate": pl.String,
    "lastpricedate": pl.String,
}


@dataclasses.dataclass(frozen=True)
class Ficha:
    """Datos descriptivos actuales de un ticker según el catálogo."""

    bolsa: str
    categoria: str
    deslistado: bool
    domicilio: str
    industria: str
    moneda: str
    nombre: str
    permaticker: str
    primera_fecha_precio: str
    relacionados: str
    sector: str
    tabla: str
    ticker: str
    ultima_fecha_precio: str


def cargar_catalogo(ruta: pathlib.Path) -> dict:
    """Lee el catálogo con esquema declarado y devuelve {ticker: Ficha} de las tablas de precios.

    Falla si un ticker aparece dos veces dentro de las tablas de precios (símbolo ambiguo).
    """
    encabezado = pl.read_csv(ruta, n_rows=0).columns
    faltantes = [c for c in COLUMNAS if c not in encabezado]
    if faltantes:
        mensaje = f"{pathlib.Path(ruta).name}: faltan columnas del catálogo {faltantes}"
        raise ValueError(mensaje)
    tabla = (
        pl.read_csv(ruta, columns=list(COLUMNAS), schema_overrides=COLUMNAS)
        .filter(pl.col("table").is_in(sorted(TABLAS_PRECIOS)))
    )
    duplicados = tabla.group_by("ticker").len().filter(pl.col("len") > 1)
    if duplicados.height:
        mensaje = f"Catálogo: tickers duplicados en tablas de precios: {duplicados['ticker'].to_list()[:10]}"
        raise ValueError(mensaje)
    salida = {}
    for fila in tabla.iter_rows(named=True):
        salida[fila["ticker"]] = Ficha(
            bolsa=fila["exchange"] or "",
            categoria=fila["category"] or "",
            deslistado=fila["isdelisted"] == "Y",
            domicilio=fila["location"] or "",
            industria=fila["industry"] or "",
            moneda=fila["currency"] or "",
            nombre=fila["name"] or "",
            permaticker=fila["permaticker"] or "",
            primera_fecha_precio=fila["firstpricedate"] or "",
            relacionados=fila["relatedtickers"] or "",
            sector=fila["sector"] or "",
            tabla=fila["table"],
            ticker=fila["ticker"],
            ultima_fecha_precio=fila["lastpricedate"] or "",
        )
    return salida


def elegibilidad_mandato(ficha: Ficha | None) -> str | None:
    """None si la ficha cumple el mandato US Equity en USD; si no, el motivo.

    Regla del proyecto (no del reto): acción común doméstica, moneda USD, bolsa estadounidense y domicilio
    "U.S.A" en el catálogo actual. El reto admite acciones y ETF de cualquier clase; ampliar el universo es
    una decisión pendiente del usuario.
    """
    if ficha is None:
        return "ausente del catálogo"
    if not ficha.categoria.startswith("Domestic Common Stock"):
        return f"categoría '{ficha.categoria}' fuera del mandato US Equity"
    if ficha.moneda != "USD":
        return f"moneda {ficha.moneda}"
    if ficha.bolsa not in BOLSAS_EEUU:
        return f"bolsa {ficha.bolsa or 'desconocida'}"
    if not ficha.domicilio.endswith("U.S.A"):
        return (
            f"domicilio '{ficha.domicilio}' según el catálogo actual: cotiza en EE. UU. en USD, pero no es empresa "
            "estadounidense; elegibilidad pendiente de decisión del usuario (el reto es más amplio que el mandato)"
        )
    return None
