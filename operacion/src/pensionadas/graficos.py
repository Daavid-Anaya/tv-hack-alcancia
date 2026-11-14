"""
Utilidades gráficas y de estilo del HTML (plotly, tablas, pestañas), compartidas por `presentacion` y `reporte`.

Se separaron de `reporte.py` sin cambiar código para romper el ciclo de importación presentacion↔reporte
(docs/AUDITORIA_ARQUITECTURA.md, P4).
"""

from __future__ import annotations

import html

import numpy as np
import plotly.graph_objects as go
import plotly.subplots

from pensionadas import regimenes

__all__ = [
    "COLORES_REGIMEN",
    "ESTILO",
    "ESTILO_PESTANAS",
    "FORMATOS",
    "GLOSARIO",
    "NOMBRES_REGIMEN",
    "PALETA",
    "PORCENTAJE",
    "SCRIPT_PESTANAS",
    "_eje_log",
    "_figura_regimen",
    "_layout",
    "_tabla_html",
]

COLORES_REGIMEN = {regimenes.ALCISTA: "#2e9e5b", regimenes.BAJISTA: "#d0453a", regimenes.LATERAL: "#9aa0a6"}

NOMBRES_REGIMEN = {regimenes.ALCISTA: "Alcista", regimenes.BAJISTA: "Bajista", regimenes.LATERAL: "Lateral"}

PALETA = ["#1f5fa8", "#e07b00", "#2e9e5b", "#8e44ad", "#c0392b", "#16a085", "#7f8c8d", "#b8860b", "#34495e", "#d35400"]

def _layout(figura: go.Figure, titulo: str, alto: int = 420, eje_y: str = "") -> go.Figure:
    """Estilo común."""
    figura.update_layout(
        title=titulo,
        height=alto,
        margin=dict(l=60, r=20, t=50, b=40),
        template="plotly_white",
        legend=dict(orientation="h", y=-0.15),
        hovermode="x unified",
        yaxis_title=eje_y,
    )
    return figura

def _figura_regimen(fechas: np.ndarray, precio: np.ndarray, causal: np.ndarray, retrospectivo: np.ndarray, titulo: str) -> go.Figure:
    """Precio con bandas de régimen causal y franja comparativa causal/retrospectiva."""
    figura = plotly.subplots.make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.8, 0.2], vertical_spacing=0.04)
    tramos = regimenes.segmentos(fechas, causal)
    for indice, (inicio, fin, codigo) in enumerate(tramos):
        hasta = tramos[indice + 1][0] if indice + 1 < len(tramos) else fin
        figura.add_shape(
            type="rect", xref="x", yref="y domain", x0=str(inicio), x1=str(hasta), y0=0, y1=1,
            fillcolor=COLORES_REGIMEN[codigo], opacity=0.22, line_width=0, layer="below",
        )
    figura.add_trace(go.Scatter(x=fechas, y=precio, name="Precio con dividendos", line=dict(color="#1f2d3d", width=1.2), connectgaps=False), row=1, col=1)
    escala = [[0, COLORES_REGIMEN[-1]], [0.5, COLORES_REGIMEN[0]], [1, COLORES_REGIMEN[1]]]
    figura.add_trace(go.Heatmap(
        x=fechas, y=["Retrospectivo (usa futuro)", "Tiempo real"], z=np.vstack([retrospectivo, causal]),
        colorscale=escala, zmin=-1, zmax=1, showscale=False, hoverongaps=False,
        hovertemplate="%{x}<br>%{y}: %{z}<extra></extra>",
    ), row=2, col=1)
    for codigo, nombre in NOMBRES_REGIMEN.items():
        figura.add_trace(go.Scatter(x=[None], y=[None], mode="markers", marker=dict(size=12, color=COLORES_REGIMEN[codigo], symbol="square"), name=nombre))
    _eje_log(figura, [precio], row=1, col=1)
    figura.update_layout(plot_bgcolor="rgba(0,0,0,0)")
    figura.update_xaxes(showgrid=False, row=1, col=1)
    return _layout(figura, titulo, 460)

