"""Registro de productos (TAVAN, KIVUN, KHATAR). FLUJO no es un producto y no aparece aquí."""

from __future__ import annotations

import pathlib

import yaml

__all__ = [
    "ESTADOS_PENDIENTE",
    "RUTA_PENDIENTES",
    "RUTA_PRODUCTOS",
    "cargar",
    "con_gestion_activa",
    "configuracion_producto",
    "ficha",
    "formatear",
    "ids",
    "nombres",
    "pendientes",
    "version_de_corrida",
]

RUTA_PRODUCTOS = pathlib.Path(__file__).with_name("productos.yaml")
RUTA_PENDIENTES = pathlib.Path(__file__).with_name("pendientes.yaml")
# Estados admitidos de un pendiente. `parcial` es una ampliación compatible: sigue abierto (todo lo que no es
# `resuelto` es un pendiente abierto para el contrato v2 y el HTML).
ESTADOS_PENDIENTE = ("pendiente", "parcial", "resuelto")


def cargar(ruta: pathlib.Path = RUTA_PRODUCTOS) -> dict:
    """Registro completo (productos, ejemplos técnicos y pasos de activación)."""
    return yaml.safe_load(pathlib.Path(ruta).read_text(encoding="utf-8"))


def nombres() -> dict:
    """{id: nombre canónico} en el orden de las pestañas (sustituye a la lista fija que tenía config.py)."""
    return {p["id"]: p["nombre"] for p in cargar()["productos"]}


def con_gestion_activa() -> set:
    """Identificadores de los productos que declaran `capacidades.gestion_activa: true`."""
    return {p["id"] for p in cargar()["productos"] if (p.get("capacidades") or {}).get("gestion_activa") is True}


def formatear(valor: object, contexto: dict) -> object:
    """
    Sustituye marcadores `{clave}` de los textos declarados por un producto con valores calculados por la corrida.

    Un texto que es exactamente `{clave}` devuelve el valor tal cual (puede ser None); los marcadores desconocidos se
    dejan sin cambiar. Recorre listas y diccionarios.
    """
    if isinstance(valor, str):
        if valor.startswith("{") and valor.endswith("}") and valor[1:-1] in contexto:
            return contexto[valor[1:-1]]
        if "{" not in valor:
            return valor

        class _Conservar(dict):
            """Deja intactos los marcadores que el contexto no conoce."""

            def __missing__(self, clave: str) -> str:
                return "{" + clave + "}"

        try:
            return valor.format_map(_Conservar(contexto))
        except (ValueError, IndexError):
            return valor
    if isinstance(valor, list):
        return [formatear(v, contexto) for v in valor]
    if isinstance(valor, dict):
        return {k: formatear(v, contexto) for k, v in valor.items()}

    return valor


def ids() -> list:
    """Identificadores de producto en el orden de las pestañas."""
    return [p["id"] for p in cargar()["productos"]]


def pendientes(product_id: str | None = None) -> list:
    """Pendientes y resueltos de `pendientes.yaml`; con `product_id`, solo los que le aplican (incluye «todos»)."""
    registro = yaml.safe_load(RUTA_PENDIENTES.read_text(encoding="utf-8"))["pendientes"]
    for pendiente in registro:
        if pendiente.get("estado") not in ESTADOS_PENDIENTE:
            mensaje = f"pendientes.yaml: {pendiente.get('id')} tiene un estado no admitido {pendiente.get('estado')!r}"
            raise ValueError(mensaje)
    if product_id is None:
        return registro
    return [p for p in registro if "todos" in p["alcance"] or product_id in p["alcance"]]


def version_de_corrida(product_id: str, carpeta: pathlib.Path | None, archivo_cartera: object = None) -> dict | None:
    """
    Versión anterior del producto a la que pertenece una corrida guardada, o None si es de la versión vigente.

    Se decide por el archivo de cartera de la corrida (`parametros.archivo_cartera` de su resultados.json, o
    `archivo_cartera` al correr) frente a
    `versiones_anteriores[].archivos_cartera` del registro: así una corrida antigua se presenta con la ficha y los textos
    con que se hizo, y nunca con los de la estrategia nueva.
    """
    archivo = archivo_cartera or ""
    if carpeta is not None:
        resultados = pathlib.Path(carpeta) / "resultados.json"
        if not resultados.exists():
            return None
        import json

        archivo = (json.loads(resultados.read_text(encoding="utf-8")).get("parametros") or {}).get("archivo_cartera") or ""
    if not archivo:
        return None
    nombre = pathlib.PureWindowsPath(str(archivo)).name
    for version in ficha(product_id).get("versiones_anteriores") or []:
        if nombre in (version.get("archivos_cartera") or []):
            return version

    return None


def configuracion_producto(product_id: str, carpeta: pathlib.Path | None = None, archivo_cartera: object = None) -> dict:
    """
    Configuración explícita de un producto (`configuracion_producto` en productos.yaml); {} si el id no existe.

    Todo producto del registro debe declarar su archivo: si falta, ValueError (no se heredan textos de otro producto).

    Contiene el nombre y tipo de su cartera, supuestos, textos de evidencia, limitaciones, líneas del resumen de corrida
    y filas de la matriz del reto. Un producto sin archivo no hereda los de otro.
    """
    if product_id not in ids():
        return {}
    relativa = ficha(product_id, carpeta, archivo_cartera).get("configuracion_producto")
    if not relativa:
        mensaje = f"productos.yaml: el producto {product_id!r} no declara configuracion_producto"
        raise ValueError(mensaje)
    ruta = RUTA_PRODUCTOS.parents[2] / relativa
    contenido = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    if contenido.get("producto") != product_id:
        mensaje = f"{relativa}: declara producto {contenido.get('producto')!r}, no {product_id!r}"
        raise ValueError(mensaje)

    return contenido


def ficha(product_id: str, carpeta: pathlib.Path | None = None, archivo_cartera: object = None) -> dict:
    """Ficha documentada de un producto; con `carpeta` (corrida guardada) o `archivo_cartera` (al correr), la de su versión."""
    for producto in cargar()["productos"]:
        if producto["id"] == product_id:
            version = version_de_corrida(product_id, carpeta, archivo_cartera)
            if version is None:
                return producto
            sustituciones = {k: v for k, v in version.items() if k not in ("id", "archivos_cartera")}
            return {**producto, **sustituciones, "version_producto": version["id"]}
    mensaje = f"Producto desconocido: {product_id}"
    raise KeyError(mensaje)
