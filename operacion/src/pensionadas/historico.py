"""Reproducción de rebalanceos históricos dados (p. ej., los 45 del motor externo de TAVAN).

Reglas (ver `docs/METODOLOGIA.md` §9):
- Pesos del archivo (suma 1, sin efectivo) × 0.70; nada se normaliza, elimina ni rellena.
- Señal al cierre de la sesión anterior a cada fecha de rebalanceo; ejecución en la apertura de esa
  fecha (el motor externo usó el VWAP del día, que no puede reproducirse con datos diarios).
- Solo se opera en las fechas de rebalanceo; entre ellas los pesos derivan.
- Cobertura por tenencia: cada posición debe ser elegible, cotizar en su fecha de compra y hasta la
  fecha en que se vende. Cualquier caso sin evidencia verificable bloquea la corrida y se lista.
"""

from __future__ import annotations

import datetime
import pathlib

import numpy as np

from pensionadas import analisis, benchmarks, experimentos, indicadores, kn_core, productos, regimenes
from pensionadas.cartera import CarteraHistorica, cargar_pesos_historicos
from pensionadas.config import Configuracion
from pensionadas.datos import fechas_serie, ruta_serie, sha256_archivo
from pensionadas.motor import CorridaBloqueada, simular
from pensionadas.benchmarks import NOMBRE_KN
from pensionadas.sesion import (
    CALENTAMIENTO_DIAS,
    SesionCorrida,
    _aviso,
    _bloques,
    _columna,
    _descomposicion_exposicion,
    _entorno,
    _metricas_tramo,
    _ok,
    _parametros,
    _sensibilidad_politicas,
    agregar_opcional,
    cargar_mercado_configurado,
    referencias_benchmark,
    validar_benchmark_y_calidad,
)
from pensionadas.politicas import GestionActivaHistorica, PesosHistoricos, RebalanceoMensual, fin_de_mes

__all__ = [
    "diagnosticar",
    "ejecutar",
    "preparar",
]


def _fin_tenencia(cartera, fecha: datetime.date, ticker: str, siguiente: datetime.date) -> datetime.date:
    """Fin de la tenencia de `ticker` comprado en `fecha`: su venta registrada (historial con eventos) o el siguiente rebalanceo."""
    if hasattr(cartera, "fin_tenencia"):
        return cartera.fin_tenencia(fecha, ticker, siguiente)

    return siguiente


def cargar_eventos(ruta: pathlib.Path | None) -> dict:
    """Eventos corporativos documentados por ticker objetivo (CSV con líneas de comentario #)."""
    if ruta is None:
        return {}
    import csv

    lineas = [linea for linea in pathlib.Path(ruta).read_text(encoding="utf-8").splitlines() if linea.strip() and not linea.startswith("#")]
    eventos = {}
    for fila in csv.DictReader(lineas):
        if fila["estado"] not in ("verificado", "aproximado"):
            continue
        eventos[fila["ticker"].strip().upper()] = {
            "ticker": fila["ticker"].strip().upper(),
            "fecha_efectiva_oficial": fila["fecha_efectiva_oficial"],
            "tipo": fila["tipo"],
            "efectivo_por_accion": float(fila["efectivo_por_accion"] or 0),
            "ticker_recibido": (fila["ticker_recibido"] or "").strip().upper() or None,
            "acciones_por_accion": float(fila["acciones_por_accion"] or 0),
            "estado": fila["estado"],
            "fuente": fila["fuente"],
            "nota": fila["nota"],
        }
    return eventos


def tabla_casos(completa: CarteraHistorica, registro: dict, eventos: dict, directorio: pathlib.Path, fin_datos: datetime.date,
                catalogo: dict | None = None) -> list:
    """Posiciones de todos los rebalanceos cuya serie termina mientras se tienen o que carecen de datos o elegibilidad."""
    import polars as pl

    rangos = {}
    filas = []
    for k, fecha in enumerate(completa.fechas):
        hasta = completa.fechas[k + 1] if k + 1 < len(completa.fechas) else fin_datos
        siguiente = hasta
        for ticker in sorted(completa.pesos_por_fecha[fecha]):
            hasta = _fin_tenencia(completa, fecha, ticker, siguiente)
            ruta = ruta_serie(directorio, ticker)
            if ticker not in rangos:
                if ruta is not None:
                    fechas = fechas_serie(ruta)
                    rangos[ticker] = (fechas.min(), fechas.max())
                else:
                    rangos[ticker] = None
            base = {"ticker": ticker, "rebalanceo_entrada": str(fecha), "salida_prevista": str(hasta)}
            if rangos[ticker] is None or ticker not in registro:
                motivo = []
                if rangos[ticker] is None:
                    motivo.append("sin serie de precios local")
                if ticker not in registro:
                    from pensionadas.catalogo import elegibilidad_mandato

                    detalle = elegibilidad_mandato((catalogo or {}).get(ticker)) if catalogo else None
                    motivo.append("fuera del registro de instrumentos elegibles" + (f" ({detalle})" if detalle else ""))
                filas.append({**base, "ultima_cotizacion": "sin serie local", "evento": "",
                              "tratamiento": "bloquea: " + "; ".join(motivo), "fuente": "", "estado": "pendiente"})
                continue
            ultima = rangos[ticker][1]
            if ultima < hasta:
                evento = eventos.get(ticker)
                if evento:
                    recibido = f" + {evento['acciones_por_accion']} {evento['ticker_recibido']}" if evento["ticker_recibido"] else ""
                    filas.append({**base, "ultima_cotizacion": str(ultima),
                                  "evento": f"{evento['tipo']} ({evento['fecha_efectiva_oficial']}): {evento['efectivo_por_accion']} USD{recibido} por acción",
                                  "tratamiento": "conversión de la posición en la primera sesión posterior a la última cotización; "
                                                 "las acciones recibidas se venden en el siguiente rebalanceo si no están en los pesos",
                                  "fuente": evento["fuente"], "estado": "resuelto (" + evento["estado"] + ")"})
                else:
                    filas.append({**base, "ultima_cotizacion": str(ultima), "evento": "sin evidencia",
                                  "tratamiento": "bloquea: deslistado sin valor recibido verificable", "fuente": "", "estado": "pendiente"})
    return filas


def diagnosticar(configuracion: Configuracion, registro: dict, cartera: CarteraHistorica, mercado, fin_datos: datetime.date, eventos: dict | None = None) -> list:
    """Lista de posiciones que no pueden reproducirse sin evidencia adicional."""
    eventos = eventos or {}
    episodios = []
    for k, fecha in enumerate(cartera.fechas):
        hasta = cartera.fechas[k + 1] if k + 1 < len(cartera.fechas) else fin_datos
        siguiente = hasta
        for ticker, peso in sorted(cartera.pesos_por_fecha[fecha].items()):
            hasta = _fin_tenencia(cartera, fecha, ticker, siguiente)
            base = {"rebalanceo": str(fecha), "vigente_hasta": str(hasta), "ticker": ticker, "peso_patrimonio": peso}
            if ticker not in registro:
                episodios.append({**base, "problema": "fuera del registro de elegibilidad del mandato (universo KN, ETF declarados y "
                                                      "acciones domésticas con domicilio U.S.A en el catálogo actual)",
                                  "evidencia_requerida": "decisión del usuario sobre la elegibilidad (el reto admite acciones de cualquier "
                                                         "clase; el mandato interno es US Equity en USD)"})
            if mercado is None or ticker not in mercado.tickers:
                episodios.append({**base, "problema": "sin archivo de precios en referencias/Time_Series",
                                  "evidencia_requerida": "serie diaria de precios brutos, dividendos y splits en USD"})
                continue
            columna = mercado.tickers.index(ticker)
            filas = mercado.tiene_fila[:, columna]
            desde_i = mercado.indice(fecha, "desde")
            hasta_i = mercado.indice(hasta, "hasta")
            con_dato = np.where(filas)[0]
            if con_dato.size == 0 or con_dato[0] > desde_i + configuracion.ejecucion.max_sesiones_sin_cotizacion:
                episodios.append({**base, "problema": "sin cotización en la fecha de compra",
                                  "evidencia_requerida": "precio negociable en la fecha de rebalanceo"})
                continue
            if con_dato[-1] < hasta_i and ticker in eventos:
                evento = eventos[ticker]
                aplicacion = con_dato[-1] + 1
                destino = evento["ticker_recibido"]
                if destino is None or (destino in mercado.tickers and mercado.tiene_fila[aplicacion, mercado.tickers.index(destino)]
                                       and mercado.ultima_fila()[mercado.tickers.index(destino)] >= hasta_i):
                    continue
                episodios.append({**base, "problema": f"evento documentado pero sin precios de {destino} para el canje o la venta",
                                  "evidencia_requerida": f"serie de {destino}"})
                continue
            if con_dato[-1] < hasta_i:
                episodios.append({**base, "problema": f"la serie termina el {mercado.fechas[con_dato[-1]]} mientras se tiene",
                                  "evidencia_requerida": "evento corporativo y valor recibido por acción (efectivo y/o acciones, "
                                                         "relación de canje, fecha de pago), con documento fuente"})
                continue
            tramo = ~filas[desde_i: hasta_i + 1]
            racha = 0
            peor = 0
            for falta in tramo:
                racha = racha + 1 if falta else 0
                peor = max(peor, racha)
            if peor > configuracion.ejecucion.max_sesiones_sin_cotizacion:
                episodios.append({**base, "problema": f"{peor} sesiones seguidas sin cotización mientras se tiene",
                                  "evidencia_requerida": "explicación de la suspensión y precios verificables"})
    return episodios


