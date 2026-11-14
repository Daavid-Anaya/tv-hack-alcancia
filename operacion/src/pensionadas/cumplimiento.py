"""Matriz de cumplimiento del reto WealthTech (ámbito operativo) y auditoría de concentración.

Fuente de los requisitos: `reto_wealthtech.yaml` (junto a este módulo) (resumen de la presentación, ver docs/RETO_WEALTHTECH.md).
Estados: "cumple verificado", "parcial", "no cumple", "no verificado", "no aplica" (con `responsabilidad_externa`
cuando el requisito corresponde a la empresa, el pitch, el cliente o la regulación). Cada estado se deriva de
evidencia de la corrida (validaciones, métricas, auditoría de concentración) o se declara como brecha. La matriz
NO es una calificación del jurado ni certifica el reto completo; pruebas aprobadas no implican rentabilidad.

Límite de 20% por acción (regla oficial del reto, p. 5): interpretación operativa del proyecto = peso sobre el
patrimonio total, por sesión al cierre, incluidas deriva y acciones recibidas por canje; los ETF no se cuentan
(la diapositiva habla de acción individual). El control reproduce los pesos externos sin ventas correctivas:
un exceso se registra como incumplimiento; no se finge una venta instantánea.
"""

from __future__ import annotations

import pathlib

import numpy as np
import yaml

from pensionadas import productos
from pensionadas.benchmarks import NOMBRE_KN

__all__ = [
    "ESTADOS",
    "LIMITE_ACCION",
    "RUTA_REQUISITOS",
    "auditar_concentracion",
    "matriz",
]

RUTA_REQUISITOS = pathlib.Path(__file__).with_name("reto_wealthtech.yaml")
ESTADOS = ("cumple verificado", "parcial", "no cumple", "no verificado", "no aplica")
LIMITE_ACCION = 0.20
NO_DECLARADO = "No declarado en la configuración del producto."


def auditar_concentracion(resultado, fechas: np.ndarray, tipos: dict, objetivos_max: float | None = None) -> dict:
    """Concentración realizada por sesión de una cartera simulada.

    resultado.pesos: matriz (sesiones x activos) de pesos sobre el patrimonio al cierre.
    tipos: {ticker: "US Equity" | "ETF"}; solo las acciones cuentan para el límite de 20%.
    """
    pesos = np.nan_to_num(resultado.pesos)
    acciones = np.array([tipos.get(t, "US Equity") != "ETF" for t in resultado.tickers])
    pesos_acciones = np.where(acciones[None, :], pesos, 0.0)
    maximo_diario = pesos_acciones.max(axis=1)
    columna_maxima = pesos_acciones.argmax(axis=1)
    excesos = np.where(maximo_diario > LIMITE_ACCION + 1e-12)[0]
    invertido = pesos.sum(axis=1)
    relativos = np.divide(pesos, invertido[:, None], out=np.zeros_like(pesos), where=invertido[:, None] > 0)
    hhi = (relativos ** 2).sum(axis=1)
    top5 = -np.sort(-pesos, axis=1)[:, :5].sum(axis=1)
    pico = int(np.argmax(maximo_diario))
    columna_etf = int(np.argmax(pesos.max(axis=0))) if pesos.size else 0
    fila_etf = int(np.argmax(pesos[:, columna_etf])) if pesos.size else 0
    return {
        "acciones_en_cartera": int(acciones.sum()),
        "peso_instrumento_maximo": float(pesos.max()) if pesos.size else 0.0,
        "ticker_instrumento_maximo": resultado.tickers[columna_etf] if resultado.tickers else None,
        "fecha_instrumento_maximo": str(fechas[fila_etf]) if pesos.size else None,
        "sesiones_instrumento_sobre_limite": int((pesos.max(axis=1) > LIMITE_ACCION + 1e-12).sum()) if pesos.size else 0,
        "cartera": resultado.nombre,
        "limite": LIMITE_ACCION,
        "peso_objetivo_maximo": objetivos_max,
        "peso_realizado_maximo": float(maximo_diario.max()),
        "fecha_peso_maximo": str(fechas[pico]),
        "ticker_peso_maximo": resultado.tickers[int(columna_maxima[pico])],
        "sesiones": int(maximo_diario.size),
        "sesiones_con_exceso": int(excesos.size),
        "excesos": [
            {"fecha": str(fechas[i]), "ticker": resultado.tickers[int(columna_maxima[i])], "peso": float(maximo_diario[i])}
            for i in excesos[:500]
        ],
        "top5_maximo": float(top5.max()),
        "top5_medio": float(top5.mean()),
        "hhi_invertido_medio": float(hhi.mean()),
        "hhi_invertido_maximo": float(hhi.max()),
        "posiciones_medias": float((pesos > 0).sum(axis=1).mean()),
        "serie_maximo_diario": maximo_diario,
    }


