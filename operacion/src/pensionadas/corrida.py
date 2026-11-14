"""Orquestación de una corrida completa: datos, pasivos, benchmarks, experimento activo y regímenes."""

from __future__ import annotations

import dataclasses
import datetime
import hashlib
import importlib.metadata
import subprocess

import numpy as np

from pensionadas import analisis, benchmarks, cumplimiento, experimentos, historico, indicadores, metricas, regimenes
from pensionadas.cumplimiento import texto_producto
from pensionadas.cartera import Cartera, cargar_cartera, cargar_registro_instrumentos
from pensionadas.config import Configuracion
import pathlib

from pensionadas.datos import Mercado, cargar_escisiones, cargar_mercado, sha256_archivo
from pensionadas.motor import CorridaBloqueada, ParametrosMotor, Resultado, simular
from pensionadas.politicas import BuyAndHold, GestionActiva, RebalanceoMensual, fin_de_mes
from pensionadas.benchmarks import NOMBRE_KN
from pensionadas.sesion import (  # reexportados: siguen disponibles como corrida.<nombre>
    _aviso,
    _bloques,
    _cargar_revisadas,
    _columna,
    _descomposicion_exposicion,
    _distribuciones_grandes,
    _entorno,
    _metricas_tramo,
    _ok,
    _parametros,
    _sensibilidad_politicas,
    agregar_opcional,
    CALENTAMIENTO_DIAS,
    cargar_mercado_configurado,
    referencias_benchmark,
    SENSIBILIDAD_BASE,
    SesionCorrida,
    UMBRAL_DISTRIBUCION_GRANDE,
    validar_benchmark_y_calidad,
)

__all__ = [
    "NOMBRE_KN",
    "resumen_corrida",
    "analisis_rendimientos",
    "completar",
    "SesionCorrida",
    "agregar_opcional",
    "cargar_mercado_configurado",
    "referencias_benchmark",
    "validar_benchmark_y_calidad",
    "ejecutar",
    "identificador_corrida",
    "preparar",
]



def identificador_corrida(configuracion: Configuracion, cartera: Cartera) -> str:
    """Fecha-hora + hash de configuración y cartera: cada cambio produce un identificador nuevo."""
    huella = hashlib.sha256()
    huella.update(configuracion.texto_original.encode("utf-8"))
    huella.update(cartera.archivo.read_bytes())
    if configuracion.archivo_experimentos is not None:
        huella.update(configuracion.archivo_experimentos.read_bytes())
    sello = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{sello}_{configuracion.producto}_{huella.hexdigest()[:10]}"