def preparar(configuracion: Configuracion, registro: dict, catalogo: dict | None = None):
    """Carga y valida los pesos históricos dentro del periodo; bloquea si hay casos sin evidencia."""

    validaciones = []
    if configuracion.convencion_fechas == "fecha_senal_explicita":
        completa = _cargar_historial(configuracion, validaciones)
    else:
        completa = cargar_pesos_historicos(
            configuracion.archivo_cartera, configuracion.suma_objetivo, configuracion.tolerancia_suma, configuracion.convencion_pesos
        )
    validaciones.append(_ok(
        "pesos_historicos",
        f"{len(completa.fechas)} rebalanceos ({completa.fechas[0]} a {completa.fechas[-1]}); "
        + ("cada fecha suma 1 en origen" if configuracion.convencion_pesos in ("suma_1_sin_efectivo", "peso_bloque_invertido_suma_1") else
           f"pesos sobre el patrimonio del motor (suma {min(sum(c.values()) for c in completa.pesos_por_fecha.values()) / configuracion.suma_objetivo:.6f}"
           f"–{max(sum(c.values()) for c in completa.pesos_por_fecha.values()) / configuracion.suma_objetivo:.6f}; supuesto: el faltante se conserva como efectivo, sin normalizar)")
        + f" y se escala × {configuracion.suma_objetivo}; sha256 {sha256_archivo(configuracion.archivo_cartera)[:16]}…",
    ))
    cartera = completa.en_periodo(configuracion.inicio, configuracion.fin)
    if not cartera.fechas:
        raise CorridaBloqueada("No hay rebalanceos dentro de fechas.inicio/fin")
    if cartera.fechas[0] != configuracion.inicio:
        cercanas = ", ".join(str(f) for f in completa.fechas if abs((f - configuracion.inicio).days) < 400)
        raise CorridaBloqueada(
            f"fechas.inicio ({configuracion.inicio}) debe ser una fecha de rebalanceo para no arrancar con pesos "
            f"de otra fecha. Fechas cercanas: {cercanas}"
        )
    maximos = [max(c.values()) for c in cartera.pesos_por_fecha.values()]
    if max(maximos) > configuracion.peso_maximo_activo + 1e-12:
        raise CorridaBloqueada(f"Un peso histórico escalado ({max(maximos):.4f}) supera peso_maximo_activo")
    directorio = pathlib.Path(configuracion.datos["directorio_series"])
    eventos = cargar_eventos(configuracion.archivo_eventos)
    casos = tabla_casos(completa, registro, eventos, directorio, configuracion.fin, catalogo)
    disponibles = [t for t in cartera.tickers if ruta_serie(directorio, t) is not None]
    recibidos = sorted({e["ticker_recibido"] for k, e in eventos.items() if k in cartera.tickers and e["ticker_recibido"]} - set(disponibles))
    recibidos = [r for r in recibidos if ruta_serie(directorio, r) is not None]
    tickers = agregar_opcional(configuracion, list(disponibles) + recibidos, validaciones)
    mercado = cargar_mercado_configurado(
        configuracion, tickers, configuracion.inicio - datetime.timedelta(days=CALENTAMIENTO_DIAS)
    )
    fin_datos = mercado.fechas[mercado.indice(configuracion.fin, "hasta")].astype(datetime.date)
    episodios = diagnosticar(configuracion, registro, cartera, mercado, fin_datos, eventos)
    for fecha in cartera.fechas:
        indice = mercado.indice(fecha, "desde")
        if indice >= mercado.fechas.size or mercado.fechas[indice] != np.datetime64(fecha, "D"):
            episodios.append({"rebalanceo": str(fecha), "vigente_hasta": "", "ticker": "", "peso_patrimonio": "",
                              "problema": "la fecha de rebalanceo no es una sesión del calendario", "evidencia_requerida": ""})
    pendientes = [c for c in casos if c["estado"] == "pendiente"]
    resueltos = [c for c in casos if c["estado"].startswith("resuelto")]
    validaciones.append(_aviso(
        "casos_historicos",
        f"Historia completa ({len(completa.fechas)} rebalanceos): {len(resueltos)} posiciones resueltas con eventos corporativos documentados; "
        f"{len(pendientes)} posiciones pendientes ({len({c['ticker'] for c in pendientes})} tickers: "
        f"{', '.join(sorted({c['ticker'] for c in pendientes}))}).",
    ))
    if episodios:
        lineas = [f"{e['rebalanceo']} {e['ticker']} ({e['peso_patrimonio'] if e['peso_patrimonio'] == '' else round(e['peso_patrimonio'], 4)}): "
                  f"{e['problema']} -> requiere: {e['evidencia_requerida']}" for e in episodios]
        raise CorridaBloqueada(
            f"{len(episodios)} posiciones no pueden reproducirse sin evidencia adicional "
            "(no se rellenan precios, no se suponen valores de deslistado ni se cambian pesos):\n  - " + "\n  - ".join(lineas)
        )
    inicio = mercado.indice(configuracion.inicio, "desde")
    fin = mercado.indice(configuracion.fin, "hasta")
    validaciones.append(_ok(
        "cobertura_por_tenencia",
        f"{len(cartera.fechas)} rebalanceos ({cartera.fechas[0]} a {cartera.fechas[-1]}), {len(cartera.tickers)} instrumentos: "
        "todos elegibles, con cotización en la compra y hasta la venta",
    ))
    validaciones.append(_aviso(
        "periodo",
        f"Periodo {mercado.fechas[inicio]} a {mercado.fechas[fin]}: "
        + (f"incluye los {len(completa.fechas)} rebalanceos del archivo; el último tramo se corta en la fecha final."
           if len(cartera.fechas) == len(completa.fechas) else
           f"{len(cartera.fechas)} de {len(completa.fechas)} rebalanceos del archivo; no equivale a la historia completa de la estrategia."),
    ))
    validaciones.append(_aviso(
        "clasificacion_sectorial",
        "Clasificación sectorial histórica NO verificada: el sector del motor y el del catálogo son actuales, no de "
        "cada fecha. La concentración por instrumento sí se calcula (ver cumplimiento); el reto no fija límite sectorial.",
    ))
    validaciones.extend(validar_benchmark_y_calidad(mercado, inicio, fin, _ventanas_tenencia(cartera, eventos, configuracion.fin)))
    tickers_cartera = list(cartera.tickers) + [r for r in recibidos if r not in cartera.tickers]
    mercado_cartera = mercado.subconjunto(tickers_cartera)
    ultima = mercado_cartera.ultima_fila()
    eventos_sim = []
    for ticker, evento in eventos.items():
        if ticker not in mercado_cartera.tickers:
            continue
        columna = mercado_cartera.tickers.index(ticker)
        sesion_evento = int(ultima[columna]) + 1
        if not (inicio <= sesion_evento <= fin):
            continue
        destino = evento["ticker_recibido"]
        eventos_sim.append({
            **evento,
            "columna": columna,
            "sesion": sesion_evento,
            "columna_recibida": mercado_cartera.tickers.index(destino) if destino else None,
        })
    validaciones.append(_ok(
        "eventos_corporativos",
        f"{len(eventos_sim)} eventos documentados con fecha dentro del periodo; se aplican solo si hay posición abierta",
    ))
    sesion = SesionCorrida(
        cartera=cartera,
        columna_opcional=_columna(mercado, configuracion.benchmark_opcional),
        configuracion=configuracion,
        fin=fin,
        inicio=inicio,
        mercado=mercado,
        mercado_cartera=mercado_cartera,
        registro=registro,
        validaciones=validaciones,
    )
    sesion.rebalanceos_en_archivo = [str(f) for f in completa.fechas]
    sesion.casos = casos
    sesion.eventos_sim = eventos_sim
    return sesion