def _eje_log(figura: go.Figure, series: list, row: int | None = None, col: int | None = None) -> None:
    """Eje logarítmico con marcas 1-2-5 legibles en lugar de las etiquetas abreviadas de plotly."""
    valores = np.concatenate([np.asarray(s, dtype=float).ravel() for s in series])
    valores = valores[np.isfinite(valores) & (valores > 0)]
    if valores.size == 0:
        return
    marcas = []
    for exponente in range(int(np.floor(np.log10(valores.min()))), int(np.ceil(np.log10(valores.max()))) + 1):
        for base in (1, 2, 5):
            marca = base * 10.0 ** exponente
            if valores.min() / 1.5 <= marca <= valores.max() * 1.5:
                marcas.append(marca)
    textos = [f"{m:,.0f}" if m >= 1 else f"{m:g}" for m in marcas]
    argumentos = {"row": row, "col": col} if row is not None else {}
    figura.update_yaxes(type="log", tickvals=marcas, ticktext=textos, **argumentos)

def _tabla_html(filas: list, columnas: list, formatos: dict | None = None) -> str:
    """Tabla HTML simple."""
    formatos = formatos or {}
    cabecera = "".join(f"<th>{html.escape(c)}</th>" for c in columnas)
    cuerpo = []
    for fila in filas:
        celdas = []
        for c in columnas:
            valor = fila.get(c, "")
            if isinstance(valor, float) and c in formatos:
                texto = "n/d" if not np.isfinite(valor) else formatos[c].format(valor)
            elif isinstance(valor, float):
                texto = "n/d" if not np.isfinite(valor) else f"{valor:.4g}"
            else:
                texto = "" if valor is None else str(valor)
            clase = " class='num'" if isinstance(valor, (int, float)) and not isinstance(valor, bool) else ""
            celdas.append(f"<td{clase}>{html.escape(texto)}</td>")
        cuerpo.append("<tr>" + "".join(celdas) + "</tr>")
    return f"<div class='tabla'><table><thead><tr>{cabecera}</tr></thead><tbody>{''.join(cuerpo)}</tbody></table></div>"

PORCENTAJE = "{:.2%}"

FORMATOS = {
    "cagr": PORCENTAJE, "rendimiento_acumulado": PORCENTAJE, "volatilidad_anual": PORCENTAJE, "drawdown_maximo": PORCENTAJE,
    "tracking_error": PORCENTAJE, "alpha_anual": PORCENTAJE, "rotacion_anual": PORCENTAJE, "costos_anual_pct_patrimonio": "{:.3%}",
    "exposicion_media": PORCENTAJE, "efectivo_min": PORCENTAJE, "efectivo_medio": PORCENTAJE, "efectivo_max": PORCENTAJE,
    "sharpe": "{:.2f}", "sortino": "{:.2f}", "information_ratio": "{:.2f}", "beta": "{:.2f}", "alpha_t_nw": "{:.2f}",
    "costos_usd": "{:,.0f}", "anios": "{:.1f}", "sharpe_sin_regimen": "{:.2f}", "sharpe_con_regimen": "{:.2f}",
    "drawdown_sin_regimen": PORCENTAJE, "drawdown_con_regimen": PORCENTAJE, "rotacion_sin_regimen": PORCENTAJE,
    "rotacion_con_regimen": PORCENTAJE, "costos_sin_regimen": "{:.3%}", "costos_con_regimen": "{:.3%}",
    "cambios_por_anio": "{:.1f}", "coincidencia_con_retrospectivo": PORCENTAJE, "fraccion_alcista": PORCENTAJE,
    "fraccion_bajista": PORCENTAJE, "fraccion_lateral": PORCENTAJE, "retraso_mediano_sesiones": "{:.0f}",
    "escala_exposicion_k": "{:.2f}", "cagr_exposicion_equivalente": PORCENTAJE, "efecto_exposicion_cagr": PORCENTAJE,
    "efecto_sincronizacion_cagr": PORCENTAJE,
}