def _validacion(salida: dict, control: str) -> dict | None:
    """Primera validación con ese nombre de control."""
    return next((v for v in salida["validaciones"] if v["control"] == control), None)


def _completo(salida: dict, serie: str) -> dict:
    """Métricas del bloque completo de una serie."""
    return next((m for m in salida["metricas"] if m["serie"] == serie and m["bloque"] == "completo"), {})


def matriz(salida: dict, configuracion, concentracion: list, ruta_requisitos: pathlib.Path) -> list:
    """Filas de la matriz R01-R13 con estado, evidencia, limitación y siguiente acción."""
    requisitos = yaml.safe_load(pathlib.Path(ruta_requisitos).read_text(encoding="utf-8"))["requisitos"]
    filas = []
    kn = _validacion(salida, "benchmark_kn")
    control_nombre = salida.get("por_accion", {}).get("principal", "")
    control = _completo(salida, control_nombre)
    kn_m = _completo(salida, NOMBRE_KN)
    activa = salida.get("experimento", {}).get("resultado_final")
    activa_m = _completo(salida, activa.nombre) if activa is not None else {}
    regresion = {f["serie"]: f for f in salida.get("alpha_beta", [])}
    pendientes = sorted({c["ticker"] for c in salida.get("historico", {}).get("casos", []) if c["estado"] == "pendiente"})

    def fila_declarada(identificador: str) -> None:
        """Fila cuyo texto declara el producto (`matriz`/`cumplimiento` en su configuración); neutra si no lo declara."""
        fila(identificador, "no verificado", NO_DECLARADO, "Sin texto declarado para este producto.",
             "Declarar el requisito en la configuración del producto (docs/ALTA_PRODUCTO.md).")

    def fila(identificador: str, estado: str, evidencia: str, limitacion: str, siguiente: str) -> None:
        """Agrega una fila con el texto fuente del requisito."""
        requisito = requisitos[identificador]
        filas.append({
            "id": identificador,
            "requisito": requisito["requisito"],
            "pagina": requisito["pagina"],
            "origen": requisito["origen"],
            "estado": estado,
            "evidencia": evidencia,
            "limitacion": limitacion,
            "siguiente_accion": siguiente,
            "responsabilidad_externa": identificador == "R13",
        })

    fila(
        "R01", "cumple verificado" if kn and kn["estado"] == "aprobado" else "no cumple",
        (kn["detalle"] if kn else "sin validación benchmark_kn") + " Archivo y SHA-256 en el manifiesto.",
        "Índice teórico sin costos ni apertura propia; tratamiento de dividendos inferido por reconstrucción "
        "(TE frente a la serie publicada en la validación kn_core_verificado), no declarado por el proveedor localmente.",
        "Confirmar con KaxaNuk la convención de retorno total del archivo publicado.",
    )
    fila_declarada("R02")
    fila_declarada("R03")
    exceso = [c for c in concentracion if c["sesiones_con_exceso"]]
    estado_r04 = "no cumple" if exceso else "cumple verificado"
    texto_r04 = "; ".join(
        f"{c['cartera']}: sin acciones individuales (solo ETF); ETF de mayor peso {c['peso_instrumento_maximo']:.2%} "
        f"({c['ticker_instrumento_maximo']}, {c['fecha_instrumento_maximo']}); {c['sesiones_instrumento_sobre_limite']} sesiones "
        "con un ETF > 20% (informativo: el límite es por acción)"
        if not c.get("acciones_en_cartera", 1) else
        f"{c['cartera']}: objetivo máx. {c['peso_objetivo_maximo']:.2%}, realizado máx. {c['peso_realizado_maximo']:.2%} "
        f"({c['ticker_peso_maximo']}, {c['fecha_peso_maximo']}), {c['sesiones_con_exceso']} sesiones > 20%"
        if c["peso_objetivo_maximo"] is not None else
        f"{c['cartera']}: realizado máx. {c['peso_realizado_maximo']:.2%}, {c['sesiones_con_exceso']} sesiones > 20%"
        for c in concentracion
    )
    fila(
        "R04", estado_r04, texto_r04 + ". Auditoría por sesión al cierre, sobre patrimonio total, con deriva y canjes.",
        "Interpretación operativa propia (la diapositiva no fija frecuencia ni tratamiento de excesos). Solo cubre el "
        "tramo simulado. El control no vende por este límite; un exceso se registraría como incumplimiento.",
        "Si aparece un exceso: variante separada y etiquetada que corrige en la siguiente ventana ejecutable.",
    )
    fila(
        "R05", "parcial",
        f"Spread {configuracion.costos.spread_bps_por_lado} pb por lado sobre cada orden; comisión "
        f"{configuracion.costos.comision_por_accion_usd} USD por acción ({'confirmada' if configuracion.costos.comision_confirmada else 'no confirmada'}); "
        f"costos del control {control.get('costos_usd', float('nan')):,.0f} USD; sensibilidad 0-25 pb; conciliación exacta.",
        "Tarifa de comisión no confirmada; spread supuesto, no medido; participación en volumen no verificada ("
        + texto_producto(configuracion.producto, "volumen", "base del volumen no declarada", configuracion.archivo_cartera) + ").",
        "Confirmar tarifas del intermediario y medir spreads.",
    )
    fila(
        "R06", "cumple verificado",
        "Volatilidad, drawdown máximo y duración, efectivo mínimo/medio/máximo, concentración (peso máximo, top 5, HHI) "
        "y límite de 20% calculados y visibles por corrida.",
        "Clasificación sectorial histórica no verificada (sector actual); no hay límite sectorial oficial.",
        "Ninguna en el ámbito operativo.",
    )
    fila_declarada("R07")
    fila_declarada("R08")
    fila(
        "R09", "parcial",
        "CLI `pensionadas validar|correr|auditar|calendario|flujo`, función `pensionadas.api.correr`, lockfile uv, "
        "versión de código y dependencias en el manifiesto; sin IA, agentes ni claves de modelos en la ejecución.",
        "Las pruebas se ejecutan aparte (`uv run python -m pytest`, desde operacion/); su resultado no forma parte de esta corrida.",
        "Registrar la corrida de pruebas junto a cada entrega (docs/RESULTADOS_VERIFICACION.md).",
    )
    fila_declarada("R10")
    fila_declarada("R11")
    alpha = regresion.get(control_nombre, {})
    exceso_control = control.get("cagr", np.nan) - kn_m.get("cagr", np.nan)
    exceso_activa = activa_m.get("cagr", np.nan) - kn_m.get("cagr", np.nan) if activa_m else np.nan
    texto_alpha = (
        f"alpha anual {alpha['alpha_anual']:.2%} [IC 95% {alpha['alpha_anual_ic95_inf']:.2%}, {alpha['alpha_anual_ic95_sup']:.2%}]"
        if "alpha_anual" in alpha else "alpha no disponible"
    )
    supera = np.isfinite(exceso_control) and exceso_control > 0 and alpha.get("alpha_anual_ic95_inf", -1) > 0
    fila(
        "R12", "cumple verificado" if supera else "no cumple",
        f"CAGR neto del control menos KN: {exceso_control:+.2%} anual; "
        + (f"activa EXPERIMENTAL menos KN: {exceso_activa:+.2%}; " if activa_m else "sin cartera activa; ")
        + f"control frente a KN: {texto_alpha}.",
        "Exceso de CAGR no es alpha; el control mantiene 30% de efectivo (beta < 1) frente a un índice 100% invertido.",
        "Reportar el resultado negativo; no ajustar el método para que parezca superior.",
    )
    fila(
        "R13", "no aplica",
        "El módulo operativo no produce pitch, modelo de negocio, idoneidad ni encuadre regulatorio.",
        "Un backtest no demuestra cumplimiento legal ni idoneidad para pensionados.",
        "A cargo del equipo de negocio.",
    )
    _aplicar_configuracion_producto(filas, configuracion.producto, {"pendientes": ", ".join(pendientes) or "ninguno"},
                                    configuracion.archivo_cartera)
    for registro in filas:
        if registro["estado"] not in ESTADOS:
            mensaje = f"Estado inválido en {registro['id']}: {registro['estado']}"
            raise ValueError(mensaje)
    return filas