def _cargar_historial(configuracion: Configuracion, validaciones: list):
    """Historial con eventos (fecha de señal explícita por fila) y su resumen de convenciones."""
    from pensionadas import calendario
    from pensionadas.eventos_motor import BASES_FECHA, ErrorHistorial, cargar_historial_eventos

    if configuracion.convencion_pesos != "peso_bloque_invertido_suma_1":
        mensaje = "convencion_fechas: fecha_senal_explicita requiere convencion_origen: peso_bloque_invertido_suma_1"
        raise CorridaBloqueada(mensaje)
    sesiones = calendario.cargar_calendario(
        configuracion.datos["calendario"], datetime.date(1997, 1, 2), configuracion.fin + datetime.timedelta(days=30)
    ).to_list()
    try:
        historial = cargar_historial_eventos(
            configuracion.archivo_cartera, configuracion.archivo_ventas, configuracion.suma_objetivo,
            configuracion.tolerancia_suma, sesiones, configuracion.ejecucion.retraso_sesiones,
        )
    except ErrorHistorial as error:
        raise CorridaBloqueada(str(error)) from error
    bases = {}
    for base in historial.base_por_fecha.values():
        bases[base] = bases.get(base, 0) + 1
    ventas_bases = {}
    for venta in historial.ventas:
        ventas_bases[venta["base_fecha"]] = ventas_bases.get(venta["base_fecha"], 0) + 1
    validaciones.append(_aviso(
        "convencion_fechas",
        f"Fechas de señal explícitas por fila. Rebalanceos: {bases}; ventas registradas: {ventas_bases}. "
        + " ".join(f"{k}: {v}." for k, v in BASES_FECHA.items())
        + " Un supuesto conservador no demuestra cuándo conoció el motor la señal: resultado exploratorio.",
    ))
    return historial


def _ventanas_tenencia(cartera: CarteraHistorica, eventos: dict, fin: datetime.date) -> dict:
    """Intervalos (fecha_rebalanceo, siguiente_rebalanceo + 7 días] en que cada instrumento puede estar en cartera.

    Los 7 días cubren la venta en la apertura posterior al rebalanceo de salida. Las acciones recibidas por canje
    cuentan desde el primer rebalanceo hasta el fin del periodo.
    """
    ventanas = {}
    fechas = list(cartera.fechas)
    for indice, fecha in enumerate(fechas):
        siguiente = fechas[indice + 1] if indice + 1 < len(fechas) else fin
        for ticker in cartera.pesos_por_fecha[fecha]:
            ventanas.setdefault(ticker, []).append((fecha, _fin_tenencia(cartera, fecha, ticker, siguiente) + datetime.timedelta(days=7)))
    for ticker, evento in eventos.items():
        if ticker in ventanas and evento["ticker_recibido"]:
            ventanas.setdefault(evento["ticker_recibido"], []).append((fechas[0], fin))
    return ventanas


def _indice_senal(sesion, fecha: datetime.date, alternativa: bool = False) -> int:
    """Índice de la sesión de señal del rebalanceo ejecutado en `fecha`.

    Historial con eventos: la fecha de señal explícita; con `alternativa`, los eventos con supuesto conservador pasan
    a la sesión anterior a su fecha registrada (escenario alternativo, solo sensibilidad). Configuraciones históricas
    identificadas (`sesion_anterior_historica`): la sesión anterior a la ejecución.
    """
    mercado = sesion.mercado_cartera
    cartera = sesion.cartera
    if not hasattr(cartera, "senal_por_fecha"):
        return mercado.indice(fecha, "desde") - 1
    if alternativa and cartera.base_por_fecha[fecha] == "supuesto_conservador":
        return mercado.indice(cartera.registrada_por_fecha[fecha], "desde") - 1
    indice = mercado.indice(cartera.senal_por_fecha[fecha], "desde")
    if mercado.fechas[indice] != np.datetime64(cartera.senal_por_fecha[fecha], "D"):
        mensaje = f"La fecha de señal {cartera.senal_por_fecha[fecha]} no es una sesión de los datos"
        raise CorridaBloqueada(mensaje)
    return indice


def _senales(sesion, alternativa: bool = False) -> dict:
    """Índice de sesión de señal -> {columna: peso}."""
    mercado = sesion.mercado_cartera
    salida = {}
    for fecha in sesion.cartera.fechas:
        salida[_indice_senal(sesion, fecha, alternativa)] = {
            mercado.tickers.index(t): w for t, w in sesion.cartera.pesos_por_fecha[fecha].items()
        }
    return salida


def _ventas_por_senal(sesion, alternativa: bool = False) -> dict:
    """Índice de señal -> ventas registradas (columnas, orden por fecha registrada); vacío sin historial con eventos."""
    mercado = sesion.mercado_cartera
    salida = {}
    for venta in getattr(sesion.cartera, "ventas", ()):
        if alternativa and venta["base_fecha"] == "supuesto_conservador":
            indice = mercado.indice(venta["fecha_registrada"], "desde") - 1
        else:
            indice = mercado.indice(venta["fecha_senal"], "desde")
        if venta["ticker"] not in mercado.tickers:
            continue
        salida.setdefault(indice, []).append({
            "columnas": [mercado.tickers.index(venta["ticker"])],
            "orden": venta["fecha_registrada"].isoformat(),
            "detalle": venta["tipo_original"],
        })
    return salida


def _orden_rebalanceo(sesion, alternativa: bool = False) -> dict:
    """Índice de señal -> fecha registrada del rebalanceo (para ordenar coincidencias con ventas)."""
    cartera = sesion.cartera
    if not hasattr(cartera, "registrada_por_fecha"):
        return {}
    return {_indice_senal(sesion, f, alternativa): cartera.registrada_por_fecha[f].isoformat() for f in cartera.fechas}


def _politica_control(sesion, nombre_cartera: str | None, alternativa: bool = False) -> PesosHistoricos:
    """Reproducción de pesos (y ventas registradas, si las hay) con la convención de fechas de la configuración."""
    n_activos = len(sesion.mercado_cartera.tickers)
    argumentos = {"ventas": _ventas_por_senal(sesion, alternativa), "orden_rebalanceo": _orden_rebalanceo(sesion, alternativa)}
    if nombre_cartera:
        return PesosHistoricos(_senales(sesion, alternativa), n_activos, nombre_cartera, **argumentos)
    return PesosHistoricos(_senales(sesion, alternativa), n_activos, **argumentos)


def _pesos_vigentes(sesion) -> np.ndarray:
    """Matriz (sesiones del periodo x activos) con los pesos objetivo vigentes desde cada ejecución."""
    mercado = sesion.mercado_cartera
    matriz = np.zeros((sesion.fin - sesion.inicio + 1, len(mercado.tickers)))
    registradas = getattr(sesion.cartera, "registrada_por_fecha", {})
    instrucciones = [(f, registradas.get(f, f), 0, f) for f in sesion.cartera.fechas]
    instrucciones += [(v["fecha_ejecucion"], v["fecha_registrada"], 1, v) for v in getattr(sesion.cartera, "ventas", ())]
    for ejecucion, _, tipo, dato in sorted(instrucciones, key=lambda x: (x[0], x[1], x[2])):
        desde = mercado.indice(ejecucion, "desde") - sesion.inicio
        if desde < 0:
            continue
        if tipo == 0:
            fila = np.zeros(len(mercado.tickers))
            for ticker, peso in sesion.cartera.pesos_por_fecha[dato].items():
                fila[mercado.tickers.index(ticker)] = peso
            matriz[desde:] = fila
        elif dato["ticker"] in mercado.tickers:
            matriz[desde:, mercado.tickers.index(dato["ticker"])] = 0.0
    return matriz


