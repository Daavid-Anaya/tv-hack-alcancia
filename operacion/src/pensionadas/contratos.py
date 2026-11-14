"""Contrato de resultados para un frontend: `resultados.json` versionado (schema_version) y CSV asociados.

El frontend consume estos datos y NO recalcula rendimientos ni reglas financieras. Convenciones:
- Fechas ISO 8601 (AAAA-MM-DD), sesiones NYSE, sin hora ni huso (cierre de mercado de Nueva York).
- Moneda USD en todos los importes; pesos y rendimientos como fracciones decimales (0.05 = 5%).
- Pesos sobre el patrimonio total; efectivo = 1 − Σ pesos.
- Valores no finitos (NaN, Infinity) se publican como null y se listan en `valores_nulos` con su motivo;
  el JSON se escribe con allow_nan=False (JSON estricto).
- Operaciones grandes: el JSON incluye solo conteos por cartera; el detalle está particionado por cartera en
  `operaciones.csv` (columna `cartera`) para paginar sin servidor.
"""

from __future__ import annotations

import datetime
import json
import math
import pathlib

import numpy as np

from pensionadas import productos

__all__ = [
    "SCHEMA_VERSION",
    "a_json",
    "exportar",
]

SCHEMA_VERSION = "1.0.0"


def a_json(objeto: object, ruta: str, nulos: list) -> object:
    """Convierte numpy/fechas a tipos JSON; NaN/Infinity -> None registrando la ruta del valor."""
    if isinstance(objeto, dict):
        return {str(k): a_json(v, f"{ruta}.{k}", nulos) for k, v in objeto.items()}
    if isinstance(objeto, (list, tuple, set)):
        return [a_json(v, f"{ruta}[{i}]", nulos) for i, v in enumerate(objeto)]
    if isinstance(objeto, np.ndarray):
        return a_json(objeto.tolist(), ruta, nulos)
    if isinstance(objeto, (np.bool_, bool)):
        return bool(objeto)
    if isinstance(objeto, (np.integer,)):
        return int(objeto)
    if isinstance(objeto, (float, np.floating)):
        valor = float(objeto)
        if not math.isfinite(valor):
            nulos.append(ruta)
            return None
        return valor
    if isinstance(objeto, (datetime.date, np.datetime64)):
        return str(objeto)
    if isinstance(objeto, pathlib.Path):
        return objeto.name
    return objeto


def _curvas(salida: dict) -> dict:
    """Patrimonio diario (USD) por cartera y referencia, con fechas compartidas."""
    series = {nombre: resultado.patrimonio for nombre, resultado in salida["carteras"].items()}
    series.update(salida["referencias"])
    return {"fechas": [str(f) for f in salida["fechas"]], "patrimonio_usd": series}


def _efectivo(salida: dict) -> dict:
    """Fracción de efectivo y exposición diaria por cartera simulada."""
    return {
        nombre: {"efectivo_fraccion": resultado.efectivo / resultado.patrimonio, "exposicion": resultado.exposicion}
        for nombre, resultado in salida["carteras"].items()
    }


def exportar(destino: pathlib.Path, run_id: str, salida: dict, configuracion) -> pathlib.Path:
    """Escribe `resultados.json` en `destino` y devuelve su ruta."""
    advertencias = [v for v in salida["validaciones"] if v["estado"] != "aprobado"]
    concentracion = [{k: v for k, v in c.items() if k != "serie_maximo_diario"} for c in salida.get("concentracion", [])]
    experimento = salida.get("experimento") or {}
    documento = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "generado": datetime.datetime.now().isoformat(timespec="seconds"),
        "producto": {
            "id": configuracion.producto,
            "nombre_canonico": configuracion.nombre_producto,
            "etiqueta_visual": productos.ficha(configuracion.producto)["etiqueta"],
        },
        "version_codigo": salida["entorno"],
        "version_datos": salida.get("version_datos"),
        "parametros": configuracion.como_dict(),
        "convenciones": {
            "moneda": "USD",
            "fechas": "ISO 8601, sesiones NYSE (config/calendario_sesiones.csv)",
            "pesos": "fracción del patrimonio total; efectivo = 1 - suma de pesos",
            "benchmark": "KN US Equity Core, serie publicada de rendimientos (teórico, sin costos)",
            "tasa_referencia": "DFF: rf_t = DFF[t-1] * días naturales / 360 (Sharpe, Sortino, alpha)",
            "remuneracion_efectivo": configuracion.remuneracion_efectivo,
            "objetivo_sortino": "DFF",
            "anualizacion": "252 sesiones; CAGR con días naturales / 365.25",
            "alpha_beta": "MCO de excesos diarios sobre KN; inferencia HAC Newey-West",
            "tracking_error": "desviación de rendimientos activos diarios (cartera - KN) * raíz(252); sin HAC",
        },
        "advertencias": advertencias,
        "validaciones": salida["validaciones"],
        "bloques": salida["bloques"],
        "resumen": [m for m in salida["metricas"] if m["bloque"] == "completo"],
        "metricas": salida["metricas"],
        "alpha_beta": salida.get("alpha_beta", []),
        "curvas": _curvas(salida),
        "efectivo": _efectivo(salida),
        "operaciones": {
            "archivo": "operaciones.csv",
            "particion": "columna cartera",
            "conteo_por_cartera": {n: len(r.operaciones) for n, r in salida["carteras"].items()},
        },
        "eventos": {"archivo": "eventos.csv", "conteo_por_cartera": {n: len(r.eventos) for n, r in salida["carteras"].items()}},
        "contribuciones": {
            "control": salida.get("por_accion", {}).get("atribucion"),
            "activa": salida.get("por_accion_activa", {}).get("atribucion"),
        },
        "regimenes": {
            "estadisticas": {k: v["estadisticas"] for k, v in salida.get("regimenes", {}).get("series", {}).items()},
            "estadisticas_cartera": salida.get("regimenes", {}).get("estadisticas_cartera"),
            "archivos": ["regimenes.csv", "regimenes_transiciones.csv"],
        },
        "experimento": {
            "modo": experimento.get("modo", "seleccion"),
            "candidato": experimento.get("candidato"),
            "seleccion": experimento.get("seleccion", {}).get("conclusion"),
            "sin_senal": experimento.get("sin_senal", []),
            "descomposicion_exposicion": experimento.get("descomposicion_exposicion", []),
            "etiqueta": "EXPERIMENTAL: simulación autorizada, no validada para inversión ni ganadora",
        } if experimento else None,
        "concentracion": concentracion,
        "cumplimiento": salida.get("cumplimiento", []),
        "manifiesto": {"sha256": salida["hashes_datos"], "version_datos": salida.get("version_datos")},
    }
    nulos = []
    limpio = a_json(documento, "$", nulos)
    limpio["valores_nulos"] = {
        "motivo": "valor no finito (NaN o Infinity): muestra insuficiente, denominador cero o serie sin dato",
        "rutas": nulos,
    }
    ruta = pathlib.Path(destino) / "resultados.json"
    ruta.write_text(json.dumps(limpio, ensure_ascii=False, allow_nan=False, indent=1), encoding="utf-8")
    return ruta
