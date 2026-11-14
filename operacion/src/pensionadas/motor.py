"""Motor de simulación por sesión con contabilidad en USD.

Orden de eventos en cada sesión t (documentado en `docs/METODOLOGIA.md`):
1. Interés del efectivo por los días naturales desde la sesión anterior, a la tasa de esa sesión.
2. Eventos corporativos efectivos en t: split (multiplica acciones) y luego dividendo en efectivo;
   después, fusiones/adquisiciones documentadas: la posición se convierte en efectivo y/o acciones
   del adquirente en la primera sesión posterior a la última cotización (nunca una venta ficticia).
3. Ejecución en la apertura de t de las órdenes generadas al cierre de t - retraso.
   Ventas primero; compras limitadas al efectivo disponible después de costos.
   Solo se opera con la apertura real de la sesión; nunca con un precio arrastrado. El tamaño de
   cada orden se limita a `participacion_maxima` x monto operado medio de las `ventana_volumen`
   sesiones anteriores a la ejecución (nunca el volumen de la propia sesión); el resto se difiere.
4. Valuación al cierre (último cierre válido si no hay dato) y conciliación. Si un activo acumula
   más de `max_sin_cotizacion` sesiones seguidas sin cotización, la corrida se detiene.
5. La política observa el cierre de t y propone pesos objetivo para t + retraso.
"""

from __future__ import annotations

import dataclasses
import math
import typing

import numpy as np

from pensionadas import indicadores
from pensionadas.datos import Mercado

__all__ = [
    "CorridaBloqueada",
    "ErrorIntegridad",
    "ParametrosMotor",
    "Resultado",
    "simular",
]


class CorridaBloqueada(RuntimeError):
    """La corrida no puede resolverse con los datos y políticas aprobadas."""


class ErrorIntegridad(RuntimeError):
    """Falla crítica de conciliación o de efectivo negativo."""


@dataclasses.dataclass(frozen=True)
class ParametrosMotor:
    """Parámetros de ejecución y costos."""

    base_dias: int
    capital: float
    comision_minima: float
    comision_por_accion: float
    fracciones: bool
    max_sin_cotizacion: int
    remunerar_efectivo: bool
    retraso: int
    spread_bps: float
    tolerancia_peso: float
    participacion_maxima: float | None = None
    ventana_volumen: int = 20


@dataclasses.dataclass
class Resultado:
    """Salida completa de una simulación."""

    acciones: np.ndarray
    compras: np.ndarray
    costos: np.ndarray
    dividendos: np.ndarray
    efectivo: np.ndarray
    eventos: list
    fechas: np.ndarray
    indices: np.ndarray
    intereses: np.ndarray
    nombre: str
    operaciones: list
    patrimonio: np.ndarray
    pesos: np.ndarray
    precios: np.ndarray
    tickers: list
    ventas: np.ndarray

    @property
    def exposicion(self) -> np.ndarray:
        """Fracción del patrimonio invertida en activos al cierre."""
        return 1.0 - self.efectivo / self.patrimonio

    @property
    def rendimientos(self) -> np.ndarray:
        """Rendimiento diario del patrimonio (el primero respecto al capital inicial)."""
        anterior = np.concatenate([[self.patrimonio_inicial], self.patrimonio[:-1]])
        return self.patrimonio / anterior - 1.0

    patrimonio_inicial: float = 0.0
    corporativos: np.ndarray | None = None


class Politica(typing.Protocol):
    """Una política decide pesos objetivo sobre el patrimonio total al cierre de una sesión."""

    nombre: str

    def objetivos(self, indice: int, acciones: np.ndarray, inicial: bool) -> dict | None:
        """Pesos objetivo por columna de activo, o None si no hay operaciones."""


def _comision(cantidad: float, parametros: ParametrosMotor) -> float:
    """Comisión de una orden."""
    if cantidad <= 0:
        return 0.0
    if parametros.comision_por_accion == 0 and parametros.comision_minima == 0:
        return 0.0
    return max(parametros.comision_minima, parametros.comision_por_accion * cantidad)


def _redondear(cantidad: float, fracciones: bool) -> float:
    """Redondea hacia abajo a acciones enteras salvo que se permitan fracciones."""
    if fracciones:
        return max(cantidad, 0.0)
    return float(max(math.floor(cantidad + 1e-9), 0))


