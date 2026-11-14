"""Métricas de desempeño con convenciones explícitas.

- Frecuencia diaria; anualización con 252 sesiones para volatilidad, Sharpe, Sortino, TE e IR.
- CAGR con días naturales efectivos / 365.25.
- Tasa de referencia de Sharpe, Sortino y alpha: DFF siempre (`libre_riesgo`), independiente de lo que gane la caja.
  rf_t = DFF[t-1] · días naturales(t-1, t) / 360: la tasa efectiva del día anterior devenga la noche (y el fin de
  semana) hasta t. Es contabilidad ex post: no interviene en ninguna decisión de la corrida.
- Sortino: objetivo mínimo aceptable = DFF diaria (misma serie); desviación bajista sobre todas las sesiones.
- Tracking error e information ratio: rendimientos activos diarios (cartera − benchmark KN), anualizados con 252;
  no son coeficientes de la regresión y no usan HAC. IR no disponible si TE < 1e-8.
- Rotación anual: (compras + ventas) / 2 / patrimonio medio / años.
- Beta y alpha: MCO de excesos diarios sobre el benchmark; inferencia (t, IC 95%) con errores HAC de Newey-West.
"""

from __future__ import annotations

import math

import numpy as np

__all__ = [
    "MUESTRA_MINIMA",
    "calcular",
    "drawdown",
    "regresion_alpha_beta",
    "rendimientos_calendario",
]

MUESTRA_MINIMA = 63


def drawdown(valores: np.ndarray) -> np.ndarray:
    """Caída desde el máximo previo (0 en máximos)."""
    maximo = np.maximum.accumulate(valores)
    return valores / maximo - 1.0


def _duracion_maxima(valores: np.ndarray) -> int:
    """Mayor número de sesiones bajo un máximo previo."""
    caida = drawdown(valores) < 0
    mejor = 0
    racha = 0
    for valor in caida:
        racha = racha + 1 if valor else 0
        mejor = max(mejor, racha)
    return mejor


def _newey_west(x: np.ndarray, residuos: np.ndarray, rezagos: int) -> np.ndarray:
    """Matriz de covarianza HAC de Newey-West para MCO."""
    n = x.shape[0]
    xu = x * residuos[:, None]
    s = xu.T @ xu
    for rezago in range(1, rezagos + 1):
        peso = 1 - rezago / (rezagos + 1)
        gamma = xu[rezago:].T @ xu[:-rezago]
        s += peso * (gamma + gamma.T)
    inversa = np.linalg.inv(x.T @ x)
    return inversa @ s @ inversa * n / (n - x.shape[1])


def calcular(
    valores: np.ndarray,
    capital: float,
    fechas: np.ndarray,
    rendimiento_efectivo: np.ndarray,
    referencia: np.ndarray | None = None,
    compras: np.ndarray | None = None,
    ventas: np.ndarray | None = None,
    costos: np.ndarray | None = None,
    exposicion: np.ndarray | None = None,
) -> dict:
    """Métricas de una serie de patrimonio respecto a su valor inicial y a una referencia opcional."""
    sesiones = valores.size
    resultado = {
        "inicio": str(fechas[0]),
        "fin": str(fechas[-1]),
        "sesiones": sesiones,
    }
    if sesiones < MUESTRA_MINIMA or not np.all(np.isfinite(valores)):
        resultado["nota"] = f"no disponible: menos de {MUESTRA_MINIMA} sesiones o valores no finitos"
        return resultado
    anteriores = np.concatenate([[capital], valores[:-1]])
    rendimientos = valores / anteriores - 1
    exceso = rendimientos - rendimiento_efectivo
    anios = ((fechas[-1] - fechas[0]).astype(int) + 1) / 365.25
    acumulado = valores[-1] / capital - 1
    volatilidad = float(np.std(rendimientos, ddof=1) * math.sqrt(252))
    desviacion_exceso = float(np.std(exceso, ddof=1))
    bajista = float(np.sqrt(np.mean(np.minimum(exceso, 0) ** 2)))
    caidas = drawdown(np.concatenate([[capital], valores]))
    resultado.update({
        "anios": anios,
        "rendimiento_acumulado": acumulado,
        "cagr": (1 + acumulado) ** (1 / anios) - 1,
        "volatilidad_anual": volatilidad,
        "sharpe": float(np.mean(exceso) / desviacion_exceso * math.sqrt(252)) if desviacion_exceso > 0 else float("nan"),
        "sortino": float(np.mean(exceso) / bajista * math.sqrt(252)) if bajista > 0 else float("nan"),
        "drawdown_maximo": float(caidas.min()),
        "duracion_drawdown_sesiones": _duracion_maxima(np.concatenate([[capital], valores])),
    })
    if referencia is not None and np.all(np.isfinite(referencia)):
        anteriores_ref = np.concatenate([[capital], referencia[:-1]])
        rend_ref = referencia / anteriores_ref - 1
        activo = rendimientos - rend_ref
        tracking = float(np.std(activo, ddof=1) * math.sqrt(252))
        resultado["tracking_error"] = tracking
        resultado["information_ratio"] = float(np.mean(activo) * 252 / tracking) if tracking > 1e-8 else float("nan")
        x = np.column_stack([np.ones(sesiones), rend_ref - rendimiento_efectivo])
        coeficientes, *_ = np.linalg.lstsq(x, exceso, rcond=None)
        residuos = exceso - x @ coeficientes
        covarianza = _newey_west(x, residuos, 5)
        error_alpha = math.sqrt(max(covarianza[0, 0], 0))
        resultado["beta"] = float(coeficientes[1])
        resultado["alpha_anual"] = float(coeficientes[0] * 252)
        resultado["alpha_t_nw"] = float(coeficientes[0] / error_alpha) if error_alpha > 0 else float("nan")
    if compras is not None and ventas is not None:
        promedio = float(np.mean(valores))
        resultado["rotacion_anual"] = float((compras.sum() + ventas.sum()) / 2 / promedio / anios)
    if costos is not None:
        resultado["costos_usd"] = float(costos.sum())
        resultado["costos_anual_pct_patrimonio"] = float(costos.sum() / np.mean(valores) / anios)
    if exposicion is not None:
        efectivo = 1 - exposicion
        resultado.update({
            "exposicion_media": float(np.mean(exposicion)),
            "efectivo_min": float(efectivo.min()),
            "efectivo_medio": float(efectivo.mean()),
            "efectivo_max": float(efectivo.max()),
        })
    return resultado


