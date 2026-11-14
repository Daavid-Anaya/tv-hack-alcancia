"""Benchmarks teóricos sin costos: KN US Equity Core (principal), mezcla KN/efectivo y SPY opcional."""

from __future__ import annotations

import numpy as np

from pensionadas.datos import Mercado

__all__ = [
    "NOMBRE_KN",
    "control_kn",
    "mezcla_con_efectivo",
    "mezcla_serie",
    "spy_retorno_total",
    "tasa_diaria",
]

NOMBRE_KN = "KN US Equity Core (serie publicada, teórico)"


def tasa_diaria(mercado: Mercado, inicio: int, fin: int, base_dias: int, remunerar: bool) -> np.ndarray:
    """Rendimiento del efectivo por sesión (0 en la primera sesión)."""
    salida = np.zeros(fin - inicio + 1)
    if not remunerar:
        return salida
    tasas = mercado.tasa_efectivo[inicio - 1: fin]
    dias = mercado.dias[inicio: fin + 1]
    salida[1:] = tasas[1:] * dias[1:] / base_dias
    return salida


def spy_retorno_total(mercado: Mercado, columna: int, inicio: int, fin: int, capital: float) -> np.ndarray:
    """Valor de invertir el capital en la apertura de la primera sesión con dividendos reinvertidos."""
    base = mercado.adj_apertura[inicio, columna]
    return capital * mercado.adj_cierre[inicio: fin + 1, columna] / base


def mezcla_con_efectivo(
    mercado: Mercado,
    columna: int,
    inicio: int,
    fin: int,
    capital: float,
    peso_efectivo: float,
    marca_mes: np.ndarray,
    rendimiento_efectivo: np.ndarray,
) -> np.ndarray:
    """SPY/efectivo con rebalanceo al cierre de cada fin de mes y deriva entre fechas, sin costos."""
    precios = mercado.adj_cierre[inicio: fin + 1, columna]
    unidades = capital * (1 - peso_efectivo) / mercado.adj_apertura[inicio, columna]
    efectivo = capital * peso_efectivo
    valores = np.zeros(precios.size)
    for paso in range(precios.size):
        efectivo *= 1 + rendimiento_efectivo[paso]
        total = unidades * precios[paso] + efectivo
        valores[paso] = total
        if marca_mes[inicio + paso] and paso < precios.size - 1:
            unidades = total * (1 - peso_efectivo) / precios[paso]
            efectivo = total * peso_efectivo
    return valores


def mezcla_serie(
    nivel: np.ndarray,
    inicio: int,
    fin: int,
    capital: float,
    peso_efectivo: float,
    marca_mes: np.ndarray,
    rendimiento_efectivo: np.ndarray,
) -> np.ndarray:
    """Índice/efectivo con base en el cierre previo al inicio, rebalanceo al cierre de cada fin de mes y deriva.

    Para un índice sin apertura propia (KN Core) se invierte al nivel del cierre de inicio-1, igual que
    `control_kn`. Sin costos: es una referencia teórica, no una réplica invertible.
    """
    niveles = nivel[inicio - 1: fin + 1]
    if np.isnan(niveles).any():
        return np.full(fin - inicio + 1, np.nan)
    unidades = capital * (1 - peso_efectivo) / niveles[0]
    efectivo = capital * peso_efectivo
    valores = np.zeros(fin - inicio + 1)
    for paso in range(valores.size):
        efectivo *= 1 + rendimiento_efectivo[paso]
        total = unidades * niveles[paso + 1] + efectivo
        valores[paso] = total
        if marca_mes[inicio + paso] and paso < valores.size - 1:
            unidades = total * (1 - peso_efectivo) / niveles[paso + 1]
            efectivo = total * peso_efectivo
    return valores


def control_kn(mercado: Mercado, inicio: int, fin: int, capital: float) -> np.ndarray:
    """Índice KN US Equity Core desde su serie publicada (retorno total, teórico, sin costos): base en el cierre previo."""
    serie = mercado.control[inicio - 1: fin + 1]
    if np.isnan(serie).any():
        return np.full(fin - inicio + 1, np.nan)
    return capital * serie[1:] / serie[0]