def preparar(configuracion: Configuracion) -> SesionCorrida:
    """Valida cartera, instrumentos y datos; no simula nada."""
    validaciones = []
    catalogo = None
    if configuracion.datos.get("catalogo"):
        from pensionadas.catalogo import cargar_catalogo

        catalogo = cargar_catalogo(configuracion.datos["catalogo"])
    registro = cargar_registro_instrumentos(
        configuracion.datos["lista_us_equity"], configuracion.datos["registro_etf"], catalogo
    )
    if configuracion.modo_cartera == "historica":
        return historico.preparar(configuracion, registro, catalogo)
    cartera = cargar_cartera(
        configuracion.archivo_cartera,
        registro,
        configuracion.suma_objetivo,
        configuracion.tolerancia_suma,
        configuracion.peso_maximo_activo,
    )
    validaciones.append(_ok("cartera", f"{len(cartera.tickers)} instrumentos; suma {cartera.peso_invertido:.6f}"))
    for instrumento in cartera.instrumentos:
        validaciones.append(_ok(
            "elegibilidad",
            f"{instrumento.ticker}: {instrumento.tipo}, {instrumento.moneda}, {instrumento.bolsa}; "
            f"exposición: {instrumento.exposicion_subyacente}; verificación: {instrumento.estado_verificacion}",
        ))
    tickers = agregar_opcional(configuracion, list(cartera.tickers), validaciones)
    desde = configuracion.inicio - datetime.timedelta(days=CALENTAMIENTO_DIAS)
    mercado = cargar_mercado_configurado(configuracion, tickers, desde)
    inicio = mercado.indice(configuracion.inicio, "desde")
    fin = mercado.indice(configuracion.fin, "hasta")
    primera = mercado.primera_fila()
    ultima = mercado.ultima_fila()
    for columna, ticker in enumerate(mercado.tickers):
        if primera[columna] < 0 or primera[columna] > inicio:
            raise CorridaBloqueada(
                f"{ticker}: no cotiza en la primera sesión ({mercado.fechas[inicio]}); ajuste fechas.inicio o retire el instrumento"
            )
        if ultima[columna] < fin:
            raise CorridaBloqueada(
                f"{ticker}: su serie termina el {mercado.fechas[ultima[columna]]}, antes de {mercado.fechas[fin]}. "
                "Posible deslistado sin retorno final: corrida bloqueada hasta definir el tratamiento"
            )
    maximo_sin_dato = mercado.max_sesiones_sin_cotizacion(inicio, fin)
    limite = configuracion.ejecucion.max_sesiones_sin_cotizacion
    for columna, ticker in enumerate(mercado.tickers):
        if maximo_sin_dato[columna] > limite:
            raise CorridaBloqueada(
                f"{ticker}: {maximo_sin_dato[columna]} sesiones seguidas sin cotización en el periodo "
                f"(máximo configurado {limite}). No se valúa ni opera con precios arrastrados."
            )
        validaciones.append(_ok(
            "sin_cotizacion",
            f"{ticker}: racha máxima sin cotización {maximo_sin_dato[columna]} sesiones (límite {limite})",
        ))
    validaciones.append(_aviso(
        "cobertura_completa",
        "Se exige cotización al inicio y hasta el fin para cada instrumento: limita el universo a "
        "instrumentos que sobrevivieron todo el periodo y puede introducir sesgo de supervivencia.",
    ))
    validaciones.append(_aviso(
        "limite_sectorial",
        "Control sectorial NO verificado: no se usa clasificación sectorial en esta versión.",
    ))
    if configuracion.ejecucion.participacion_maxima is None:
        validaciones.append(_aviso("participacion_volumen", "Límite de participación en volumen desactivado."))
    if inicio < 260:
        validaciones.append(_aviso("calentamiento", f"solo {inicio} sesiones previas al inicio para indicadores"))
    validaciones.append(_ok(
        "calendario",
        f"{mercado.fechas[inicio]} a {mercado.fechas[fin]}: {fin - inicio + 1} sesiones; {inicio} de calentamiento",
    ))
    validaciones.extend(validar_benchmark_y_calidad(mercado, inicio, fin, None))
    mercado_cartera = mercado.subconjunto(list(cartera.tickers))
    return SesionCorrida(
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


def ejecutar(sesion: SesionCorrida) -> dict:
    """Corre pasivos, benchmarks, experimento activo, sensibilidad y regímenes; completa auditorías comunes."""
    if sesion.configuracion.modo_cartera == "historica":
        return completar(sesion, historico.ejecutar(sesion))
    return completar(sesion, _ejecutar_estatica(sesion))


def completar(sesion: SesionCorrida, salida: dict) -> dict:
    """Alpha/beta frente a KN, auditoría de concentración, matriz del reto y verificación de entradas.

    Las entradas se vuelven a hashear al final: si un archivo cambió durante la corrida, la corrida se invalida
    (no se escribe un reporte con datos mezclados).
    """

    configuracion = sesion.configuracion
    cambiados = [
        nombre for nombre, ruta in sesion.mercado.rutas.items()
        if not ruta.exists() or sha256_archivo(ruta) != sesion.mercado.hashes[nombre]
    ]
    if cambiados:
        mensaje = f"Entradas modificadas durante la corrida (corrida invalidada): {', '.join(sorted(cambiados)[:20])}"
        raise CorridaBloqueada(mensaje)
    salida["version_datos"] = hashlib.sha256(
        "".join(f"{k}:{v};" for k, v in sorted(salida["hashes_datos"].items())).encode("utf-8")
    ).hexdigest()
    capital = configuracion.capital_inicial_usd
    referencia = salida["referencias"][NOMBRE_KN]
    rend_kn = analisis_rendimientos(referencia, capital)
    filas = []
    candidatas = {n: r.patrimonio for n, r in salida["carteras"].items()}
    candidatas.update({n: v for n, v in salida["referencias"].items() if n != NOMBRE_KN})
    for nombre, valores in candidatas.items():
        if not np.all(np.isfinite(valores)):
            filas.append({"serie": nombre, "nota": "no disponible: la serie tiene valores faltantes"})
            continue
        filas.append({
            "serie": nombre,
            **metricas.regresion_alpha_beta(analisis_rendimientos(valores, capital), rend_kn, salida["libre_riesgo_diario"]),
        })
    salida["alpha_beta"] = filas
    tipos = {t: sesion.registro[t].tipo for t in sesion.mercado_cartera.tickers if t in sesion.registro}
    if configuracion.modo_cartera == "historica":
        objetivo = max(max(p.values()) for p in sesion.cartera.pesos_por_fecha.values())
    else:
        objetivo = float(max(sesion.cartera.pesos))
    salida["concentracion"] = [
        cumplimiento.auditar_concentracion(resultado, salida["fechas"], tipos, objetivo)
        for resultado in salida["carteras"].values()
    ]
    salida["cumplimiento"] = cumplimiento.matriz(salida, configuracion, salida["concentracion"], cumplimiento.RUTA_REQUISITOS)
    for auditoria in salida["concentracion"]:
        salida["validaciones"].append({
            "control": "limite_20_por_accion",
            "estado": "aprobado" if not auditoria["sesiones_con_exceso"] else "advertencia",
            "detalle": (
                f"{auditoria['cartera']}: peso realizado máx. {auditoria['peso_realizado_maximo']:.2%} "
                f"({auditoria['ticker_peso_maximo']}, {auditoria['fecha_peso_maximo']}); "
                f"{auditoria['sesiones_con_exceso']} de {auditoria['sesiones']} sesiones por encima de 20% "
                "(cierre, patrimonio total, con deriva y canjes; sin ventas correctivas)."
                if auditoria["acciones_en_cartera"]
                else f"{auditoria['cartera']}: sin acciones individuales; el límite de 20% por acción no se aplica a los ETF. "
                f"Peso máx. de un ETF {auditoria['peso_instrumento_maximo']:.2%} ({auditoria['ticker_instrumento_maximo']}, "
                f"{auditoria['fecha_instrumento_maximo']}), informativo."
            ),
        })
    return salida


def analisis_rendimientos(valores: np.ndarray, capital: float) -> np.ndarray:
    """Rendimientos diarios con base en el capital inicial (primer día: valor / capital - 1)."""
    anteriores = np.concatenate([[capital], valores[:-1]])
    return valores / anteriores - 1


def _ejecutar_estatica(sesion: SesionCorrida) -> dict:
    """Cartera estática: pasivos, benchmarks, experimento activo, sensibilidad y regímenes."""
    configuracion = sesion.configuracion
    mercado = sesion.mercado_cartera
    inicio = sesion.inicio
    fin = sesion.fin
    capital = configuracion.capital_inicial_usd
    pesos = np.array(sesion.cartera.pesos)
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

    pasivo_bh = simular(mercado, BuyAndHold(pesos), parametros, inicio, fin)
    pasivo_reb = simular(mercado, RebalanceoMensual(pesos, marca_mes), parametros, inicio, fin)
    carteras = {
        pasivo_bh.nombre: pasivo_bh,
        pasivo_reb.nombre: pasivo_reb,
    }

    salida = {
        "bloques": {k: (str(fechas[a]), str(fechas[b])) for k, (a, b) in bloques.items()},
        "carteras": carteras,
        "efectivo_diario": efectivo_diario,
        "libre_riesgo_diario": libre_riesgo,
        "fechas": fechas,
        "referencias": referencias,
        "validaciones": list(sesion.validaciones),
    }
    for resultado in carteras.values():
        salida["validaciones"].append(_ok(
            "conciliacion",
            f"{resultado.nombre}: efectivo conciliado con el libro; efectivo mínimo {resultado.efectivo.min():,.2f} USD",
        ))

    for resultado in carteras.values():
        tipos = [e["tipo"] for e in resultado.eventos]
        for tipo in ("orden_limitada_volumen", "participacion_no_verificada", "sin_cotizacion", "orden_diferida"):
            if tipos.count(tipo):
                salida["validaciones"].append(_aviso("ejecucion", f"{resultado.nombre}: {tipos.count(tipo)} eventos '{tipo}'"))
    if not configuracion.gestion_activa_permitida:
        salida["validaciones"].append(_ok(
            "gestion_activa",
            f"{configuracion.nombre_producto}: gestión activa deshabilitada (sin reglas activas aprobadas); solo pasivos y benchmarks.",
        ))

    activo = None
    if configuracion.archivo_experimentos is not None:
        activo = _experimento_activo(sesion, parametros, marca_mes, efectivo_diario, libre_riesgo, referencia_kn, bloques, pasivo_reb)
        salida["experimento"] = activo
        salida["validaciones"].extend(activo.pop("validaciones"))
        if activo["resultado_final"] is not None:
            carteras[activo["resultado_final"].nombre] = activo["resultado_final"]
        if activo.get("control_exposicion") is not None:
            carteras[activo["control_exposicion"].nombre] = activo["control_exposicion"]

    tabla = []
    for nombre, valores in [*((n, r.patrimonio) for n, r in carteras.items()), *referencias.items()]:
        resultado = carteras.get(nombre)
        for bloque, tramo in bloques.items():
            if bloque == "prueba" and activo is not None and nombre in activo.get("candidatos_sin_prueba", set()):
                continue
            fila = _metricas_tramo(valores, capital, fechas, libre_riesgo, referencia_kn, tramo, resultado)
            fila.update({"serie": nombre, "bloque": bloque, "tipo": "cartera simulada con costos" if resultado else "referencia"})
            tabla.append(fila)
    salida["metricas"] = tabla
    salida["por_accion"] = {
        "principal": pasivo_reb.nombre,
        "atribucion": analisis.atribucion(pasivo_reb, mercado, inicio, capital),
        "detalle": analisis.datos_detalle(pasivo_reb, mercado, inicio, fin, configuracion.regimenes),
    }
    conciliacion = salida["por_accion"]["atribucion"]["conciliacion"]
    salida["validaciones"].append({
        "control": "atribucion_por_accion",
        "estado": "aprobado" if conciliacion["aprobada"] else "advertencia",
        "detalle": f"Σ resultados por acción + intereses = {conciliacion['explicado_usd']:,.2f} USD; variación patrimonial "
                   f"{conciliacion['variacion_patrimonio_usd']:,.2f} USD; diferencia {conciliacion['diferencia_usd']:.6f} USD",
    })
    salida["sensibilidad"] = _sensibilidad(sesion, marca_mes, pesos, activo, referencia_kn, bloques)
    salida["regimenes"] = _regimenes(sesion, pasivo_reb)
    salida["entorno"] = _entorno(configuracion)
    salida["hashes_datos"] = dict(sesion.mercado.hashes)
    salida["hashes_datos"][configuracion.archivo_cartera.name] = sha256_archivo(configuracion.archivo_cartera)
    return salida


def _experimento_activo(sesion, parametros, marca_mes, efectivo_diario, libre_riesgo, referencia_kn, bloques, pasivo_reb) -> dict:
    """Evalúa todos los candidatos dentro del presupuesto y aplica el protocolo de selección."""
    configuracion = sesion.configuracion
    definicion = experimentos.cargar_experimentos(configuracion.archivo_experimentos)
    mercado = sesion.mercado_cartera
    pesos = np.array(sesion.cartera.pesos)
    capital = configuracion.capital_inicial_usd
    fechas = sesion.mercado.fechas[sesion.inicio: sesion.fin + 1]
    parametros_regimen = configuracion.regimenes
    validaciones = []

    # Separación técnica de la prueba final: la selección usa un mercado truncado al cierre de
    # validación. Ninguna sesión posterior existe para los candidatos ni para el control de selección.
    _, fin_validacion = bloques["validacion"]
    ultima_seleccion = sesion.inicio + fin_validacion
    mercado_seleccion = mercado.truncar(ultima_seleccion)
    marca_seleccion = marca_mes[: ultima_seleccion + 1]
    fechas_seleccion = fechas[: fin_validacion + 1]
    efectivo_seleccion = efectivo_diario[: fin_validacion + 1]
    libre_riesgo_seleccion = libre_riesgo[: fin_validacion + 1]
    referencia_seleccion = referencia_kn[: fin_validacion + 1]
    control_seleccion = simular(
        mercado_seleccion, RebalanceoMensual(pesos, marca_seleccion), parametros, sesion.inicio, ultima_seleccion
    )
    validaciones.append(_ok(
        "separacion_prueba",
        f"Selección simulada solo hasta {fechas_seleccion[-1]} con datos truncados en esa fecha; "
        f"la prueba final ({bloques_fechas(fechas, bloques['prueba'])}) no se simula para candidatos no elegidos.",
    ))
    control = {
        bloque: _metricas_tramo(
            control_seleccion.patrimonio, capital, fechas_seleccion, libre_riesgo_seleccion, referencia_seleccion,
            bloques[bloque], control_seleccion,
        )
        for bloque in ("calibracion", "validacion")
    }
    variantes = []
    for candidato in definicion["candidatos"]:
        variantes.append((candidato["id"], candidato, False))
        if definicion.get("filtro_regimen"):
            variantes.append((candidato["id"] + "+regimen", candidato, True))

    cortes = [sesion.inicio + k * (ultima_seleccion - sesion.inicio) // 4 for k in (1, 2, 3)]
    registros = []
    metricas_bloques = {}
    complejidad = {}
    resultados = {}
    definiciones = {}
    for identificador, candidato, con_regimen in variantes:
        matriz = experimentos.senal(
            mercado_seleccion, candidato, con_regimen, parametros_regimen, configuracion.base_dias_efectivo
        )
        causalidad = experimentos.comprobar_causalidad(
            mercado_seleccion, candidato, con_regimen, parametros_regimen, configuracion.base_dias_efectivo, cortes
        )
        estado = _ok if causalidad["aprobado"] else _aviso
        validaciones.append(estado(
            "sin_anticipacion",
            f"{identificador}: señal idéntica tras alterar datos futuros en {causalidad['cortes']} cortes "
            f"({causalidad['celdas_distintas']} celdas distintas)",
        ))
        if not causalidad["aprobado"]:
            raise RuntimeError(f"{identificador}: la señal cambia al alterar el futuro; corrida detenida")
        politica = GestionActiva(pesos, matriz, marca_seleccion, f"Activa {identificador}")
        resultado = simular(mercado_seleccion, politica, parametros, sesion.inicio, ultima_seleccion)
        resultados[identificador] = resultado
        definiciones[identificador] = (candidato, con_regimen)
        complejidad[identificador] = len(candidato.get("parametros", {})) + (3 if con_regimen else 0)
        metricas_bloques[identificador] = {
            bloque: _metricas_tramo(
                resultado.patrimonio, capital, fechas_seleccion, libre_riesgo_seleccion, referencia_seleccion,
                bloques[bloque], resultado,
            )
            for bloque in ("calibracion", "validacion")
        }
        for bloque, valores in metricas_bloques[identificador].items():
            descomposicion = _descomposicion_exposicion(
                resultado, control_seleccion, efectivo_seleccion, fechas_seleccion, bloques[bloque], control[bloque]
            )
            registros.append({
                "candidato": identificador,
                "familia": candidato["familia"],
                "parametros": str(candidato.get("parametros", {})),
                "filtro_regimen": con_regimen,
                "bloque": bloque,
                "origen": candidato.get("origen", ""),
                **{k: valores.get(k) for k in (
                    "cagr", "volatilidad_anual", "sharpe", "sortino", "drawdown_maximo",
                    "rotacion_anual", "costos_anual_pct_patrimonio", "exposicion_media",
                )},
                **descomposicion,
            })
    seleccion = experimentos.seleccionar(metricas_bloques, control, definicion["criterio"], complejidad)

    resultado_final = None
    control_exposicion = None
    senal_final = None
    elegido = seleccion["elegido"]
    if elegido is not None:
        # Única simulación que entra en la prueba final: el elegido, con su regla congelada.
        candidato, con_regimen = definiciones[elegido]
        senal_final = experimentos.senal(mercado, candidato, con_regimen, parametros_regimen, configuracion.base_dias_efectivo)
        resultado_final = simular(
            mercado, GestionActiva(pesos, senal_final, marca_mes, f"Activa seleccionada ({elegido})"),
            parametros, sesion.inicio, sesion.fin,
        )
        exposicion_activa = float(np.mean(resultado_final.exposicion))
        exposicion_pasiva = float(np.mean(pasivo_reb.exposicion))
        escala = exposicion_activa / exposicion_pasiva
        control_exposicion = simular(
            mercado,
            RebalanceoMensual(pesos * escala, marca_mes, f"Pasivo con exposición equivalente ({exposicion_activa:.0%})"),
            parametros, sesion.inicio, sesion.fin,
        )
    else:
        validaciones.append(_ok("seleccion", seleccion["conclusion"]))

    comparacion_regimen = []
    for candidato in definicion["candidatos"]:
        base = candidato["id"]
        filtrado = base + "+regimen"
        if filtrado not in metricas_bloques:
            continue
        for bloque in ("calibracion", "validacion"):
            sin = metricas_bloques[base][bloque]
            con = metricas_bloques[filtrado][bloque]
            comparacion_regimen.append({
                "candidato": base,
                "bloque": bloque,
                "sharpe_sin_regimen": sin.get("sharpe"),
                "sharpe_con_regimen": con.get("sharpe"),
                "drawdown_sin_regimen": sin.get("drawdown_maximo"),
                "drawdown_con_regimen": con.get("drawdown_maximo"),
                "rotacion_sin_regimen": sin.get("rotacion_anual"),
                "rotacion_con_regimen": con.get("rotacion_anual"),
                "costos_sin_regimen": sin.get("costos_anual_pct_patrimonio"),
                "costos_con_regimen": con.get("costos_anual_pct_patrimonio"),
            })

    curvas = {i: r.patrimonio for i, r in resultados.items()}
    curvas["Pasivo rebalanceado mensual (control)"] = control_seleccion.patrimonio
    return {
        "curvas_hasta_validacion": curvas,
        "candidatos_sin_prueba": {f"Activa {i}" for i in resultados if i != elegido},
        "comparacion_regimen": comparacion_regimen,
        "control": control,
        "control_exposicion": control_exposicion,
        "definicion": definicion,
        "registro": registros,
        "resultado_final": resultado_final,
        "senal_final": senal_final,
        "fin_seleccion": str(fechas_seleccion[-1]),
        "seleccion": seleccion,
        "validaciones": validaciones,
    }


def bloques_fechas(fechas: np.ndarray, tramo: tuple) -> str:
    """Texto 'desde a hasta' de un tramo."""
    return f"{fechas[tramo[0]]} a {fechas[tramo[1]]}"


def _sensibilidad(sesion, marca_mes, pesos, activo, referencia_kn, bloques) -> list:
    """Sensibilidad del pasivo (y del activo seleccionado, si existe) a costos, efectivo y retraso."""
    politicas = {"Pasivo rebalanceado mensual": RebalanceoMensual(pesos, marca_mes)}
    grid = None
    if activo is not None:
        grid = activo["definicion"]["sensibilidad"]
        if activo["senal_final"] is not None:
            politicas["Activa seleccionada"] = GestionActiva(pesos, activo["senal_final"], marca_mes, "Activa seleccionada")
    return _sensibilidad_politicas(sesion, politicas, grid, referencia_kn, bloques)


def _regimenes(sesion: SesionCorrida, pasivo_reb: Resultado) -> dict:
    """Regímenes causales y retrospectivos por activo, agregado de cartera y curva pasiva."""
    parametros = sesion.configuracion.regimenes
    mercado = sesion.mercado
    tramo = slice(sesion.inicio, sesion.fin + 1)
    fechas = mercado.fechas[tramo]
    causal_total = indicadores.aplicar_por_activo(
        lambda a, b, c, d: regimenes.regimen_causal(a, b, c, d, parametros),
        mercado.alto, mercado.bajo, mercado.cierre_split, mercado.adj_cierre,
    )
    retro_total = indicadores.aplicar_por_activo(
        lambda x: regimenes.regimen_retrospectivo(x, parametros), mercado.adj_cierre,
    )
    series = {}
    for columna, ticker in enumerate(mercado.tickers):
        causal = causal_total[tramo, columna]
        retro = retro_total[tramo, columna]
        series[ticker] = {
            "causal": causal,
            "retrospectivo": retro,
            "precio": mercado.adj_cierre[tramo, columna],
            "estadisticas": regimenes.estadisticas(fechas, causal, retro),
            "es_cartera": ticker in sesion.cartera.tickers,
        }
    columnas_cartera = [mercado.tickers.index(t) for t in sesion.cartera.tickers]
    agregado = regimenes.agregar(causal_total[tramo][:, columnas_cartera], np.array(sesion.cartera.pesos))
    curva = pasivo_reb.patrimonio
    retro_curva = regimenes.regimen_retrospectivo(curva, parametros)
    return {
        "fechas": fechas,
        "parametros": parametros,
        "series": series,
        "cartera_agregado_causal": agregado,
        "cartera_curva_pasiva_retrospectiva": retro_curva,
        "curva_pasiva": curva,
        "estadisticas_cartera": regimenes.estadisticas(fechas, agregado, retro_curva),
    }


def resumen_corrida(salida: dict, configuracion) -> list:
    """Hallazgos y limitaciones para el encabezado del reporte (antes en cli.py; la API y la CLI la comparten)."""
    lineas = []
    if configuracion.es_ejemplo:
        lineas.append("CARTERA DE EJEMPLO: resultados solo para verificar el software; no son evidencia financiera del producto.")
    if configuracion.modo_cartera == "historica":
        historico = salida.get("historico", {})
        lineas.append(
            f"{texto_producto(configuracion.producto, 'etiqueta_cartera', 'Cartera', configuracion.archivo_cartera)}: reproducción de {len(historico.get('rebalanceos', []))} rebalanceos del archivo histórico "
            f"({', '.join(historico.get('rebalanceos', [])[:1])} a {', '.join(historico.get('rebalanceos', [])[-1:])}), "
            + ("peso del bloque invertido (peso del motor ÷ (1 − reserva del motor)) × " if configuracion.convencion_pesos == "peso_bloque_invertido_suma_1"
               else "pesos de origen × ")
            + f"{configuracion.suma_objetivo}"
            + ("; ventas registradas por el motor solo sobre el instrumento indicado" if configuracion.archivo_ventas is not None else "")
            + "; ejecución en la apertura de la sesión de ejecución; dividendos al efectivo hasta el siguiente rebalanceo"
            + f" ({texto_producto(configuracion.producto, 'ejecucion_motor', 'precio de ejecución y tratamiento de dividendos del motor externo no declarados', configuracion.archivo_cartera)})."
        )
    lineas.append(f"Producto: {configuracion.nombre_producto}." + ("" if configuracion.gestion_activa_permitida else " Gestión activa deshabilitada: sin reglas activas propias."))
    metricas = {(m["serie"], m["bloque"]): m for m in salida["metricas"]}
    for serie in [*salida["carteras"].keys(), *salida["referencias"].keys()]:
        m = metricas.get((serie, "completo"))
        if m and "cagr" in m:
            lineas.append(
                f"{serie}: CAGR {m['cagr']:.2%}, volatilidad {m['volatilidad_anual']:.2%}, Sharpe {m['sharpe']:.2f}, "
                f"drawdown máx {m['drawdown_maximo']:.2%} ({m['inicio']} a {m['fin']}, {m['anios']:.1f} años)."
            )
    if "experimento" in salida and salida["experimento"].get("modo") == "fijo":
        lineas.append(
            f"EXPERIMENTAL. {salida['experimento']['resultado_final'].nombre}: regla fija autorizada solo para simulación; "
            "no es ganadora ni hipótesis previa; sin señal válida el peso queda en efectivo."
        )
    elif "experimento" in salida:
        seleccion = salida["experimento"]["seleccion"]
        lineas.append(
            f"EXPERIMENTAL. Gestión activa (no es validación de Quality Momentum; selección simulada solo hasta "
            f"{salida['experimento']['fin_seleccion']}): {seleccion['conclusion']}"
        )
        if seleccion["elegido"]:
            prueba = metricas.get((f"Activa seleccionada ({seleccion['elegido']})", "prueba"))
            control = metricas.get(("Pasivo rebalanceado mensual", "prueba"))
            igual = [m for (s, b), m in metricas.items() if s.startswith("Pasivo con exposición equivalente") and b == "prueba"]
            if prueba and control:
                lineas.append(
                    f"Prueba final (una sola evaluación): activa Sharpe {prueba['sharpe']:.2f}, CAGR {prueba['cagr']:.2%}, "
                    f"DD {prueba['drawdown_maximo']:.2%}; pasivo rebalanceado Sharpe {control['sharpe']:.2f}, "
                    f"CAGR {control['cagr']:.2%}, DD {control['drawdown_maximo']:.2%}."
                )
            if igual and prueba:
                lineas.append(
                    f"Control de exposición equivalente en prueba: Sharpe {igual[0]['sharpe']:.2f}, CAGR {igual[0]['cagr']:.2%}, "
                    f"DD {igual[0]['drawdown_maximo']:.2%}. La diferencia frente a este control aproxima el efecto de "
                    "sincronización, separado de la menor exposición media."
                )
    lineas.extend([
        "Benchmark principal: KN US Equity Core (serie publicada; teórico, sin costos, no invertible). SPY es solo una comparación opcional.",
        "Efectivo remunerado con DFF (tasa de fondos federales, Act/360): aproximación, no tasa pagada por un broker. "
        "Sharpe, Sortino y alpha siempre en exceso de DFF.",
        f"Costos: spread/slippage {configuracion.costos.spread_bps_por_lado} pb por lado; comisión por acción "
        f"{configuracion.costos.comision_por_accion_usd} USD"
        + ("" if configuracion.costos.comision_confirmada else " (tarifa no confirmada: comisiones excluidas)") + ".",
        "Dividendos acreditados en efectivo en la fecha ex; sin impuestos ni retenciones. Sin apalancamiento ni cortos.",
        "Elegibilidad US Equity: universo KN, ETF declarados y catálogo Sharadar actual (domicilio U.S.A); no point-in-time.",
        (
            "Cobertura exigida por tenencia: una posición sin precio, no elegible o deslistada sin valor verificable bloquea la corrida; "
            "elegir un tramo sin esos casos puede introducir sesgo de supervivencia."
            if configuracion.modo_cartera == "historica"
            else "Se exige cotización desde el inicio hasta el fin (deslistados bloqueados): limita el universo y puede introducir sesgo de supervivencia."
        ),
        f"Sin cotización más de {configuracion.ejecucion.max_sesiones_sin_cotizacion} sesiones seguidas: la corrida se detiene; nunca se opera con precios arrastrados.",
        (
            f"Participación máxima {configuracion.ejecucion.participacion_maxima:.0%} del monto operado medio de las "
            f"{configuracion.ejecucion.ventana_volumen_sesiones} sesiones previas a la ejecución."
            if configuracion.ejecucion.participacion_maxima is not None
            else "Límite de participación en volumen desactivado."
        ),
        texto_producto(configuracion.producto, "concentracion",
                        "Concentración por instrumento auditada; límite de 20% por acción del reto.", configuracion.archivo_cartera),
        texto_producto(configuracion.producto, "datos_precios", "", configuracion.archivo_cartera),
        "Un backtest no demuestra rendimientos futuros ni idoneidad para pensionados.",
    ])
    return [linea for linea in lineas if linea]