def rendimientos_calendario(valores: np.ndarray, capital: float, fechas: np.ndarray, frecuencia: str) -> list:
    """Rendimientos mensuales ('M') o anuales ('Y') marcando periodos incompletos."""
    periodos = fechas.astype(f"datetime64[{frecuencia}]")
    filas = []
    anterior = capital
    claves = np.unique(periodos)
    for indice, clave in enumerate(claves):
        mascara = periodos == clave
        final = valores[mascara][-1]
        primera_fecha = fechas[mascara][0]
        ultima_fecha = fechas[mascara][-1]
        incompleto = (indice == 0 and primera_fecha > clave.astype("datetime64[D]") + np.timedelta64(6, "D")) or (
            indice == len(claves) - 1
            and ultima_fecha < (clave + np.timedelta64(1, frecuencia)).astype("datetime64[D]") - np.timedelta64(7, "D")
        )
        filas.append({
            "periodo": str(clave),
            "rendimiento": final / anterior - 1,
            "incompleto": bool(incompleto),
        })
        anterior = final
    return filas


def regresion_alpha_beta(rendimientos: np.ndarray, rendimientos_benchmark: np.ndarray, libre_riesgo: np.ndarray) -> dict:
    """Alpha y beta por MCO de excesos diarios con errores HAC de Newey-West.

    Modelo: (r_p,t - rf_t) = a + b (r_b,t - rf_t) + e_t, con rf_t = DFF[t-1] x días / 360 (o 0).
    Rezagos de Newey-West: floor(4 (n/100)^(2/9)). Alpha anualizado = 252 x a (aritmético).
    Intervalos del 95%: estimador ± 1.96 x error estándar HAC (aproximación normal).
    """
    excesos = rendimientos - libre_riesgo
    excesos_b = rendimientos_benchmark - libre_riesgo
    validos = np.isfinite(excesos) & np.isfinite(excesos_b)
    n = int(validos.sum())
    if n < MUESTRA_MINIMA:
        return {"n": n, "nota": f"no disponible: {n} observaciones (< {MUESTRA_MINIMA})"}
    y = excesos[validos]
    x = np.column_stack([np.ones(n), excesos_b[validos]])
    if np.var(x[:, 1]) == 0:
        return {"n": n, "nota": "no disponible: el benchmark no varía"}
    coef, *_ = np.linalg.lstsq(x, y, rcond=None)
    residuos = y - x @ coef
    rezagos = int(np.floor(4 * (n / 100) ** (2 / 9)))
    covarianza = _newey_west(x, residuos, rezagos)
    error_a = math.sqrt(max(covarianza[0, 0], 0))
    error_b = math.sqrt(max(covarianza[1, 1], 0))
    r2 = 1 - float(residuos @ residuos) / float(((y - y.mean()) ** 2).sum())
    return {
        "n": n,
        "rezagos_nw": rezagos,
        "alpha_diario": float(coef[0]),
        "alpha_anual": float(coef[0] * 252),
        "alpha_anual_ic95_inf": float((coef[0] - 1.96 * error_a) * 252),
        "alpha_anual_ic95_sup": float((coef[0] + 1.96 * error_a) * 252),
        "alpha_t_nw": float(coef[0] / error_a) if error_a > 0 else float("nan"),
        "beta": float(coef[1]),
        "beta_ic95_inf": float(coef[1] - 1.96 * error_b),
        "beta_ic95_sup": float(coef[1] + 1.96 * error_b),
        "r2": r2,
    }