def ejecutar(sesion) -> dict:
    """Reproducción (control), capa activa EXPERIMENTAL, referencias KN, sensibilidad y regímenes."""

    configuracion = sesion.configuracion
    inicio = sesion.inicio
    fin = sesion.fin
    capital = configuracion.capital_inicial_usd
    marca_mes = fin_de_mes(sesion.mercado.fechas)
    parametros = _parametros(configuracion)
    fechas = sesion.mercado.fechas[inicio: fin + 1]
    efectivo_diario = benchmarks.tasa_diaria(
        sesion.mercado, inicio, fin, configuracion.base_dias_efectivo, configuracion.remuneracion_efectivo == "dff"
    )
    # Tasa libre de riesgo de Sharpe, Sortino y alfa: siempre DFF, aunque el efectivo no se remunere.
    libre_riesgo = benchmarks.tasa_diaria(sesion.mercado, inicio, fin, configuracion.base_dias_efectivo, True)
    bloques = _bloques(sesion)
    referencias = referencias_benchmark(sesion, capital, marca_mes, efectivo_diario)
    referencia_kn = referencias[NOMBRE_KN]
    senales = _senales(sesion)
    n_activos = len(sesion.mercado_cartera.tickers)
    # Nombre de la cartera declarado por el producto (p. ej., KHATAR); si no declara ninguno, el del módulo.
    nombre_cartera = (productos.configuracion_producto(configuracion.producto, archivo_cartera=configuracion.archivo_cartera)
                      .get("cartera") or {}).get("nombre")
    politica = _politica_control(sesion, nombre_cartera)
    reproduccion = simular(
        sesion.mercado_cartera, politica, parametros, inicio, fin, cobertura_completa=False,
        eventos_corporativos=sesion.eventos_sim,
    )
    carteras = {reproduccion.nombre: reproduccion}
    validaciones = list(sesion.validaciones)
    validaciones.append(_ok("conciliacion", f"{reproduccion.nombre}: efectivo conciliado; mínimo {reproduccion.efectivo.min():,.2f} USD"))
    validaciones.extend(_fidelidad(sesion, reproduccion))
    validaciones.extend(_salidas(sesion, reproduccion))
    tipos = [e["tipo"] for e in reproduccion.eventos]
    for tipo in ("orden_limitada_volumen", "participacion_no_verificada", "sin_cotizacion", "orden_diferida", "orden_parcial"):
        if tipos.count(tipo):
            validaciones.append({"control": "ejecucion", "estado": "advertencia", "detalle": f"{tipos.count(tipo)} eventos '{tipo}'"})

    tabla = []
    for nombre, valores in [*((n, r.patrimonio) for n, r in carteras.items()), *referencias.items()]:
        resultado = carteras.get(nombre)
        for bloque, tramo in bloques.items():
            fila = _metricas_tramo(valores, capital, fechas, libre_riesgo, referencia_kn, tramo, resultado)
            fila.update({"serie": nombre, "bloque": bloque, "tipo": "cartera simulada con costos" if resultado else "referencia"})
            tabla.append(fila)
    sensibilidad = _sensibilidad_politicas(
        sesion, {reproduccion.nombre: politica}, None, referencia_kn, bloques, cobertura_completa=False,
        eventos_corporativos=sesion.eventos_sim,
    )
    sensibilidad.extend(_sensibilidad_adicional(sesion, reproduccion.nombre, nombre_cartera, parametros, referencia_kn, bloques))
    validaciones.extend(_ventas_registradas(sesion, reproduccion))
    contraste = _contraste_motor(sesion, reproduccion)
    validaciones.extend(contraste.pop("validaciones", []))
    salida = {
        "bloques": {k: (str(fechas[a]), str(fechas[b])) for k, (a, b) in bloques.items()},
        "carteras": carteras,
        "efectivo_diario": efectivo_diario,
        "libre_riesgo_diario": libre_riesgo,
        "fechas": fechas,
        "metricas": tabla,
        "referencias": referencias,
        "sensibilidad": sensibilidad,
        "validaciones": validaciones,
        "regimenes": _regimenes_historico(sesion, reproduccion),
        "entorno": _entorno(configuracion),
        "hashes_datos": {**sesion.mercado.hashes, configuracion.archivo_cartera.name: sha256_archivo(configuracion.archivo_cartera)},
        "historico": {
            "casos": getattr(sesion, "casos", []),
            "rebalanceos": [str(f) for f in sesion.cartera.fechas],
            "rebalanceos_en_archivo": getattr(sesion, "rebalanceos_en_archivo", []),
            "instrumentos": len(sesion.cartera.tickers),
            "eventos_motor": _eventos_motor_usados(sesion),
            "contraste": contraste,
        },
    }
    if configuracion.archivo_experimentos is not None:
        if experimentos.cargar_experimentos(configuracion.archivo_experimentos).get("modo") == "fijo":
            activo = _activa_fija(sesion, parametros, senales, efectivo_diario, reproduccion, bloques)
        else:
            activo = _experimento_activo_historico(sesion, parametros, senales, efectivo_diario, libre_riesgo, referencia_kn, bloques, reproduccion)
        salida["experimento"] = activo
        validaciones.extend(activo.pop("validaciones"))
        if activo["resultado_final"] is not None:
            carteras[activo["resultado_final"].nombre] = activo["resultado_final"]
            for bloque, tramo in bloques.items():
                fila = _metricas_tramo(activo["resultado_final"].patrimonio, capital, fechas, libre_riesgo, referencia_kn, tramo, activo["resultado_final"])
                fila.update({"serie": activo["resultado_final"].nombre, "bloque": bloque, "tipo": "cartera simulada con costos (EXPERIMENTAL)"})
                tabla.append(fila)
    try:
        kn = kn_core.verificar(
            pathlib.Path(configuracion.datos["directorio_series"]),
            pathlib.Path(configuracion.datos["lista_us_equity"]).parent,
            None,
            sesion.mercado.fechas[inicio].astype(datetime.date), sesion.mercado.fechas[fin].astype(datetime.date),
        )
        salida["kn_core_verificacion"] = kn
        validaciones.append({
            "control": "kn_core_verificado",
            "estado": "aprobado" if kn["correlacion_diaria"] > 0.999 and kn["tracking_error_anual"] < 0.005 else "advertencia",
            # La fuente fijada es la serie publicada; la reconstrucción solo la contrasta.
            "detalle": f"KN Core reconstruido con sus pesos diarios y precios locales ({kn['periodo']}): correlación {kn['correlacion_diaria']:.6f}, "
                       f"TE {kn['tracking_error_anual']:.2%}, CAGR reconstruido {kn['cagr_reconstruido']:.2%} vs publicado {kn['cagr_publicado']:.2%}, "
                       f"diferencia diaria máx. {kn['diferencia_diaria_max_abs_pb']:.1f} pb; peso sin precio máx. {kn['peso_sin_precio_max']:.4%}. "
                       "Fuente fijada: serie publicada de rendimientos; la reconstrucción solo la contrasta (diferencias por precios redondeados, "
                       "instrumentos sin serie local y convención de pesos). Índice teórico sin costos, no invertible.",
        })
    except Exception as error:
        validaciones.append({"control": "kn_core_verificado", "estado": "advertencia", "detalle": f"no disponible: {error}"})
    if salida.get("experimento") and salida["experimento"].get("resultado_final") is not None:
        activa = salida["experimento"]["resultado_final"]
        salida["por_accion_activa"] = {
            "principal": activa.nombre,
            "atribucion": analisis.atribucion(activa, sesion.mercado_cartera, inicio, capital),
            "detalle": analisis.datos_detalle(activa, sesion.mercado_cartera, inicio, fin, configuracion.regimenes),
        }
    salida["por_accion"] = {
        "principal": reproduccion.nombre,
        "atribucion": analisis.atribucion(reproduccion, sesion.mercado_cartera, inicio, capital),
        "detalle": analisis.datos_detalle(reproduccion, sesion.mercado_cartera, inicio, fin, configuracion.regimenes),
    }
    conciliacion = salida["por_accion"]["atribucion"]["conciliacion"]
    validaciones.append({
        "control": "atribucion_por_accion",
        "estado": "aprobado" if conciliacion["aprobada"] else "advertencia",
        "detalle": f"Σ resultados por acción + intereses = {conciliacion['explicado_usd']:,.2f} USD; variación patrimonial "
                   f"{conciliacion['variacion_patrimonio_usd']:,.2f} USD; diferencia {conciliacion['diferencia_usd']:.6f} USD",
    })
    return salida


