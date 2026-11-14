"""Clasificación de regímenes alcista (1), bajista (-1) y lateral (0).

Dos familias separadas:
- Tiempo real (causal): ADX de Wilder y pendiente de una media móvil, con confirmación.
  Adaptación diaria de `determine_regime` del bot de referencia, que usa ADX >= 22 y la pendiente
  de la banda superior de Bollinger en velas de un minuto.
- Retrospectiva (descriptiva): fechado de picos y valles con umbral, que conoce los extremos
  futuros. Solo describe y sirve para medir el retraso de detección; nunca alimenta señales.
"""

from __future__ import annotations

import numpy as np

from pensionadas import indicadores

__all__ = [
    "agregar",
    "confirmar",
    "estadisticas",
    "regimen_causal",
    "regimen_retrospectivo",
    "segmentos",
    "transiciones",
]

ALCISTA = 1
BAJISTA = -1
LATERAL = 0


def confirmar(crudo: np.ndarray, sesiones: int) -> np.ndarray:
    """Cambia de estado solo cuando el nuevo estado crudo persiste `sesiones` sesiones seguidas."""
    salida = np.full(crudo.shape, np.nan)
    estado = np.nan
    candidato = np.nan
    racha = 0
    for t, valor in enumerate(crudo):
        if np.isnan(valor):
            salida[t] = estado
            continue
        if np.isnan(estado):
            estado = valor
        elif valor != estado:
            if valor == candidato:
                racha += 1
            else:
                candidato = valor
                racha = 1
            if racha >= sesiones:
                estado = valor
                racha = 0
                candidato = np.nan
        else:
            racha = 0
            candidato = np.nan
        salida[t] = estado
    return salida


def regimen_causal(
    alto: np.ndarray,
    bajo: np.ndarray,
    cierre_split: np.ndarray,
    cierre_ajustado: np.ndarray,
    parametros: dict,
) -> np.ndarray:
    """Régimen en tiempo real de una serie (filas con dato)."""
    periodo = int(parametros.get("adx_periodo", 14))
    umbral = float(parametros.get("adx_umbral", 20))
    ventana = int(parametros.get("media_ventana", 50))
    pendiente_ventana = int(parametros.get("pendiente_ventana", 20))
    sesiones = int(parametros.get("confirmacion_sesiones", 5))
    fuerza = indicadores.adx(alto, bajo, cierre_split, periodo)
    media = indicadores.sma(cierre_ajustado, ventana)
    pendiente = np.full(media.shape, np.nan)
    pendiente[pendiente_ventana:] = media[pendiente_ventana:] / media[:-pendiente_ventana] - 1
    crudo = np.where(fuerza >= umbral, np.sign(pendiente), LATERAL).astype(float)
    crudo[np.isnan(fuerza) | np.isnan(pendiente)] = np.nan
    return confirmar(crudo, sesiones)


def puntos_de_giro(serie: np.ndarray, umbral: float) -> list:
    """Picos y valles alternados cuyo movimiento entre ellos supera `umbral` (usa toda la serie)."""
    giros = [0]
    tendencia = 0
    extremo = 0
    for t in range(1, serie.size):
        if tendencia >= 0:
            if serie[t] > serie[extremo]:
                extremo = t
            elif serie[t] <= serie[extremo] * (1 - umbral):
                if tendencia == 0 or extremo != giros[-1]:
                    giros.append(extremo)
                tendencia = -1
                extremo = t
        else:
            if serie[t] < serie[extremo]:
                extremo = t
            elif serie[t] >= serie[extremo] * (1 + umbral):
                giros.append(extremo)
                tendencia = 1
                extremo = t
    if giros[-1] != serie.size - 1:
        giros.append(serie.size - 1)
    return sorted(set(giros))


def regimen_retrospectivo(cierre_ajustado: np.ndarray, parametros: dict) -> np.ndarray:
    """Etiqueta descriptiva fechando picos y valles con el umbral `retro_umbral_giro` (usa el futuro).

    Cada tramo entre giros es alcista o bajista según su dirección; se marca lateral si su
    rendimiento anualizado en valor absoluto es menor que `retro_umbral_lateral_anual`.
    """
    umbral = float(parametros.get("retro_umbral_giro", 0.15))
    lateral = float(parametros.get("retro_umbral_lateral_anual", 0.10))
    salida = np.full(cierre_ajustado.shape, np.nan)
    validos = np.where(np.isfinite(cierre_ajustado))[0]
    if validos.size < 3:
        return salida
    serie = cierre_ajustado[validos]
    giros = puntos_de_giro(serie, umbral)
    for a, b in zip(giros[:-1], giros[1:]):
        cambio = serie[b] / serie[a]
        anual = cambio ** (252 / max(b - a, 1)) - 1
        if abs(anual) < lateral:
            codigo = LATERAL
        else:
            codigo = ALCISTA if cambio > 1 else BAJISTA
        salida[validos[a]: validos[b] + 1] = codigo
    return salida


