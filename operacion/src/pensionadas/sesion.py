"""
Infraestructura común de una corrida (compartida por `corrida` e `historico`).

Sesión preparada, validaciones, mercado configurado, métricas por tramo y sensibilidad. Se separó de `corrida.py`
sin cambiar código para romper el ciclo de importación corrida↔historico (docs/AUDITORIA_ARQUITECTURA.md, P4).
"""

from __future__ import annotations

import dataclasses
import datetime
import importlib.metadata
import pathlib
import subprocess

import numpy as np

from pensionadas import benchmarks, metricas
from pensionadas.benchmarks import NOMBRE_KN
from pensionadas.cartera import Cartera
from pensionadas.config import Configuracion
from pensionadas.datos import Mercado, cargar_escisiones, cargar_mercado
from pensionadas.motor import CorridaBloqueada, ParametrosMotor, Resultado, simular

__all__ = [
    "SesionCorrida",
    "agregar_opcional",
    "cargar_mercado_configurado",
    "referencias_benchmark",
    "validar_benchmark_y_calidad",
]

CALENTAMIENTO_DIAS = 800

@dataclasses.dataclass
class SesionCorrida:
    """Estado preparado y validado antes de simular."""

    cartera: Cartera
    columna_opcional: int | None
    configuracion: Configuracion
    fin: int
    inicio: int
    mercado: Mercado
    mercado_cartera: Mercado
    registro: dict
    validaciones: list

def _ok(control: str, detalle: str) -> dict:
    """Registro de validación aprobada."""
    return {"control": control, "estado": "aprobado", "detalle": detalle}

def _aviso(control: str, detalle: str) -> dict:
    """Registro de validación con advertencia."""
    return {"control": control, "estado": "advertencia", "detalle": detalle}

def _columna(mercado: Mercado, ticker: str | None) -> int | None:
    """Columna del ticker opcional en el mercado, o None si no se cargó."""
    if ticker is None or ticker not in mercado.tickers:
        return None
    return mercado.tickers.index(ticker)

def agregar_opcional(configuracion: Configuracion, tickers: list, validaciones: list) -> list:
    """Añade el benchmark opcional (p. ej. SPY) si existe su serie; su ausencia solo omite esa comparación."""
    opcional = configuracion.benchmark_opcional
    if not opcional or opcional in tickers:
        return tickers
    from pensionadas.datos import ruta_serie

    if ruta_serie(pathlib.Path(configuracion.datos["directorio_series"]), opcional) is None:
        validaciones.append(_aviso(
            "benchmark_opcional",
            f"{opcional}: sin serie local en la versión de datos vigente; la comparación opcional se omite "
            "(el benchmark principal es KN US Equity Core).",
        ))
        return tickers
    return [*tickers, opcional]

def cargar_mercado_configurado(configuracion: Configuracion, tickers: list, desde: datetime.date) -> Mercado:
    """Carga el mercado con las rutas de rol explícito de la configuración."""
    datos = configuracion.datos
    mercado = cargar_mercado(
        datos["directorio_series"],
        tickers,
        desde,
        configuracion.fin,
        ruta_calendario=datos["calendario"],
        ruta_efectivo=datos["archivo_efectivo"],
        ruta_benchmark=datos["archivo_benchmark"],
        escisiones=cargar_escisiones(datos.get("archivo_escisiones")),
    )
    revisadas = _cargar_revisadas(datos.get("archivo_discrepancias_revisadas"))
    mercado.calidad.extend(_distribuciones_grandes(mercado, datos.get("archivo_eventos_confirmados")))
    if datos.get("archivo_dividendos_oficiales"):
        # Importes oficiales leídos en un documento: sustituyen al valor inferido en la misma fecha ex (dato de entrada,
        # no regla de la estrategia). Una fecha sin abono inferido o fuera de las series se rechaza.
        import csv

        lineas = [
            linea for linea in pathlib.Path(datos["archivo_dividendos_oficiales"]).read_text(encoding="utf-8").splitlines()
            if linea.strip() and not linea.startswith("#")
        ]
        fechas = [str(f) for f in mercado.fechas]
        for fila in csv.DictReader(lineas):
            if fila["ticker"] not in mercado.tickers or fila["fecha"] not in fechas:
                continue
            columna = mercado.tickers.index(fila["ticker"])
            sesion = fechas.index(fila["fecha"])
            if not mercado.dividendo[sesion, columna] > 0:
                mensaje = f"{fila['ticker']} {fila['fecha']}: importe oficial sin abono inferido en esa fecha ex"
                raise ValueError(mensaje)
            mercado.dividendo[sesion, columna] = float(fila["usd_por_accion"])
    for hallazgo in mercado.calidad:
        clave = (hallazgo["ticker"], hallazgo["fecha"])
        if clave in revisadas:
            hallazgo["revisada"] = revisadas[clave]
    return mercado

