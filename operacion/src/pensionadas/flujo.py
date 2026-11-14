"""Diagrama FLUJO: carga, validación estática y renderizado local de `flujo.yaml`.

La validación no importa ningún módulo (evita efectos secundarios): analiza con `ast` los archivos fuente y
comprueba que cada función o clase citada en un nodo "implementado" exista como definición de nivel superior
(o `Clase.metodo`). El SVG se genera sin bibliotecas externas ni recursos de red.
"""

from __future__ import annotations

import ast
import html
import pathlib

import yaml

__all__ = [
    "RUTA_FLUJO",
    "cargar",
    "detalles_html",
    "markdown",
    "svg",
    "validar",
]

RUTA_FLUJO = pathlib.Path(__file__).with_name("flujo.yaml")
ANCHO_NODO = 186
ALTO_NODO = 34
ESTADOS = {"implementado", "propuesto"}
COLORES = {
    "externa": ("#eef6ee", "#2e7d32"),
    "calculo": ("#eef3fa", "#1f5fa8"),
    "rama": ("#fff7e8", "#b26a00"),
    "error": ("#fdecec", "#c62828"),
    "salida": ("#f3ecfa", "#6a3fa0"),
}


def cargar(ruta: pathlib.Path = RUTA_FLUJO) -> dict:
    """Lee la definición del flujo."""
    return yaml.safe_load(pathlib.Path(ruta).read_text(encoding="utf-8"))


def _definiciones(ruta_modulo: pathlib.Path) -> set:
    """Nombres definidos en un módulo: funciones y clases de nivel superior y `Clase.metodo`."""
    arbol = ast.parse(ruta_modulo.read_text(encoding="utf-8"))
    nombres = set()
    for nodo in arbol.body:
        if isinstance(nodo, (ast.FunctionDef, ast.ClassDef)):
            nombres.add(nodo.name)
        if isinstance(nodo, ast.ClassDef):
            for interno in nodo.body:
                if isinstance(interno, ast.FunctionDef):
                    nombres.add(f"{nodo.name}.{interno.name}")
    return nombres


def validar(definicion: dict, carpeta_paquete: pathlib.Path | None = None) -> list:
    """Lista de errores (vacía si el diagrama es consistente con el código)."""
    carpeta = pathlib.Path(carpeta_paquete or RUTA_FLUJO.parent)
    errores = []
    ids = [n["id"] for n in definicion["nodos"]]
    if len(ids) != len(set(ids)):
        errores.append("ids de nodo duplicados")
    for nodo in definicion["nodos"]:
        for campo in ("titulo", "tipo", "estado", "modulo", "funciones", "entrada", "transformacion", "salida", "validaciones",
                      "errores", "alcance"):
            if not nodo.get(campo):
                errores.append(f"{nodo['id']}: falta '{campo}'")
        if nodo.get("tipo") not in COLORES:
            errores.append(f"{nodo['id']}: tipo desconocido {nodo.get('tipo')}")
        if nodo.get("estado") not in ESTADOS:
            errores.append(f"{nodo['id']}: estado desconocido {nodo.get('estado')}")
        if nodo.get("estado") != "implementado":
            continue
        ruta = carpeta / f"{nodo['modulo']}.py"
        if not ruta.exists():
            errores.append(f"{nodo['id']}: no existe el módulo {nodo['modulo']}")
            continue
        definidas = _definiciones(ruta)
        for funcion in nodo["funciones"]:
            if funcion not in definidas:
                errores.append(f"{nodo['id']}: {nodo['modulo']}.{funcion} no está definida")
    conectados = set()
    for arista in definicion["aristas"]:
        if len(arista) > 3 and arista[3] not in ("recta", "codo", "izquierda", "bucle"):
            errores.append(f"ruta desconocida en la arista {arista[:2]}: {arista[3]}")
        for extremo in arista[:2]:
            if extremo not in ids:
                errores.append(f"arista con nodo inexistente: {extremo}")
            conectados.add(extremo)
    for identificador in ids:
        if identificador not in conectados:
            errores.append(f"nodo sin aristas: {identificador}")
    return errores


def _centro(nodo: dict) -> tuple:
    """Coordenadas del centro de un nodo."""
    return (nodo["x"] + ANCHO_NODO / 2, nodo["y"] + ALTO_NODO / 2)


