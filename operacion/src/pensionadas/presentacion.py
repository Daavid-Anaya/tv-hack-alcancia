"""HTML de cuatro pestañas (TAVAN, KIVUN, KHATAR, FLUJO) generado SOLO desde contratos v2 y archivos guardados.

- Una sola plantilla de producto (`panel_producto`) para los tres productos, con secciones A/B/C/D en el mismo orden
  y ids prefijados por `product_id` (los datos de un producto nunca se mezclan con los de otro).
- No simula ni recalcula reglas financieras: lee `producto.json`, `detalle_instrumentos.json` y los CSV de la corrida.
  Las únicas agregaciones son de presentación (base 100, drawdown de una curva ya calculada, máximo diario de pesos
  ya calculados, costos acumulados de las operaciones registradas).
- Productos sin motor o sin corrida: «Producto en preparación», métricas «No disponible», sin gráficas ni descargas.
- Funciona sin internet ni servidor: plotly.js se incrusta una sola vez y los datos van en el propio HTML.
"""

from __future__ import annotations

import csv
import html
import json
import os
import pathlib

import numpy as np
import plotly.graph_objects as go

from pensionadas import contrato_producto, contratos, flujo, metricas, regimenes
from pensionadas.graficos import (
    ESTILO,
    ESTILO_PESTANAS,
    FORMATOS,
    GLOSARIO,
    PALETA,
    PORCENTAJE,
    SCRIPT_PESTANAS,
    _eje_log,
    _figura_regimen,
    _layout,
    _tabla_html,
)

__all__ = ["renderizar"]

NO_DISPONIBLE = "No disponible"
# Etiqueta visual provisional usada antes del 2026-11-13 (noche); solo se detecta en registros históricos inmutables.
DENOMINACION_ANTERIOR = "K" + "AVAN"
SIN_RESULTADOS = "Sin resultados: pendiente de integrar y ejecutar el motor"
COLORES_SERIE = {
    "kn": "#6b7785", "activa_experimental": "#e07b00", "control": "#1f5fa8", "kn_efectivo": "#16a085",
    "reproduccion_historica": "#1f5fa8",
}
BASES = ("control", "reproduccion_historica")
ETIQUETA_ESTADO = {
    "cumple verificado": "est-ok", "parcial": "est-parcial", "no cumple": "est-no", "no verificado": "est-nv", "no aplica": "est-fuera",
}


class _Graficas:
    """Convierte figuras a HTML incrustando plotly.js solo en la primera."""

    def __init__(self) -> None:
        """Estado: si plotly.js ya se incluyó."""
        self.incluido = False

    def html(self, titulo: str, figura: go.Figure) -> str:
        """Fragmento HTML de una figura."""
        fragmento = figura.to_html(full_html=False, include_plotlyjs=not self.incluido, config={"displaylogo": False, "responsive": True})
        self.incluido = True
        return f"<h4>{html.escape(titulo)}</h4>{fragmento}"


def _num(valor: object, formato: str, motivo: str = "") -> str:
    """Valor formateado o «No disponible» con su motivo (nunca cero por ausencia)."""
    if valor is None or (isinstance(valor, float) and not np.isfinite(valor)):
        titulo = f" title='{html.escape(motivo)}'" if motivo else ""
        return f"<span class='nd'{titulo}>{NO_DISPONIBLE}</span>"
    return html.escape(formato.format(valor))


def _estado_html(estado: str) -> str:
    """Etiqueta de estado de requisito (texto + color)."""
    return f"<span class='estado {ETIQUETA_ESTADO.get(estado, 'est-nv')}'>{html.escape(estado)}</span>"