def _activa_fija(sesion, parametros, senales, efectivo_diario, control, bloques) -> dict:
    """Capa activa EXPERIMENTAL con una sola regla fija (sin búsqueda ni selección), sobre todo el periodo.

    La curva se calcula y se muestra siempre: no depende de superar ningún criterio. Las señales se verifican
    sin anticipación (alterar el futuro no cambia ninguna celda pasada). Las posiciones del archivo externo
    sin señal válida en su rebalanceo quedan en efectivo y se registran con su motivo.
    """

    configuracion = sesion.configuracion
    definicion = experimentos.cargar_experimentos(configuracion.archivo_experimentos)
    if len(definicion["candidatos"]) != 1:
        raise experimentos.ErrorExperimento("modo fijo: se requiere exactamente un candidato")
    candidato = definicion["candidatos"][0]
    mercado = sesion.mercado_cartera
    matriz = experimentos.senal(mercado, candidato, False, configuracion.regimenes, configuracion.base_dias_efectivo)
    cortes = [sesion.inicio + k * (sesion.fin - sesion.inicio) // 4 for k in (1, 2, 3)]
    causalidad = experimentos.comprobar_causalidad(
        mercado, candidato, False, configuracion.regimenes, configuracion.base_dias_efectivo, cortes
    )
    if not causalidad["aprobado"]:
        mensaje = f"{candidato['id']}: la señal cambia al alterar el futuro; corrida detenida"
        raise CorridaBloqueada(mensaje)
    en_efectivo = bool(definicion.get("sin_senal_en_efectivo", True))
    nombre = f"Gestión activa EXPERIMENTAL ({candidato['id'].replace('_', ' ').upper()})"
    resultado = simular(
        mercado, GestionActivaHistorica(senales, matriz, nombre, sin_senal_en_efectivo=en_efectivo), parametros,
        sesion.inicio, sesion.fin, cobertura_completa=False, eventos_corporativos=sesion.eventos_sim,
    )
    sin_senal = []
    for indice in sorted(senales):
        if indice < sesion.inicio - 1:
            continue
        for columna in senales[indice]:
            if np.isnan(matriz[indice, columna]):
                sin_senal.append({
                    "fecha_senal": str(mercado.fechas[indice]),
                    "ticker": mercado.tickers[columna],
                    "motivo": "EMA lenta sin historia suficiente (calentamiento); el peso externo queda en efectivo",
                })
    capital = configuracion.capital_inicial_usd
    fechas = sesion.mercado.fechas[sesion.inicio: sesion.fin + 1]
    # Solo se usa el CAGR del control por bloque; la referencia de la regresión no interviene aquí.
    control_metricas = {
        b: _metricas_tramo(control.patrimonio, capital, fechas, efectivo_diario, control.patrimonio, bloques[b], control)
        for b in bloques
    }
    descomposicion = [
        {"bloque": b, **_descomposicion_exposicion(resultado, control, efectivo_diario, fechas, bloques[b], control_metricas[b])}
        for b in bloques
    ]
    validaciones = [
        _ok(
            "sin_anticipacion_activa",
            f"{candidato['id']}: 0 celdas distintas al alterar datos futuros en {causalidad['cortes']} cortes",
        ),
        {
            "control": "activa_experimental",
            "estado": "advertencia",
            "detalle": (
                f"{nombre}: regla fija autorizada solo para simulación; no es ganadora ni hipótesis previa. "
                f"{len(sin_senal)} posiciones de rebalanceo sin señal válida quedaron en efectivo. "
                + str(definicion.get("resultado_anterior", "")).strip()
            ),
        },
    ]
    return {
        "candidato": candidato,
        "candidatos_sin_prueba": set(),
        "comparacion_regimen": [],
        "control": control_metricas,
        "control_exposicion": None,
        "curvas_hasta_validacion": {},
        "definicion": definicion,
        "descomposicion_exposicion": descomposicion,
        "fin_seleccion": "",
        "modo": "fijo",
        "particion": {b: (str(fechas[a]), str(fechas[z])) for b, (a, z) in bloques.items()},
        "registro": [],
        "resultado_final": resultado,
        "senal_final": matriz,
        "seleccion": {"elegido": candidato["id"], "conclusion": "Regla fija autorizada; sin selección."},
        "sin_senal": sin_senal,
        "validaciones": validaciones,
    }


def _experimento_activo_historico(sesion, parametros, senales, efectivo_diario, libre_riesgo, referencia_kn, bloques, control_completo) -> dict:
    """Protocolo pre-registrado sobre el control histórico: selección con datos truncados al fin de validación."""

    configuracion = sesion.configuracion
    definicion = experimentos.cargar_experimentos(configuracion.archivo_experimentos)
    mercado = sesion.mercado_cartera
    capital = configuracion.capital_inicial_usd
    fechas = sesion.mercado.fechas[sesion.inicio: sesion.fin + 1]
    n_activos = len(mercado.tickers)
    validaciones = []
    _, fin_validacion = bloques["validacion"]
    ultima = sesion.inicio + fin_validacion
    mercado_sel = mercado.truncar(ultima)
    eventos_sel = [e for e in sesion.eventos_sim if e["sesion"] <= ultima]
    senales_sel = {k: v for k, v in senales.items() if k < ultima}
    fechas_sel = fechas[: fin_validacion + 1]
    efectivo_sel = efectivo_diario[: fin_validacion + 1]
    libre_riesgo_sel = libre_riesgo[: fin_validacion + 1]
    referencia_sel = referencia_kn[: fin_validacion + 1]
    control_sel = simular(mercado_sel, PesosHistoricos(senales_sel, n_activos), parametros, sesion.inicio, ultima,
                          cobertura_completa=False, eventos_corporativos=eventos_sel)
    validaciones.append(_ok(
        "separacion_prueba_activa",
        f"Selección de la capa activa simulada solo hasta {fechas_sel[-1]} con datos truncados; prueba final "
        f"{fechas[bloques['prueba'][0]]} a {fechas[bloques['prueba'][1]]} solo para un candidato elegido.",
    ))
    control = {
        b: _metricas_tramo(control_sel.patrimonio, capital, fechas_sel, libre_riesgo_sel, referencia_sel, bloques[b], control_sel)
        for b in ("calibracion", "validacion")
    }
    variantes = []
    for candidato in definicion["candidatos"]:
        variantes.append((candidato["id"], candidato, False))
        if definicion.get("filtro_regimen"):
            variantes.append((candidato["id"] + "+regimen", candidato, True))
    cortes = [sesion.inicio + k * (ultima - sesion.inicio) // 4 for k in (1, 2, 3)]
    registros = []
    metricas_bloques = {}
    complejidad = {}
    resultados = {}
    definiciones = {}
    tenencia = control_sel.acciones > 0
    for identificador, candidato, con_regimen in variantes:
        matriz = experimentos.senal(mercado_sel, candidato, con_regimen, configuracion.regimenes, configuracion.base_dias_efectivo)
        causalidad = experimentos.comprobar_causalidad(mercado_sel, candidato, con_regimen, configuracion.regimenes,
                                                       configuracion.base_dias_efectivo, cortes)
        if not causalidad["aprobado"]:
            raise RuntimeError(f"{identificador}: la señal cambia al alterar el futuro; corrida detenida")
        validaciones.append(_ok("sin_anticipacion_activa", f"{identificador}: 0 celdas distintas en {causalidad['cortes']} cortes"))
        sin_senal = float(np.mean(np.isnan(matriz[sesion.inicio: ultima + 1])[tenencia])) if tenencia.any() else 0.0
        resultado = simular(mercado_sel, GestionActivaHistorica(senales_sel, matriz, f"Activa {identificador}"), parametros,
                            sesion.inicio, ultima, cobertura_completa=False, eventos_corporativos=eventos_sel)
        resultados[identificador] = resultado
        definiciones[identificador] = (candidato, con_regimen)
        complejidad[identificador] = len(candidato.get("parametros", {})) + (3 if con_regimen else 0)
        metricas_bloques[identificador] = {
            b: _metricas_tramo(resultado.patrimonio, capital, fechas_sel, libre_riesgo_sel, referencia_sel, bloques[b], resultado)
            for b in ("calibracion", "validacion")
        }
        for b, valores in metricas_bloques[identificador].items():
            registros.append({
                "candidato": identificador, "familia": candidato["familia"], "parametros": str(candidato.get("parametros", {})),
                "filtro_regimen": con_regimen, "bloque": b, "origen": candidato.get("origen", ""),
                "dias_posicion_sin_senal": sin_senal,
                **{k: valores.get(k) for k in ("cagr", "volatilidad_anual", "sharpe", "sortino", "drawdown_maximo", "rotacion_anual",
                                                "costos_anual_pct_patrimonio", "exposicion_media")},
                **_descomposicion_exposicion(resultado, control_sel, efectivo_sel, fechas_sel, bloques[b], control[b]),
            })
    seleccion = experimentos.seleccionar(metricas_bloques, control, definicion["criterio"], complejidad)
    elegido = seleccion["elegido"]
    resultado_final = None
    if elegido is not None:
        candidato, con_regimen = definiciones[elegido]
        matriz = experimentos.senal(mercado, candidato, con_regimen, configuracion.regimenes, configuracion.base_dias_efectivo)
        resultado_final = simular(mercado, GestionActivaHistorica(senales, matriz, f"Activa seleccionada ({elegido}) EXPERIMENTAL"),
                                  parametros, sesion.inicio, sesion.fin, cobertura_completa=False, eventos_corporativos=sesion.eventos_sim)
    validaciones.append(_ok("seleccion_activa", seleccion["conclusion"]))
    comparacion = []
    for candidato in definicion["candidatos"]:
        base, filtrado = candidato["id"], candidato["id"] + "+regimen"
        if filtrado not in metricas_bloques:
            continue
        for b in ("calibracion", "validacion"):
            sin, con = metricas_bloques[base][b], metricas_bloques[filtrado][b]
            comparacion.append({
                "candidato": base, "bloque": b,
                "sharpe_sin_regimen": sin.get("sharpe"), "sharpe_con_regimen": con.get("sharpe"),
                "drawdown_sin_regimen": sin.get("drawdown_maximo"), "drawdown_con_regimen": con.get("drawdown_maximo"),
                "rotacion_sin_regimen": sin.get("rotacion_anual"), "rotacion_con_regimen": con.get("rotacion_anual"),
                "costos_sin_regimen": sin.get("costos_anual_pct_patrimonio"), "costos_con_regimen": con.get("costos_anual_pct_patrimonio"),
            })
    curvas = {i: r.patrimonio for i, r in resultados.items()}
    curvas["Control sin gestión táctica (control)"] = control_sel.patrimonio
    return {
        "candidatos_sin_prueba": {f"Activa {i}" for i in resultados if i != elegido},
        "comparacion_regimen": comparacion,
        "control": control,
        "control_exposicion": None,
        "curvas_hasta_validacion": curvas,
        "definicion": definicion,
        "fin_seleccion": str(fechas_sel[-1]),
        "registro": registros,
        "resultado_final": resultado_final,
        "senal_final": None,
        "seleccion": seleccion,
        "validaciones": validaciones,
        "particion": {b: (str(fechas[a]), str(fechas[z])) for b, (a, z) in bloques.items()},
    }


def _sensibilidad_adicional(sesion, nombre: str, nombre_cartera: str | None, parametros, referencia_kn, bloques) -> list:
    """Escenario alternativo de fechas (historial con eventos) y comisión de referencia declarada; solo sensibilidad."""
    import dataclasses

    configuracion = sesion.configuracion
    escenarios = []
    cartera = sesion.cartera
    conservadores = [f for f in getattr(cartera, "base_por_fecha", {}).values() if f == "supuesto_conservador"]
    conservadores += [v for v in getattr(cartera, "ventas", ()) if v["base_fecha"] == "supuesto_conservador"]
    if conservadores:
        escenarios.append((
            "convencion_fechas",
            "alternativa: eventos con supuesto conservador ejecutados en la apertura de su fecha registrada",
            _politica_control(sesion, nombre_cartera, alternativa=True),
            parametros,
        ))
    if configuracion.comision_referencia_usd is not None:
        escenarios.append((
            "comision_por_accion_usd",
            configuracion.comision_referencia_usd,
            _politica_control(sesion, nombre_cartera),
            dataclasses.replace(parametros, comision_por_accion=configuracion.comision_referencia_usd),
        ))
    filas = []
    fechas = sesion.mercado.fechas[sesion.inicio: sesion.fin + 1]
    libre_riesgo = benchmarks.tasa_diaria(sesion.mercado, sesion.inicio, sesion.fin, configuracion.base_dias_efectivo, True)
    for parametro, valor, politica, parametros_escenario in escenarios:
        resultado = simular(
            sesion.mercado_cartera, politica, parametros_escenario, sesion.inicio, sesion.fin, cobertura_completa=False,
            eventos_corporativos=sesion.eventos_sim,
        )
        fila = _metricas_tramo(resultado.patrimonio, configuracion.capital_inicial_usd, fechas, libre_riesgo, referencia_kn,
                               bloques["completo"], resultado)
        filas.append({
            "serie": nombre,
            "parametro": parametro,
            "valor": valor,
            "bloque": "completo",
            **{k: fila.get(k) for k in ("cagr", "sharpe", "drawdown_maximo", "rotacion_anual", "costos_usd")},
        })
    return filas


def _ventas_registradas(sesion, resultado) -> list:
    """Cada venta registrada del motor dentro del periodo: ejecutada, sin posición o reemplazada; nunca omitida en silencio."""
    ventas = list(getattr(sesion.cartera, "ventas", ()))
    if not ventas:
        return []
    from pensionadas.politicas import PesosHistoricos

    ejecutadas = {}
    for operacion in resultado.operaciones:
        if operacion["lado"] == "venta" and operacion["motivo"] == PesosHistoricos.MOTIVO_VENTA:
            ejecutadas.setdefault(operacion["ticker"], []).append(operacion["fecha_ejecucion"])
    sin_posicion = {(e["ticker"], e["fecha"]) for e in resultado.eventos if e["tipo"] == "orden_sin_posicion"}
    reemplazadas = {e["ticker"] for e in resultado.eventos if e["tipo"] in ("orden_reemplazada", "orden_absorbida")}
    conteo = {"ejecutada": 0, "sin_posicion": 0, "reemplazada": 0, "sin_explicar": []}
    for venta in ventas:
        fecha = venta["fecha_ejecucion"].isoformat()
        if any(f >= fecha for f in ejecutadas.get(venta["ticker"], [])):
            conteo["ejecutada"] += 1
        elif (venta["ticker"], fecha) in sin_posicion:
            conteo["sin_posicion"] += 1
        elif venta["ticker"] in reemplazadas:
            conteo["reemplazada"] += 1
        else:
            conteo["sin_explicar"].append(f"{venta['ticker']} {fecha}")
    return [{
        "control": "ventas_registradas_motor",
        "estado": "aprobado" if not conteo["sin_explicar"] else "advertencia",
        "detalle": (
            f"{len(ventas)} ventas registradas por el motor en el periodo: {conteo['ejecutada']} ejecutadas solo sobre el "
            f"instrumento indicado (las demás posiciones no se rebalancean), {conteo['sin_posicion']} sin posición abierta "
            f"(convertida o vendida antes), {conteo['reemplazada']} reemplazadas por una instrucción posterior; sin explicar: "
            f"{conteo['sin_explicar'] or 'ninguna'}. Se reproducen eventos externos: el módulo no genera stops propios."
        ),
    }]


def _eventos_motor_usados(sesion) -> list:
    """Rebalanceos y ventas usados en la corrida con sus fechas registrada, de señal y de ejecución y su base."""
    cartera = sesion.cartera
    filas = []
    for fecha in cartera.fechas:
        filas.append({
            "tipo": "rebalanceo",
            "ticker": "",
            "fecha_registrada": str(getattr(cartera, "registrada_por_fecha", {}).get(fecha, fecha)),
            "fecha_senal": str(getattr(cartera, "senal_por_fecha", {}).get(fecha, "sesión anterior a la ejecución")),
            "fecha_rebalanceo": str(fecha),
            "base_fecha": getattr(cartera, "base_por_fecha", {}).get(fecha, "sesion_anterior_historica"),
            "en_periodo": True,
        })
    usadas = {str(f) for f in cartera.fechas}
    for fecha in getattr(sesion, "rebalanceos_en_archivo", []):
        if fecha not in usadas:
            filas.append({"tipo": "rebalanceo", "ticker": "", "fecha_registrada": "", "fecha_senal": "", "fecha_rebalanceo": fecha,
                          "base_fecha": "", "en_periodo": False})
    for venta in getattr(cartera, "ventas", ()):
        filas.append({
            "tipo": "venta registrada",
            "ticker": venta["ticker"],
            "fecha_registrada": str(venta["fecha_registrada"]),
            "fecha_senal": str(venta["fecha_senal"]),
            "fecha_rebalanceo": str(venta["fecha_ejecucion"]),
            "base_fecha": venta["base_fecha"],
            "en_periodo": True,
        })
    return sorted(filas, key=lambda f: (f["fecha_rebalanceo"], f["tipo"]))


PUNTOS_VALUACION = ("cierre_sesion_anterior", "apertura", "cierre")


def _precios_punto(mercado, fecha: datetime.date, punto: str) -> np.ndarray | None:
    """Precios ajustados (dividendos y splits) en un punto de valuación de `fecha`; None si no es sesión."""
    indice = mercado.indice(fecha, "desde")
    if indice >= mercado.fechas.size or mercado.fechas[indice] != np.datetime64(fecha, "D"):
        return None
    if punto == "cierre_sesion_anterior":
        return mercado.adj_cierre[indice - 1]
    if punto == "apertura":
        return mercado.adj_apertura[indice]
    return mercado.adj_cierre[indice]


def _derivar(previos: dict, vendidos: set, mercado, desde: datetime.date, hasta: datetime.date, punto_desde: str,
             punto_hasta: str) -> dict | None:
    """Pesos del motor llevados por precios de `desde` a `hasta`; lo vendido o ausente pasa a efectivo (sin costos)."""
    precio_desde = _precios_punto(mercado, desde, punto_desde)
    precio_hasta = _precios_punto(mercado, hasta, punto_hasta)
    if precio_desde is None or precio_hasta is None:
        return None
    valores = {"EFECTIVO": previos.get("EFECTIVO", 0.0)}
    for ticker, peso in previos.items():
        if ticker == "EFECTIVO":
            continue
        if ticker not in mercado.tickers:
            return None
        columna = mercado.tickers.index(ticker)
        a = precio_desde[columna]
        b = precio_hasta[columna]
        if not (np.isfinite(a) and np.isfinite(b)) or ticker in vendidos:
            if ticker in vendidos and np.isfinite(a) and np.isfinite(b):
                valores["EFECTIVO"] += peso * b / a
                continue
            if ticker in vendidos:
                valores["EFECTIVO"] += peso
                continue
            return None
        valores[ticker] = peso * b / a
    total = sum(valores.values())
    return {t: v / total for t, v in valores.items()}


def _contraste_motor(sesion, resultado) -> dict:
    """
    Diagnóstico independiente de la simulación: deriva de los pesos del motor entre eventos frente a sus pesos realizados,
    y deriva hasta la fotografía final. Mide qué punto de valuación encaja mejor; NO demuestra cuándo se conoció la señal.
    """
    configuracion = sesion.configuracion
    if configuracion.archivo_pesos_realizados is None:
        return {}
    from pensionadas.eventos_motor import _filas

    eventos = {}
    for fila in _filas(configuracion.archivo_cartera):
        evento = eventos.setdefault(datetime.date.fromisoformat(fila["fecha_registrada"]), {"tipo": "rebalanceo", "pesos": {}})
        evento["pesos"][fila["ticker"]] = float(fila["peso_motor"])
    for evento in eventos.values():
        evento["pesos"]["EFECTIVO"] = 1.0 - sum(evento["pesos"].values())
    for fila in _filas(configuracion.archivo_pesos_realizados):
        evento = eventos.setdefault(datetime.date.fromisoformat(fila["fecha_registrada"]), {"tipo": fila["tipo_original"], "pesos": {}})
        evento["pesos"][fila["ticker"]] = float(fila["peso_motor"])
    inicio = sesion.mercado.fechas[sesion.inicio].astype(datetime.date)
    fin = sesion.mercado.fechas[sesion.fin].astype(datetime.date)
    fechas = [f for f in sorted(eventos) if inicio <= f <= fin]
    filas = []
    for anterior, actual in zip(fechas[:-1], fechas[1:]):
        if eventos[actual]["tipo"] == "rebalanceo":
            continue
        vendidos = {t.strip() for t in eventos[actual]["tipo"].split(":", 1)[1].split(",")}
        fila = {"fecha_previa": str(anterior), "fecha_evento": str(actual), "tipo": eventos[actual]["tipo"]}
        for punto in PUNTOS_VALUACION:
            derivados = _derivar(eventos[anterior]["pesos"], vendidos, sesion.mercado, anterior, actual, punto, punto)
            if derivados is None:
                fila[f"error_max_{punto}"] = None
                continue
            observados = eventos[actual]["pesos"]
            fila[f"error_max_{punto}"] = max(abs(derivados.get(t, 0.0) - observados.get(t, 0.0)) for t in set(derivados) | set(observados))
        validos = {p: fila[f"error_max_{p}"] for p in PUNTOS_VALUACION if fila.get(f"error_max_{p}") is not None}
        fila["mejor_ajuste"] = min(validos, key=validos.get) if validos else "sin precios"
        filas.append(fila)
    salida = {"eventos": filas, "fotografia": []}
    resumen = {p: [f[f"error_max_{p}"] for f in filas if f.get(f"error_max_{p}") is not None] for p in PUNTOS_VALUACION}
    mejores = {p: sum(1 for f in filas if f["mejor_ajuste"] == p) for p in PUNTOS_VALUACION}
    validaciones = [{
        "control": "contraste_pesos_realizados_motor",
        "estado": "advertencia",
        "detalle": (
            f"Diagnóstico (no prueba de disponibilidad): {len(filas)} ventas del periodo; pesos del evento previo llevados "
            "con precios ajustados y comparados con los pesos realizados del motor. Error máximo mediano por punto de "
            "valuación: " + "; ".join(f"{p} {float(np.median(v)):.4%} (mejor en {mejores[p]})" for p, v in resumen.items() if v)
            + ". Diferencias por costos, acciones enteras, efectivo e interés del motor y precios de ejecución no publicados."
        ),
    }]
    if configuracion.archivo_fotografia is not None and fechas:
        foto = {}
        fecha_foto = None
        for fila in _filas(configuracion.archivo_fotografia):
            fecha_foto = datetime.date.fromisoformat(fila["fecha"])
            foto[fila["ticker"]] = float(fila["peso_motor"])
        ultimo = max(f for f in eventos if f <= fecha_foto)
        tickers = sorted((set(foto) | set(eventos[ultimo]["pesos"])) - {"EFECTIVO"})
        paso = sesion.mercado.indice(fecha_foto, "hasta") - sesion.inicio
        invertido_sim = {t: float(resultado.pesos[paso, resultado.tickers.index(t)]) if t in resultado.tickers else 0.0 for t in tickers}
        total_sim = sum(invertido_sim.values())
        total_foto = sum(v for t, v in foto.items() if t != "EFECTIVO")
        mejor = None
        for punto in PUNTOS_VALUACION:
            derivados = _derivar(eventos[ultimo]["pesos"], set(), sesion.mercado, ultimo, fecha_foto, punto, "cierre")
            error = None if derivados is None else max(abs(derivados.get(t, 0.0) - foto.get(t, 0.0)) for t in set(derivados) | set(foto))
            salida["fotografia"].append({"evento_previo": str(ultimo), "fecha_fotografia": str(fecha_foto),
                                         "punto_valuacion_evento_previo": punto, "error_max_deriva": error})
            if error is not None and (mejor is None or error < mejor[1]):
                mejor = (punto, error)
        relativos = [{
            "ticker": t,
            "peso_motor": foto.get(t, 0.0),
            "relativo_motor_en_invertido": foto.get(t, 0.0) / total_foto if total_foto else None,
            "peso_simulado_patrimonio": invertido_sim[t],
            "relativo_simulado_en_invertido": invertido_sim[t] / total_sim if total_sim else None,
        } for t in tickers]
        salida["fotografia_relativos"] = relativos
        diferencia = max(abs((r["relativo_motor_en_invertido"] or 0) - (r["relativo_simulado_en_invertido"] or 0)) for r in relativos)
        validaciones.append({
            "control": "contraste_fotografia_final",
            "estado": "advertencia",
            "detalle": (
                f"Fotografía del motor al {fecha_foto} ({len(foto) - 1} posiciones, efectivo del motor {foto.get('EFECTIVO', 0):.2%}): "
                f"la deriva desde el último evento ({ultimo}) la reproduce con error máximo "
                f"{mejor[1]:.4%} ({mejor[0]}) — es una fotografía a mercado, no un objetivo. "
                if mejor else f"Fotografía del motor al {fecha_foto}: sin precios para derivarla. "
            ) + (
                f"Pesos relativos dentro del bloque invertido, motor frente a simulación: diferencia máxima {diferencia:.2%} "
                f"(nuestro efectivo {1 - total_sim:.2%} frente a {foto.get('EFECTIVO', 0):.2%} del motor: política 70/30, costos, "
                "acciones enteras, intereses y canjes documentados). No se ajusta el historial para igualarla."
            ),
        })
    salida["validaciones"] = validaciones
    return salida


def _salidas(sesion, resultado) -> list:
    """Cada instrumento que sale del archivo en un rebalanceo debe tener venta ejecutada o evento corporativo previo."""
    fechas = sesion.cartera.fechas
    ventas = {(o["ticker"], o["fecha_ejecucion"]) for o in resultado.operaciones if o["lado"] == "venta"}
    convertidos = {e["ticker"] for e in resultado.eventos if e["tipo"] == "evento_corporativo"}
    esperadas = 0
    faltantes = []
    vendidas_antes = 0
    sin_posicion = 0
    mercado = sesion.mercado_cartera
    registradas = [(v["ticker"], v["fecha_ejecucion"]) for v in getattr(sesion.cartera, "ventas", ())]
    for anterior, actual in zip(fechas[:-1], fechas[1:]):
        salen = set(sesion.cartera.pesos_por_fecha[anterior]) - set(sesion.cartera.pesos_por_fecha[actual])
        for ticker in salen:
            esperadas += 1
            if (ticker, str(actual)) in ventas or ticker in convertidos:
                continue
            # Vendida antes por una venta registrada del motor entre ambos rebalanceos (ejecutada o sin posición).
            if any(t == ticker and anterior < f <= actual and (t, str(f)) in ventas for t, f in registradas):
                vendidas_antes += 1
                continue
            # Sin acciones al cierre previo a la salida: nunca se compró (peso menor que una acción entera) o ya salió.
            paso = mercado.indice(actual, "desde") - sesion.inicio - 1
            if ticker in resultado.tickers and 0 <= paso and resultado.acciones[paso, resultado.tickers.index(ticker)] <= 0:
                sin_posicion += 1
                continue
            faltantes.append(f"{ticker} {actual}")
    recibidas = {e["ticker_recibido"] for e in resultado.eventos if e["tipo"] == "evento_corporativo" and e["ticker_recibido"]}
    return [{
        "control": "salidas_de_cartera",
        "estado": "aprobado" if not faltantes else "advertencia",
        "detalle": f"{esperadas} salidas por cambio de pesos: {esperadas - len(faltantes) - vendidas_antes} con venta ejecutada en la apertura del "
                   f"rebalanceo o convertidas antes por evento corporativo; {vendidas_antes} vendidas antes por una venta registrada del motor; "
                   f"{sin_posicion} sin acciones que vender (peso menor que una acción entera o salida previa); "
                   f"sin ejecución: {faltantes or 'ninguna'}. Acciones recibidas por canje: "
                   f"{', '.join(sorted(recibidas)) or 'ninguna'}.",
    }]


def _fidelidad(sesion, resultado) -> list:
    """Compara pesos realizados tras cada rebalanceo con los objetivos del archivo × 0.70."""
    mercado = sesion.mercado_cartera
    desviaciones = []
    for fecha in sesion.cartera.fechas:
        paso = mercado.indice(fecha, "desde") - sesion.inicio
        objetivo = np.zeros(len(mercado.tickers))
        for ticker, peso in sesion.cartera.pesos_por_fecha[fecha].items():
            objetivo[mercado.tickers.index(ticker)] = peso
        # Pesos al cierre del día de ejecución; incluyen el movimiento de precios de esa sesión.
        desviaciones.append(float(np.max(np.abs(resultado.pesos[paso] - objetivo))))
    fuera = [p for p in desviaciones if p > 0.005]
    return [{
        "control": "fidelidad_rebalanceos",
        "estado": "aprobado" if not fuera else "advertencia",
        "detalle": (
            f"{len(desviaciones)} rebalanceos: desviación máx. |peso realizado al cierre − objetivo| = {max(desviaciones):.4f}; "
            f"mediana {float(np.median(desviaciones)):.4f}; {len(fuera)} con desviación > 0.5 pp (incluye el movimiento "
            "del precio entre la apertura de ejecución y el cierre)"
        ),
    }]


def _regimenes_historico(sesion, reproduccion) -> dict:
    """Regímenes de las tenencias del último rebalanceo; voto de cartera con pesos vigentes.

    KN Core no tiene máximo ni mínimo publicados: su ADX no es calculable y no se muestra.
    """
    parametros = sesion.configuracion.regimenes
    mercado = sesion.mercado
    tramo = slice(sesion.inicio, sesion.fin + 1)
    fechas = mercado.fechas[tramo]
    causal_total = indicadores.aplicar_por_activo(
        lambda a, b, c, d: regimenes.regimen_causal(a, b, c, d, parametros),
        mercado.alto, mercado.bajo, mercado.cierre_split, mercado.adj_cierre,
    )
    retro_total = indicadores.aplicar_por_activo(lambda x: regimenes.regimen_retrospectivo(x, parametros), mercado.adj_cierre)
    ultimos = sorted(sesion.cartera.pesos_por_fecha[sesion.cartera.fechas[-1]])
    mostrar = list(ultimos)
    series = {}
    for ticker in mostrar:
        columna = mercado.tickers.index(ticker)
        causal = causal_total[tramo, columna]
        retro = retro_total[tramo, columna]
        series[ticker] = {
            "causal": causal,
            "retrospectivo": retro,
            "precio": mercado.adj_cierre[tramo, columna],
            "estadisticas": regimenes.estadisticas(fechas, causal, retro),
            "es_cartera": ticker in ultimos,
        }
    columnas = [mercado.tickers.index(t) for t in sesion.mercado_cartera.tickers]
    agregado = regimenes.agregar(causal_total[tramo][:, columnas], _pesos_vigentes(sesion))
    retro_curva = regimenes.regimen_retrospectivo(reproduccion.patrimonio, parametros)
    return {
        "fechas": fechas,
        "parametros": parametros,
        "series": series,
        "cartera_agregado_causal": agregado,
        "cartera_curva_pasiva_retrospectiva": retro_curva,
        "curva_pasiva": reproduccion.patrimonio,
        "estadisticas_cartera": regimenes.estadisticas(fechas, agregado, retro_curva),
        "nota": "Series individuales: tenencias del último rebalanceo (KN Core sin máximo/mínimo: ADX no calculable). Voto de cartera con los pesos vigentes de cada rebalanceo.",
    }
