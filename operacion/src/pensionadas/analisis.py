"""Historial y atribución por acción, y datos del detalle interactivo por ticker.

Metodología de atribución (USD, por acción de la cartera principal):
- Base de costo = suma de nocionales de compra (sin costos). Una venta de q de Q acciones retira
  base × q / Q (costo promedio). Los splits cambian Q, no la base.
- Resultado realizado = nocional de venta − base retirada.
- Resultado no realizado = valor al cierre final (acciones × último cierre) − base remanente.
- Dividendos = efectivo recibido en fechas ex. Costos = spread/slippage y comisiones de sus órdenes.
- Resultado neto = realizado + no realizado + dividendos − costos.
- Conciliación: Σ resultado neto + intereses del efectivo = patrimonio final − capital inicial.

El rendimiento del activo (retorno total de su precio con dividendos) es distinto del resultado de
nuestras operaciones, que depende de cuándo y cuánto se tuvo y de los costos.
"""

from __future__ import annotations

import numpy as np

from pensionadas import indicadores, regimenes
from pensionadas.datos import Mercado
from pensionadas.motor import Resultado

__all__ = [
    "atribucion",
    "datos_detalle",
]


def _intervalos(fechas: np.ndarray, tenencia: np.ndarray) -> list:
    """Tramos contiguos con posición abierta al cierre."""
    tramos = []
    inicio = None
    for t, abierta in enumerate(tenencia):
        if abierta and inicio is None:
            inicio = t
        if not abierta and inicio is not None:
            tramos.append((str(fechas[inicio]), str(fechas[t - 1])))
            inicio = None
    if inicio is not None:
        tramos.append((str(fechas[inicio]), str(fechas[-1]) + " (abierta)"))
    return tramos


def _movimientos(resultado: Resultado) -> list:
    """Operaciones del libro más eventos corporativos expresados como entrega (objetivo) y recepción (adquirente).

    El objetivo entrega sus acciones a cambio de efectivo + valor de las acciones recibidas (precio de apertura del
    adquirente en la sesión del evento); el adquirente recibe esas acciones con base igual a ese valor. No hay costos.
    """
    movimientos = [{**o, "origen": "operacion"} for o in resultado.operaciones]
    for evento in resultado.eventos:
        if evento["tipo"] != "evento_corporativo":
            continue
        movimientos.append({
            "ticker": evento["ticker"], "fecha_ejecucion": evento["fecha"], "lado": "venta", "cantidad": evento["acciones_entregadas"],
            "acciones_previas": evento["acciones_entregadas"], "nocional_usd": evento["monto_usd"] + evento["valor_recibido_usd"],
            "costo_usd": 0.0, "origen": "evento",
        })
        if evento["ticker_recibido"] and evento["acciones_recibidas"] > 0:
            movimientos.append({
                "ticker": evento["ticker_recibido"], "fecha_ejecucion": evento["fecha"], "lado": "compra",
                "cantidad": evento["acciones_recibidas"], "acciones_previas": 0.0, "nocional_usd": evento["valor_recibido_usd"],
                "costo_usd": 0.0, "origen": "evento",
            })
    # Mismo día: el evento corporativo ocurre antes de la ejecución en la apertura.
    return sorted(movimientos, key=lambda m: (m["fecha_ejecucion"], 0 if m["origen"] == "evento" else 1))


