"""Exportación de las tablas de una corrida (CSV/JSON) y utilidades de presentación compartidas.

El HTML de cuatro pestañas (TAVAN, KIVUN, KHATAR, FLUJO) lo genera `pensionadas.presentacion` desde los archivos
exportados aquí; este módulo no recalcula reglas financieras.
"""

from __future__ import annotations

import csv
import html
import json
import pathlib

import numpy as np

from pensionadas import contratos, indice, metricas, presentacion, regimenes
from pensionadas.config import Configuracion
from pensionadas.graficos import (  # reexportados: siguen disponibles como reporte.<nombre>
    _eje_log,
    _figura_regimen,
    _layout,
    _tabla_html,
    COLORES_REGIMEN,
    ESTILO,
    ESTILO_PESTANAS,
    FORMATOS,
    GLOSARIO,
    NOMBRES_REGIMEN,
    PALETA,
    PORCENTAJE,
    SCRIPT_PESTANAS,
)

__all__ = ["escribir"]


def _csv(ruta: pathlib.Path, filas: list) -> None:
    """Escribe una lista de diccionarios como CSV UTF-8."""
    if not filas:
        ruta.write_text("", encoding="utf-8")
        return
    columnas = list(dict.fromkeys(k for fila in filas for k in fila))
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(filas)


