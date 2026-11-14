"""
Metadatos portables de corridas y reportes, e índice central de reportes (P5 de docs/AUDITORIA_ARQUITECTURA.md).

- `metadatos_corrida.json` (corridas nuevas): rutas relativas a la raíz del proyecto (`operacion/`). No sustituye a
  `resultados.json` ni a `configuracion_efectiva.json`, que conservan su formato (y sus rutas absolutas) por
  compatibilidad.
- `metadatos_reporte.json` y `LEEME.txt` (reportes nuevos de `pensionadas reporte`): fecha, corridas de origen y estado
  AL GENERARSE. Nunca afirman ser el vigente: eso lo dice solo el índice central.
- Índice central `docs/indice_reportes.yaml`: lista de reportes con su estado. Exactamente uno es `vigente`.

No modifica corridas ni reportes existentes. No usa red.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import pathlib

import yaml

__all__ = [
    "ESTADOS_REPORTE",
    "RUTA_INDICE",
    "cargar_indice",
    "escribir_metadatos_corrida",
    "registrar_reporte",
    "validar_indice",
    "vigente",
]

RAIZ_PROYECTO = pathlib.Path(__file__).resolve().parents[2]
RUTA_INDICE = RAIZ_PROYECTO / "docs" / "indice_reportes.yaml"
ESQUEMA_METADATOS = "1.0.0"
ESTADOS_REPORTE = ("vigente", "superado", "intermedio", "defectuoso", "historico", "generado")


def _relativa(ruta: pathlib.Path | str | None, raiz: pathlib.Path) -> str | None:
    """Ruta relativa a `raiz` con separador `/` (None si no hay ruta o está en otra unidad)."""
    if ruta is None:
        return None
    try:
        return pathlib.Path(os.path.relpath(pathlib.Path(ruta).resolve(), raiz.resolve())).as_posix()
    except ValueError:
        return None


def _sha256(ruta: pathlib.Path) -> str | None:
    """SHA-256 de un archivo (None si no existe)."""
    return hashlib.sha256(ruta.read_bytes()).hexdigest() if ruta.is_file() else None


def escribir_metadatos_corrida(destino: pathlib.Path, run_id: str, configuracion: object) -> pathlib.Path:
    """`metadatos_corrida.json`: identificación y rutas de entrada relativas a la raíz del proyecto (portables)."""
    raiz = pathlib.Path(configuracion.raiz)
    datos = {clave: _relativa(valor, raiz) for clave, valor in sorted(configuracion.datos.items())
             if isinstance(valor, (str, pathlib.Path)) and clave != "directorio_series"}
    datos["directorio_series"] = _relativa(configuracion.datos.get("directorio_series"), raiz)
    documento = {
        "esquema_metadatos": ESQUEMA_METADATOS,
        "run_id": run_id,
        "producto": configuracion.producto,
        "generado": datetime.datetime.now().isoformat(timespec="seconds"),
        "raiz_proyecto": "carpeta con pyproject.toml (operacion/); todas las rutas son relativas a ella",
        "cartera": _relativa(getattr(configuracion, "archivo_cartera", None), raiz),
        "datos": datos,
        "nota": "resultados.json y configuracion_efectiva.json conservan rutas absolutas del equipo por compatibilidad.",
    }
    ruta = destino / "metadatos_corrida.json"
    ruta.write_text(json.dumps(documento, ensure_ascii=False, indent=1), encoding="utf-8")

    return ruta


def cargar_indice(ruta: pathlib.Path = RUTA_INDICE) -> dict:
    """Índice central de reportes ({version, reportes: [...]})."""
    if not ruta.exists():
        return {"version": 1, "reportes": []}

    return yaml.safe_load(ruta.read_text(encoding="utf-8")) or {"version": 1, "reportes": []}


def validar_indice(indice: dict) -> list:
    """Errores del índice: estados admitidos, carpetas únicas y exactamente un reporte vigente."""
    errores = []
    carpetas = [r.get("carpeta") for r in indice.get("reportes", [])]
    if len(carpetas) != len(set(carpetas)):
        errores.append("carpetas repetidas en el índice")
    for registro in indice.get("reportes", []):
        if registro.get("estado") not in ESTADOS_REPORTE:
            errores.append(f"{registro.get('carpeta')}: estado no admitido {registro.get('estado')!r}")
    vigentes = [r["carpeta"] for r in indice.get("reportes", []) if r.get("estado") == "vigente"]
    if len(vigentes) != 1:
        errores.append(f"debe haber exactamente un reporte vigente; hay {len(vigentes)}: {vigentes}")

    return errores


def vigente(ruta: pathlib.Path = RUTA_INDICE) -> dict | None:
    """Registro del reporte vigente según el índice central."""
    return next((r for r in cargar_indice(ruta).get("reportes", []) if r.get("estado") == "vigente"), None)


def registrar_reporte(
    destino: pathlib.Path,
    corridas: dict,
    marcar_vigente: bool = False,
    motivo: str = "",
    ruta_indice: pathlib.Path = RUTA_INDICE,
) -> dict:
    """
    Escribe `metadatos_reporte.json` y `LEEME.txt` en `destino` y añade el reporte al índice central.

    Con `marcar_vigente`, el reporte nuevo pasa a `vigente` y el anterior vigente a `superado`; sin él, queda
    `generado` (el vigente no cambia). Los LEEME dicen solo el estado AL GENERARSE y remiten al índice.
    Solo se registran en el índice los reportes escritos dentro de `operacion/reports/` (no los de carpetas temporales
    o de pruebas); fuera de ahí se escriben los metadatos, pero el índice no cambia.
    """
    raiz = RAIZ_PROYECTO
    fecha = datetime.datetime.now().isoformat(timespec="seconds")
    origen = {}
    for producto, carpeta in sorted(corridas.items()):
        carpeta = pathlib.Path(carpeta)
        resultados = carpeta / "resultados.json"
        run_id = json.loads(resultados.read_text(encoding="utf-8")).get("run_id") if resultados.exists() else None
        origen[producto] = {
            "ruta": _relativa(carpeta, raiz),
            "tipo": "configuracion" if carpeta.suffix in (".yaml", ".yml") else "corrida",
            "run_id": run_id,
            "sha256_resultados": _sha256(resultados),
        }
    estado = "vigente" if marcar_vigente else "generado"
    registro = {
        "carpeta": _relativa(destino, raiz),
        "fecha": fecha,
        "estado": estado,
        "corridas": {p: (o["run_id"] or o["ruta"]) for p, o in origen.items()},
        "motivo": motivo or ("marcado como vigente al generarse" if marcar_vigente else "generado; no se marcó como vigente"),
    }
    dentro = destino.resolve().is_relative_to((raiz / "reports").resolve())
    if not dentro:
        registro["estado"] = estado = "generado"
        registro["motivo"] = "generado fuera de operacion/reports/: no se registra en el índice central"
    indice = cargar_indice(ruta_indice)
    if dentro and any(r.get("carpeta") == registro["carpeta"] for r in indice["reportes"]):
        mensaje = f"{registro['carpeta']} ya está en el índice; no se sobrescribe"
        raise ValueError(mensaje)
    if marcar_vigente and dentro:
        for anterior in indice["reportes"]:
            if anterior.get("estado") == "vigente":
                anterior["estado"] = "superado"
                anterior["motivo"] = f"superado por {registro['carpeta']} ({fecha[:10]})"
    if dentro:
        indice["reportes"].append(registro)
    metadatos = {
        "esquema_metadatos": ESQUEMA_METADATOS,
        "generado": fecha,
        "estado_al_generarse": estado,
        "estado_actual": f"consultar el índice central {_relativa(ruta_indice, raiz)}",
        "corridas_origen": origen,
        "motivo": registro["motivo"],
    }
    (destino / "metadatos_reporte.json").write_text(json.dumps(metadatos, ensure_ascii=False, indent=1), encoding="utf-8")
    lineas = [
        "Reporte HTML de pensionadas (index.html).",
        f"Generado: {fecha}.",
        f"Estado al generarse: {estado}. Este archivo NO indica el estado actual: consulte {_relativa(ruta_indice, raiz)}.",
        "Corridas de origen (rutas relativas a operacion/):",
        *(f"  - {p}: {o['ruta']} (run_id {o['run_id'] or 'n/a'})" for p, o in origen.items()),
        f"Motivo: {registro['motivo']}.",
    ]
    (destino / "LEEME.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    if dentro:
        errores = validar_indice(indice)
        if errores and marcar_vigente:
            raise ValueError("; ".join(errores))
        ruta_indice.write_text(_yaml_indice(indice), encoding="utf-8")

    return registro


def _yaml_indice(indice: dict) -> str:
    """Serializa el índice con un encabezado explicativo."""
    encabezado = (
        "# Índice central de reportes HTML. FUENTE ÚNICA del reporte vigente (exactamente uno con estado: vigente).\n"
        "# Lo actualiza `pensionadas reporte` (estado generado, o vigente con --vigente) y puede editarse a mano para\n"
        "# reclasificar (superado, intermedio, defectuoso, historico). Rutas relativas a operacion/. Los LEEME.txt de cada\n"
        "# carpeta solo dicen el estado AL GENERARSE.\n"
    )

    return encabezado + yaml.safe_dump(indice, allow_unicode=True, sort_keys=False, width=120)