def atribucion(resultado: Resultado, mercado: Mercado, inicio: int, capital: float) -> dict:
    """Tabla por acción y conciliación con la variación patrimonial."""
    fechas = resultado.fechas
    operaciones = _movimientos(resultado)
    dividendos = {}
    for evento in resultado.eventos:
        if evento["tipo"] == "dividendo":
            dividendos[evento["ticker"]] = dividendos.get(evento["ticker"], 0.0) + evento.get("monto_usd", 0.0)
    filas = []
    for columna, ticker in enumerate(resultado.tickers):
        propias = [o for o in operaciones if o["ticker"] == ticker]
        if not propias:
            continue
        base = 0.0
        realizado = 0.0
        compras = 0.0
        ventas = 0.0
        costos = 0.0
        for orden in propias:
            costos += orden["costo_usd"]
            if orden["lado"] == "compra":
                base += orden["nocional_usd"]
                compras += orden["nocional_usd"]
            else:
                retirada = base * orden["cantidad"] / orden["acciones_previas"] if orden["acciones_previas"] > 0 else 0.0
                realizado += orden["nocional_usd"] - retirada
                base -= retirada
                ventas += orden["nocional_usd"]
        acciones_finales = float(resultado.acciones[-1, columna])
        valor_final = acciones_finales * float(resultado.precios[-1, columna]) if acciones_finales > 0 else 0.0
        no_realizado = valor_final - base if acciones_finales > 0 else 0.0
        if acciones_finales <= 0:
            realizado += -base
            base = 0.0
        recibido = dividendos.get(ticker, 0.0)
        neto = realizado + no_realizado + recibido - costos
        tenencia = resultado.acciones[:, columna] > 0
        tramos = _intervalos(fechas, tenencia)
        ajustado = mercado.adj_cierre[inicio: inicio + fechas.size, mercado.tickers.index(ticker)]
        rend_diario = np.zeros(fechas.size)
        rend_diario[1:] = ajustado[1:] / ajustado[:-1] - 1
        en_cartera = np.zeros(fechas.size, dtype=bool)
        en_cartera[1:] = tenencia[:-1]
        rend_tenencia = float(np.prod(1 + np.nan_to_num(rend_diario[en_cartera])) - 1) if en_cartera.any() else float("nan")
        validos = np.isfinite(ajustado)
        rend_periodo = float(ajustado[validos][-1] / ajustado[validos][0] - 1) if validos.sum() > 1 else float("nan")
        filas.append({
            "ticker": ticker,
            "primera_compra": propias[0]["fecha_ejecucion"],
            "ultima_operacion": propias[-1]["fecha_ejecucion"],
            "tramos_de_tenencia": len(tramos),
            "sesiones_con_posicion": int(tenencia.sum()),
            "detalle_tramos": "; ".join(f"{a} a {b}" for a, b in tramos),
            "compras": sum(1 for o in propias if o["lado"] == "compra" and o["origen"] == "operacion"),
            "ventas": sum(1 for o in propias if o["lado"] == "venta" and o["origen"] == "operacion"),
            "eventos_corporativos": sum(1 for o in propias if o["origen"] == "evento"),
            "comprado_usd": compras,
            "vendido_usd": ventas,
            "dividendos_usd": recibido,
            "costos_usd": costos,
            "realizado_usd": realizado,
            "no_realizado_usd": no_realizado,
            "resultado_neto_usd": neto,
            "contribucion_pct_capital": neto / capital,
            "posicion_final_acciones": acciones_finales,
            "valor_final_usd": valor_final,
            "rend_activo_mientras_se_tuvo": rend_tenencia,
            "rend_activo_periodo_completo": rend_periodo,
        })
    total_neto = sum(f["resultado_neto_usd"] for f in filas)
    for fila in filas:
        fila["participacion_en_resultado"] = fila["resultado_neto_usd"] / total_neto if total_neto else float("nan")
    intereses = float(resultado.intereses.sum())
    variacion = float(resultado.patrimonio[-1] - capital)
    explicado = total_neto + intereses
    tickers_con_dividendo_sin_operacion = sorted(set(dividendos) - {f["ticker"] for f in filas})
    conciliacion = {
        "variacion_patrimonio_usd": variacion,
        "suma_resultados_por_accion_usd": total_neto,
        "intereses_efectivo_usd": intereses,
        "explicado_usd": explicado,
        "diferencia_usd": variacion - explicado,
        "costos_totales_usd": float(resultado.costos.sum()),
        "costos_en_tabla_usd": sum(f["costos_usd"] for f in filas),
        "dividendos_totales_usd": float(resultado.dividendos.sum()),
        "dividendos_en_tabla_usd": sum(f["dividendos_usd"] for f in filas),
        "efectivo_corporativo_usd": float(resultado.corporativos.sum()) if resultado.corporativos is not None else 0.0,
        "efectivo_final_usd": float(resultado.efectivo[-1]),
        "valor_posiciones_final_usd": sum(f["valor_final_usd"] for f in filas),
        "dividendos_sin_operacion": ", ".join(tickers_con_dividendo_sin_operacion),
    }
    tolerancia = 1e-6 * max(capital, 1.0)
    conciliacion["aprobada"] = bool(
        abs(conciliacion["diferencia_usd"]) <= tolerancia
        and abs(conciliacion["costos_totales_usd"] - conciliacion["costos_en_tabla_usd"]) <= tolerancia
        and abs(conciliacion["dividendos_totales_usd"] - conciliacion["dividendos_en_tabla_usd"]) <= tolerancia
        and abs(conciliacion["efectivo_final_usd"] + conciliacion["valor_posiciones_final_usd"] - resultado.patrimonio[-1]) <= tolerancia
    )
    filas.sort(key=lambda f: -f["resultado_neto_usd"])
    return {"filas": filas, "conciliacion": conciliacion}


