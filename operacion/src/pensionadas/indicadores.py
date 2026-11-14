"""Indicadores técnicos causales en numpy: el valor en t usa solo observaciones hasta t.

Todos se calculan sobre las filas con dato de cada activo y se arrastran a las sesiones sin dato.
Solo se usan formas invariantes a escala (comparaciones de precios con sus promedios, razones),
de modo que el ajuste retroactivo por splits y dividendos no introduce información futura.
"""

from __future__ import annotations

import numpy as np

__all__ = [
    "adx",
    "aplicar_por_activo",
    "ema",
    "macd",
    "momentum",
    "rsi",
    "sma",
    "volatilidad_bajista",
]


def sma(serie: np.ndarray, ventana: int) -> np.ndarray:
    """Media móvil simple; NaN hasta completar la ventana."""
    salida = np.full(serie.shape, np.nan)
    if serie.size < ventana:
        return salida
    acumulada = np.cumsum(np.insert(serie, 0, 0.0))
    salida[ventana - 1:] = (acumulada[ventana:] - acumulada[:-ventana]) / ventana
    return salida


def ema(serie: np.ndarray, span: int) -> np.ndarray:
    """Media exponencial recursiva (alpha = 2 / (span + 1)); NaN durante las primeras span - 1 sesiones."""
    alpha = 2.0 / (span + 1.0)
    salida = np.empty(serie.shape)
    if serie.size == 0:
        return salida
    salida[0] = serie[0]
    for t in range(1, serie.size):
        salida[t] = alpha * serie[t] + (1 - alpha) * salida[t - 1]
    salida[: span - 1] = np.nan
    return salida


def macd(serie: np.ndarray, rapida: int, lenta: int, senal: int) -> np.ndarray:
    """Diferencia MACD menos su línea de señal, normalizada por el precio (invariante a escala)."""
    linea = (ema(serie, rapida) - ema(serie, lenta)) / serie
    linea_valida = np.where(np.isnan(linea), 0.0, linea)
    linea_senal = ema(linea_valida, senal)
    resultado = linea - linea_senal
    resultado[np.isnan(linea)] = np.nan
    resultado[: lenta + senal - 2] = np.nan
    return resultado


def momentum(serie: np.ndarray, ventana: int) -> np.ndarray:
    """Rendimiento acumulado de las últimas `ventana` sesiones."""
    salida = np.full(serie.shape, np.nan)
    salida[ventana:] = serie[ventana:] / serie[:-ventana] - 1.0
    return salida


def _wilder(valores: np.ndarray, periodo: int) -> np.ndarray:
    """Suavizado de Wilder iniciado con la media simple de los primeros `periodo` valores."""
    salida = np.full(valores.shape, np.nan)
    if valores.size < periodo:
        return salida
    salida[periodo - 1] = np.mean(valores[:periodo])
    for t in range(periodo, valores.size):
        salida[t] = salida[t - 1] + (valores[t] - salida[t - 1]) / periodo
    return salida


def rsi(serie: np.ndarray, periodo: int = 14) -> np.ndarray:
    """Índice de fuerza relativa de Wilder."""
    cambios = np.diff(serie, prepend=serie[0])
    subidas = _wilder(np.clip(cambios, 0, None)[1:], periodo)
    bajadas = _wilder(np.clip(-cambios, 0, None)[1:], periodo)
    salida = np.full(serie.shape, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        relacion = subidas / bajadas
        salida[1:] = np.where(bajadas == 0, 100.0, 100 - 100 / (1 + relacion))
    return salida


def adx(alto: np.ndarray, bajo: np.ndarray, cierre: np.ndarray, periodo: int = 14) -> np.ndarray:
    """Índice direccional medio (ADX) de Wilder con precios ajustados por split."""
    salida = np.full(cierre.shape, np.nan)
    if cierre.size < 2 * periodo + 1:
        return salida
    subida = alto[1:] - alto[:-1]
    bajada = bajo[:-1] - bajo[1:]
    mas = np.where((subida > bajada) & (subida > 0), subida, 0.0)
    menos = np.where((bajada > subida) & (bajada > 0), bajada, 0.0)
    rango = np.maximum.reduce([alto[1:] - bajo[1:], np.abs(alto[1:] - cierre[:-1]), np.abs(bajo[1:] - cierre[:-1])])
    rango_suave = _wilder(rango, periodo)
    with np.errstate(divide="ignore", invalid="ignore"):
        di_mas = 100 * _wilder(mas, periodo) / rango_suave
        di_menos = 100 * _wilder(menos, periodo) / rango_suave
        dx = 100 * np.abs(di_mas - di_menos) / (di_mas + di_menos)
    dx = np.where(np.isfinite(dx), dx, 0.0)
    valido = dx[periodo - 1:]
    adx_valido = _wilder(valido, periodo)
    salida[periodo:] = adx_valido
    return salida


def volatilidad_bajista(serie: np.ndarray, ventana: int) -> np.ndarray:
    """Desviación estándar de los rendimientos logarítmicos negativos (positivos = 0)."""
    salida = np.full(serie.shape, np.nan)
    rendimientos = np.diff(np.log(serie), prepend=np.nan)
    negativos = np.where(rendimientos < 0, rendimientos, 0.0)
    if serie.size <= ventana:
        return salida
    vistas = np.lib.stride_tricks.sliding_window_view(negativos[1:], ventana)
    salida[ventana:] = vistas.std(axis=1, ddof=1)
    return salida


def aplicar_por_activo(funcion, *matrices: np.ndarray) -> np.ndarray:
    """Aplica `funcion` columna a columna sobre las filas con dato y arrastra el último valor."""
    base = matrices[0]
    salida = np.full(base.shape, np.nan)
    for columna in range(base.shape[1]):
        filas = np.isfinite(base[:, columna])
        if not filas.any():
            continue
        argumentos = [m[filas, columna] for m in matrices]
        valores = np.full(base.shape[0], np.nan)
        valores[filas] = funcion(*argumentos)
        salida[:, columna] = _arrastrar(valores, filas)
    return salida


def _arrastrar(valores: np.ndarray, filas: np.ndarray) -> np.ndarray:
    """Arrastra el último valor calculado a las sesiones sin dato (nunca hacia atrás)."""
    salida = valores.copy()
    ultimo = np.nan
    for t in range(salida.size):
        if filas[t]:
            ultimo = salida[t]
        else:
            salida[t] = ultimo
    return salida