UMBRAL_DISTRIBUCION_GRANDE = 0.05

def _distribuciones_grandes(mercado: Mercado, ruta_confirmados: pathlib.Path | None) -> list:
    """
    Distribuciones inferidas del adjusted_close de un CSV mayores que el 5% del cierre previo.

    No se tratan automáticamente como efectivo: si el evento no figura con su tratamiento en el archivo de eventos
    confirmados, el hallazgo queda sin revisar y bloquea la corrida cuando cae dentro de una tenencia.
    """
    import csv

    declarados = {}
    if ruta_confirmados is not None:
        lineas = [
            linea for linea in pathlib.Path(ruta_confirmados).read_text(encoding="utf-8").splitlines()
            if linea.strip() and not linea.startswith("#")
        ]
        declarados = {(f["ticker"], f["fecha"]): f for f in csv.DictReader(lineas) if f.get("tratamiento")}
    hallazgos = []
    for columna, ticker in enumerate(mercado.tickers):
        if f"{ticker}.csv" not in mercado.rutas:
            continue
        dividendo = np.nan_to_num(mercado.dividendo[1:, columna])
        previo = mercado.cierre[:-1, columna]
        proporcion = np.divide(dividendo, previo, out=np.zeros_like(dividendo), where=previo > 0)
        for indice in np.where(proporcion > UMBRAL_DISTRIBUCION_GRANDE)[0]:
            fecha = str(mercado.fechas[indice + 1])
            declarado = declarados.get((ticker, fecha))
            hallazgo = {
                "ticker": ticker,
                "fecha": fecha,
                "tipo": "distribucion_inferida_grande",
                "detalle": f"{proporcion[indice]:.2%} del cierre previo inferido del adjusted_close; tratamiento no declarado",
            }
            if declarado:
                hallazgo["revisada"] = f"{declarado['tipo']}: {declarado['tratamiento']}"
            hallazgos.append(hallazgo)

    return hallazgos