def datos_detalle(resultado: Resultado, mercado: Mercado, inicio: int, fin: int, parametros_regimen: dict) -> dict:
    """Series y operaciones por ticker para el selector del reporte.

    Precio mostrado: cierre ajustado solo por splits (`m_close_split_adjusted`). Cada ejecución se
    dibuja en esa misma escala (precio real × factor de split del día) y conserva el precio real.
    """
    tramo = slice(inicio, fin + 1)
    fechas = [str(f) for f in mercado.fechas[tramo]]
    corporativos = [e for e in resultado.eventos if e["tipo"] == "evento_corporativo"]
    negociados = sorted({o["ticker"] for o in resultado.operaciones} | {e["ticker"] for e in corporativos}
                        | {e["ticker_recibido"] for e in corporativos if e["ticker_recibido"]})
    columnas = [mercado.tickers.index(t) for t in negociados]
    sub = mercado.subconjunto(negociados)
    causal = indicadores.aplicar_por_activo(
        lambda a, b, c, d: regimenes.regimen_causal(a, b, c, d, parametros_regimen),
        sub.alto, sub.bajo, sub.cierre_split, sub.adj_cierre,
    )[tramo]
    retro = indicadores.aplicar_por_activo(lambda x: regimenes.regimen_retrospectivo(x, parametros_regimen), sub.adj_cierre[tramo])
    salida = {}
    for k, (ticker, columna) in enumerate(zip(negociados, columnas)):
        precio = mercado.cierre_split[tramo, columna]
        factor = mercado.cierre_split[tramo, columna] / mercado.cierre[tramo, columna]
        marcas = []
        for orden in resultado.operaciones:
            if orden["ticker"] != ticker:
                continue
            t = fechas.index(orden["fecha_ejecucion"])
            marcas.append({
                "fecha_senal": orden["fecha_senal"],
                "fecha_ejecucion": orden["fecha_ejecucion"],
                "lado": orden["lado"],
                "tipo": orden["tipo"],
                "cantidad": round(orden["cantidad"], 6),
                "precio_real": round(orden["precio_usd"], 4),
                "precio_escala": round(orden["precio_usd"] * float(factor[t]), 4),
                "importe": round(orden["nocional_usd"], 2),
                "costo": round(orden["costo_usd"], 2),
                "motivo": orden["motivo"],
                "acciones_previas": round(orden["acciones_previas"], 6),
                "acciones_posteriores": round(orden["acciones_posteriores"], 6),
                "peso_objetivo": round(orden["peso_objetivo"], 6),
            })
        eventos_ticker = []
        for evento in corporativos:
            if ticker not in (evento["ticker"], evento["ticker_recibido"]):
                continue
            t = fechas.index(evento["fecha"])
            if evento["ticker"] == ticker:
                validos = np.where(np.isfinite(precio[: t + 1]))[0]
                y = float(precio[validos[-1]]) if validos.size else None
                papel = "entrega"
            else:
                y = float(mercado.apertura[inicio + t, columna] * factor[t]) if np.isfinite(factor[t]) else None
                papel = "recepcion"
            eventos_ticker.append({
                "fecha": evento["fecha"], "papel": papel, "y": None if y is None else round(y, 4),
                "detalle": evento["detalle"], "fuente": evento.get("fuente", ""), "estado": evento.get("estado", ""),
                "fecha_efectiva_oficial": evento.get("fecha_efectiva_oficial", ""),
                "acciones_entregadas": round(evento["acciones_entregadas"], 6), "acciones_recibidas": round(evento["acciones_recibidas"], 6),
                "efectivo_usd": round(evento["monto_usd"], 2), "valor_recibido_usd": round(evento["valor_recibido_usd"], 2),
                "ticker_objetivo": evento["ticker"], "ticker_recibido": evento["ticker_recibido"],
            })
        salida[ticker] = {
            "eventos": eventos_ticker,
            "precio": [None if not np.isfinite(v) else round(float(v), 4) for v in precio],
            "causal": [[str(a), str(b), int(c)] for a, b, c in regimenes.segmentos(mercado.fechas[tramo], causal[:, k])],
            "retro": [[str(a), str(b), int(c)] for a, b, c in regimenes.segmentos(mercado.fechas[tramo], retro[:, k])],
            "operaciones": marcas,
        }
    return {"fechas": fechas, "tickers": salida}
