"""Funciones públicas estables del backend, independientes del HTML y de la CLI.

Ejemplo:
    from pensionadas import api
    resultado = api.correr("config/tavan_historico_2015_ema.yaml")
    print(resultado.run_id, resultado.ruta_json)

Ninguna función usa IA, agentes ni claves de modelos: cargan datos locales, simulan con reglas deterministas y
escriben archivos. Errores: `ErrorConfiguracion`, `ErrorCartera`, `ErrorDatos` (entrada inválida) y
`CorridaBloqueada` / `ErrorIntegridad` (la corrida no puede completarse de forma defendible).
"""

from __future__ import annotations

import dataclasses
import pathlib

from pensionadas import auditoria, corrida
from pensionadas.config import cargar_configuracion

__all__ = [
    "ResultadoCorrida",
    "auditar",
    "correr",
    "importar_eventos",
    "reporte",
    "simular",
    "validar",
]


@dataclasses.dataclass(frozen=True)
class ResultadoCorrida:
    """Rutas y salida en memoria de una corrida terminada."""

    carpeta: pathlib.Path
    resumen: list
    ruta_html: pathlib.Path
    ruta_json: pathlib.Path
    run_id: str
    salida: dict


def validar(ruta_configuracion: str | pathlib.Path) -> list:
    """Valida configuración, cartera y datos sin simular. Devuelve la lista de validaciones."""
    configuracion = cargar_configuracion(ruta_configuracion)
    return corrida.preparar(configuracion).validaciones


def simular(ruta_configuracion: str | pathlib.Path) -> dict:
    """Corre la simulación completa y devuelve la salida en memoria, sin escribir archivos."""
    configuracion = cargar_configuracion(ruta_configuracion)
    return corrida.ejecutar(corrida.preparar(configuracion))


def correr(ruta_configuracion: str | pathlib.Path, carpeta_reportes: str | pathlib.Path | None = None) -> ResultadoCorrida:
    """Corre y escribe `reports/<run_id>/` (resultados.json, CSV y reporte.html). Nunca sobrescribe una corrida."""
    from pensionadas.corrida import resumen_corrida

    configuracion = cargar_configuracion(ruta_configuracion)
    sesion = corrida.preparar(configuracion)
    run_id = corrida.identificador_corrida(configuracion, sesion.cartera)
    destino = pathlib.Path(carpeta_reportes or configuracion.raiz / "reports") / run_id
    salida = corrida.ejecutar(sesion)
    resumen = resumen_corrida(salida, configuracion)
    from pensionadas.reporte import escribir

    ruta_html = escribir(destino, run_id, salida, configuracion, resumen)
    return ResultadoCorrida(
        carpeta=destino,
        resumen=resumen,
        ruta_html=ruta_html,
        ruta_json=destino / "resultados.json",
        run_id=run_id,
        salida=salida,
    )


def reporte(corridas: dict, destino: str | pathlib.Path, vigente: bool = False, motivo: str = "") -> pathlib.Path:
    """HTML de 4 pestañas (TAVAN, KIVUN, KHATAR, FLUJO) desde carpetas de corridas guardadas, sin simular.

    `corridas` = {product_id: carpeta}; los productos sin carpeta aparecen «en preparación». Escribe también
    `productos/<id>/producto.json` (contrato v2) en `destino`.
    Escribe además `metadatos_reporte.json` y `LEEME.txt` y, si `destino` está en `operacion/reports/`, registra el
    reporte en el índice central `docs/indice_reportes.yaml` (con `vigente=True`, como vigente).
    """
    from pensionadas import indice, presentacion

    seleccion = {k: pathlib.Path(v) for k, v in corridas.items() if v}
    ruta = presentacion.renderizar(seleccion, pathlib.Path(destino))
    indice.registrar_reporte(pathlib.Path(destino), seleccion, vigente, motivo)

    return ruta


def importar_eventos(
    origen: str | pathlib.Path,
    estrategia: str,
    reserva_motor: float,
    prefijo: str | pathlib.Path,
    nota_regla: str,
    calendario: str | pathlib.Path = "config/calendario_sesiones.csv",
    meses_regla_documentada: tuple = (6, 12),
    eventos_corporativos: str | pathlib.Path | None = None,
    fotografia: str | pathlib.Path | None = None,
    copias: tuple = (),
) -> dict:
    """Importa UNA estrategia de un historial con eventos a entradas normalizadas nuevas (ver `pensionadas.eventos_motor`).

    No sobrescribe archivos ni modifica el original; devuelve el resumen (hash, rebalanceos, ventas y salidas sin venta).
    """
    import datetime

    from pensionadas import calendario as modulo_calendario
    from pensionadas.eventos_motor import importar_historial_eventos

    sesiones = modulo_calendario.cargar_calendario(pathlib.Path(calendario), datetime.date(1997, 1, 2), datetime.date(2026, 12, 31)).to_list()
    return importar_historial_eventos(
        pathlib.Path(origen), estrategia, reserva_motor, pathlib.Path(prefijo), sesiones, tuple(meses_regla_documentada),
        nota_regla, pathlib.Path(eventos_corporativos) if eventos_corporativos else None,
        pathlib.Path(fotografia) if fotografia else None, tuple(pathlib.Path(c) for c in copias),
    )


def auditar(directorio: str | pathlib.Path, destino: str | pathlib.Path, **opciones: object) -> dict:
    """Auditoría de solo lectura de una carpeta de datos (ver `pensionadas.auditoria.auditar`)."""
    return auditoria.auditar(pathlib.Path(directorio), pathlib.Path(destino), **opciones)