def _borde(origen: dict, destino: dict) -> list:
    """Puntos de salida y llegada en los bordes de las cajas, según la dirección dominante."""
    ox, oy = _centro(origen)
    dx, dy = _centro(destino)
    if abs(dx - ox) >= abs(dy - oy) * 1.2:
        signo = 1 if dx > ox else -1
        return [ox + signo * ANCHO_NODO / 2, oy, dx - signo * ANCHO_NODO / 2, dy]
    signo = 1 if dy > oy else -1
    return [ox, oy + signo * ALTO_NODO / 2, dx, dy - signo * ALTO_NODO / 2]


def svg(definicion: dict) -> str:
    """SVG del diagrama con nodos enlazados a sus detalles (`#nodo-<id>`)."""
    lienzo = definicion["lienzo"]
    nodos = {n["id"]: n for n in definicion["nodos"]}
    partes = [
        f"<svg viewBox='0 0 {lienzo['ancho']} {lienzo['alto']}' role='img' xmlns='http://www.w3.org/2000/svg' "
        "aria-labelledby='flujo-titulo flujo-desc'>",
        "<title id='flujo-titulo'>Flujo de información de la corrida</title>",
        "<desc id='flujo-desc'>Entradas, versionado, validaciones, bucle diario del motor (interés y eventos, ejecución "
        "en apertura, valuación, rebalanceo externo, control y capa activa con EMA, objetivos) y cierre (conciliación, "
        "métricas, atribución, cumplimiento y exportaciones).</desc>",
        "<defs><marker id='punta' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' "
        "orient='auto-start-reverse'><path d='M0,0 L10,5 L0,10 z' fill='#40505f'/></marker></defs>",
    ]
    for banda in definicion["bandas"]:
        partes.append(
            f"<rect x='4' y='{banda['y']}' width='{lienzo['ancho'] - 8}' height='{banda['alto']}' rx='10' "
            "fill='none' stroke='#b8c2cc' stroke-dasharray='6 4'/>"
            f"<text x='{lienzo['ancho'] - 12}' y='{banda['y'] + 16}' text-anchor='end' class='fl-banda'>"
            f"{html.escape(banda['titulo'])}</text>"
        )
    for arista in definicion["aristas"]:
        origen, destino = nodos[arista[0]], nodos[arista[1]]
        ruta = arista[3] if len(arista) > 3 else "recta"
        etiqueta = html.escape(arista[2]) if len(arista) > 2 else ""
        clase = "fl-rama" if destino["tipo"] in ("rama", "error") else "fl-linea"
        ox, oy = _centro(origen)
        dx, dy = _centro(destino)
        if ruta == "codo":
            # Baja desde el borde inferior del origen, cruza sobre la fila del destino y entra por arriba.
            nivel = destino["y"] - 12
            camino = f"M{ox},{origen['y'] + ALTO_NODO} V{nivel} H{dx} V{destino['y']}"
            partes.append(f"<path d='{camino}' class='{clase}' fill='none' marker-end='url(#punta)'/>")
            partes.append(f"<text x='{ox + 4}' y='{nivel - 4}' class='fl-etiqueta'>{etiqueta}</text>")
            continue
        if ruta == "izquierda":
            camino = f"M{origen['x']},{oy} H{origen['x'] - 9} V{dy} H{destino['x']}"
            partes.append(f"<path d='{camino}' class='{clase}' fill='none' marker-end='url(#punta)'/>")
            partes.append(f"<text x='{destino['x'] + 4}' y='{destino['y'] - 5}' class='fl-etiqueta'>{etiqueta}</text>")
            continue
        if ruta == "bucle":
            # Regreso del bucle diario: rodea las ramas por debajo y entra por el borde derecho del destino.
            nivel = nodo_y_max(nodos) + ALTO_NODO + 18
            entrada_x = destino["x"] + ANCHO_NODO
            camino = f"M{ox},{origen['y'] + ALTO_NODO} V{nivel} H{entrada_x + 10} V{dy + 9} H{entrada_x}"
            partes.append(f"<path d='{camino}' class='fl-bucle' marker-end='url(#punta)'/>")
            partes.append(
                f"<text x='{(ox + entrada_x) / 2}' y='{nivel - 4}' class='fl-etiqueta' text-anchor='middle'>"
                f"{etiqueta} (bucle diario)</text>"
            )
            continue
        x1, y1, x2, y2 = _borde(origen, destino)
        partes.append(f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' class='{clase}' marker-end='url(#punta)'/>")
        if etiqueta:
            partes.append(f"<text x='{(x1 + x2) / 2 + 4}' y='{(y1 + y2) / 2 - 4}' class='fl-etiqueta'>{etiqueta}</text>")
    for nodo in definicion["nodos"]:
        relleno, borde = COLORES[nodo["tipo"]]
        guion = " stroke-dasharray='4 3'" if nodo["estado"] == "propuesto" else ""
        partes.append(
            f"<a href='#nodo-{nodo['id']}' class='fl-nodo'><title>{html.escape(nodo['titulo'])}: "
            f"{html.escape(nodo['modulo'])}.{html.escape(', '.join(nodo['funciones']))} ({nodo['estado']})</title>"
            f"<rect x='{nodo['x']}' y='{nodo['y']}' width='{ANCHO_NODO}' height='{ALTO_NODO}' rx='6' fill='{relleno}' "
            f"stroke='{borde}' stroke-width='1.4'{guion}/>"
            f"<text x='{nodo['x'] + 8}' y='{nodo['y'] + 14}' class='fl-titulo'>{html.escape(nodo['titulo'])}</text>"
            f"<text x='{nodo['x'] + 8}' y='{nodo['y'] + 27}' class='fl-funcion'>{html.escape(_rotulo_funcion(nodo))}</text></a>"
        )
    partes.append("</svg>")
    return "".join(partes)


def _rotulo_funcion(nodo: dict) -> str:
    """`modulo.funcion` si cabe en la caja; si no, solo la función (el detalle muestra el módulo)."""
    completo = f"{nodo['modulo']}.{nodo['funciones'][0]}"
    return completo if len(completo) <= 30 else nodo["funciones"][0]


def nodo_y_max(nodos: dict) -> float:
    """Ordenada inferior de los nodos del bucle diario (banda B)."""
    return max(n["y"] for n in nodos.values() if n["y"] < 640)


def detalles_html(definicion: dict, evidencia: dict | None = None) -> str:
    """Detalles desplegables por nodo; `evidencia` = {R0x: estado} para mostrar el estado del requisito."""
    evidencia = evidencia or {}
    partes = []
    for nodo in definicion["nodos"]:
        requisitos = ", ".join(
            f"{r} ({evidencia[r]})" if r in evidencia else r for r in nodo.get("reto", [])
        )
        partes.append(
            f"<details class='fl-detalle' id='nodo-{nodo['id']}'><summary><span class='fl-tipo fl-{nodo['tipo']}'>"
            f"{html.escape(definicion['tipos'][nodo['tipo']])}</span> {html.escape(nodo['titulo'])} "
            f"<small>({nodo['estado']})</small></summary><dl>"
            f"<dt>Módulo y funciones</dt><dd><code>pensionadas.{html.escape(nodo['modulo'])}</code>: "
            f"{html.escape(', '.join(nodo['funciones']))}</dd>"
            f"<dt>Entrada</dt><dd>{html.escape(nodo['entrada'])}</dd>"
            f"<dt>Transformación</dt><dd>{html.escape(nodo['transformacion'])}</dd>"
            f"<dt>Salida</dt><dd>{html.escape(nodo['salida'])}</dd>"
            f"<dt>Controles</dt><dd>{html.escape(nodo['validaciones'])}</dd>"
            f"<dt>Errores posibles</dt><dd>{html.escape(nodo['errores'])}</dd>"
            f"<dt>Alcance</dt><dd>{'compartido por todos los productos' if nodo['alcance'] == 'compartido' else 'específico de ' + html.escape(nodo['alcance'].upper())}</dd>"
            f"<dt>Requisitos del reto relacionados</dt><dd>{html.escape(requisitos or 'ninguno')}</dd></dl></details>"
        )
    return "".join(partes)


def markdown(definicion: dict) -> str:
    """Tabla Markdown del flujo (para docs/FLUJO_OPERACION.md)."""
    lineas = [
        "| Nodo | Tipo | Estado | Alcance | Módulo.funciones | Entrada | Transformación | Salida | Controles | Errores posibles |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for nodo in definicion["nodos"]:
        celdas = [
            nodo["titulo"], nodo["tipo"], nodo["estado"], nodo["alcance"],
            f"`{nodo['modulo']}.{', '.join(nodo['funciones'])}`",
            nodo["entrada"], nodo["transformacion"], nodo["salida"], nodo["validaciones"], nodo["errores"],
        ]
        lineas.append("| " + " | ".join(c.replace("|", "/") for c in celdas) + " |")
    lineas.append("")
    lineas.append("Aristas (origen → destino [etiqueta]; la ruta solo afecta el dibujo):")
    lineas.append("")
    for arista in definicion["aristas"]:
        etiqueta = f" [{arista[2]}]" if len(arista) > 2 else ""
        lineas.append(f"- {arista[0]} → {arista[1]}{etiqueta}")
    return "\n".join(lineas) + "\n"