def simular(
    mercado: Mercado,
    politica: Politica,
    parametros: ParametrosMotor,
    inicio: int,
    fin: int,
    cobertura_completa: bool = True,
    eventos_corporativos: list | None = None,
) -> Resultado:
    """Ejecuta la política entre los índices de sesión inicio y fin (inclusive).

    Con `cobertura_completa` cada activo debe cotizar desde el inicio hasta el fin (carteras
    estáticas). Sin ella (pesos históricos), la cobertura se exige por tenencia: una posición
    abierta cuya serie termina detiene la corrida.
    """
    n_activos = len(mercado.tickers)
    tiene_fila = mercado.tiene_fila
    primera = mercado.primera_fila()
    ultima = mercado.ultima_fila()
    for columna, ticker in enumerate(mercado.tickers):
        if not cobertura_completa:
            break
        if primera[columna] < 0 or primera[columna] > inicio:
            mensaje = (
                f"{ticker}: no cotiza en la primera sesión ({mercado.fechas[inicio]}); "
                "no se rellenan precios anteriores al listado."
            )
            raise CorridaBloqueada(mensaje)
        if ultima[columna] < fin:
            mensaje = (
                f"{ticker}: su serie termina el {mercado.fechas[ultima[columna]]}, antes del fin "
                f"({mercado.fechas[fin]}). Posible deslistado sin retorno final en los datos: "
                "la corrida se bloquea hasta definir el tratamiento (no se vende al último cierre)."
            )
            raise CorridaBloqueada(mensaje)

    sesiones = fin - inicio + 1
    acciones_hist = np.zeros((sesiones, n_activos))
    precios_hist = np.zeros((sesiones, n_activos))
    efectivo_hist = np.zeros(sesiones)
    patrimonio_hist = np.zeros(sesiones)
    flujos = {nombre: np.zeros(sesiones) for nombre in ("compras", "corporativos", "costos", "dividendos", "intereses", "ventas")}
    por_sesion = {}
    for evento in eventos_corporativos or []:
        por_sesion.setdefault(evento["sesion"], []).append(evento)
    operaciones = []
    eventos = []

    efectivo = float(parametros.capital)
    acciones = np.zeros(n_activos)
    ultimo_cierre = np.full(n_activos, np.nan)
    sin_dato = np.zeros(n_activos, dtype=int)
    for columna in range(n_activos):
        previos = np.where(tiene_fila[: inicio, columna])[0]
        if previos.size:
            ultimo_cierre[columna] = mercado.cierre[previos[-1], columna]
            sin_dato[columna] = inicio - 1 - previos[-1]
    volumen_previo = volumen_conocido(mercado, parametros.ventana_volumen)

    pendientes = {}
    senal_de = {}
    motivo_de = {}
    completos = set()
    iniciales = politica.objetivos(inicio - 1, acciones.copy(), True)
    if iniciales:
        pendientes[inicio - 1 + parametros.retraso] = dict(iniciales)
        senal_de.update({columna: inicio - 1 for columna in iniciales})
        _anotar_senal(politica, inicio - 1, iniciales, motivo_de, completos, inicio - 1 + parametros.retraso, eventos,
                      str(mercado.fechas[inicio - 1]) if inicio > 0 else "", mercado.tickers)
    diferidas = {}

    for paso, sesion in enumerate(range(inicio, fin + 1)):
        fecha = str(mercado.fechas[sesion])

        # 1. Interés del efectivo desde la sesión anterior.
        if paso > 0 and parametros.remunerar_efectivo:
            tasa = mercado.tasa_efectivo[sesion - 1]
            interes = efectivo * tasa * mercado.dias[sesion] / parametros.base_dias
            efectivo += interes
            flujos["intereses"][paso] = interes

        # 2. Eventos corporativos.
        fila = tiene_fila[sesion]
        for columna in np.where(fila & (acciones > 0))[0]:
            factor = mercado.split[sesion, columna]
            if factor != 1.0 and np.isfinite(factor):
                previas = acciones[columna]
                acciones[columna] = previas * factor
                eventos.append({
                    "fecha": fecha,
                    "ticker": mercado.tickers[columna],
                    "tipo": "split",
                    "detalle": f"factor {factor:.6g}: {previas:.6g} -> {acciones[columna]:.6g} acciones",
                })
            dividendo = mercado.dividendo[sesion, columna]
            if dividendo > 0:
                monto = acciones[columna] * dividendo
                efectivo += monto
                flujos["dividendos"][paso] = flujos["dividendos"][paso] + monto
                eventos.append({
                    "fecha": fecha,
                    "ticker": mercado.tickers[columna],
                    "tipo": "dividendo",
                    "detalle": f"{dividendo:.6g} USD/acción x {acciones[columna]:.6g} = {monto:.2f} USD",
                    "monto_usd": monto,
                })

        # 2b. Eventos corporativos documentados (fusiones, adquisiciones): no son compraventas.
        for evento in por_sesion.get(sesion, []):
            columna = evento["columna"]
            entregadas = acciones[columna]
            if entregadas <= 0:
                continue
            efectivo_evento = entregadas * evento["efectivo_por_accion"]
            recibidas = 0.0
            valor_recibido = 0.0
            fraccion_usd = 0.0
            if evento["columna_recibida"] is not None:
                destino = evento["columna_recibida"]
                precio_destino = mercado.apertura[sesion, destino]
                if not np.isfinite(precio_destino):
                    precio_destino = mercado.cierre[sesion, destino]
                if not np.isfinite(precio_destino):
                    mensaje = f"{evento['ticker']}: sin precio de {evento['ticker_recibido']} el {fecha} para el canje"
                    raise CorridaBloqueada(mensaje)
                teoricas = entregadas * evento["acciones_por_accion"]
                recibidas = float(math.floor(teoricas + 1e-9))
                fraccion_usd = (teoricas - recibidas) * precio_destino
                acciones[destino] += recibidas
                valor_recibido = recibidas * precio_destino
            acciones[columna] = 0.0
            efectivo += efectivo_evento + fraccion_usd
            flujos["corporativos"][paso] += efectivo_evento + fraccion_usd
            eventos.append({
                "fecha": fecha,
                "ticker": evento["ticker"],
                "tipo": "evento_corporativo",
                "detalle": (
                    f"{entregadas:.6g} acciones entregadas: {efectivo_evento:,.2f} USD en efectivo"
                    + (f" + {recibidas:.0f} {evento['ticker_recibido']} (valor {valor_recibido:,.2f} USD) + fracción {fraccion_usd:,.2f} USD"
                       if evento["columna_recibida"] is not None else "")
                    + f". {evento.get('nota', '')}"
                ),
                "monto_usd": efectivo_evento + fraccion_usd,
                "acciones_entregadas": entregadas,
                "ticker_recibido": evento.get("ticker_recibido") or "",
                "acciones_recibidas": recibidas,
                "valor_recibido_usd": valor_recibido,
                "fecha_efectiva_oficial": evento.get("fecha_efectiva_oficial", ""),
                "fuente": evento.get("fuente", ""),
                "estado": evento.get("estado", ""),
            })

        # 3. Ejecución en la apertura. Un rebalanceo completo cancela las órdenes diferidas que ya no pide
        #    (obsoletas) y reemplaza las que cambia; ambas cosas quedan registradas como eventos.
        if sesion in completos and diferidas:
            nuevas = pendientes.get(sesion, {})
            for columna in sorted(diferidas):
                if columna not in nuevas:
                    eventos.append({"fecha": fecha, "ticker": mercado.tickers[columna], "tipo": "orden_obsoleta_cancelada",
                                    "detalle": f"orden diferida (peso {diferidas[columna]:.6f}) cancelada: el rebalanceo de esta sesión no la incluye"})
                    del diferidas[columna]
                elif nuevas[columna] != diferidas[columna]:
                    eventos.append({"fecha": fecha, "ticker": mercado.tickers[columna], "tipo": "orden_reemplazada",
                                    "detalle": f"orden diferida (peso {diferidas[columna]:.6f}) reemplazada por el rebalanceo de esta sesión ({nuevas[columna]:.6f})"})
        ordenes = dict(diferidas)
        ordenes.update(pendientes.pop(sesion, {}) or {})
        diferidas = {}
        if ordenes:
            efectivo = _ejecutar(
                mercado, sesion, paso, ordenes, acciones, ultimo_cierre, volumen_previo, efectivo,
                parametros, flujos, operaciones, eventos, diferidas, senal_de, motivo_de,
            )

        # 4. Valuación al cierre.
        ultimo_cierre = np.where(fila, mercado.cierre[sesion], ultimo_cierre)
        sin_dato = np.where(fila, 0, sin_dato + 1)
        for columna in np.where((acciones > 0) & (sesion > ultima))[0]:
            mensaje = (
                f"{mercado.tickers[columna]}: posición abierta ({acciones[columna]:.6g} acciones) y la serie terminó el "
                f"{mercado.fechas[ultima[columna]]}. Deslistado sin valor final verificable: corrida bloqueada."
            )
            raise CorridaBloqueada(mensaje)
        for columna in np.where((sin_dato > 0) & (acciones > 0))[0]:
            if sin_dato[columna] > parametros.max_sin_cotizacion:
                mensaje = (
                    f"{mercado.tickers[columna]}: {sin_dato[columna]} sesiones seguidas sin cotización al {fecha} "
                    f"(máximo {parametros.max_sin_cotizacion}). Corrida detenida: no se valúa ni opera con precios arrastrados."
                )
                raise CorridaBloqueada(mensaje)
            if sin_dato[columna] == 1:
                eventos.append({
                    "fecha": fecha,
                    "ticker": mercado.tickers[columna],
                    "tipo": "sin_cotizacion",
                    "detalle": "sesión sin dato: valuación al último cierre válido; no se opera",
                })
        valor = acciones * ultimo_cierre
        patrimonio = efectivo + float(np.nansum(valor))
        if efectivo < -1e-6:
            mensaje = f"{politica.nombre} {fecha}: efectivo negativo {efectivo:.6f} USD"
            raise ErrorIntegridad(mensaje)
        if (acciones < -1e-12).any():
            raise ErrorIntegridad(f"{politica.nombre} {fecha}: posición negativa")
        acciones_hist[paso] = acciones
        precios_hist[paso] = ultimo_cierre
        efectivo_hist[paso] = efectivo
        patrimonio_hist[paso] = patrimonio

        # 5. Política al cierre.
        if sesion < fin:
            objetivos = politica.objetivos(sesion, acciones.copy(), False)
            if objetivos:
                destino = sesion + parametros.retraso
                pendientes.setdefault(destino, {}).update(objetivos)
                senal_de.update({columna: sesion for columna in objetivos})
                _anotar_senal(politica, sesion, objetivos, motivo_de, completos, destino, eventos, fecha, mercado.tickers)

    _conciliar(efectivo_hist, flujos, parametros.capital, politica.nombre)
    valor_hist = np.where(acciones_hist > 0, acciones_hist * np.nan_to_num(precios_hist), 0.0)
    pesos = valor_hist / patrimonio_hist[:, None]
    return Resultado(
        acciones=acciones_hist,
        compras=flujos["compras"],
        corporativos=flujos["corporativos"],
        costos=flujos["costos"],
        dividendos=flujos["dividendos"],
        efectivo=efectivo_hist,
        eventos=eventos,
        fechas=mercado.fechas[inicio: fin + 1],
        indices=np.arange(inicio, fin + 1),
        intereses=flujos["intereses"],
        nombre=politica.nombre,
        operaciones=operaciones,
        patrimonio=patrimonio_hist,
        patrimonio_inicial=float(parametros.capital),
        pesos=pesos,
        precios=precios_hist,
        tickers=list(mercado.tickers),
        ventas=flujos["ventas"],
    )