def _cargar_revisadas(ruta: pathlib.Path | None) -> dict:
    """Discrepancias revisadas {(ticker, fecha): motivo y fuente} (CSV con comentarios #)."""
    if ruta is None:
        return {}
    import csv

    lineas = [l for l in pathlib.Path(ruta).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    salida = {}
    for fila in csv.DictReader(lineas):
        if not fila.get("motivo") or not fila.get("fuente"):
            mensaje = f"{pathlib.Path(ruta).name}: {fila.get('ticker')} {fila.get('fecha')} sin motivo o fuente"
            raise ValueError(mensaje)
        salida[(fila["ticker"].strip().upper(), fila["fecha"].strip())] = f"{fila['motivo']} ({fila['fuente']})"
    return salida

def validar_benchmark_y_calidad(mercado: Mercado, inicio: int, fin: int, ventanas: dict | None) -> list:
    """KN debe cubrir cada sesión del periodo (y la previa); calidad de precios dentro de las tenencias.

    ventanas: {ticker: [(desde, hasta)]} de tenencia; None = todo el periodo para cada instrumento cargado.
    Una discrepancia de rendimiento total o de split dentro de una tenencia detiene la corrida.
    """
    salida = []
    kn = mercado.control[inicio - 1: fin + 1]
    if np.isnan(kn).any():
        primera = mercado.fechas[inicio - 1 + int(np.argmax(np.isnan(kn)))]
        mensaje = f"KN US Equity Core no tiene dato publicado para la sesión {primera}: benchmark principal incompleto"
        raise CorridaBloqueada(mensaje)
    salida.append(_ok(
        "benchmark_kn",
        f"KN US Equity Core (serie publicada de rendimientos) cubre las {fin - inicio + 2} sesiones del calendario NYSE "
        f"de {mercado.fechas[inicio - 1]} a {mercado.fechas[fin]}.",
    ))
    desde = mercado.fechas[inicio].astype(datetime.date)
    hasta = mercado.fechas[fin].astype(datetime.date)
    bloqueos = []
    for hallazgo in mercado.calidad:
        fecha = datetime.date.fromisoformat(hallazgo["fecha"])
        if ventanas is None:
            dentro = desde < fecha <= hasta
        else:
            dentro = any(a < fecha <= b for a, b in ventanas.get(hallazgo["ticker"], []))
        if dentro and not hallazgo.get("revisada"):
            bloqueos.append(f"{hallazgo['ticker']} {hallazgo['fecha']}: {hallazgo['tipo']} ({hallazgo['detalle']})")
    if bloqueos:
        separador = "\n  - "
        mensaje = (
            "Discrepancias de precios dentro de tenencias sin tratamiento documentado (escisión, split o error del "
            "proveedor); no se inventa un valor:" + separador + separador.join(bloqueos)
        )
        raise CorridaBloqueada(mensaje)
    salida.append(_ok(
        "calidad_precios",
        "Rendimiento total propio (m_close + splits + dividendos + escisiones documentadas) frente a closeadj de "
        f"Sharadar o adjusted_close del CSV: sin diferencias > 0.5% ni splits inconsistentes dentro de las tenencias salvo "
        f"{sum(1 for h in mercado.calidad if h.get('revisada') and h['tipo'] != 'distribucion_inferida_grande')} discrepancias "
        "revisadas con motivo y fuente (archivo_discrepancias_revisadas) y "
        f"{sum(1 for h in mercado.calidad if h.get('revisada') and h['tipo'] == 'distribucion_inferida_grande')} distribuciones "
        "inferidas > 5% declaradas con su tratamiento (archivo_eventos_confirmados); el resto de los hallazgos está fuera de tenencia.",
    ))
    return salida

def referencias_benchmark(sesion: SesionCorrida, capital: float, marca_mes: np.ndarray, efectivo_diario: np.ndarray) -> dict:
    """Referencias teóricas sin costos: KN 100% (principal), KN/efectivo 70/30 y SPY opcional."""
    configuracion = sesion.configuracion
    inicio = sesion.inicio
    fin = sesion.fin
    mezcla = f"KN/efectivo {configuracion.suma_objetivo:.0%}/{configuracion.efectivo_objetivo:.0%} (teórico)"
    referencias = {
        NOMBRE_KN: benchmarks.control_kn(sesion.mercado, inicio, fin, capital),
        mezcla: benchmarks.mezcla_serie(
            sesion.mercado.control, inicio, fin, capital, configuracion.efectivo_objetivo, marca_mes, efectivo_diario
        ),
    }
    if sesion.columna_opcional is not None:
        nombre = f"{configuracion.benchmark_opcional} 100% con dividendos (teórico, comparación opcional)"
        referencias[nombre] = benchmarks.spy_retorno_total(sesion.mercado, sesion.columna_opcional, inicio, fin, capital)
    return referencias

def _parametros(configuracion: Configuracion, spread: float | None = None, efectivo: str | None = None, retraso: int | None = None) -> ParametrosMotor:
    """Parámetros del motor con sobrescrituras para sensibilidad."""
    return ParametrosMotor(
        base_dias=configuracion.base_dias_efectivo,
        capital=configuracion.capital_inicial_usd,
        comision_minima=configuracion.costos.comision_minima_usd,
        comision_por_accion=configuracion.costos.comision_por_accion_usd,
        fracciones=configuracion.ejecucion.fracciones,
        max_sin_cotizacion=configuracion.ejecucion.max_sesiones_sin_cotizacion,
        participacion_maxima=configuracion.ejecucion.participacion_maxima,
        ventana_volumen=configuracion.ejecucion.ventana_volumen_sesiones,
        remunerar_efectivo=(efectivo or configuracion.remuneracion_efectivo) == "dff",
        retraso=retraso or configuracion.ejecucion.retraso_sesiones,
        spread_bps=configuracion.costos.spread_bps_por_lado if spread is None else spread,
        tolerancia_peso=configuracion.ejecucion.tolerancia_peso,
    )

def _bloques(sesion: SesionCorrida) -> dict:
    """Índices relativos (desde el inicio de la corrida) de cada bloque de la partición."""
    salida = {}
    for nombre, (desde, hasta) in sesion.configuracion.particion.items():
        a = sesion.mercado.indice(desde, "desde") - sesion.inicio
        b = sesion.mercado.indice(hasta, "hasta") - sesion.inicio
        salida[nombre] = (a, b)
    salida["completo"] = (0, sesion.fin - sesion.inicio)
    return salida

def _metricas_tramo(valores: np.ndarray, capital: float, fechas: np.ndarray, efectivo: np.ndarray, referencia: np.ndarray, tramo: tuple, resultado: Resultado | None = None) -> dict:
    """Métricas de un tramo con base en el valor de la sesión previa."""
    a, b = tramo
    base = capital if a == 0 else valores[a - 1]
    base_ref = capital if a == 0 else referencia[a - 1]
    referencia_reescalada = referencia[a: b + 1] * base / base_ref
    argumentos = {}
    if resultado is not None:
        argumentos = {
            "compras": resultado.compras[a: b + 1],
            "costos": resultado.costos[a: b + 1],
            "exposicion": resultado.exposicion[a: b + 1],
            "ventas": resultado.ventas[a: b + 1],
        }
    return metricas.calcular(
        valores[a: b + 1], base, fechas[a: b + 1], efectivo[a: b + 1], referencia_reescalada, **argumentos
    )

def _descomposicion_exposicion(activa: Resultado, pasiva: Resultado, efectivo: np.ndarray, fechas: np.ndarray, tramo: tuple, control: dict) -> dict:
    """Separa la diferencia de CAGR frente al pasivo en efecto de exposición y de sincronización.

    El comparador de exposición equivalente es teórico: efectivo + k x (exceso diario del pasivo
    rebalanceado), con k = exposición media activa / exposición media pasiva en el bloque
    (rebalanceo diario implícito, sin costos adicionales). Base: Velu et al. (2020, PDF p. 180-181),
    que ajustan las reglas de entrada y salida por la fracción del tiempo fuera del mercado.
    """
    a, b = tramo
    k = float(np.mean(activa.exposicion[a: b + 1]) / np.mean(pasiva.exposicion[a: b + 1]))
    rend_pasivo = pasiva.rendimientos[a: b + 1]
    equivalente = np.cumprod(1 + efectivo[a: b + 1] + k * (rend_pasivo - efectivo[a: b + 1]))
    anios = ((fechas[b] - fechas[a]).astype(int) + 1) / 365.25
    cagr_equivalente = equivalente[-1] ** (1 / anios) - 1
    base = activa.patrimonio_inicial if a == 0 else activa.patrimonio[a - 1]
    cagr_activa = (activa.patrimonio[b] / base) ** (1 / anios) - 1
    return {
        "escala_exposicion_k": k,
        "cagr_exposicion_equivalente": cagr_equivalente,
        "efecto_exposicion_cagr": cagr_equivalente - control.get("cagr", np.nan),
        "efecto_sincronizacion_cagr": cagr_activa - cagr_equivalente,
    }

SENSIBILIDAD_BASE = {"spread_bps": [0, 5, 10, 25], "efectivo": ["dff", "cero"], "retraso_sesiones": [1, 2]}

def _sensibilidad_politicas(sesion, politicas: dict, grid: dict | None, referencia_kn, bloques, cobertura_completa: bool = True,
                            eventos_corporativos: list | None = None) -> list:
    """Corre cada política con cada escenario de costos, remuneración del efectivo y retraso (periodo completo)."""
    configuracion = sesion.configuracion
    definicion = grid or SENSIBILIDAD_BASE
    capital = configuracion.capital_inicial_usd
    fechas = sesion.mercado.fechas[sesion.inicio: sesion.fin + 1]
    escenarios = [("spread_bps", s, None, None) for s in definicion["spread_bps"]]
    escenarios += [("efectivo", None, e, None) for e in definicion["efectivo"]]
    escenarios += [("retraso_sesiones", None, None, r) for r in definicion["retraso_sesiones"]]
    filas = []
    for nombre, politica in politicas.items():
        for parametro, spread, efectivo, retraso in escenarios:
            valor = {"spread_bps": spread, "efectivo": efectivo, "retraso_sesiones": retraso}[parametro]
            resultado = simular(
                sesion.mercado_cartera, politica, _parametros(configuracion, spread, efectivo, retraso),
                sesion.inicio, sesion.fin, cobertura_completa=cobertura_completa, eventos_corporativos=eventos_corporativos,
            )
            efectivo_diario = benchmarks.tasa_diaria(
                sesion.mercado, sesion.inicio, sesion.fin, configuracion.base_dias_efectivo,
                True,  # tasa libre de riesgo: DFF en todos los escenarios, incluido efectivo sin remunerar
            )
            fila = _metricas_tramo(resultado.patrimonio, capital, fechas, efectivo_diario, referencia_kn, bloques["completo"], resultado)
            filas.append({
                "serie": nombre,
                "parametro": parametro,
                "valor": valor,
                "bloque": "completo",
                **{k: fila.get(k) for k in ("cagr", "sharpe", "drawdown_maximo", "rotacion_anual", "costos_usd")},
            })
    return filas

def _entorno(configuracion: Configuracion) -> dict:
    """Versión de código, estado de Git y dependencias."""
    def git(*argumentos: str) -> str:
        """Ejecuta git de solo lectura en la raíz."""
        try:
            return subprocess.run(
                ["git", *argumentos], cwd=configuracion.raiz, capture_output=True, text=True, timeout=20
            ).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return "no disponible"

    paquetes = {}
    for nombre in ("numpy", "plotly", "polars", "pyyaml", "pensionadas"):
        try:
            paquetes[nombre] = importlib.metadata.version(nombre)
        except importlib.metadata.PackageNotFoundError:
            paquetes[nombre] = "no instalado"
    return {
        "commit": git("rev-parse", "HEAD"),
        "rama": git("rev-parse", "--abbrev-ref", "HEAD"),
        "cambios_sin_commit": git("status", "--porcelain"),
        "paquetes": paquetes,
        "fecha_corrida": datetime.datetime.now().isoformat(timespec="seconds"),
    }
