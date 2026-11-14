"""Línea de comandos: validar, correr, reporte, auditar, calendario y flujo (sin IA, agentes ni claves de modelos).

Códigos de salida: 0 éxito; 1 diagrama inconsistente (flujo --validar); 2 configuración o datos rechazados;
3 corrida detenida por un bloqueo o error de integridad (se escribe BLOQUEADA.md, no un reporte).
"""

from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import sys
import traceback

from pensionadas import corrida, indice, productos, reporte
from pensionadas.corrida import resumen_corrida
from pensionadas.cartera import ErrorCartera
from pensionadas.config import ErrorConfiguracion, cargar_configuracion
from pensionadas.datos import ErrorDatos
from pensionadas.motor import CorridaBloqueada, ErrorIntegridad

__all__ = ["main", "resumen_corrida"]


def main(argumentos: list | None = None) -> int:
    """Punto de entrada."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    analizador = argparse.ArgumentParser(prog="pensionadas", description="Backtest en USD de carteras y gestión activa.")
    sub = analizador.add_subparsers(dest="comando", required=True)
    for nombre in ("validar", "correr"):
        comando = sub.add_parser(nombre)
        comando.add_argument("--config", required=True, type=pathlib.Path)
        if nombre == "correr":
            comando.add_argument("--salida", type=pathlib.Path, default=None, help="Carpeta de reportes (por defecto reports/)")
    comando = sub.add_parser("auditar", help="Inventario de solo lectura de una carpeta de datos")
    comando.add_argument("--directorio", required=True, type=pathlib.Path)
    comando.add_argument("--destino", required=True, type=pathlib.Path)
    comando.add_argument("--manifiesto-previo", type=pathlib.Path, default=None)
    comando.add_argument("--calendario", type=pathlib.Path, default=None)
    comando.add_argument("--kn", type=pathlib.Path, default=None)
    comando = sub.add_parser("reporte", help="HTML de 4 pestañas desde corridas guardadas (no simula)")
    comando.add_argument("--destino", required=True, type=pathlib.Path)
    comando.add_argument("--vigente", action="store_true",
                         help="Marca el reporte nuevo como vigente en docs/indice_reportes.yaml (el anterior pasa a superado)")
    comando.add_argument("--motivo", default="", help="Motivo que se registra en el índice central")
    for producto in productos.ids():
        comando.add_argument(f"--{producto}", type=pathlib.Path, default=None,
                             help=f"Carpeta de una corrida de {producto} o, si aún no hay corrida, su configuración YAML (se valida sin simular)")
    comando = sub.add_parser("importar-pesos", help="Convierte pesos de un motor en formato ancho al formato largo (no transforma valores)")
    comando.add_argument("--origen", required=True, type=pathlib.Path)
    comando.add_argument("--destino", required=True, type=pathlib.Path)
    comando.add_argument("--calendario", type=pathlib.Path, default=pathlib.Path("config/calendario_sesiones.csv"))
    comando.add_argument("--descripcion", default="Pesos del motor importados")
    comando = sub.add_parser("importar-eventos", help="Importa UNA estrategia de un historial con eventos (rebalanceos y ventas) sin sobrescribir")
    comando.add_argument("--origen", required=True, type=pathlib.Path)
    comando.add_argument("--estrategia", required=True, help="Nombre exacto de la estrategia en el archivo")
    comando.add_argument("--reserva-motor", required=True, type=float, help="Reserva de efectivo del motor en cada rebalanceo (p. ej. 0.02)")
    comando.add_argument("--prefijo", required=True, type=pathlib.Path, help="Prefijo de los archivos nuevos, p. ej. config/kivun")
    comando.add_argument("--nota-regla", required=True, help="Fuente de la regla documentada de fechas (texto de procedencia)")
    comando.add_argument("--meses-regla-documentada", default="6,12", help="Meses cuyo primer día hábil sigue la regla documentada")
    comando.add_argument("--calendario", type=pathlib.Path, default=pathlib.Path("config/calendario_sesiones.csv"))
    comando.add_argument("--eventos-corporativos", type=pathlib.Path, default=None)
    comando.add_argument("--fotografia", type=pathlib.Path, default=None)
    comando.add_argument("--copia", type=pathlib.Path, action="append", default=[], help="Copia del origen cuyo hash se compara (no se usa)")
    comando = sub.add_parser("calendario", help="Genera el calendario de sesiones NYSE por reglas documentadas")
    comando.add_argument("--destino", required=True, type=pathlib.Path)
    comando.add_argument("--desde", default="1997-01-01")
    comando.add_argument("--hasta", default="2026-12-31")
    comando = sub.add_parser("flujo", help="Valida el diagrama contra el código o lo exporta en Markdown")
    comando.add_argument("--markdown", type=pathlib.Path, default=None)
    opciones = analizador.parse_args(argumentos)

    if opciones.comando == "auditar":
        from pensionadas import auditoria

        resumen = auditoria.auditar(
            opciones.directorio, opciones.destino, opciones.manifiesto_previo, opciones.calendario, opciones.kn
        )
        print(json.dumps({k: v for k, v in resumen.items() if k != "catalogo"}, indent=1, ensure_ascii=False)[:4000])
        print(f"Auditoría: {opciones.destino}")
        return 0
    if opciones.comando == "reporte":
        from pensionadas import presentacion

        corridas = {p: getattr(opciones, p) for p in productos.ids() if getattr(opciones, p)}
        for producto, carpeta in corridas.items():
            es_configuracion = carpeta.suffix in (".yaml", ".yml") and carpeta.is_file()
            if not es_configuracion and not (carpeta / "resultados.json").exists() and not (carpeta / "BLOQUEADA.md").exists():
                print(f"RECHAZADA: {carpeta} no es una carpeta de corrida ni una configuración YAML ({producto})")
                return 2
        if opciones.destino.exists() and any(opciones.destino.iterdir()):
            print(f"RECHAZADA: {opciones.destino} ya existe y no está vacía; no se sobrescriben reportes")
            return 2
        ruta = presentacion.renderizar(corridas, opciones.destino)
        registro = indice.registrar_reporte(opciones.destino, corridas, opciones.vigente, opciones.motivo)
        print(f"Reporte: {ruta}")
        print(f"Índice central: {registro['carpeta']} → {registro['estado']} ({indice.RUTA_INDICE.name})")
        return 0
    if opciones.comando == "importar-pesos":
        from pensionadas import calendario
        from pensionadas.cartera import importar_pesos_anchos

        if opciones.destino.exists():
            print(f"RECHAZADA: {opciones.destino} ya existe; no se sobrescribe")
            return 2
        sesiones = calendario.cargar_calendario(
            opciones.calendario, datetime.date(1997, 1, 2), datetime.date(2026, 12, 31)).to_list()
        resumen = importar_pesos_anchos(opciones.origen, opciones.destino, sesiones, opciones.descripcion)
        print(json.dumps(resumen, ensure_ascii=False, indent=1))
        return 0
    if opciones.comando == "importar-eventos":
        from pensionadas import api
        from pensionadas.eventos_motor import ErrorHistorial

        try:
            resumen = api.importar_eventos(
                opciones.origen, opciones.estrategia, opciones.reserva_motor, opciones.prefijo, opciones.nota_regla,
                opciones.calendario, tuple(int(m) for m in opciones.meses_regla_documentada.split(",") if m.strip()),
                opciones.eventos_corporativos, opciones.fotografia, tuple(opciones.copia),
            )
        except ErrorHistorial as error:
            print(f"RECHAZADA: {error}")
            return 2
        print(json.dumps(resumen, ensure_ascii=False, indent=1))
        return 0
    if opciones.comando == "calendario":
        from pensionadas import calendario

        ruta = calendario.escribir_calendario(
            opciones.destino, datetime.date.fromisoformat(opciones.desde), datetime.date.fromisoformat(opciones.hasta)
        )
        print(f"Calendario: {ruta}")
        return 0
    if opciones.comando == "flujo":
        from pensionadas import flujo

        definicion = flujo.cargar()
        errores = flujo.validar(definicion)
        for error in errores:
            print(f"ERROR: {error}")
        if opciones.markdown is not None:
            opciones.markdown.write_text(flujo.markdown(definicion), encoding="utf-8")
            print(f"Markdown: {opciones.markdown}")
        print("Diagrama consistente con el código." if not errores else f"{len(errores)} inconsistencias.")
        return 1 if errores else 0

    try:
        configuracion = cargar_configuracion(opciones.config)
        sesion = corrida.preparar(configuracion)
    except (ErrorConfiguracion, ErrorCartera, ErrorDatos, CorridaBloqueada, ValueError) as error:
        print(f"RECHAZADA: {error}")
        return 2
    if opciones.comando == "validar":
        for validacion in sesion.validaciones:
            print(f"[{validacion['estado']}] {validacion['control']}: {validacion['detalle']}")
        print("Configuración y cartera válidas.")
        return 0

    run_id = corrida.identificador_corrida(configuracion, sesion.cartera)
    base = opciones.salida or configuracion.raiz / "reports"
    destino = pathlib.Path(base) / run_id
    try:
        salida = corrida.ejecutar(sesion)
    except (CorridaBloqueada, ErrorIntegridad, RuntimeError) as error:
        destino.mkdir(parents=True, exist_ok=False)
        diagnostico = destino / "BLOQUEADA.md"
        diagnostico.write_text(
            f"# Corrida {run_id} detenida\n\nMotivo: {error}\n\n```\n{traceback.format_exc()}\n```\n", encoding="utf-8"
        )
        print(f"DETENIDA: {error}\nDiagnóstico: {diagnostico}")
        return 3
    resumen = resumen_corrida(salida, configuracion)
    ruta = reporte.escribir(destino, run_id, salida, configuracion, resumen)
    for linea in resumen:
        print("-", linea)
    print(f"Reporte: {ruta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
