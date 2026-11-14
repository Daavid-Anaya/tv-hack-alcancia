"""Constructores de mercados sintéticos para pruebas con resultados calculables a mano."""

from __future__ import annotations

import numpy as np
import pytest

from pensionadas.datos import Mercado
from pensionadas.motor import ParametrosMotor


def construir_mercado(cierres: np.ndarray, aperturas: np.ndarray | None = None, tasa: float = 0.0,
                      splits: np.ndarray | None = None, dividendos: np.ndarray | None = None,
                      inicio: str = "2020-01-01") -> Mercado:
    """Mercado diario consecutivo (incluye fines de semana para simplificar los días de interés = 1)."""
    cierres = np.asarray(cierres, dtype=float)
    if cierres.ndim == 1:
        cierres = cierres[:, None]
    sesiones, activos = cierres.shape
    aperturas = cierres.copy() if aperturas is None else np.asarray(aperturas, dtype=float).reshape(sesiones, activos)
    splits = np.ones((sesiones, activos)) if splits is None else np.asarray(splits, dtype=float).reshape(sesiones, activos)
    dividendos = np.zeros((sesiones, activos)) if dividendos is None else np.asarray(dividendos, dtype=float).reshape(sesiones, activos)
    splits = np.where(np.isnan(cierres), np.nan, splits)
    dividendos = np.where(np.isnan(cierres), np.nan, dividendos)
    fechas = np.arange(np.datetime64(inicio), np.datetime64(inicio, "D") + np.timedelta64(sesiones, "D")).astype("datetime64[D]")
    dias = np.ones(sesiones)
    dias[0] = 0
    return Mercado(
        adj_apertura=aperturas.copy(),
        adj_cierre=cierres.copy(),
        alto=cierres.copy(),
        apertura=aperturas,
        bajo=cierres.copy(),
        cierre=cierres,
        cierre_split=cierres.copy(),
        control=np.full(sesiones, np.nan),
        dias=dias,
        dividendo=dividendos,
        fechas=fechas,
        hashes={},
        monto_operado=np.full((sesiones, activos), 1e9),
        split=splits,
        tasa_efectivo=np.full(sesiones, tasa),
        tickers=[f"A{k}" for k in range(activos)],
    )


def parametros(**cambios) -> ParametrosMotor:
    """Parámetros base: sin costos, con fracciones, retraso 1."""
    base = dict(
        max_sin_cotizacion=5, base_dias=360, capital=1000.0, comision_minima=0.0, comision_por_accion=0.0,
        fracciones=True, remunerar_efectivo=True, retraso=1, spread_bps=0.0, tolerancia_peso=0.0,
    )
    base.update(cambios)
    return ParametrosMotor(**base)


@pytest.fixture
def mercado_plano() -> Mercado:
    """Dos activos con precio constante durante 40 sesiones."""
    return construir_mercado(np.full((40, 2), 50.0))
