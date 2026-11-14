"""Candidatos de gestión activa, cálculo de señales causales y protocolo de selección."""

from __future__ import annotations

import pathlib

import numpy as np
import yaml

from pensionadas import indicadores, regimenes
from pensionadas.datos import Mercado

__all__ = [
    "ErrorExperimento",
    "cargar_experimentos",
    "comprobar_causalidad",
    "indice_efectivo",
    "senal",
    "seleccionar",
]


class ErrorExperimento(ValueError):
    """Definición de experimentos inválida."""


FAMILIAS = {"media_movil", "cruce_ema", "macd", "momentum_absoluto", "puntaje_bot"}


def cargar_experimentos(ruta: pathlib.Path) -> dict:
    """Lee y valida la lista de candidatos y el presupuesto."""
    definicion = yaml.safe_load(pathlib.Path(ruta).read_text(encoding="utf-8"))
    candidatos = definicion.get("candidatos") or []
    identificadores = [c["id"] for c in candidatos]
    if len(set(identificadores)) != len(identificadores):
        raise ErrorExperimento("Identificadores de candidatos duplicados")
    for candidato in candidatos:
        if candidato.get("familia") not in FAMILIAS:
            raise ErrorExperimento(f"Familia desconocida en {candidato['id']}: {candidato.get('familia')}")
    total = len(candidatos) * (2 if definicion.get("filtro_regimen") else 1)
    if total > int(definicion["presupuesto_maximo"]):
        mensaje = f"{total} candidatos superan el presupuesto declarado ({definicion['presupuesto_maximo']})"
        raise ErrorExperimento(mensaje)
    definicion["total_candidatos"] = total
    return definicion


def indice_efectivo(mercado: Mercado, base_dias: int) -> np.ndarray:
    """Índice acumulado del efectivo DFF sobre todo el calendario cargado (causal)."""
    crecimiento = np.ones(mercado.fechas.size)
    crecimiento[1:] = 1 + mercado.tasa_efectivo[:-1] * mercado.dias[1:] / base_dias
    return np.cumprod(crecimiento)


def _puntaje_bot(alto: np.ndarray, bajo: np.ndarray, cierre_split: np.ndarray, ajustado: np.ndarray, minimo: int) -> np.ndarray:
    """Adaptación diaria del puntaje de entrada del bot; el spread intradía se omite por falta de datos."""
    fuerza_rsi = indicadores.rsi(ajustado, 14)
    condicion_rsi = (fuerza_rsi > 40) & (fuerza_rsi < 70)
    nvol = indicadores.volatilidad_bajista(ajustado, 30)
    umbral_nvol = np.full(nvol.shape, np.nan)
    if nvol.size > 80:
        vistas = np.lib.stride_tricks.sliding_window_view(nvol, 50)
        umbral_nvol[49:] = np.nanquantile(vistas, 0.45, axis=1)
    condicion_nvol = nvol < umbral_nvol
    condicion_macd = indicadores.macd(ajustado, 9, 26, 9) > 0
    tendencia = indicadores.ema(ajustado, 130)
    condicion_tendencia = np.zeros(ajustado.shape, dtype=bool)
    condicion_tendencia[5:] = tendencia[5:] > tendencia[:-5]
    rapida = indicadores.ema(ajustado, 9)
    lenta = indicadores.ema(ajustado, 26)
    condicion_cruce = (rapida - lenta) > 0.005 * lenta
    regimen = regimenes.regimen_causal(alto, bajo, cierre_split, ajustado, {"adx_umbral": 22, "confirmacion_sesiones": 1})
    maximo_previo = np.full(ajustado.shape, np.nan)
    if ajustado.size > 51:
        vistas = np.lib.stride_tricks.sliding_window_view(ajustado[:-1], 50)
        maximo_previo[50:] = vistas.max(axis=1)
    ruptura = ajustado > maximo_previo
    condicion_quinta = np.where(regimen == regimenes.LATERAL, ruptura, condicion_cruce)
    puntaje = (
        condicion_rsi.astype(int)
        + condicion_nvol.astype(int)
        + condicion_macd.astype(int)
        + condicion_tendencia.astype(int)
        + condicion_quinta.astype(int)
    )
    salida = (puntaje >= minimo).astype(float)
    salida[: 180] = np.nan
    return salida