def _aplicar_configuracion_producto(filas: list, product_id: str, contexto: dict, archivo_cartera: object = None) -> None:
    """
    Filas cuyo texto declara la configuración explícita del producto (productos.configuracion_producto).

    Al correr se aplican `matriz` (solo al correr) y luego `cumplimiento` (también al regenerar el contrato).
    """
    configuracion = productos.formatear(productos.configuracion_producto(product_id, archivo_cartera=archivo_cartera), contexto)
    declaradas = {**(configuracion.get("matriz") or {}), **(configuracion.get("cumplimiento") or {})}
    for registro in filas:
        for clave in ("evidencia", "limitacion", "siguiente_accion"):
            for viejo, nuevo in (configuracion.get("reemplazos_texto") or {}).items():
                registro[clave] = registro[clave].replace(viejo, nuevo)
        if registro["id"] in declaradas:
            registro.update({k: " ".join(str(v).split()) for k, v in declaradas[registro["id"]].items()})


def texto_producto(product_id: str, clave: str, predeterminado: str, archivo_cartera: object = None) -> str:
    """Línea `resumen_corrida.<clave>` de la configuración del producto (de su versión), o el texto neutro del módulo."""
    resumen = productos.configuracion_producto(product_id, archivo_cartera=archivo_cartera).get("resumen_corrida") or {}

    return " ".join(str(resumen.get(clave, predeterminado)).split())
