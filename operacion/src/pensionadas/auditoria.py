"""Auditoría de una versión de datos: inventario con roles explícitos, SHA-256, esquema, cobertura y comparación.

Solo lectura: no modifica, mueve ni restaura ningún archivo de origen. Roles:
- precio_ohlcv: Parquet con el esquema `datos.COLUMNAS` (Data Curator / Sharadar).
- tasa: Parquet con columnas exactas (m_date, rate), p. ej. DFF.
- catalogo: CSV con las columnas de `catalogo.COLUMNAS`.
- otro: cualquier otro archivo (desktop.ini, .gitkeep...): se lista y nunca se carga.
"""

from __future__ import annotations

import collections
import datetime
import json
import pathlib

import polars as pl

from pensionadas import calendario, catalogo
from pensionadas.datos import COLUMNAS, COLUMNAS_CSV, md5_archivo, sha256_archivo

__all__ = ["auditar"]


def _rol(ruta: pathlib.Path) -> str:
    """Rol del archivo según su esquema (no según su nombre)."""
    if ruta.suffix == ".parquet":
        esquema = pl.read_parquet_schema(ruta)
        if set(esquema) == {"m_date", "rate"}:
            return "tasa"
        if all(c in esquema for c in COLUMNAS):
            return "precio_ohlcv"
        return "otro"
    if ruta.suffix == ".csv":
        encabezado = pl.read_csv(ruta, n_rows=0).columns
        if all(c in encabezado for c in catalogo.COLUMNAS):
            return "catalogo"
        if encabezado == COLUMNAS_CSV:
            return "precio_csv"
    return "otro"