GLOSARIO = [
    ("Base 100", "Valor de la serie dividido entre el capital inicial, por 100."),
    ("Rendimiento acumulado", "Patrimonio final / capital inicial - 1."),
    ("CAGR", "Tasa anual compuesta: (1 + acumulado)^(1/años) - 1, con años = días naturales / 365.25."),
    ("Volatilidad", "Desviación estándar de rendimientos diarios por raíz de 252."),
    ("Sharpe", "Media / desviación estándar del rendimiento diario en exceso de DFF, por raíz de 252."),
    ("Drawdown máximo", "Peor caída desde un máximo previo del patrimonio."),
    ("Beta", "Pendiente de la regresión de excesos diarios de la serie sobre los de KN US Equity Core. Depende de la exposición invertida (el efectivo la reduce), de qué activos se tienen, de sus pesos y de cómo cambian en el tiempo."),
    ("Alpha", "Intercepto de esa regresión, anualizado por 252. No es la diferencia de CAGR, y un alpha positivo no demuestra habilidad: puede venir de factores omitidos (tamaño, momentum, calidad, sector) o del azar."),
    ("R²", "Fracción de la varianza de los excesos explicada por KN US Equity Core."),
    ("Tracking error e IR", "Desviación estándar anualizada (raíz de 252) de los rendimientos activos diarios (serie − KN) y su media anualizada dividida entre esa desviación. No son coeficientes de la regresión ni usan HAC."),
    ("Sortino", "Media del exceso diario sobre DFF / raíz de la media de los excesos negativos al cuadrado, por raíz de 252. Objetivo mínimo aceptable: DFF."),
    ("IC 95% (HAC)", "Estimador ± 1.96 errores estándar de Newey-West, robustos a heterocedasticidad y autocorrelación."),
    ("Rotación", "(Compras + ventas) / 2 / patrimonio medio / años."),
    ("Resultado realizado / no realizado", "Ganancia de lo vendido frente a su costo promedio / del valor final de lo que se conserva frente a su costo."),
    ("Contribución", "Resultado neto de una acción (realizado + no realizado + dividendos - costos) / capital inicial."),
    ("Régimen causal", "Etiqueta calculada solo con datos hasta cada cierre (ADX de Wilder y pendiente de media móvil)."),
    ("Régimen retrospectivo", "Etiqueta descriptiva que conoce picos y valles futuros; no puede usarse para decidir."),
]

SCRIPT_PESTANAS = """
<script>
(function(){
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role=tab]'));
  function activar(tab, foco){
    tabs.forEach(function(t){
      var sel = (t === tab);
      t.setAttribute('aria-selected', sel ? 'true' : 'false');
      t.tabIndex = sel ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !sel;
    });
    if (foco) tab.focus();
    if (window.Plotly) {
      document.getElementById(tab.getAttribute('aria-controls')).querySelectorAll('.js-plotly-plot').forEach(function(g){ Plotly.Plots.resize(g); });
    }
  }
  tabs.forEach(function(tab, i){
    tab.addEventListener('click', function(){ activar(tab, false); });
    tab.addEventListener('keydown', function(e){
      var j = null;
      if (e.key === 'ArrowRight') j = (i + 1) % tabs.length;
      if (e.key === 'ArrowLeft') j = (i - 1 + tabs.length) % tabs.length;
      if (e.key === 'Home') j = 0;
      if (e.key === 'End') j = tabs.length - 1;
      if (j !== null) { e.preventDefault(); activar(tabs[j], true); }
    });
  });
  function seguir(hash){
    if (!hash) return;
    var destino = document.getElementById(hash.slice(1));
    if (!destino) return;
    var panel = destino.closest('[role=tabpanel]');
    if (panel && panel.hidden) { activar(document.querySelector('[aria-controls=' + panel.id + ']'), false); }
    if (destino.tagName === 'DETAILS') destino.open = true;
    destino.scrollIntoView();
  }
  document.addEventListener('click', function(e){
    var a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (a) { e.preventDefault(); history.replaceState(null, '', a.getAttribute('href')); seguir(a.getAttribute('href')); }
  });
  seguir(location.hash);
})();
</script>"""