def _anotar_senal(politica: Politica, indice: int, objetivos: dict, motivo_de: dict, completos: set, destino: int,
                  eventos: list, fecha: str, tickers: list) -> None:
    """Motivos por columna, rebalanceos completos e incidencias que declare la política (todas son opcionales)."""
    motivos = politica.motivos(indice) if hasattr(politica, "motivos") else {}
    for columna in objetivos:
        if columna in motivos:
            motivo_de[columna] = motivos[columna]
        else:
            motivo_de.pop(columna, None)
    if hasattr(politica, "es_completo") and politica.es_completo(indice):
        completos.add(destino)
    for incidencia in (politica.incidencias(indice) if hasattr(politica, "incidencias") else []):
        eventos.append({
            "fecha": fecha,
            "ticker": tickers[incidencia["columna"]],
            "tipo": incidencia.get("tipo", "orden_reemplazada"),
            "detalle": (f"{incidencia['reemplazada']} absorbida por {incidencia['por']}, que pide lo mismo (misma señal; una sola orden)"
                        if incidencia.get("tipo") == "orden_absorbida" else
                        f"{incidencia['reemplazada']} reemplazada por {incidencia['por']} (misma señal; prevalece la instrucción registrada después)"),
        })


def volumen_conocido(mercado: Mercado, ventana: int) -> np.ndarray:
    """Monto operado medio (USD) de las `ventana` sesiones con dato ANTERIORES a cada sesión.

    El valor en la fila s solo usa sesiones < s: la orden ejecutada en la apertura de s no conoce
    el volumen de su propia sesión.
    """
    incluyente = indicadores.aplicar_por_activo(lambda x: indicadores.sma(x, ventana), mercado.monto_operado)
    previo = np.full(incluyente.shape, np.nan)
    previo[1:] = incluyente[:-1]
    return previo


