"""Pruebas de estructura del módulo: separación de pruebas, registro de productos e importaciones sin ciclos."""

import ast
import pathlib
import re

RAIZ = pathlib.Path(__file__).resolve().parents[1]
PAQUETE = RAIZ / "src" / "pensionadas"


def test_toda_prueba_que_se_omite_por_datos_es_de_integracion():
    """La prueba mínima (`-m "not integracion"`) no debe omitir nada: cada `skipif` va con el marcador integracion."""
    for archivo in sorted((RAIZ / "tests").glob("test_*.py")):
        if archivo.name == pathlib.Path(__file__).name:
            continue
        lineas = archivo.read_text(encoding="utf-8").splitlines()
        for numero, linea in enumerate(lineas):
            if "pytest.mark.skipif(" in linea and not linea.lstrip().startswith("omitir ="):
                anterior = lineas[numero - 1].strip() if numero else ""
                assert anterior == "@pytest.mark.integracion", f"{archivo.name}:{numero + 1} skipif sin @pytest.mark.integracion"
        texto = "\n".join(lineas)
        assert "pytest.skip(" not in texto, f"{archivo.name}: pytest.skip() dentro de una prueba; use el marcador integracion"
        assert not re.search(r"importorskip", texto), f"{archivo.name}: importorskip ocultaría una dependencia faltante"


def test_registro_unico_de_productos():
    """Identificadores, nombres y capacidades salen de productos.yaml; cada producto declara su archivo de configuración."""
    from pensionadas import config, productos

    registro = productos.cargar()["productos"]
    assert config.PRODUCTOS == {p["id"]: p["nombre"] for p in registro}
    assert config.PRODUCTOS_CON_GESTION_ACTIVA == {p["id"] for p in registro if p["capacidades"]["gestion_activa"]}
    for producto in registro:
        assert isinstance(producto["capacidades"]["gestion_activa"], bool), producto["id"]
        assert productos.configuracion_producto(producto["id"])["producto"] == producto["id"]
    codigo = "\n".join(p.read_text(encoding="utf-8") for p in PAQUETE.glob("*.py"))
    for identificador in productos.ids():
        for patron in (f'"{identificador}"', f"'{identificador}'"):
            assert patron not in codigo, f"literal de producto {patron} en el código: debe venir del registro"


def test_textos_neutros_sin_configuracion():
    """Un producto sin textos declarados recibe textos neutros, nunca los de TAVAN o KHATAR."""
    from pensionadas import cumplimiento, productos

    assert productos.formatear("Pendientes: {pendientes}.", {"pendientes": "SHPG"}) == "Pendientes: SHPG."
    assert productos.formatear("{resultado_anterior}", {"resultado_anterior": None}) is None
    assert productos.formatear("sin marcadores {desconocido}", {}) == "sin marcadores {desconocido}"
    assert cumplimiento.texto_producto("kivun", "clave_no_declarada", "neutro") == "neutro"
    assert cumplimiento.texto_producto("tavan", "volumen", "neutro") == "volumen de Sharadar con doble ajuste en algunos splits"


def _grafo_importaciones() -> dict:
    """Módulo → módulos de pensionadas que importa, incluidas las importaciones dentro de funciones."""
    grafo = {}
    for archivo in PAQUETE.glob("*.py"):
        nombre = archivo.stem
        destinos = set()
        for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
            if isinstance(nodo, ast.ImportFrom) and nodo.module and nodo.module.startswith("pensionadas"):
                if nodo.module == "pensionadas":
                    destinos.update(alias.name for alias in nodo.names)
                else:
                    destinos.add(nodo.module.split(".")[1])
            elif isinstance(nodo, ast.Import):
                destinos.update(a.name.split(".")[1] for a in nodo.names if a.name.startswith("pensionadas."))
        grafo[nombre] = {d for d in destinos if d != nombre and (PAQUETE / f"{d}.py").exists()}
    return grafo


def ciclos_de_importacion() -> list:
    """Ciclos del grafo de importaciones (cada uno como lista de módulos)."""
    grafo = _grafo_importaciones()
    ciclos = []
    for inicio in sorted(grafo):
        pila = [(inicio, [inicio])]
        while pila:
            actual, camino = pila.pop()
            for siguiente in sorted(grafo.get(actual, ())):
                if siguiente == inicio:
                    ciclo = camino
                    if min(ciclo) == inicio and ciclo not in ciclos:
                        ciclos.append(ciclo)
                elif siguiente not in camino and len(camino) < 8:
                    pila.append((siguiente, [*camino, siguiente]))
    return ciclos


def test_sin_ciclos_de_importacion_ni_api_dependiente_de_cli():
    """Ningún ciclo entre módulos (contando importaciones diferidas) y la API no importa la CLI."""
    grafo = _grafo_importaciones()
    assert "cli" not in grafo["api"], "pensionadas.api no debe depender de pensionadas.cli"
    assert ciclos_de_importacion() == []


def test_indice_central_tiene_un_solo_vigente():
    from pensionadas import indice

    contenido = indice.cargar_indice()
    assert indice.validar_indice(contenido) == []
    assert indice.vigente()["estado"] == "vigente"


def test_registro_de_reportes_y_metadatos_portables(tmp_path, monkeypatch):
    """Los LEEME solo dicen el estado al generarse; el índice marca un único vigente; fuera de reports/ no se registra."""
    import json

    from pensionadas import api, ejemplo_sintetico, indice

    real = indice.RUTA_INDICE.read_bytes()
    resultado = api.correr(ejemplo_sintetico.crear(tmp_path / "fixture"), tmp_path / "corridas")
    carpeta = pathlib.Path(resultado.ruta_json).parent
    metadatos = json.loads((carpeta / "metadatos_corrida.json").read_text(encoding="utf-8"))
    assert metadatos["run_id"] == resultado.run_id
    for ruta in [metadatos["cartera"], *metadatos["datos"].values()]:
        assert ruta is None or not pathlib.PurePath(ruta).is_absolute(), ruta
    # Fuera de operacion/reports/: metadatos y LEEME, pero el índice real no cambia.
    api.reporte({"tavan": carpeta}, tmp_path / "reporte_externo", vigente=True)
    assert indice.RUTA_INDICE.read_bytes() == real
    leeme = (tmp_path / "reporte_externo" / "LEEME.txt").read_text(encoding="utf-8")
    assert "NO indica el estado actual" in leeme
    # Dentro de una raíz simulada: el nuevo vigente desplaza al anterior y queda uno solo.
    monkeypatch.setattr(indice, "RAIZ_PROYECTO", tmp_path)
    ruta_indice = tmp_path / "indice.yaml"
    (tmp_path / "reports" / "a").mkdir(parents=True)
    (tmp_path / "reports" / "b").mkdir(parents=True)
    indice.registrar_reporte(tmp_path / "reports" / "a", {"tavan": carpeta}, True, "primero", ruta_indice)
    indice.registrar_reporte(tmp_path / "reports" / "b", {"tavan": carpeta}, True, "segundo", ruta_indice)
    contenido = indice.cargar_indice(ruta_indice)
    assert [r["estado"] for r in contenido["reportes"]] == ["superado", "vigente"]
    assert indice.validar_indice(contenido) == []
    for nombre in ("a", "b"):
        assert "Estado al generarse: vigente" in (tmp_path / "reports" / nombre / "LEEME.txt").read_text(encoding="utf-8")