ESTILO_PESTANAS = """
.pestanas{display:flex;gap:4px;border-bottom:2px solid #1f5fa8;margin:12px 0 8px;position:sticky;top:0;background:#fff;z-index:5}
.pestanas button{font:600 1rem Segoe UI,Arial,sans-serif;padding:8px 22px;border:1px solid #c9d3de;border-bottom:none;background:#f3f6fa;
  color:#1f2d3d;border-radius:6px 6px 0 0;cursor:pointer}
.pestanas button[aria-selected=true]{background:#1f5fa8;color:#fff;border-color:#1f5fa8}
.pestanas button:focus-visible{outline:3px solid #e07b00;outline-offset:2px}
.estado{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12px;font-weight:600;border:1px solid}
.est-ok{background:#e8f5e9;color:#1b5e20;border-color:#2e7d32} .est-parcial{background:#fff8e1;color:#7a4f00;border-color:#b26a00}
.est-no{background:#fdecec;color:#8e1c1c;border-color:#c62828} .est-nv{background:#eceff1;color:#37474f;border-color:#78909c}
.est-fuera{background:#f3ecfa;color:#4a2a7a;border-color:#6a3fa0}
table.matriz td.texto{white-space:normal;min-width:220px;max-width:420px}
.fl-banda{font:600 12px Segoe UI,Arial,sans-serif;fill:#5b6b7b} .fl-titulo{font:600 11px Segoe UI,Arial,sans-serif;fill:#1f2d3d}
.fl-funcion{font:10px Consolas,monospace;fill:#3a4856} .fl-etiqueta{font:10px Segoe UI,Arial,sans-serif;fill:#5b6b7b}
.fl-linea{stroke:#40505f;stroke-width:1.2} .fl-rama{stroke:#b26a00;stroke-width:1.1;stroke-dasharray:5 3}
.fl-bucle{stroke:#1f5fa8;stroke-width:1.4;fill:none;stroke-dasharray:7 4} .fl-nodo:focus rect,.fl-nodo:hover rect{stroke-width:3}
.leyenda{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}
.fl-tipo{display:inline-block;padding:1px 8px;border-radius:4px;font-size:12px;border:1px solid}
.fl-externa{background:#eef6ee;border-color:#2e7d32} .fl-calculo{background:#eef3fa;border-color:#1f5fa8}
.fl-rama{background:#fff7e8;border-color:#b26a00} .fl-error{background:#fdecec;border-color:#c62828} .fl-salida{background:#f3ecfa;border-color:#6a3fa0}
[id]{scroll-margin-top:64px}
details.fl-detalle{border:1px solid #dde3ea;border-radius:6px;margin:4px 0;padding:2px 10px}
"""

ESTILO = """
body{font-family:Segoe UI,Arial,sans-serif;margin:0 auto;max-width:1300px;padding:16px;color:#1f2d3d;background:#fff}
h1{font-size:1.45rem;margin-bottom:4px} h3{font-size:1rem;margin:18px 0 6px}
.aviso{background:#fff4e5;border:1px solid #e07b00;padding:8px 12px;margin:10px 0;font-weight:600}
.kpis{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0} .kpis div{border:1px solid #dde3ea;border-radius:6px;padding:8px 12px;min-width:130px}
.kpis span{display:block;font-size:12px;color:#5b6b7b} .kpis b{font-size:1.1rem} .kpis small{display:block;font-size:11px;color:#5b6b7b} .nota{font-size:12px;color:#5b6b7b}
.grupos{display:flex;flex-direction:column;gap:6px} .grupo h4{margin:6px 0 2px;font-size:.95rem} .grupo .kpis{margin:4px 0}
.tabla{overflow-x:auto} .tabla.alta{max-height:520px;overflow:auto} table{border-collapse:collapse;font-size:12px} th,td{border:1px solid #ddd;padding:3px 6px;text-align:left;white-space:nowrap} td.num{text-align:right}
th{background:#f3f5f7;position:sticky;top:0}
pre{background:#f6f8fa;padding:10px;overflow-x:auto;font-size:12px}
details.seccion{border:1px solid #dde3ea;border-radius:6px;margin:10px 0;padding:0 12px} details.seccion>summary{font-size:1.08rem;font-weight:600;padding:10px 0;cursor:pointer}
details summary{cursor:pointer} .cuerpo{padding-bottom:12px} dt{font-weight:600;margin-top:6px} dd{margin-left:16px}
select{font-size:14px;padding:3px} .diagrama{margin:8px 0;max-width:1180px} .diagrama svg{width:100%;height:auto}
"""