def agregar(codigos: np.ndarray, pesos: np.ndarray, umbral: float = 1 / 3) -> np.ndarray:
    """Régimen agregado de cartera: voto ponderado por pesos estratégicos de los regímenes causales.

    puntaje(t) = sum_i w_i * c_i(t) / sum_i w_i, sobre los activos con etiqueta en t, con
    c = +1 alcista, 0 lateral, -1 bajista y w = pesos del archivo (suman 0.70). El denominador
    es la suma de pesos con etiqueta: con todos los activos etiquetados es exactamente el bloque
    invertido de 0.70, de modo que el efectivo (0.30) no vota ni diluye el puntaje. El puntaje está
    en [-1, 1] y equivale a (fracción alcista - fracción bajista) del bloque invertido.
    Alcista si puntaje >= 1/3; bajista si <= -1/3; lateral en otro caso. Ejemplo: con 50% del
    bloque alcista y 50% lateral, puntaje 0.5 (alcista); con 40% alcista y 20% bajista, 0.2 (lateral).
    """
    validos = ~np.isnan(codigos)
    pesos_base = pesos if np.ndim(pesos) == 2 else np.asarray(pesos)[None, :]
    pesos_matriz = np.where(validos, pesos_base, 0.0)
    total = pesos_matriz.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        puntaje = np.nansum(np.where(validos, codigos, 0.0) * pesos_matriz, axis=1) / total
    salida = np.where(puntaje >= umbral, ALCISTA, np.where(puntaje <= -umbral, BAJISTA, LATERAL)).astype(float)
    salida[total == 0] = np.nan
    return salida


NOMBRES = {ALCISTA: "alcista", BAJISTA: "bajista", LATERAL: "lateral"}


def transiciones(fechas: np.ndarray, codigos: np.ndarray) -> list:
    """Lista de cambios de régimen: fecha, régimen previo, nuevo y sesiones en el régimen previo."""
    filas = []
    previo = None
    desde = 0
    for t, valor in enumerate(codigos):
        if np.isnan(valor):
            continue
        actual = int(valor)
        if previo is None:
            previo = actual
            desde = t
            filas.append({"fecha": str(fechas[t]), "desde": "sin etiqueta", "hacia": NOMBRES[actual], "sesiones_en_previo": ""})
            continue
        if actual != previo:
            filas.append({
                "fecha": str(fechas[t]),
                "desde": NOMBRES[previo],
                "hacia": NOMBRES[actual],
                "sesiones_en_previo": t - desde,
            })
            previo = actual
            desde = t
    return filas


def segmentos(fechas: np.ndarray, codigos: np.ndarray) -> list:
    """Tramos contiguos (inicio, fin, código) para graficar bandas."""
    tramos = []
    inicio = None
    actual = None
    for t, valor in enumerate(codigos):
        valor = None if np.isnan(valor) else int(valor)
        if valor != actual:
            if actual is not None:
                tramos.append((fechas[inicio], fechas[t - 1], actual))
            inicio = t
            actual = valor
    if actual is not None:
        tramos.append((fechas[inicio], fechas[len(codigos) - 1], actual))
    return tramos


def estadisticas(fechas: np.ndarray, causal: np.ndarray, retrospectivo: np.ndarray) -> dict:
    """Cambios por año, coincidencia con la etiqueta retrospectiva y retraso de detección bajista."""
    validos = ~np.isnan(causal)
    cambios = int(np.sum((causal[1:] != causal[:-1]) & validos[1:] & validos[:-1]))
    anios = max((fechas[-1] - fechas[0]).astype(int) / 365.25, 1e-9)
    ambos = validos & ~np.isnan(retrospectivo)
    coincidencia = float(np.mean(causal[ambos] == retrospectivo[ambos])) if ambos.any() else float("nan")
    retrasos = []
    no_detectados = 0
    t = 1
    while t < retrospectivo.size:
        if retrospectivo[t] == BAJISTA and retrospectivo[t - 1] != BAJISTA:
            fin = t
            while fin < retrospectivo.size and retrospectivo[fin] == BAJISTA:
                fin += 1
            aciertos = np.where(causal[t:fin] == BAJISTA)[0]
            if aciertos.size:
                retrasos.append(int(aciertos[0]))
            else:
                no_detectados += 1
            t = fin
        t += 1
    distribucion = {
        nombre: float(np.mean(causal[validos] == codigo)) if validos.any() else float("nan")
        for nombre, codigo in (("alcista", ALCISTA), ("bajista", BAJISTA), ("lateral", LATERAL))
    }
    return {
        "cambios_totales": cambios,
        "cambios_por_anio": cambios / anios,
        "coincidencia_con_retrospectivo": coincidencia,
        "episodios_bajistas_retrospectivos": len(retrasos) + no_detectados,
        "episodios_bajistas_no_detectados": no_detectados,
        "retraso_mediano_sesiones": float(np.median(retrasos)) if retrasos else float("nan"),
        **{f"fraccion_{k}": v for k, v in distribucion.items()},
    }