def senal(mercado: Mercado, candidato: dict, con_regimen: bool, parametros_regimen: dict, base_dias: int) -> np.ndarray:
    """Matriz de señal 1/0 (NaN sin historia) calculada solo con datos hasta cada cierre."""
    familia = candidato["familia"]
    parametros = candidato.get("parametros", {})
    ajustado = mercado.adj_cierre
    if familia == "media_movil":
        ventana = int(parametros["ventana"])
        base = indicadores.aplicar_por_activo(
            lambda x: np.where(np.isnan(indicadores.sma(x, ventana)), np.nan, x > indicadores.sma(x, ventana)),
            ajustado,
        )
    elif familia == "cruce_ema":
        rapida = int(parametros["rapida"])
        lenta = int(parametros["lenta"])

        def cruce(x: np.ndarray) -> np.ndarray:
            """EMA rápida por encima de la lenta."""
            lenta_valor = indicadores.ema(x, lenta)
            return np.where(np.isnan(lenta_valor), np.nan, indicadores.ema(x, rapida) > lenta_valor)

        base = indicadores.aplicar_por_activo(cruce, ajustado)
    elif familia == "macd":
        valor = indicadores.aplicar_por_activo(
            lambda x: indicadores.macd(x, int(parametros["rapida"]), int(parametros["lenta"]), int(parametros["senal"])),
            ajustado,
        )
        base = np.where(np.isnan(valor), np.nan, valor > 0)
    elif familia == "momentum_absoluto":
        ventana = int(parametros["ventana"])
        efectivo = indice_efectivo(mercado, base_dias)
        rendimiento = indicadores.aplicar_por_activo(lambda x: indicadores.momentum(x, ventana), ajustado)
        rendimiento_efectivo = np.full(efectivo.shape, np.nan)
        rendimiento_efectivo[ventana:] = efectivo[ventana:] / efectivo[:-ventana] - 1
        base = np.where(np.isnan(rendimiento), np.nan, rendimiento > rendimiento_efectivo[:, None])
    elif familia == "puntaje_bot":
        minimo = int(parametros.get("minimo", 3))
        base = indicadores.aplicar_por_activo(
            lambda a, b, c, d: _puntaje_bot(a, b, c, d, minimo),
            mercado.alto, mercado.bajo, mercado.cierre_split, ajustado,
        )
    else:
        raise ErrorExperimento(f"Familia no implementada: {familia}")
    base = base.astype(float)
    if not con_regimen:
        return base
    regimen = indicadores.aplicar_por_activo(
        lambda a, b, c, d: regimenes.regimen_causal(a, b, c, d, parametros_regimen),
        mercado.alto, mercado.bajo, mercado.cierre_split, ajustado,
    )
    filtrada = np.where(regimen == regimenes.BAJISTA, 0.0, base)
    filtrada[np.isnan(base)] = np.nan
    return filtrada


def comprobar_causalidad(mercado: Mercado, candidato: dict, con_regimen: bool, parametros_regimen: dict, base_dias: int, cortes: list) -> dict:
    """Recalcula la señal con datos truncados en cada corte y verifica que el pasado no cambia.

    Además altera todos los precios posteriores al corte (x3) para confirmar que no influyen.
    """
    completa = senal(mercado, candidato, con_regimen, parametros_regimen, base_dias)
    diferencias = 0
    for corte in cortes:
        alterado = _alterar_futuro(mercado, corte)
        parcial = senal(alterado, candidato, con_regimen, parametros_regimen, base_dias)
        a = completa[: corte + 1]
        b = parcial[: corte + 1]
        iguales = (a == b) | (np.isnan(a) & np.isnan(b))
        diferencias += int((~iguales).sum())
    return {"cortes": len(cortes), "celdas_distintas": diferencias, "aprobado": diferencias == 0}


def _alterar_futuro(mercado: Mercado, corte: int) -> Mercado:
    """Copia del mercado con precios posteriores al corte multiplicados por 3 y tasas alteradas."""
    import dataclasses

    campos = {}
    for campo in dataclasses.fields(mercado):
        valor = getattr(mercado, campo.name)
        if isinstance(valor, np.ndarray) and valor.ndim == 2 and campo.name not in ("split", "dividendo"):
            copia = valor.copy()
            copia[corte + 1:] = copia[corte + 1:] * 3.0
            campos[campo.name] = copia
        elif campo.name == "tasa_efectivo":
            copia = valor.copy()
            copia[corte + 1:] = 0.5
            campos[campo.name] = copia
        else:
            campos[campo.name] = valor
    return Mercado(**campos)


def seleccionar(metricas_bloques: dict, control: dict, criterio: dict, complejidad: dict) -> dict:
    """Aplica el protocolo pre-registrado: calibración -> finalistas -> validación -> elección o control."""
    mejora = float(criterio["mejora_minima_sharpe"])
    tolerancia = float(criterio["tolerancia_drawdown"])
    finalistas_max = int(criterio["finalistas"])
    bitacora = []

    def supera(metricas: dict, referencia: dict) -> tuple:
        """Evalúa si un candidato supera al control en un bloque; devuelve (bool, motivo)."""
        if "sharpe" not in metricas or "sharpe" not in referencia:
            return False, "métricas no disponibles"
        if not metricas["sharpe"] >= referencia["sharpe"] + mejora:
            return False, f"Sharpe {metricas['sharpe']:.3f} < control {referencia['sharpe']:.3f} + {mejora}"
        if metricas["drawdown_maximo"] < referencia["drawdown_maximo"] - tolerancia:
            return False, (
                f"drawdown {metricas['drawdown_maximo']:.3f} peor que control "
                f"{referencia['drawdown_maximo']:.3f} - {tolerancia}"
            )
        return True, "supera al control"

    elegibles = []
    for identificador, bloques in metricas_bloques.items():
        aprobado, motivo = supera(bloques["calibracion"], control["calibracion"])
        bitacora.append({"etapa": "calibracion", "candidato": identificador, "aprobado": aprobado, "motivo": motivo})
        if aprobado:
            elegibles.append(identificador)
    elegibles.sort(key=lambda i: (-metricas_bloques[i]["calibracion"]["sharpe"], complejidad[i], i))
    finalistas = elegibles[:finalistas_max]

    elegido = None
    mejor = -np.inf
    for identificador in finalistas:
        aprobado, motivo = supera(metricas_bloques[identificador]["validacion"], control["validacion"])
        bitacora.append({"etapa": "validacion", "candidato": identificador, "aprobado": aprobado, "motivo": motivo})
        sharpe = metricas_bloques[identificador]["validacion"].get("sharpe", -np.inf)
        if aprobado and sharpe > mejor:
            elegido = identificador
            mejor = sharpe
    return {
        "elegido": elegido,
        "finalistas": finalistas,
        "bitacora": bitacora,
        "conclusion": (
            f"Se selecciona {elegido} para la prueba final."
            if elegido
            else "Ningún candidato aporta una mejora defendible: se conserva el control pasivo."
        ),
    }