def _ejecutar(
    mercado: Mercado,
    sesion: int,
    paso: int,
    ordenes: dict,
    acciones: np.ndarray,
    ultimo_cierre: np.ndarray,
    volumen_previo: np.ndarray,
    efectivo: float,
    parametros: ParametrosMotor,
    flujos: dict,
    operaciones: list,
    eventos: list,
    diferidas: dict,
    senal_de: dict,
    motivo_de: dict | None = None,
) -> float:
    """Convierte pesos objetivo en órdenes a la apertura; modifica acciones y devuelve el efectivo."""
    fecha = str(mercado.fechas[sesion])
    apertura = mercado.apertura[sesion]
    referencia = np.where(np.isfinite(apertura), apertura, ultimo_cierre)
    patrimonio_apertura = efectivo + float(np.nansum(acciones * referencia))
    tasa_spread = parametros.spread_bps / 1e4

    motivo_de = motivo_de if motivo_de is not None else {}
    ejecutables = {}
    for columna, peso in ordenes.items():
        if peso == 0 and acciones[columna] == 0:
            if columna in motivo_de:
                eventos.append({"fecha": fecha, "ticker": mercado.tickers[columna], "tipo": "orden_sin_posicion",
                                "detalle": f"{motivo_de[columna]}: sin posición abierta (vendida o convertida antes); no se opera"})
            continue
        precio = apertura[columna]
        if not np.isfinite(precio) or precio <= 0:
            diferidas[columna] = peso
            eventos.append({
                "fecha": fecha,
                "ticker": mercado.tickers[columna],
                "tipo": "orden_diferida",
                "detalle": "sin apertura negociable; se reintenta en la siguiente sesión",
            })
            continue
        objetivo = _redondear(peso * patrimonio_apertura / precio, parametros.fracciones)
        diferencia = objetivo - acciones[columna]
        if objetivo > 0 and abs(diferencia) * precio < parametros.tolerancia_peso * patrimonio_apertura:
            continue
        if diferencia != 0 and parametros.participacion_maxima is not None:
            referencia_volumen = volumen_previo[sesion, columna]
            if not np.isfinite(referencia_volumen):
                eventos.append({
                    "fecha": fecha,
                    "ticker": mercado.tickers[columna],
                    "tipo": "participacion_no_verificada",
                    "detalle": "sin historia de volumen suficiente; límite de participación no verificado",
                })
            else:
                limite = parametros.participacion_maxima * referencia_volumen
                if abs(diferencia) * precio > limite:
                    permitida = _redondear(limite / precio, parametros.fracciones)
                    eventos.append({
                        "fecha": fecha,
                        "ticker": mercado.tickers[columna],
                        "tipo": "orden_limitada_volumen",
                        "detalle": (
                            f"{abs(diferencia):.6g} acciones solicitadas; máximo {permitida:.6g} "
                            f"({parametros.participacion_maxima:.1%} de {referencia_volumen:,.0f} USD medios "
                            f"de {parametros.ventana_volumen} sesiones previas); el resto se difiere"
                        ),
                    })
                    diferencia = float(np.sign(diferencia)) * permitida
                    diferidas[columna] = peso
        if diferencia != 0:
            ejecutables[columna] = (diferencia, peso, precio)

    peso_previo = {c: acciones[c] * referencia[c] / patrimonio_apertura for c in ejecutables}

    for columna, (diferencia, peso, precio) in ejecutables.items():
        if diferencia >= 0:
            continue
        cantidad = -diferencia
        nocional = cantidad * precio
        costo = nocional * tasa_spread + _comision(cantidad, parametros)
        previas = acciones[columna]
        acciones[columna] -= cantidad
        efectivo += nocional - costo
        flujos["ventas"][paso] += nocional
        flujos["costos"][paso] += costo
        operaciones.append(_registro(
            fecha, mercado.tickers[columna], "venta", cantidad, precio, nocional, costo,
            peso_previo[columna], peso, efectivo,
            motivo_de.get(columna) or ("reducir a objetivo" if acciones[columna] > 0 else "salida total"),
            str(mercado.fechas[senal_de.get(columna, sesion - 1)]), previas, acciones[columna],
        ))

    compras = {c: v for c, v in ejecutables.items() if v[0] > 0}
    if compras:
        necesario = sum(
            d * p * (1 + tasa_spread) + _comision(d, parametros) for d, _, p in compras.values()
        )
        factor = 1.0 if necesario <= efectivo else max(efectivo / necesario, 0.0) * (1 - 1e-9)
        for columna, (diferencia, peso, precio) in compras.items():
            cantidad = _redondear(diferencia * factor, parametros.fracciones)
            costo_total = cantidad * precio * (1 + tasa_spread) + _comision(cantidad, parametros)
            while cantidad > 0 and costo_total > efectivo + 1e-9:
                cantidad = cantidad - 1 if not parametros.fracciones else cantidad * 0.999
                costo_total = cantidad * precio * (1 + tasa_spread) + _comision(cantidad, parametros)
            if cantidad <= 0:
                eventos.append({
                    "fecha": fecha,
                    "ticker": mercado.tickers[columna],
                    "tipo": "orden_rechazada",
                    "detalle": "efectivo insuficiente para comprar al menos una acción",
                })
                continue
            if cantidad < diferencia - 1e-9:
                eventos.append({
                    "fecha": fecha,
                    "ticker": mercado.tickers[columna],
                    "tipo": "orden_parcial",
                    "detalle": f"compra limitada por efectivo: {cantidad:.6g} de {diferencia:.6g}",
                })
            nocional = cantidad * precio
            costo = costo_total - nocional
            previas = acciones[columna]
            acciones[columna] += cantidad
            efectivo -= costo_total
            flujos["compras"][paso] += nocional
            flujos["costos"][paso] += costo
            operaciones.append(_registro(
                fecha, mercado.tickers[columna], "compra", cantidad, precio, nocional, costo,
                peso_previo[columna], peso, efectivo, motivo_de.get(columna) or "comprar a objetivo",
                str(mercado.fechas[senal_de.get(columna, sesion - 1)]), previas, acciones[columna],
            ))
    return efectivo