def _exportar(destino: pathlib.Path, salida: dict, configuracion: Configuracion) -> None:
    """Tablas subyacentes por corrida."""
    fechas = [str(f) for f in salida["fechas"]]
    carteras = salida["carteras"]
    patrimonio = []
    rendimientos = []
    for t, fecha in enumerate(fechas):
        fila = {"fecha": fecha}
        fila_r = {"fecha": fecha}
        for nombre, resultado in carteras.items():
            fila[f"{nombre} | patrimonio_usd"] = resultado.patrimonio[t]
            fila[f"{nombre} | efectivo_usd"] = resultado.efectivo[t]
            fila_r[nombre] = resultado.rendimientos[t]
        for nombre, valores in salida["referencias"].items():
            fila[f"{nombre} | valor_usd"] = valores[t]
            anterior = configuracion.capital_inicial_usd if t == 0 else valores[t - 1]
            fila_r[nombre] = valores[t] / anterior - 1
        fila_r["efectivo (rendimiento diario)"] = salida["efectivo_diario"][t]
        patrimonio.append(fila)
        rendimientos.append(fila_r)
    _csv(destino / "patrimonio.csv", patrimonio)
    _csv(destino / "rendimientos.csv", rendimientos)

    posiciones = []
    pesos = []
    operaciones = []
    eventos = []
    for nombre, resultado in carteras.items():
        for t in range(0, len(fechas)):
            fila_pos = {"cartera": nombre, "fecha": fechas[t]}
            fila_peso = {"cartera": nombre, "fecha": fechas[t], "efectivo": resultado.efectivo[t] / resultado.patrimonio[t]}
            for c, ticker in enumerate(resultado.tickers):
                fila_pos[ticker] = resultado.acciones[t, c]
                fila_peso[ticker] = resultado.pesos[t, c]
            posiciones.append(fila_pos)
            pesos.append(fila_peso)
        operaciones.extend({"cartera": nombre, **o} for o in resultado.operaciones)
        eventos.extend({"cartera": nombre, **e} for e in resultado.eventos)
    _csv(destino / "posiciones.csv", posiciones)
    _csv(destino / "pesos.csv", pesos)
    _csv(destino / "operaciones.csv", operaciones)
    _csv(destino / "eventos.csv", eventos)
    _csv(destino / "metricas.csv", salida["metricas"])
    _csv(destino / "validaciones.csv", salida["validaciones"])
    _csv(destino / "sensibilidad.csv", salida.get("sensibilidad", []))
    if "experimento" in salida and salida["experimento"].get("modo") != "fijo":
        _csv(destino / "registro_experimentos.csv", salida["experimento"]["registro"])
        _csv(destino / "seleccion.csv", salida["experimento"]["seleccion"]["bitacora"])
        _csv(destino / "comparacion_regimen.csv", salida["experimento"]["comparacion_regimen"])
    filas_reg = []
    reg = salida["regimenes"]
    for t, fecha in enumerate(reg["fechas"]):
        fila = {"fecha": str(fecha)}
        for ticker, datos in reg["series"].items():
            fila[f"{ticker} | tiempo_real"] = datos["causal"][t]
            fila[f"{ticker} | retrospectivo"] = datos["retrospectivo"][t]
        fila["cartera | agregado_tiempo_real"] = reg["cartera_agregado_causal"][t]
        fila["cartera | curva_pasiva_retrospectiva"] = reg["cartera_curva_pasiva_retrospectiva"][t]
        filas_reg.append(fila)
    _csv(destino / "regimenes.csv", filas_reg)
    estadisticas = [{"serie": k, **v["estadisticas"]} for k, v in reg["series"].items()]
    estadisticas.append({"serie": "cartera (agregado causal vs curva pasiva retrospectiva)", **reg["estadisticas_cartera"]})
    _csv(destino / "regimenes_estadisticas.csv", estadisticas)
    _csv(destino / "regimenes_transiciones.csv", _transiciones(reg))
    if "por_accion" in salida:
        _csv(destino / "atribucion_por_accion.csv", salida["por_accion"]["atribucion"]["filas"])
        _csv(destino / "conciliacion_atribucion.csv", [salida["por_accion"]["atribucion"]["conciliacion"]])
    _csv(destino / "resumen_estrategia.csv", _resumen_estrategia(salida, configuracion))
    if salida.get("kn_core_verificacion"):
        kn = dict(salida["kn_core_verificacion"])
        diario = kn.pop("_diario", None)
        if diario is not None:
            diario.write_csv(destino / "kn_core_verificacion_diaria.csv")
        (destino / "kn_core_verificacion.json").write_text(json.dumps(kn, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    if "historico" in salida:
        _csv(destino / "casos_historicos.csv", salida["historico"].get("casos", []))
        if salida["historico"].get("eventos_motor") and configuracion.convencion_fechas == "fecha_senal_explicita":
            _csv(destino / "eventos_motor_usados.csv", salida["historico"]["eventos_motor"])
        contraste = salida["historico"].get("contraste") or {}
        if contraste.get("eventos"):
            _csv(destino / "contraste_pesos_motor.csv", contraste["eventos"])
        if contraste.get("fotografia"):
            _csv(destino / "contraste_fotografia_final.csv", contraste["fotografia"])
            _csv(destino / "contraste_fotografia_relativos.csv", contraste.get("fotografia_relativos", []))
    if configuracion.archivo_ventas is not None:
        (destino / "ventas_usadas.csv").write_bytes(configuracion.archivo_ventas.read_bytes())
    _csv(destino / "alpha_beta.csv", _alpha_beta(salida))
    _csv(destino / "cumplimiento.csv", salida.get("cumplimiento", []))
    _csv(destino / "concentracion.csv", [{k: v for k, v in c.items() if k not in ("serie_maximo_diario", "excesos")} for c in salida.get("concentracion", [])])
    if "por_accion_activa" in salida:
        _csv(destino / "atribucion_por_accion_activa.csv", salida["por_accion_activa"]["atribucion"]["filas"])
    if salida.get("experimento", {}).get("sin_senal") is not None:
        _csv(destino / "activa_sin_senal.csv", salida["experimento"]["sin_senal"])

    (destino / "configuracion_efectiva.json").write_text(
        json.dumps(configuracion.como_dict(), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (destino / "configuracion_original.yaml").write_text(configuracion.texto_original, encoding="utf-8")
    (destino / "cartera_usada.csv").write_bytes(configuracion.archivo_cartera.read_bytes())
    (destino / "manifiesto_corrida.json").write_text(
        json.dumps({"hashes_sha256": salida["hashes_datos"], "version_datos": salida.get("version_datos"),
                    "entorno": salida["entorno"]}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _transiciones(reg: dict) -> list:
    """Transiciones de régimen de todas las series, tiempo real y retrospectivas."""
    filas = []
    for serie, datos in reg["series"].items():
        for tipo, codigos in (("tiempo real", datos["causal"]), ("retrospectivo (usa futuro)", datos["retrospectivo"])):
            filas.extend({"serie": serie, "tipo": tipo, **f} for f in regimenes.transiciones(reg["fechas"], codigos))
    for tipo, codigos in (
        ("tiempo real (agregado de activos)", reg["cartera_agregado_causal"]),
        ("retrospectivo de la curva pasiva (usa futuro)", reg["cartera_curva_pasiva_retrospectiva"]),
    ):
        filas.extend({"serie": "Cartera", "tipo": tipo, **f} for f in regimenes.transiciones(reg["fechas"], codigos))
    return filas


NO_DISPONIBLE = "no disponible"


def _principal(salida: dict) -> str:
    """Nombre de la cartera principal del reporte."""
    if "por_accion" in salida:
        return salida["por_accion"]["principal"]
    return next(iter(salida["carteras"]))


def _resumen_estrategia(salida: dict, configuracion: Configuracion) -> list:
    """Tabla resumen del periodo completo con convenciones comunes."""
    capital = configuracion.capital_inicial_usd
    completas = {m["serie"]: m for m in salida["metricas"] if m["bloque"] == "completo"}
    principal = _principal(salida)
    orden = [principal, *[n for n in salida["carteras"] if n != principal], *salida["referencias"]]
    filas = []
    for nombre in orden:
        m = completas.get(nombre, {})
        resultado = salida["carteras"].get(nombre)
        valores = resultado.patrimonio if resultado is not None else salida["referencias"][nombre]
        fila = {
            "serie": nombre,
            "tipo": "cartera simulada con costos" if resultado is not None else "referencia teórica sin costos",
            "periodo": f"{m.get('inicio', '')} a {m.get('fin', '')}",
            "capital_inicial_usd": capital,
            "capital_final_usd": float(valores[-1]) if np.isfinite(valores[-1]) else NO_DISPONIBLE,
            **{k: m.get(k, NO_DISPONIBLE) for k in ("rendimiento_acumulado", "cagr", "volatilidad_anual", "sharpe", "drawdown_maximo")},
        }
        if resultado is not None:
            fila["costos_usd"] = float(resultado.costos.sum())
            fila["efectivo_medio"] = m.get("efectivo_medio", NO_DISPONIBLE)
            fila["efectivo_min"] = m.get("efectivo_min", NO_DISPONIBLE)
            fila["efectivo_max"] = m.get("efectivo_max", NO_DISPONIBLE)
        else:
            fila["costos_usd"] = "0 (teórico)"
            if nombre.startswith("KN US") or "100% con dividendos" in nombre:
                fila["efectivo_medio"] = fila["efectivo_min"] = fila["efectivo_max"] = 0.0
            else:
                motivo = "no disponible: serie teórica sin registro diario de efectivo (30% en cada fin de mes)"
                fila["efectivo_medio"] = fila["efectivo_min"] = fila["efectivo_max"] = motivo
        filas.append(fila)
    return filas


def _alpha_beta(salida: dict) -> list:
    """Regresión de excesos diarios de cada serie contra KN US Equity Core (calculada en el backend)."""
    return list(salida.get("alpha_beta", []))


def escribir(destino: pathlib.Path, run_id: str, salida: dict, configuracion: Configuracion, resumen: list) -> pathlib.Path:
    """Exporta CSV/JSON de la corrida y genera `reporte.html` con la plantilla común de 4 pestañas.

    El HTML se construye desde los archivos recién escritos (contrato v2 vía `contrato_producto`), igual que para
    corridas guardadas: un solo camino de presentación. `resumen` se conserva en la firma por compatibilidad.
    """

    del resumen
    destino.mkdir(parents=True, exist_ok=False)
    _exportar(destino, salida, configuracion)
    contratos.exportar(destino, run_id, salida, configuracion)
    indice.escribir_metadatos_corrida(destino, run_id, configuracion)
    conjuntos = {}
    for clave in ("por_accion", "por_accion_activa"):
        if clave in salida:
            conjuntos[salida[clave]["principal"]] = salida[clave]["detalle"]
    if conjuntos:
        nulos = []
        (destino / "detalle_instrumentos.json").write_text(
            json.dumps(contratos.a_json({"carteras": conjuntos}, "$", nulos), ensure_ascii=False, allow_nan=False,
                       separators=(",", ":")),
            encoding="utf-8",
        )
    return presentacion.renderizar({configuracion.producto: destino}, destino, "reporte.html")