def auditar(
    directorio: pathlib.Path,
    destino: pathlib.Path,
    manifiesto_previo: pathlib.Path | None = None,
    ruta_calendario: pathlib.Path | None = None,
    ruta_kn: pathlib.Path | None = None,
    tickers_clave: tuple = ("ASN", "EQR", "SHPG", "SPY", "BLS", "FRX1"),
) -> dict:
    """Inventario y diagnóstico de `directorio`; escribe `inventario.csv` y `auditoria.json` en `destino`."""
    directorio = pathlib.Path(directorio)
    destino = pathlib.Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    filas = []
    fechas_por_archivo = collections.Counter()
    for ruta in sorted(p for p in directorio.iterdir() if p.is_file()):
        rol = _rol(ruta)
        fila = {"archivo": ruta.name, "rol": rol, "bytes": ruta.stat().st_size, "sha256": sha256_archivo(ruta)}
        if rol == "precio_ohlcv":
            marco = pl.read_parquet(ruta, columns=["m_date", "m_close"])
            fechas = marco["m_date"]
            fila.update({
                "filas": marco.height,
                "desde": str(fechas.min()),
                "hasta": str(fechas.max()),
                "fechas_duplicadas": int(fechas.is_duplicated().sum()),
                "ordenado": bool(fechas.is_sorted()),
                "cierres_no_positivos": int((marco["m_close"] <= 0).sum()),
                "cierres_nulos": int(marco["m_close"].null_count()),
            })
            fechas_por_archivo.update(fechas.to_list())
        elif rol == "tasa":
            marco = pl.read_parquet(ruta)
            fila.update({"filas": marco.height, "desde": str(marco["m_date"].min()), "hasta": str(marco["m_date"].max())})
        filas.append(fila)
    inventario = pl.DataFrame(filas)
    inventario.write_csv(destino / "inventario.csv")
    roles = dict(collections.Counter(f["rol"] for f in filas))
    resumen = {
        "directorio": directorio.name,
        "fecha_auditoria": datetime.datetime.now().isoformat(timespec="seconds"),
        "archivos": len(filas),
        "roles": roles,
        "version_datos": sha256_texto("".join(f"{f['archivo']}:{f['sha256']};" for f in filas)),
        "precios_con_problemas": [
            f["archivo"] for f in filas
            if f["rol"] == "precio_ohlcv" and (f["fechas_duplicadas"] or not f["ordenado"] or f["cierres_no_positivos"])
        ],
        "archivos_otro_rol": [f["archivo"] for f in filas if f["rol"] == "otro"],
    }
    if manifiesto_previo is not None and pathlib.Path(manifiesto_previo).exists():
        previo = json.loads(pathlib.Path(manifiesto_previo).read_text(encoding="utf-8"))
        hashes = previo.get("hashes_md5") or previo.get("hashes_sha256") or {}
        algoritmo = "md5" if "hashes_md5" in previo else "sha256"
        comparacion = {"ausentes": [], "modificados": [], "iguales": []}
        for nombre, valor in hashes.items():
            ruta = directorio / nombre
            if not ruta.exists():
                comparacion["ausentes"].append(nombre)
                continue
            actual = md5_archivo(ruta) if algoritmo == "md5" else sha256_archivo(ruta)
            comparacion["iguales" if actual == valor else "modificados"].append(nombre)
        resumen["comparacion_manifiesto_previo"] = {
            "manifiesto": pathlib.Path(manifiesto_previo).parent.name,
            "algoritmo": algoritmo,
            "ausentes": comparacion["ausentes"],
            "modificados": len(comparacion["modificados"]),
            "iguales": comparacion["iguales"],
            "nota": "Un hash detecta cambios; no recupera el archivo anterior. Sin copia de los datos previos no hay regeneración exacta.",
        }
        resumen["comparacion_manifiesto_previo"]["anadidos"] = len([f for f in filas if f["archivo"] not in hashes])
    if ruta_calendario is not None:
        sesiones = set(
            calendario.cargar_calendario(ruta_calendario, datetime.date(1998, 1, 2), datetime.date(2026, 8, 14)).to_list()
        )
        fuera = sorted(d for d in fechas_por_archivo if d not in sesiones and d >= datetime.date(1998, 1, 2))
        escasas = sorted(d for d in sesiones if fechas_por_archivo.get(d, 0) < 500)
        resumen["calendario"] = {
            "fechas_con_datos_fuera_del_calendario": [str(d) for d in fuera[:50]],
            "sesiones_con_menos_de_500_archivos": [str(d) for d in escasas[:50]],
        }
        if ruta_kn is not None:
            kn = pl.read_csv(ruta_kn, try_parse_dates=True)["m_date"].to_list()
            en_rango = {d for d in kn if datetime.date(1998, 1, 2) <= d <= datetime.date(2026, 8, 14)}
            resumen["calendario"]["kn_fuera_del_calendario"] = [str(d) for d in sorted(en_rango - sesiones)]
            resumen["calendario"]["calendario_sin_kn"] = [
                str(d) for d in sorted(sesiones - en_rango) if d >= min(en_rango)
            ][:50]
    rutas_catalogo = [directorio / f["archivo"] for f in filas if f["rol"] == "catalogo"]
    if rutas_catalogo:
        fichas = catalogo.cargar_catalogo(rutas_catalogo[0])
        resumen["catalogo"] = {
            "archivo": rutas_catalogo[0].name,
            "tickers_tablas_precio": len(fichas),
            "categorias": dict(collections.Counter(f.categoria for f in fichas.values()).most_common(12)),
            "monedas": dict(collections.Counter(f.moneda for f in fichas.values()).most_common(8)),
            "clave": {
                t: ({
                    "nombre": fichas[t].nombre, "categoria": fichas[t].categoria, "moneda": fichas[t].moneda,
                    "domicilio": fichas[t].domicilio, "deslistado": fichas[t].deslistado,
                    "precio_desde": fichas[t].primera_fecha_precio, "precio_hasta": fichas[t].ultima_fecha_precio,
                    "relacionados": fichas[t].relacionados,
                    "elegibilidad_mandato": catalogo.elegibilidad_mandato(fichas[t]) or "elegible",
                    "serie_local": any((directorio / f"{t}{x}").exists() for x in (".parquet", ".csv")),
                } if t in fichas else {"en_catalogo": False,
                                       "serie_local": any((directorio / f"{t}{x}").exists() for x in (".parquet", ".csv"))})
                for t in tickers_clave
            },
            "nota": "Foto actual del catálogo (no point-in-time). El ticker 'DFF' del catálogo es otro instrumento, no la tasa.",
        }
    (destino / "auditoria.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    return resumen


def sha256_texto(texto: str) -> str:
    """SHA-256 de un texto UTF-8."""
    import hashlib

    return hashlib.sha256(texto.encode("utf-8")).hexdigest()