def _registro(
    fecha: str,
    ticker: str,
    lado: str,
    cantidad: float,
    precio: float,
    nocional: float,
    costo: float,
    peso_previo: float,
    peso_objetivo: float,
    efectivo: float,
    motivo: str,
    fecha_senal: str,
    acciones_previas: float,
    acciones_posteriores: float,
) -> dict:
    """Fila del libro de operaciones; `tipo` distingue entrada, aumento, reducción y salida."""
    if lado == "compra":
        tipo = "entrada" if acciones_previas <= 0 else "aumento"
    else:
        tipo = "salida" if acciones_posteriores <= 1e-12 else "reduccion"
    return {
        "fecha_senal": fecha_senal,
        "fecha_ejecucion": fecha,
        "tipo": tipo,
        "acciones_previas": acciones_previas,
        "acciones_posteriores": acciones_posteriores,
        "ticker": ticker,
        "lado": lado,
        "cantidad": cantidad,
        "precio_usd": precio,
        "nocional_usd": nocional,
        "costo_usd": costo,
        "peso_previo": peso_previo,
        "peso_objetivo": peso_objetivo,
        "efectivo_posterior_usd": efectivo,
        "motivo": motivo,
    }


def _conciliar(efectivo: np.ndarray, flujos: dict, capital: float, nombre: str) -> None:
    """Verifica que cada variación de efectivo se explique por flujos registrados."""
    explicado = (
        capital
        + np.cumsum(flujos["intereses"])
        + np.cumsum(flujos["dividendos"])
        + np.cumsum(flujos["corporativos"])
        + np.cumsum(flujos["ventas"])
        - np.cumsum(flujos["compras"])
        - np.cumsum(flujos["costos"])
    )
    error = float(np.max(np.abs(explicado - efectivo)))
    if error > 1e-6 * max(capital, 1.0):
        mensaje = f"{nombre}: el efectivo no concilia con el libro de movimientos (error {error:.6f} USD)"
        raise ErrorIntegridad(mensaje)