def _leer_csv(ruta: pathlib.Path) -> list:
    """Filas de un CSV o lista vacía."""
    if not ruta.exists() or ruta.stat().st_size == 0:
        return []
    with open(ruta, encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def _series_principales(paquete: dict) -> list:
    """(id, nombre, valores) de KN, activa experimental y control, en ese orden."""
    patrimonio = paquete["series"]["patrimonio_usd"]
    salida = []
    for referencia in paquete["referencias"]:
        if referencia["id"] == "kn":
            salida.append(("kn", referencia["nombre"], np.array(patrimonio[referencia["nombre"]], dtype=float)))
    for tipo in ("activa_experimental", *BASES):
        for cartera in paquete["carteras"]:
            if cartera["tipo"] == tipo:
                salida.append((tipo, cartera["nombre"], np.array(patrimonio[cartera["nombre"]], dtype=float)))
    return salida


def _vacio(mensaje: str = SIN_RESULTADOS) -> str:
    """Espacio informativo en lugar de una gráfica (sin curvas ficticias)."""
    return f"<div class='vacio' role='note'>{html.escape(mensaje)}</div>"


# --- Producto con motor integrado y sin corrida (estado motor_no_ejecutado) ----------------------------------------------

ENCABEZADO_ESTADO = {
    "sin_motor": "Producto en preparación",
    "motor_no_ejecutado": "Motor integrado: corrida pendiente",
    "corrida_bloqueada": "Corrida bloqueada",
}


def _b_configurado(paquete: dict, graficas: _Graficas) -> dict:
    """Sección B de un producto configurado: contexto y composición OBJETIVO del motor (entrada, no resultado)."""
    entradas = paquete["entradas_motor"]
    fechas = entradas["fechas_ejecucion"]
    tickers = entradas["tickers_riesgo"] + entradas["tickers_defensivos"]
    figura = go.Figure()
    for indice, ticker in enumerate(tickers):
        valores = [100 * entradas["pesos_patrimonio"][f].get(ticker, 0.0) for f in fechas]
        figura.add_trace(go.Bar(x=fechas, y=valores, name=ticker, marker_color=PALETA[indice % 10] if ticker in entradas["tickers_riesgo"] else "#8fa7c4",
                                hovertemplate=f"{ticker}: %{{y:.2f}}%<extra></extra>"))
    figura.add_trace(go.Bar(x=fechas, y=[100 * entradas["efectivo_objetivo"][f] for f in fechas], name="Efectivo USD", marker_color="#cccccc"))
    figura.update_layout(barmode="stack")
    _layout(figura, "Pesos objetivo sobre el patrimonio en cada ejecución (ENTRADA del motor × 0.70; no es un resultado simulado)", 440, "%")
    figura.update_layout(hovermode="closest")
    patrones = entradas["patrones"]["por_fecha"]
    reparto = go.Figure()
    reparto.add_trace(go.Scatter(x=[p["fecha_senal"] for p in patrones], y=[100 * p["riesgo_total"] for p in patrones], name="Riesgo (14 ETF)",
                                 line=dict(color="#e07b00", shape="hv")))
    reparto.add_trace(go.Scatter(x=[p["fecha_senal"] for p in patrones], y=[100 * p["defensivo_total"] for p in patrones], name="Tesoro (5 ETF)",
                                 line=dict(color="#1f5fa8", shape="hv")))
    _layout(reparto, "Reparto del motor entre riesgo y Tesoro por fecha de señal (% del patrimonio del motor)", 320, "%")
    contexto = (
        f"<p><strong>{html.escape(paquete['nombre'])}.</strong> {html.escape(paquete['descripcion'])}</p>"
        f"<div class='aviso'>{html.escape(paquete['estado_motivo'])} No hay curvas, métricas, posiciones ni operaciones: "
        "no existe una corrida. Lo que se muestra abajo son los pesos objetivo que declara el motor, no resultados.</div>"
        "<ul><li>Cartera única: los pesos del motor ya incluyen su gestión de tendencia y volatilidad. No se agrega la EMA de "
        "TAVAN ni otra capa, y no se fabrica un control sin gestión táctica porque el archivo no contiene una política comparable.</li>"
        f"<li>Conversión: {html.escape(entradas['formula'])} (convención <code>{html.escape(entradas['convencion'])}</code>). "
        "Supuesto explícito (no documentado por el motor): las columnas suman 0.99 y no se normalizan; resultan 69.3% invertido y "
        "30.7% de efectivo objetivo. No consta si el 1% faltante es una reserva intencional o redondeo.</li>"
        "<li>Supuesto de fechas (el motor no lo documenta): cada columna es la señal al cierre de esa fecha y se ejecuta en la "
        "apertura de la sesión NYSE siguiente. Desplazar la ejecución no demuestra que la señal no use información posterior.</li>"
        "<li>Benchmark: KN US Equity Core (alpha y beta se calcularán contra esa serie cuando exista la corrida).</li></ul>"
    )
    elegibilidad = _tabla_html(
        [{"ticker": e["ticker"], "exposicion_subyacente": e["exposicion_subyacente"], "no_es_accion_estadounidense": "sí" if e["fuera_de_us_equity"] else "no",
          "serie_de_precios_local": "sí" if e["serie_local"] else "no"} for e in entradas["elegibilidad"]],
        ["ticker", "exposicion_subyacente", "no_es_accion_estadounidense", "serie_de_precios_local"],
    )
    return {
        "contexto": contexto,
        "b2": _tarjetas_vacias(),
        "b3": _vacio(f"Sin resultados: {paquete['estado_motivo']}"),
        "b4": (graficas.html("Composición objetivo declarada por el motor (entrada, no resultado)", figura)
               + graficas.html("Reparto riesgo / Tesoro del motor", reparto)
               + "<h4>Exposición subyacente y disponibilidad de datos por ETF</h4>" + elegibilidad
               + "<p class='nota'>Cotizar en EE. UU. en USD no implica activos subyacentes estadounidenses. Exposición declarada por "
                 "conocimiento general, pendiente de contrastar con los prospectos. El límite de 20% del reto es por acción individual: "
                 "no aplica a estos ETF.</p>"),
        "b5": _vacio("Sin operaciones: no existe una corrida de este producto."),
    }


def _c_configurado(paquete: dict) -> str:
    """Evidencia técnica de un producto configurado: interpretación del motor, patrones, validación y pasos."""
    entradas = paquete["entradas_motor"]
    motor = paquete.get("motor") or {}
    motivos = paquete.get("motivos_nulos", {})
    patrones = entradas["patrones"]
    filas = [{
        "fecha_senal": p["fecha_senal"], "riesgo_total": p["riesgo_total"], "defensivo_total": p["defensivo_total"],
        "riesgo_en_cero": p["riesgo_en_cero"], "riesgo_a_medio_peso": p["riesgo_a_medio_peso"],
        "riesgo_a_peso_pleno": p["riesgo_a_peso_pleno"], "escalado_global": "sí" if p["escalado_global"] else "no",
        "suma_motor": p["suma_motor"],
    } for p in patrones["por_fecha"]]
    formatos = {"riesgo_total": "{:.4f}", "defensivo_total": "{:.4f}", "suma_motor": "{:.6f}"}
    pasos = [
        ("Archivo recibido", "hecho", f"{motor.get('procedencia', '')}"),
        ("Motor interpretado", "hecho", entradas["convencion_texto"]),
        ("Integración (configuración, entradas normalizadas, elegibilidad, contrato)", "hecho",
         "config/khatar_historico.yaml, config/khatar_pesos_motor.csv, config/etf_elegibles.yaml"),
        ("Corrida verificada", "bloqueada", paquete["estado_motivo"]),
    ]
    return (
        "<h4>Estado de integración</h4>"
        + _tabla_html([{"paso": a, "estado": b, "evidencia": c} for a, b, c in pasos], ["paso", "estado", "evidencia"])
        + "<h4>Hipótesis</h4><p>" + html.escape(motivos.get("$.motor.hipotesis.texto", "")) + " Previa: no verificado.</p>"
        + f"<h4>Interpretación de pesos y efectivo</h4><p>{html.escape(entradas['convencion_texto'])} Fórmula: "
          f"<code>{html.escape(entradas['formula'])}</code>.</p>"
        + f"<h4>Patrones del motor (inferidos de los pesos)</h4><p>{html.escape(patrones['nota'])} Peso pleno de un activo de riesgo: "
          f"{patrones['peso_pleno_riesgo']:.6f} (= 0.99 / 14).</p>"
        + _tabla_html(filas, list(filas[0]), formatos).replace("<div class='tabla'>", "<div class='tabla alta'>", 1)
        + f"<h4>Validación de la corrida (sin simular)</h4><p>{html.escape(str(entradas.get('bloqueo_validacion') or 'sin bloqueos'))} "
          f"Posiciones afectadas: {entradas['posiciones_bloqueadas']}. ETF sin serie local: {html.escape(', '.join(entradas['sin_serie_de_precios']) or 'ninguno')}.</p>"
        + "<p>Para correr: aportar las series diarias de esos ETF con el esquema del Data Curator en Time_Series (o la ruta "
          "configurada), validar y correr. No se descargan ni se sustituyen precios sin autorización.</p>"
    )


# --- A. Reto Talavera ------------------------------------------------------------------------------------------------

def _seccion_a(paquete: dict) -> str:
    """Requisitos y evidencia, breve y al inicio."""
    pid = paquete["product_id"]
    corrida = paquete.get("corrida") or {}
    estados = {f["id"]: f for f in paquete["cumplimiento"]}
    motivos = paquete.get("motivos_nulos", {})

    def req(identificador: str) -> str:
        """Estado y evidencia breve de un requisito."""
        fila = estados.get(identificador)
        if not fila:
            return _estado_html("no verificado")
        return f"{_estado_html(fila['estado'])} <span class='nota'>{html.escape(fila['evidencia'][:220])}</span>"

    objetivo = (html.escape(paquete["objetivo"]) if paquete.get("objetivo")
                else f"<span class='nd'>No documentado</span> <span class='nota'>{html.escape(motivos.get('$.objetivo', ''))}</span>")
    periodo = (f"{corrida['periodo']['inicio']} a {corrida['periodo']['fin']}; {corrida['rebalanceos_usados']} de "
               f"{corrida['rebalanceos_archivo']} rebalanceos; {html.escape(corrida['cobertura'])}") if corrida.get("periodo") else NO_DISPONIBLE
    filas = [
        ("Objetivo del producto", objetivo, "—"),
        ("Estado", f"<strong>{html.escape(paquete['estado_etiqueta'])}</strong> <span class='nota'>{html.escape(paquete['estado_motivo'])}</span>", "—"),
        ("Periodo, rebalanceos y cobertura", periodo, "—"),
        ("Benchmark: KN US Equity Core (modalidad con código)", req("R01"), "regla oficial"),
        ("Moneda USD", req("R02"), "regla oficial"),
        ("Máximo 20% por acción", req("R04"), "regla oficial"),
        ("Costos incluidos y supuestos pendientes", req("R05"), "regla oficial"),
        ("Riesgo y concentración visibles", req("R06"), "criterio de evaluación"),
        ("Evidencia contra sobreajuste", req("R08"), "criterio de evaluación"),
        ("Uso real del Investment Lab", req("R10"), "criterio de evaluación"),
        ("70% invertido / 30% efectivo", "Política interna del proyecto; <strong>no es exigencia del reto</strong>.", "decisión interna"),
        ("Empresa, pitch, cliente y regulación", req("R13"), "fuera del módulo"),
        ("Trabajo pendiente", f"{sum(1 for p in paquete.get('pendientes', []) if p['estado'] == 'pendiente')} pendientes vigentes "
         f"<a href='#{pid}-pendientes'>(ver lista en D)</a>", "—"),
    ]
    cuerpo = "".join(f"<tr><th scope='row'>{html.escape(a)}</th><td>{b}</td><td>{html.escape(c)}</td></tr>" for a, b, c in filas)
    return (
        f"<section class='seccion-a' id='{pid}-a' aria-labelledby='{pid}-a-t'><h2 id='{pid}-a-t'>A. Reto Talavera: requisitos y evidencia</h2>"
        "<p class='nota'>Cada requisito tiene su propio estado; no existe un «cumple» global. Pruebas de software aprobadas no implican "
        "rentabilidad ni cumplimiento regulatorio.</p>"
        f"<div class='tabla'><table class='requisitos'><thead><tr><th>Aspecto</th><th>Estado y evidencia</th><th>Origen</th></tr></thead>"
        f"<tbody>{cuerpo}</tbody></table></div>"
        f"<p><a href='#{pid}-matriz'>Ver todos los requisitos con evidencia, limitación y página de la presentación</a></p></section>"
    )


# --- B. Vista de inversión -------------------------------------------------------------------------------------------

def _tarjetas(paquete: dict) -> str:
    """Resumen por cartera y referencia KN; datos ausentes como «No disponible»."""
    grupos = []
    entradas = [(c["nombre"], c, False) for c in sorted(paquete["carteras"], key=lambda c: c["tipo"] not in BASES)]
    entradas += [(r["nombre"], r, True) for r in paquete["referencias"] if r["id"] == "kn"]
    for nombre, elemento, es_referencia in entradas:
        m = elemento.get("metricas") or {}
        ab = elemento.get("alpha_beta_kn") or {}
        if es_referencia:
            alpha = "<div><span>Alpha / beta vs KN</span><b>referencia</b><small>alpha 0 y beta 1 por definición</small></div>"
            extra = "<div><span>Costos</span><b>0 (teórico)</b></div><div><span>Efectivo al cierre</span><b>0% (100% invertido)</b></div>"
            capital = ""
        else:
            alpha = (f"<div><span>Alpha anual vs KN (IC 95%)</span><b>{_num(ab.get('alpha_anual'), '{:.2%}')}</b>"
                     f"<small>[{_num(ab.get('alpha_anual_ic95_inf'), '{:.2%}')}, {_num(ab.get('alpha_anual_ic95_sup'), '{:.2%}')}]</small></div>"
                     f"<div><span>Beta vs KN</span><b>{_num(ab.get('beta'), '{:.2f}')}</b></div>")
            extra = (f"<div><span>Costos acumulados</span><b>{_num(m.get('costos_usd'), '{:,.0f} USD')}</b></div>"
                     f"<div><span>Efectivo / exposición al cierre</span><b>{_num(elemento.get('efectivo_cierre'), '{:.1%}')} / "
                     f"{_num(elemento.get('exposicion_cierre'), '{:.1%}')}</b></div>")
            capital = f"<div><span>Capital final</span><b>{_num(elemento.get('capital_final_usd'), '{:,.0f} USD')}</b></div>"
        etiqueta = "EXPERIMENTAL · " if elemento.get("tipo") == "activa_experimental" and "EXPERIMENTAL" not in nombre else ""
        grupos.append(
            f"<div class='grupo'><h4>{html.escape(etiqueta + nombre)}</h4><div class='kpis'>{capital}"
            f"<div><span>Rendimiento acumulado</span><b>{_num(m.get('rendimiento_acumulado'), '{:.1%}')}</b></div>"
            f"<div><span>CAGR</span><b>{_num(m.get('cagr'), '{:.2%}')}</b></div>"
            f"<div><span>Volatilidad</span><b>{_num(m.get('volatilidad_anual'), '{:.2%}')}</b></div>"
            f"<div><span>Sharpe (DFF)</span><b>{_num(m.get('sharpe'), '{:.2f}')}</b></div>"
            f"<div><span>Drawdown máximo</span><b>{_num(m.get('drawdown_maximo'), '{:.1%}')}</b></div>{alpha}{extra}</div></div>"
        )
    return "<div class='grupos'>" + "".join(grupos) + "</div>"


def _fuentes_externas(fuentes: list | None) -> str:
    """Tabla de evidencia externa con enlace, documento, fecha y dato (vacía si el producto no declara ninguna)."""
    if not fuentes:
        return ""
    filas = "".join(
        "<tr>"
        + f"<td>{html.escape(f.get('ticker', ''))}</td><td>{html.escape(f.get('comprobacion', ''))}</td>"
        + (f"<td><a href='{html.escape(f['url'])}' rel='noopener noreferrer'>{html.escape(f.get('documento', ''))}</a></td>"
           if f.get("url") else f"<td>{html.escape(f.get('documento', ''))}</td>")
        + f"<td>{html.escape(f.get('fecha_documento', ''))}</td><td>{html.escape(f.get('fecha_consulta', ''))}</td>"
        + f"<td>{html.escape(f.get('dato', ''))}</td><td>{html.escape(f.get('lectura', ''))}</td>"
        + "</tr>"
        for f in fuentes
    )
    return (
        "<h4>Evidencia externa sobre los ETF (no certifica los CSV de precios)</h4>"
        "<p class='nota'>«documento_primario_leido»: documento del emisor o ante la SEC, leído. «fuente_secundaria_leida»: "
        "documento de un tercero, leído. «referencia_no_consultada»: página que no se pudo abrir; no confirma nada.</p>"
        "<div class='tabla alta'><table><thead><tr><th>ticker</th><th>comprobación</th><th>documento</th><th>fecha del documento</th>"
        "<th>consulta</th><th>dato</th><th>lectura</th></tr></thead><tbody>" + filas + "</tbody></table></div>"
    )


def _tarjetas_vacias() -> str:
    """Mismas tarjetas, sin valores."""
    celdas = "".join(f"<div><span>{c}</span><b class='nd'>{NO_DISPONIBLE}</b></div>" for c in (
        "Capital final", "Rendimiento acumulado", "CAGR", "Volatilidad", "Sharpe (DFF)", "Drawdown máximo",
        "Alpha anual vs KN (IC 95%)", "Beta vs KN", "Costos acumulados", "Efectivo / exposición al cierre"))
    return f"<div class='grupos'><div class='grupo'><h4>Sin carteras simuladas</h4><div class='kpis'>{celdas}</div></div></div>"


def _figuras_producto(paquete: dict, carpeta: pathlib.Path, graficas: _Graficas) -> dict:
    """Gráficas B3 y B4 desde el contrato y los CSV de la corrida."""
    fechas = paquete["series"]["fechas"]
    capital = paquete["configuracion"]["capital_inicial_usd"]
    principales = _series_principales(paquete)
    salida = {}
    curvas = go.Figure()
    caidas = go.Figure()
    for tipo, nombre, valores in principales:
        color = COLORES_SERIE[tipo]
        curvas.add_trace(go.Scatter(x=fechas, y=100 * valores / capital, name=nombre, line=dict(color=color, width=1.6)))
        caidas.add_trace(go.Scatter(x=fechas, y=100 * metricas.drawdown(np.concatenate([[capital], valores]))[1:], name=nombre,
                                    line=dict(color=color, width=1.3)))
    for bloque in ("validacion", "prueba"):
        inicio = (paquete["evidencia_tecnica"] or {}).get("particiones", {}).get(bloque)
        if inicio:
            curvas.add_vline(x=inicio[0], line=dict(color="#555", dash="dash", width=1))
            curvas.add_annotation(x=inicio[0], y=1, yref="paper", showarrow=False, xanchor="left",
                                  text={"validacion": "inicio validación", "prueba": "inicio prueba"}[bloque])
    _eje_log(curvas, [100 * v / capital for _, _, v in principales])
    con_activa = any(c["tipo"] == "activa_experimental" for c in paquete["carteras"])
    salida["curvas"] = graficas.html("Base 100 (escala log): KN US Equity Core, gestión activa experimental y control" if con_activa
                                     else "Base 100 (escala log): KN US Equity Core y la cartera simulada",
                                     _layout(curvas, "Base 100 = capital inicial en USD; sin ganador declarado", 500, "Índice base 100"))
    salida["drawdown"] = graficas.html("Drawdown", _layout(caidas, "Caída desde el máximo previo (%)", 400, "%"))
    efectivo = go.Figure()
    for cartera in paquete["carteras"]:
        serie = paquete["series"]["efectivo_fraccion"].get(cartera["nombre"])
        if serie:
            efectivo.add_trace(go.Scatter(x=fechas, y=100 * np.array(serie, dtype=float), name=cartera["nombre"],
                                          line=dict(color=COLORES_SERIE[cartera["tipo"]], width=1.3)))
    efectivo.add_hline(y=30, line=dict(color="black", dash="dash"), annotation_text="objetivo 30% en rebalanceos (decisión interna)")
    salida["efectivo"] = graficas.html("Efectivo (% del patrimonio)", _layout(efectivo, "Efectivo al cierre", 360, "%"))
    pesos = _leer_csv(carpeta / "pesos.csv")
    concentracion = go.Figure()
    composiciones = []
    for cartera in paquete["carteras"]:
        filas = [f for f in pesos if f["cartera"] == cartera.get("nombre_en_archivos", cartera["nombre"])]
        if not filas:
            continue
        tickers = [c for c in filas[0] if c not in ("cartera", "fecha", "efectivo")]
        matriz = np.array([[float(f[t] or 0) for t in tickers] for f in filas])
        fechas_p = [f["fecha"] for f in filas]
        concentracion.add_trace(go.Scatter(x=fechas_p, y=100 * matriz.max(axis=1), name=cartera["nombre"],
                                           line=dict(color=COLORES_SERIE[cartera["tipo"]], width=1.2)))
        figura = go.Figure()
        for c, ticker in enumerate(tickers):
            columna = matriz[:, c]
            if not (columna > 0).any():
                continue
            ventana = columna > 0
            ventana[1:] |= columna[:-1] > 0
            ventana[:-1] |= columna[1:] > 0
            figura.add_trace(go.Scatter(x=np.array(fechas_p)[ventana], y=np.round(100 * columna[ventana], 3), name=ticker,
                                        stackgroup="pesos", stackgaps="infer zero", showlegend=False,
                                        line=dict(width=0.3, color=PALETA[c % 10]), hovertemplate=f"{ticker}: %{{y:.2f}}%<extra></extra>"))
        figura.add_trace(go.Scatter(x=fechas_p, y=[100 * float(f["efectivo"]) for f in filas], name="Efectivo USD",
                                    stackgroup="pesos", line=dict(width=0.5, color="#bbbbbb")))
        _layout(figura, "% del patrimonio al cierre; cursor para ver cada instrumento", 400, "%")
        figura.update_layout(hovermode="closest")
        composiciones.append(graficas.html(f"Pesos y efectivo históricos: {cartera['nombre']}", figura))
    solo_etf = all((c.get("concentracion") or {}).get("acciones_en_cartera", 1) == 0 for c in paquete["carteras"])
    concentracion.add_hline(y=20, line=dict(color="#c62828", dash="dash"),
                            annotation_text="20%: límite del reto por acción (referencia; aquí solo hay ETF)" if solo_etf else "límite del reto: 20% por acción")
    salida["concentracion"] = graficas.html("Concentración: peso máximo de un instrumento en cada sesión" if solo_etf
                                            else "Concentración: peso máximo por acción en cada sesión",
                                            _layout(concentracion, "Peso de la mayor posición sobre el patrimonio total (%)", 340, "%"))
    salida["composicion"] = "".join(composiciones)
    regimen = _leer_csv(carpeta / "regimenes.csv")
    control = next((c for c in paquete["carteras"] if c["tipo"] in BASES), None)
    if regimen and control and "cartera | agregado_tiempo_real" in regimen[0]:
        causal = np.array([float(f["cartera | agregado_tiempo_real"]) if f["cartera | agregado_tiempo_real"] not in ("", "nan") else np.nan for f in regimen])
        retro = np.array([float(f["cartera | curva_pasiva_retrospectiva"]) if f["cartera | curva_pasiva_retrospectiva"] not in ("", "nan") else np.nan for f in regimen])
        curva = np.array(paquete["series"]["patrimonio_usd"][control["nombre"]], dtype=float)
        salida["regimen"] = graficas.html(f"Régimen de la cartera ({'control' if control['tipo'] == 'control' else control['nombre']})", _figura_regimen(
            np.array([f["fecha"] for f in regimen], dtype="datetime64[D]"), 100 * curva / capital, causal, retro,
            "Bandas: régimen causal (tiempo real) del voto de cartera; franja inferior: retrospectivo (usa el futuro, solo descriptivo)"))
    operaciones = _leer_csv(carpeta / "operaciones.csv")
    if operaciones and "costo_usd" in operaciones[0]:
        costos = go.Figure()
        for cartera in paquete["carteras"]:
            propias = sorted((o["fecha_ejecucion"], float(o["costo_usd"])) for o in operaciones
                             if o["cartera"] == cartera.get("nombre_en_archivos", cartera["nombre"]) and o["costo_usd"] not in ("", None))
            if propias:
                costos.add_trace(go.Scatter(x=[f for f, _ in propias], y=np.cumsum([c for _, c in propias]), name=cartera["nombre"],
                                            line=dict(color=COLORES_SERIE[cartera["tipo"]], shape="hv")))
        salida["costos"] = graficas.html("Costos acumulados (USD)", _layout(costos, "Suma de costos de las operaciones registradas (USD)", 320, "USD"))
    else:
        salida["costos"] = "<h4>Costos acumulados (USD)</h4>" + _vacio("No disponible: operaciones.csv sin columna costo_usd en esta corrida.")
    return salida


def _detalle_instrumentos(paquete: dict, detalle: dict | None) -> str:
    """B5: selector de cartera y ticker; datos propios del producto incrustados (sin fetch)."""
    pid = paquete["product_id"]
    if not detalle or not detalle.get("carteras"):
        return _vacio("Detalle por instrumento no disponible en los artefactos de la corrida.")
    nulos = []
    datos = json.dumps(contratos.a_json(detalle, "$", nulos), ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("</", "<\\/")
    opciones = "".join(f"<option value='{html.escape(n)}'>{html.escape(n)}</option>" for n in detalle["carteras"])
    tablas = ""
    formatos = {k: "{:,.2f}" for k in ("comprado_usd", "vendido_usd", "dividendos_usd", "costos_usd", "resultado_neto_usd", "valor_final_usd")}
    formatos["contribucion_pct_capital"] = "{:.2%}"
    for cartera in paquete["carteras"]:
        atr = cartera.get("contribuciones") or {}
        filas = [{k: (float(v) if isinstance(v, (int, float)) else v) for k, v in f.items()} for f in atr.get("filas", [])]
        if filas:
            tablas += (f"<details><summary>Operaciones, dividendos, costos y contribución por acción: {html.escape(cartera['nombre'])} "
                       f"({len(filas)} acciones)</summary>" + _tabla_html(filas, [
                           "ticker", "compras", "ventas", "eventos_corporativos", "comprado_usd", "vendido_usd", "dividendos_usd",
                           "costos_usd", "resultado_neto_usd", "contribucion_pct_capital", "valor_final_usd"], formatos
                       ).replace("<div class='tabla'>", "<div class='tabla alta'>", 1) + "</details>")
    return (
        "<p>Cada triángulo es una ejecución registrada de la cartera elegida (no señales): verde lleno = entrada, verde hueco = aumento, "
        "rojo hueco = reducción, rojo lleno = salida. Rombo morado: evento corporativo (no es compraventa). Fondo: régimen causal "
        "(tiempo real); franjas inferiores: causal y retrospectivo (usa el futuro). Las carteras no se mezclan.</p>"
        f"<div class='detalle' data-detalle='{pid}'>"
        f"<label for='{pid}-sel-cartera'><strong>Cartera:</strong></label> <select id='{pid}-sel-cartera' class='sel-cartera'>{opciones}</select> "
        f"<label for='{pid}-sel-ticker'><strong>Ticker:</strong></label> <select id='{pid}-sel-ticker' class='sel-ticker'></select>"
        f"<div class='graf-detalle' id='{pid}-graf-detalle' style='height:560px'></div><div class='tabla alta tabla-detalle'></div>"
        f"<script type='application/json' class='datos-detalle'>{datos}</script></div>" + tablas
    )


def _seccion_b(paquete: dict, carpeta: pathlib.Path | None, detalle: dict | None, graficas: _Graficas) -> str:
    """Vista de inversión (B1-B5)."""
    pid = paquete["product_id"]
    corrida = paquete.get("corrida") or {}
    if paquete["visualizable"]:
        contexto = (
            f"<p><strong>{html.escape(paquete['nombre'])}</strong>. Carteras: "
            + " ".join(f"<strong>{html.escape(c['nombre'])}</strong>: {html.escape(c['reglas'])}" for c in paquete["carteras"])
            + f" Periodo {corrida['periodo']['inicio']} a {corrida['periodo']['fin']}; capital inicial "
              f"{paquete['configuracion']['capital_inicial_usd']:,.0f} USD; benchmark KN US Equity Core.</p>"
            "<div class='aviso'>Simulación histórica, no una cuenta ni una recomendación. Limitaciones materiales: "
            + " ".join(html.escape(x) for x in paquete["limitaciones"]) + "</div>"
        )
        figuras = _figuras_producto(paquete, carpeta, graficas)
        con_activa = any(c["tipo"] == "activa_experimental" for c in paquete["carteras"])
        supuestos = "".join(f"<li>{html.escape(s)}</li>" for s in paquete.get("supuestos") or [])
        if supuestos:
            contexto += "<p><strong>Supuestos explícitos (no documentados por el motor):</strong></p><ul>" + supuestos + "</ul>"
        b2 = _tarjetas(paquete) + (
            "<p class='nota'>Control y gestión activa se reportan por separado, sobre la misma corrida." if con_activa
            else "<p class='nota'>Una sola cartera: " + html.escape(" ".join(c["reglas"] for c in paquete["carteras"]))
            + " No se inventa un comparable pasivo."
        ) + " «No disponible» indica un dato ausente (el motivo aparece al pasar el cursor).</p>"
        b3 = figuras["curvas"] + (
            "<p class='nota'>Mismos nombres y colores en todo el reporte: gris = KN, naranja = activa EXPERIMENTAL, azul = control. No se declara ganador.</p>"
            if con_activa else "<p class='nota'>Gris = KN US Equity Core (teórico, 100% invertido); azul = "
            + html.escape(", ".join(c["nombre"] for c in paquete["carteras"])) + ". No se declara ganador.</p>"
        )
        b4 = figuras["drawdown"] + figuras["efectivo"] + figuras["composicion"] + figuras["concentracion"] + figuras.get("regimen", "") + figuras["costos"] + (
            "<p class='nota'>Sector: el del motor externo y el del catálogo son clasificaciones <strong>actuales</strong>, no históricas; "
            "no se usan para límites ni se grafican como históricas.</p>")
        b5 = _detalle_instrumentos(paquete, detalle)
    elif paquete.get("entradas_motor"):
        partes_b = _b_configurado(paquete, graficas)
        contexto, b2, b3, b4, b5 = (partes_b[k] for k in ("contexto", "b2", "b3", "b4", "b5"))
    else:
        contexto = (
            f"<p class='en-preparacion'><strong>Producto en preparación.</strong> {html.escape(paquete['descripcion'])}</p>"
            f"<div class='aviso'>{html.escape(paquete['estado_motivo'])}. No se muestran curvas, posiciones ni operaciones: "
            "no existe una corrida de este producto.</div>"
        )
        b2 = _tarjetas_vacias()
        b3 = _vacio()
        b4 = _vacio()
        b5 = _vacio()
    partes = [
        ("1", "Contexto de la simulación", contexto),
        ("2", "Resumen de resultados", b2),
        ("3", "Comparación gráfica", b3),
        ("4", "Riesgo y composición", b4),
        ("5", "Detalle por instrumento", b5),
    ]
    cuerpo = "".join(f"<div class='sub' id='{pid}-b{n}'><h3>B{n}. {html.escape(t)}</h3>{c}</div>" for n, t, c in partes)
    return f"<section id='{pid}-b' aria-labelledby='{pid}-b-t'><h2 id='{pid}-b-t'>B. Vista de inversión</h2>{cuerpo}</section>"


# --- C. Evidencia técnica ----------------------------------------------------------------------------------------------

def _matriz(paquete: dict) -> str:
    """Matriz completa del reto con página, estado, evidencia, limitación y siguiente acción."""
    cuerpo = "".join(
        f"<tr><td>{html.escape(f['id'])}</td><td>{html.escape(f['requisito'])}</td><td>{html.escape(f['pagina'])}</td>"
        f"<td>{html.escape(f['origen'])}</td><td>{_estado_html(f['estado'])}"
        + (" <small>responsabilidad externa</small>" if f.get("responsabilidad_externa") else "")
        + f"</td><td class='texto'>{html.escape(f['evidencia'])}</td><td class='texto'>{html.escape(f['limitacion'])}</td>"
        f"<td class='texto'>{html.escape(f['siguiente_accion'])}</td></tr>"
        for f in paquete["cumplimiento"]
    )
    return (f"<div class='tabla'><table class='matriz'><thead><tr><th>ID</th><th>Requisito</th><th>Página</th><th>Origen</th><th>Estado</th>"
            f"<th>Evidencia</th><th>Limitación</th><th>Siguiente acción</th></tr></thead><tbody>{cuerpo}</tbody></table></div>")


def _seccion_c(paquete: dict) -> str:
    """Evidencia técnica para jueces (desplegable)."""
    pid = paquete["product_id"]
    ev = paquete.get("evidencia_tecnica")
    if ev is None and paquete.get("entradas_motor"):
        contenido = _c_configurado(paquete)
    elif ev is None:
        contenido = (
            f"<p><strong>No verificado:</strong> {html.escape(paquete['estado_motivo'])}. La evidencia técnica depende de una corrida.</p>"
            "<h4>Para activar el producto</h4><ol>" + "".join(f"<li>{html.escape(p)}</li>" for p in paquete["activacion"]) + "</ol>"
            "<p>Formato de entrada y procedimiento: docs/ALTA_PRODUCTO.md y docs/CONTRATO_RESULTADOS.md (plantilla v2 idéntica a TAVAN).</p>"
        )
    else:
        hipotesis = [h for h in ev["hipotesis"] if h]
        filas_h = [{"componente": h["componente"], "texto": h.get("texto"), "fecha_formulacion": h.get("fecha_formulacion") or "no disponible",
                    "previa": h.get("previa"), "nota": h.get("motivo_fecha", "")} for h in hipotesis]
        experimentos = [e for e in ev["experimentos"] if e]
        sensibilidad = [{k: (float(v) if k in ("cagr", "sharpe", "drawdown_maximo", "rotacion_anual", "costos_usd") and v not in ("", None) else v)
                         for k, v in f.items()} for f in ev.get("sensibilidad") or []]
        kn = ev["datos"].get("kn_verificacion") or {}
        contenido = (
            "<h4>Hipótesis y fecha de formulación</h4>" + _tabla_html(filas_h, ["componente", "texto", "fecha_formulacion", "previa", "nota"])
            + "<p class='nota'>Una hipótesis redactada después del backtest no se presenta como previa; una simulación histórica no es prueba prospectiva.</p>"
            + f"<h4>Origen del motor de pesos y reglas tácticas</h4><p>{html.escape((paquete.get('motor') or {}).get('procedencia', ''))}</p>"
            + "<ul>" + "".join(f"<li><strong>{html.escape(c['nombre'])}</strong>: {html.escape(c['reglas'])}</li>" for c in paquete["carteras"]) + "</ul>"
            + "<h4>Datos, cobertura, disponibilidad y sesgos</h4><ul>"
            + "".join(f"<li><strong>{k}</strong>: {html.escape(str(ev['datos'][k]))}</li>" for k in ("fuentes", "disponibilidad", "sesgos"))
            + f"<li><strong>cobertura</strong>: {html.escape(paquete['corrida']['cobertura'])}</li>"
            + (f"<li><details><summary>Rebalanceos excluidos del tramo ({len(ev.get('rebalanceos_excluidos') or [])}) y motivo</summary>"
               + _tabla_html(ev.get("rebalanceos_excluidos") or [], ["rebalanceo", "motivo"]) + "</details></li>")
            + (f"<li><strong>KN</strong>: fuente fijada = serie publicada; reconstrucción TE {kn.get('tracking_error_anual', float('nan')):.2%}, "
               f"correlación {kn.get('correlacion_diaria', float('nan')):.6f} (contraste, no sustituto).</li>" if kn else "")
            + "</ul><h4>Ejecución, costos, liquidez, efectivo y límites</h4><ul>"
            + "".join(f"<li><strong>{k}</strong>: {html.escape(v)}</li>" for k, v in ev["ejecucion"].items()) + "</ul>"
            + "<h4>Particiones y periodos ya observados</h4>"
            + _tabla_html([{"bloque": b, "inicio": v[0], "fin": v[1]} for b, v in ev["particiones"].items()], ["bloque", "inicio", "fin"])
            + f"<p>{html.escape(ev['periodos_observados'])}</p>"
            + "<h4>Experimentos (incluidos resultados negativos)</h4>" + _tabla_html(experimentos, ["nombre", "resultado", "detalle"])
            + ("<h4>Sensibilidad del control</h4>" if any(c["tipo"] == "control" for c in paquete["carteras"])
               else "<h4>Sensibilidad de la reproducción de pesos</h4>") + _tabla_html(sensibilidad, ["parametro", "valor", "cagr", "sharpe", "drawdown_maximo", "costos_usd"], FORMATOS)
            + ("<h4>Atribución: exposición frente a sincronización (activa vs control)</h4>"
               + _tabla_html(ev.get("descomposicion_exposicion") or [], ["bloque", "escala_exposicion_k", "efecto_exposicion_cagr", "efecto_sincronizacion_cagr"], FORMATOS)
               if ev.get("descomposicion_exposicion") else "")
            + f"<h4>Metodología de alpha y beta</h4><p>{html.escape(ev['metodologia_alpha'])}</p>"
            + "<h4>Eventos corporativos y distribuciones</h4><ul>" + "".join(f"<li>{html.escape(v)}</li>" for v in ev["eventos"].values()) + "</ul>"
            + (("<h4>Eventos declarados: estado de evidencia y tratamiento</h4>"
                + _tabla_html(ev["eventos_clasificacion"]["declarados"],
                              ["ticker", "fecha", "tipo", "valor_inferido", "valor_oficial", "estado", "tratamiento", "abono_en_corrida", "monto_usd"], FORMATOS))
               if ev.get("eventos_clasificacion") else "")
            + _fuentes_externas(ev.get("fuentes_externas"))
            + "<h4>Conciliación, pruebas y reproducibilidad</h4><ul>"
            + "<li>La conciliación comprueba que la contabilidad cuadra; no prueba la exactitud económica de los insumos.</li>"
            + "".join(f"<li>{html.escape(n)}: conciliación {'aprobada' if (c or {}).get('aprobada') else 'no disponible'}"
                      + (f", diferencia {c['diferencia_usd']:.6f} USD" if c and c.get('diferencia_usd') is not None else "") + "</li>"
                      for n, c in ev["conciliacion"].items())
            + f"<li>{html.escape(ev['pruebas'])}</li><li>{html.escape(ev['reproducibilidad'])}</li></ul>"
            + f"<h4>Investment Lab: uso comprobado y brechas</h4><p>{html.escape(ev['lab'])}</p>"
            + "<h4>Validaciones de la corrida</h4>" + _tabla_html(ev["validaciones"], ["control", "estado", "detalle"])
        )
    return (
        f"<section id='{pid}-c' aria-labelledby='{pid}-c-t'><details class='seccion'><summary id='{pid}-c-t'>C. Evidencia técnica para jueces</summary>"
        f"<div class='cuerpo'>{contenido}<h4 id='{pid}-matriz'>Matriz completa del reto (ámbito operativo)</h4>{_matriz(paquete)}"
        "<p class='nota'>Páginas de la presentación del reto (docs/RETO_WEALTHTECH.md). No es dictamen del jurado.</p></div></details></section>"
    )


# --- D. Anexos ---------------------------------------------------------------------------------------------------------

def _seccion_d(paquete: dict, enlaces: dict) -> str:
    """Anexos y trazabilidad: configuración, versiones, manifiesto, descargas existentes, glosario, decisiones."""
    pid = paquete["product_id"]
    anexos = paquete["anexos"]
    corrida = paquete.get("corrida") or {}
    partes = []
    if corrida:
        partes.append(
            f"<h4>Corrida y versiones</h4><ul><li>run_id: <code>{html.escape(corrida['run_id'])}</code></li>"
            f"<li>Versión de datos: <code>{html.escape(str(corrida.get('version_datos')))}</code></li>"
            f"<li>Código: commit <code>{html.escape(str((corrida.get('version_codigo') or {}).get('commit')))}</code>, rama "
            f"{html.escape(str((corrida.get('version_codigo') or {}).get('rama')))} (con cambios sin commit)</li>"
            f"<li>Esquema: producto {html.escape(paquete['schema_version'])}; resultados de origen {html.escape(str(corrida.get('schema_origen')))}</li></ul>"
        )
    if anexos.get("configuracion_original"):
        original = anexos["configuracion_original"]
        nota = ("<p class='nota'>Texto guardado tal como se usó en la corrida (registro inmutable, no se modifica). Contiene una "
                "denominación anterior del producto; el nombre vigente es TAVAN.</p>" if DENOMINACION_ANTERIOR in original else "")
        partes.append("<details><summary>Configuración efectiva (YAML original)</summary>" + nota + "<pre>"
                      + html.escape(original) + "</pre></details>")
    if anexos.get("manifiesto_sha256"):
        filas = [{"archivo": k, "sha256": v} for k, v in anexos["manifiesto_sha256"].items()]
        partes.append(f"<details><summary>Manifiesto de fuentes (SHA-256, {len(filas)} archivos)</summary>" + _tabla_html(filas, ["archivo", "sha256"]) + "</details>")
    if enlaces:
        partes.append("<h4>Descargas JSON/CSV</h4><ul>" + "".join(
            f"<li><a href='{html.escape(ruta)}' download>{html.escape(nombre)}</a></li>" for nombre, ruta in enlaces.items()) + "</ul>")
    else:
        partes.append("<h4>Descargas</h4><p>No hay archivos de resultados: el producto no tiene corrida.</p>")
    if anexos.get("ejemplo_tecnico"):
        partes.append(f"<h4>Ejemplo técnico (no es resultado del producto)</h4><p>{html.escape(anexos['ejemplo_tecnico'])}</p>")
    partes.append("<details><summary>Glosario</summary><dl>" + "".join(
        f"<dt>{html.escape(a)}</dt><dd>{html.escape(b)}</dd>" for a, b in GLOSARIO) + "</dl></details>")
    partes.append(f"<h4>Decisiones y erratas</h4><p>{html.escape(anexos['decisiones'])}"
                  + (f"; {html.escape(anexos['erratas'])}" if anexos.get("erratas") else "") + ".</p>")
    partes.append("<h4>Limitaciones</h4><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in paquete["limitaciones"])
                  + "".join(f"<li>Advertencia: {html.escape(a['control'])}: {html.escape(a['detalle'])}</li>" for a in paquete["advertencias"]) + "</ul>")
    vigentes = [p for p in paquete.get("pendientes", []) if p["estado"] != "resuelto"]
    resueltos = [p for p in paquete.get("pendientes", []) if p["estado"] == "resuelto"]
    partes.append(
        f"<h4 id='{pid}-pendientes'>Trabajo pendiente ({len(vigentes)})</h4>"
        + _tabla_html([{"id": p["id"], "pendiente": p["titulo"], "estado": p["estado"], "detalle": p["detalle"], "corrida": p["corrida"],
                        "siguiente_accion": p["siguiente_accion"]} for p in vigentes],
                      ["id", "pendiente", "estado", "detalle", "corrida", "siguiente_accion"]).replace("<table>", "<table class='matriz'>")
        + (f"<details><summary>Resueltos con evidencia ({len(resueltos)})</summary>"
           + _tabla_html([{"id": p["id"], "resuelto": p["titulo"], "evidencia": p["evidencia"], "corrida": p["corrida"]} for p in resueltos],
                         ["id", "resuelto", "evidencia", "corrida"]) + "</details>" if resueltos else "")
    )
    nulos = paquete.get("motivos_nulos", {})
    if nulos:
        partes.append(f"<details><summary>Datos ausentes y su motivo ({len(nulos)})</summary>"
                      + _tabla_html([{"ruta": k, "motivo": v} for k, v in nulos.items()], ["ruta", "motivo"]) + "</details>")
    return (f"<section id='{pid}-d' aria-labelledby='{pid}-d-t'><details class='seccion'><summary id='{pid}-d-t'>D. Anexos y trazabilidad</summary>"
            f"<div class='cuerpo'>{''.join(partes)}</div></details></section>")


def panel_producto(paquete: dict, carpeta: pathlib.Path | None, detalle: dict | None, enlaces: dict, graficas: _Graficas) -> str:
    """Plantilla común de producto: A, B, C y D en este orden."""
    encabezado = (f"<h1 class='producto'>{html.escape(paquete['etiqueta'])}</h1>"
                  + (f"<p class='en-preparacion'><strong>{html.escape(ENCABEZADO_ESTADO.get(paquete['estado'], 'Sin resultados'))}</strong></p>"
                     if not paquete["visualizable"] else ""))
    return (encabezado + _seccion_a(paquete) + _seccion_b(paquete, carpeta, detalle, graficas)
            + _seccion_c(paquete) + _seccion_d(paquete, enlaces))


# --- FLUJO ---------------------------------------------------------------------------------------------------------------

def panel_flujo() -> str:
    """Explicación compartida del módulo (no es un producto)."""
    definicion = flujo.cargar()
    errores = flujo.validar(definicion)
    leyenda = "".join(f"<li><span class='fl-tipo fl-{t}'>{html.escape(x)}</span></li>" for t, x in definicion["tipos"].items())
    aviso = ("<div class='aviso'>El diagrama no coincide con el código: " + html.escape("; ".join(errores)) + "</div>" if errores else
             f"<p class='nota'>Validado contra el código por análisis estático: {len(definicion['nodos'])} nodos, {len(definicion['aristas'])} aristas, "
             f"versión {definicion['version']} ({definicion['actualizado']}). Fuente única editable: src/pensionadas/flujo.yaml.</p>")
    por_producto = {}
    for nodo in definicion["nodos"]:
        if nodo["alcance"] != "compartido":
            por_producto.setdefault(nodo["alcance"].upper(), []).append(nodo["titulo"])
    especificos = [f"{p}: {', '.join(t)}" for p, t in sorted(por_producto.items())]
    propuestos = [n["titulo"] for n in definicion["nodos"] if n["estado"] != "implementado"]
    return (
        "<h1 class='producto'>FLUJO</h1><p>Explicación compartida de cómo funciona el módulo y cómo se integra con un frontend. "
        "No es un producto, una estrategia ni una cartera.</p>"
        "<section id='flujo-1'><h2>1. Recorrido general</h2><p>Entradas → validaciones → pesos externos → control o capa táctica → "
        "ejecución simulada → contabilidad → métricas → entregables.</p>"
        f"<ul class='leyenda'>{leyenda}</ul>{aviso}<figure class='diagrama'>{flujo.svg(definicion)}</figure>"
        f"<p>Componentes específicos por producto: {html.escape('; '.join(especificos)) or 'ninguno'}. Todo lo demás es compartido "
        "(KHATAR usa sin cambios la validación, el motor de simulación, las métricas y la presentación). "
        f"Pasos propuestos (contorno punteado): {html.escape(', '.join(propuestos)) or 'ninguno; todos los nodos están implementados'}.</p></section>"
        "<section id='flujo-2'><h2>2. Detalle por etapa</h2><p>Entrada, transformación, función o módulo real, salida, controles y errores posibles.</p>"
        + flujo.detalles_html(definicion) + "</section>"
        "<section id='flujo-3'><h2>3. Integración de un nuevo producto (KIVUN, KHATAR)</h2>"
        "<ol><li>Registrar el motor en <code>src/pensionadas/productos.yaml</code> (id, versión, procedencia, hipótesis y fecha).</li>"
        "<li>Entregar los pesos externos: CSV <code>ticker, fecha_rebalanceo, peso_objetivo</code> con suma 1 por fecha (sin efectivo).</li>"
        "<li>Crear <code>config/&lt;producto&gt;.yaml</code> con <code>producto</code>, <code>cartera.modo: historica</code>, convención "
        "<code>suma_1_sin_efectivo</code>, datos con rol explícito y benchmark KN.</li>"
        "<li>Opcional: reglas tácticas fijadas y fechadas antes de correr (<code>config/experimentos_*.yaml</code>, modo fijo).</li>"
        "<li><code>uv run python -m pensionadas validar</code> y <code>correr</code>: la corrida escribe <code>producto.json</code> v2.</li>"
        "<li><code>uv run python -m pensionadas reporte --tavan … --kivun reports/&lt;run&gt;</code>: la pestaña se llena con la misma plantilla, sin cambiar el HTML.</li></ol>"
        "<p>Detalle: docs/ALTA_PRODUCTO.md.</p></section>"
        "<section id='flujo-4'><h2>4. Integración con un frontend</h2><ul>"
        "<li>API: <code>pensionadas.api.correr(yaml)</code>, <code>api.simular(yaml)</code>, <code>api.reporte(corridas, destino)</code>, "
        "<code>pensionadas.contrato_producto.producto_desde_corrida(carpeta)</code>.</li>"
        "<li>CLI (desde <code>operacion/</code>): <code>uv run python -m pensionadas validar | correr | reporte | auditar | calendario | flujo</code> "
        "(o el ejecutable <code>pensionadas</code> si el sistema lo permite).</li>"
        f"<li>Contratos: <code>producto.json</code> v{contrato_producto.SCHEMA_VERSION_PRODUCTO} (común a los tres productos), "
        f"<code>resultados.json</code> v{contratos.SCHEMA_VERSION} (por corrida), <code>detalle_instrumentos.json</code> y CSV "
        "(operaciones, pesos, posiciones, eventos, regímenes; columna <code>cartera</code>).</li>"
        "<li>El frontend no recalcula rendimientos ni reglas: muestra lo que trae el contrato y respeta <code>motivos_nulos</code>.</li>"
        "<li>Ejemplo mínimo (desde <code>operacion/</code>): <code>uv run python examples/ejemplo_programatico.py</code>.</li></ul>"
        "<p>Detalle: docs/GUIA_INTEGRACION_FRONTEND.md, docs/CONTRATO_RESULTADOS.md, docs/ESTRUCTURA_HTML.md.</p></section>"
        "<section id='flujo-5'><h2>5. Reproducibilidad</h2><ul>"
        "<li>Dependencias: Python ≥ 3.12, numpy, polars, plotly, pyyaml; versiones fijadas en <code>uv.lock</code>.</li>"
        "<li>Módulo en la carpeta <code>operacion/</code> del repositorio; instalación desde ahí: <code>uv sync</code>; prueba rápida sin datos: "
        "<code>uv run python -m pytest -q</code>.</li>"
        "<li>Datos requeridos (no versionados, en <code>../referencias/</code> o la ruta configurada en el YAML): precios del Data Curator/Sharadar, "
        "catálogo TICKERS, KN US Equity Core, DFF y pesos del motor.</li>"
        "<li>Ejecución sin IA ni claves de modelos; corrida determinista con manifiesto SHA-256 y versión de datos.</li>"
        "<li>Validación: <code>pensionadas validar</code>, <code>pensionadas flujo</code> y las pruebas.</li></ul></section>"
    )


SCRIPT_DETALLE = """
<script>
(function(){
  var COL = {'1':'#2e9e5b','-1':'#d0453a','0':'#9aa0a6'};
  var NOM = {'1':'Alcista','-1':'Bajista','0':'Lateral'};
  var SIM = {entrada:{s:'triangle-up',c:'#1a7f37',l:'Compra: entrada'}, aumento:{s:'triangle-up-open',c:'#1a7f37',l:'Compra: aumento'},
             reduccion:{s:'triangle-down-open',c:'#c62828',l:'Venta: reducción'}, salida:{s:'triangle-down',c:'#c62828',l:'Venta: salida completa'}};
  function fmt(v, d){ return (v===null||v===undefined) ? 'No disponible' : Number(v).toLocaleString('es-MX',{minimumFractionDigits:d, maximumFractionDigits:d}); }
  function bandas(seg, y0, y1, op){
    var out = [];
    for (var i=0;i<seg.length;i++){ var x1 = (i+1<seg.length) ? seg[i+1][0] : seg[i][1];
      out.push({type:'rect', xref:'x', yref:'paper', x0:seg[i][0], x1:x1, y0:y0, y1:y1, fillcolor:COL[String(seg[i][2])], opacity:op, line:{width:0}, layer:'below'}); }
    return out;
  }
  document.querySelectorAll('[data-detalle]').forEach(function(caja){
    var TODO = JSON.parse(caja.querySelector('.datos-detalle').textContent);
    var selC = caja.querySelector('.sel-cartera'), sel = caja.querySelector('.sel-ticker');
    var graf = caja.querySelector('.graf-detalle'), tabla = caja.querySelector('.tabla-detalle');
    var D = null, dibujado = false;
    function opciones(){
      D = TODO.carteras[selC.value];
      sel.innerHTML = Object.keys(D.tickers).sort().map(function(t){ var d=D.tickers[t], ev=(d.eventos||[]).length;
        return '<option value="'+t+'">'+t+' ('+d.operaciones.length+' operaciones'+(ev? ', '+ev+' eventos':'')+')</option>'; }).join('');
    }
    function dibujar(t){
      var d = D.tickers[t]; if (!d) return; dibujado = true;
      var trazas = [{x:D.fechas, y:d.precio, type:'scatter', mode:'lines', name:'Cierre ajustado por splits (USD)', line:{color:'#1f2d3d', width:1.2}, connectgaps:false}];
      ['entrada','aumento','reduccion','salida'].forEach(function(tipo){
        var ops = d.operaciones.filter(function(o){return o.tipo===tipo;}); if (!ops.length) return;
        trazas.push({x:ops.map(function(o){return o.fecha_ejecucion;}), y:ops.map(function(o){return o.precio_escala;}), type:'scatter', mode:'markers',
          name:SIM[tipo].l+' ('+ops.length+')', marker:{symbol:SIM[tipo].s, size:13, color:SIM[tipo].c, line:{width:2, color:SIM[tipo].c}},
          customdata: ops.map(function(o){return [o.fecha_senal, o.fecha_ejecucion, fmt(o.cantidad,4), fmt(o.precio_real,2), fmt(o.costo,2), o.motivo];}),
          hovertemplate:'<b>'+SIM[tipo].l+'</b><br>Señal: %{customdata[0]}<br>Ejecución: %{customdata[1]}<br>Cantidad: %{customdata[2]}<br>Precio real: %{customdata[3]} USD<br>Costos: %{customdata[4]} USD<br>Motivo: %{customdata[5]}<extra></extra>'});
      });
      ['entrega','recepcion'].forEach(function(papel){
        var evs = (d.eventos||[]).filter(function(e){return e.papel===papel && e.y!==null;}); if (!evs.length) return;
        trazas.push({x:evs.map(function(e){return e.fecha;}), y:evs.map(function(e){return e.y*1.10;}), type:'scatter', mode:'markers',
          name:(papel==='entrega'?'Evento corporativo: entrega':'Evento corporativo: acciones recibidas'), marker:{symbol:(papel==='entrega'?'diamond':'diamond-open'), size:14, color:'#7b2cbf', line:{width:2,color:'#7b2cbf'}},
          customdata: evs.map(function(e){return [e.fecha, e.detalle, e.estado];}), hovertemplate:'<b>Evento corporativo</b><br>%{customdata[0]}<br>%{customdata[1]}<br>Estado: %{customdata[2]}<extra></extra>'});
      });
      ['1','-1','0'].forEach(function(c){ trazas.push({x:[null], y:[null], type:'scatter', mode:'markers', marker:{symbol:'square', size:12, color:COL[c]}, name:'Régimen '+NOM[c]}); });
      var formas = bandas(d.causal, 0.22, 1, 0.18).concat(bandas(d.causal, 0.10, 0.15, 0.9)).concat(bandas(d.retro, 0.02, 0.07, 0.9));
      Plotly.react(graf, trazas, {title:{text:t+': precio, operaciones y régimen'}, height:560, margin:{l:160,r:20,t:50,b:40}, yaxis:{domain:[0.22,1], type:'log', title:{text:'USD (escala split, log)'}},
        shapes:formas, hovermode:'closest', legend:{orientation:'h', y:-0.08},
        annotations:[{xref:'paper', yref:'paper', x:-0.01, y:0.125, xanchor:'right', text:'Causal (tiempo real)', showarrow:false, font:{size:11}},
                     {xref:'paper', yref:'paper', x:-0.01, y:0.045, xanchor:'right', text:'Retrospectivo (usa futuro)', showarrow:false, font:{size:11}}]},
        {displaylogo:false, responsive:true});
      tabla.innerHTML = '<table><caption>Operaciones de '+t+' en '+selC.value+'</caption><thead><tr><th>Señal</th><th>Ejecución</th><th>Tipo</th><th>Cantidad</th><th>Precio real USD</th><th>Costos USD</th><th>Motivo</th></tr></thead><tbody>'
        + d.operaciones.map(function(o){ return '<tr><td>'+o.fecha_senal+'</td><td>'+o.fecha_ejecucion+'</td><td>'+o.tipo+'</td><td class="num">'+fmt(o.cantidad,4)+'</td><td class="num">'+fmt(o.precio_real,2)+'</td><td class="num">'+fmt(o.costo,2)+'</td><td>'+o.motivo+'</td></tr>'; }).join('') + '</tbody></table>';
    }
    opciones();
    sel.addEventListener('change', function(){ dibujar(sel.value); });
    selC.addEventListener('change', function(){ var a = sel.value; opciones(); if (D.tickers[a]) sel.value = a; dibujar(sel.value); });
    var panel = caja.closest('[role=tabpanel]');
    function asegurar(){ if (!dibujado && panel && !panel.hidden && window.Plotly) dibujar(sel.value); }
    document.querySelectorAll('[role=tab]').forEach(function(tab){ tab.addEventListener('click', asegurar); tab.addEventListener('keydown', function(){ setTimeout(asegurar, 0); }); });
    asegurar();
  });
})();
</script>"""

ESTILO_PRODUCTO = """
h1.producto{font-size:1.4rem;margin:10px 0 4px} h2{font-size:1.15rem;margin:16px 0 8px;border-bottom:1px solid #dde3ea;padding-bottom:4px}
h4{font-size:.98rem;margin:14px 0 6px} .sub{margin:6px 0 14px}
.seccion-a table.requisitos th[scope=row]{background:#fff;font-weight:600;white-space:normal;min-width:200px}
.seccion-a table.requisitos td{white-space:normal}
.vacio{border:1px dashed #9aa6b2;border-radius:6px;padding:28px 16px;text-align:center;color:#4a5866;background:#f8fafc;margin:8px 0}
.nd{color:#6b7785;font-style:italic} .en-preparacion{font-size:1.05rem;color:#7a4f00}
"""


def _enlaces(paquete: dict, carpeta: pathlib.Path | None, carpeta_producto: pathlib.Path, destino: pathlib.Path) -> dict:
    """Descargas existentes con rutas relativas al HTML (nunca absolutas)."""
    if not paquete["visualizable"] or carpeta is None:
        return {}
    salida = {"producto.json (contrato v2)": os.path.relpath(carpeta_producto / "producto.json", destino).replace("\\", "/")}
    if (carpeta_producto / "detalle_instrumentos.json").exists():
        salida["detalle_instrumentos.json"] = os.path.relpath(carpeta_producto / "detalle_instrumentos.json", destino).replace("\\", "/")
    for nombre in paquete["anexos"]["descargas"]:
        if nombre in ("producto.json", "detalle_instrumentos.json"):
            continue
        if (carpeta / nombre).exists():
            salida[nombre] = os.path.relpath(carpeta / nombre, destino).replace("\\", "/")
    return salida


def renderizar(corridas: dict, destino: pathlib.Path, nombre_html: str = "index.html") -> pathlib.Path:
    """Escribe el HTML de 4 pestañas y los contratos v2 en `destino`; `corridas` = {product_id: carpeta | None}.

    No simula: cada producto con corrida se construye desde su carpeta guardada; los demás quedan en preparación.
    """
    from pensionadas import productos

    destino = pathlib.Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    graficas = _Graficas()
    pestanas = []
    paneles = []
    for indice, pid in enumerate(productos.ids()):
        carpeta = corridas.get(pid)
        carpeta = pathlib.Path(carpeta) if carpeta else None
        config_producto = None
        if carpeta is not None and carpeta.suffix in (".yaml", ".yml"):
            # Producto con motor integrado y configuración, sin corrida: se valida sin simular.
            config_producto, carpeta = carpeta, None
            paquete = contrato_producto.producto_configurado(config_producto)
            if paquete["product_id"] != pid:
                mensaje = f"La configuración {config_producto.name} es del producto {paquete['product_id']}, no de {pid}"
                raise ValueError(mensaje)
            detalle = None
        elif carpeta is not None:
            paquete = contrato_producto.producto_desde_corrida(carpeta)
            if paquete["product_id"] != pid:
                mensaje = f"La corrida {carpeta.name} es del producto {paquete['product_id']}, no de {pid}"
                raise ValueError(mensaje)
            detalle = (contrato_producto.renombrar_detalle(contrato_producto.detalle_desde_corrida(carpeta), pid, carpeta)
                       if paquete["visualizable"] else None)
        else:
            paquete = contrato_producto.producto_sin_corrida(pid)
            detalle = None
        carpeta_producto = destino / "productos" / pid
        contrato_producto.escribir(paquete, carpeta_producto, detalle)
        enlaces = _enlaces(paquete, carpeta, carpeta_producto, destino)
        if config_producto is not None:
            enlaces = {"producto.json (contrato v2)": os.path.relpath(carpeta_producto / "producto.json", destino).replace("\\", "/")}
            from pensionadas.config import cargar_configuracion

            for ruta in (config_producto.resolve(), cargar_configuracion(config_producto).archivo_cartera):
                if ruta.exists():
                    enlaces[ruta.name] = os.path.relpath(ruta, destino.resolve()).replace("\\", "/")
        seleccionada = indice == 0
        pestanas.append(
            f"<button role='tab' id='tab-{pid}' aria-selected='{'true' if seleccionada else 'false'}' aria-controls='panel-{pid}' "
            f"tabindex='{0 if seleccionada else -1}'>{html.escape(paquete['etiqueta'])}</button>"
        )
        paneles.append(
            f"<section role='tabpanel' id='panel-{pid}' aria-labelledby='tab-{pid}' data-producto='{pid}'{'' if seleccionada else ' hidden'}>"
            f"{panel_producto(paquete, carpeta, detalle, enlaces, graficas)}</section>"
        )
    pestanas.append("<button role='tab' id='tab-flujo' aria-selected='false' aria-controls='panel-flujo' tabindex='-1'>FLUJO</button>")
    paneles.append(f"<section role='tabpanel' id='panel-flujo' aria-labelledby='tab-flujo' hidden>{panel_flujo()}</section>")
    documento = (
        "<!doctype html><html lang='es'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>Productos TAVAN, KIVUN y KHATAR</title><style>{ESTILO}{ESTILO_PESTANAS}{ESTILO_PRODUCTO}</style></head><body>"
        "<p class='nota'>Módulo operativo de backtest en USD. Simulaciones históricas: no son cuentas, órdenes ni recomendaciones. "
        "Funciona sin internet ni servidor. Cambiar de pestaña no ejecuta simulaciones ni modifica datos.</p>"
        "<div class='pestanas' role='tablist' aria-label='Productos y flujo'>" + "".join(pestanas) + "</div>"
        + "".join(paneles) + SCRIPT_DETALLE + SCRIPT_PESTANAS + "</body></html>"
    )
    ruta = destino / nombre_html
    ruta.write_text(documento, encoding="utf-8")
    return ruta
