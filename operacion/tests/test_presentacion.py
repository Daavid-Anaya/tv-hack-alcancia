"""Criterios de aceptación del HTML de cuatro pestañas y del contrato común de producto v2."""

import csv
import json
import pathlib
import re
import shutil

import pytest

from pensionadas import api, contrato_producto, ejemplo_sintetico, presentacion, productos

RAIZ = pathlib.Path(__file__).resolve().parents[1]
# Corrida histórica guardada en la raíz del repositorio (anterior al traslado a operacion/); no se modifica.
CORRIDA_REAL = RAIZ.parent / "reports" / "20261113-193040_tavan_36223de542"


@pytest.fixture(scope="module")
def corrida_sintetica(tmp_path_factory):
    """Una corrida SINTÉTICA completa de TAVAN (sin datos licenciados)."""
    base = tmp_path_factory.mktemp("sintetico")
    return api.correr(ejemplo_sintetico.crear(base / "fixture"), base / "reports")


@pytest.fixture(scope="module")
def reporte(corrida_sintetica, tmp_path_factory):
    """HTML de 4 pestañas generado desde la corrida guardada, sin simular."""
    destino = tmp_path_factory.mktemp("reporte")
    ruta = api.reporte({"tavan": corrida_sintetica.carpeta}, destino)
    return ruta, ruta.read_text(encoding="utf-8")


def _panel(html: str, pid: str) -> str:
    """Contenido del panel de un producto."""
    inicio = html.index(f"id='panel-{pid}'")
    fin = html.find("role='tabpanel'", inicio + 10)
    return html[inicio: fin if fin > 0 else len(html)]


def test_cuatro_pestanas_en_orden_y_tavan_inicial(reporte):
    _, html = reporte
    etiquetas = re.findall(r"<button role='tab'[^>]*>([^<]+)</button>", html)
    assert etiquetas == ["TAVAN | Quality Momentum", "KIVUN | Trend Factor", "KHATAR | Riesgo Alternativo", "FLUJO"]
    assert re.search(r"id='tab-tavan' aria-selected='true'", html)
    assert presentacion.DENOMINACION_ANTERIOR not in html.split("Configuración efectiva (YAML original)")[0]


def test_flujo_no_es_producto(reporte):
    ruta, _ = reporte
    assert productos.ids() == ["tavan", "kivun", "khatar"]
    assert sorted(p.name for p in (ruta.parent / "productos").iterdir()) == ["khatar", "kivun", "tavan"]


def test_misma_plantilla_y_orden_abcd_en_los_tres_productos(reporte):
    _, html = reporte
    for pid in productos.ids():
        panel = _panel(html, pid)
        posiciones = [panel.index(f"id='{pid}-{s}'") for s in ("a", "b", "b1", "b2", "b3", "b4", "b5", "c", "d")]
        assert posiciones == sorted(posiciones), pid


@pytest.mark.parametrize("pid, estado, encabezado", [
    ("kivun", "motor_no_ejecutado", "Motor integrado: corrida pendiente"),
    ("khatar", "motor_no_ejecutado", "Motor integrado: corrida pendiente"),
])
def test_productos_sin_corrida_sin_resultados_inventados(reporte, pid, estado, encabezado):
    ruta, html = reporte
    paquete = json.loads((ruta.parent / "productos" / pid / "producto.json").read_text(encoding="utf-8"))
    assert paquete["estado"] == estado and paquete["visualizable"] is False
    assert paquete["carteras"] == [] and paquete["series"] is None and paquete["corrida"] is None
    assert all(f["estado"] in ("no verificado", "no aplica") for f in paquete["cumplimiento"])
    for nulo in ("$.series", "$.corrida", "$.configuracion"):
        assert paquete["motivos_nulos"][nulo]
    panel = _panel(html, pid)
    assert encabezado in panel
    assert "plotly-graph-div" not in panel and " download>" not in panel
    assert "Control sin gestión táctica" not in panel


def test_datos_del_producto_no_se_mezclan(reporte):
    _, html = reporte
    tavan = _panel(html, "tavan")
    assert "data-detalle='tavan'" in tavan
    assert html.count("data-detalle=") == 1


def test_html_sin_red_sin_servidor_y_sin_rutas_absolutas(reporte):
    _, html = reporte
    assert not re.search(r"<script[^>]+src=", html)
    # plotly.js incrustado contiene código de red que no se usa; los scripts propios no hacen solicitudes.
    for script in (presentacion.SCRIPT_DETALLE, presentacion.SCRIPT_PESTANAS):
        assert "fetch" not in script and "XMLHttpRequest" not in script
    assert not re.search(r"[A-Za-z]:[\\/](Users|Proyectos)", html)
    assert "/Users/" not in html


def test_descargas_solo_de_archivos_existentes(reporte):
    ruta, html = reporte
    for enlace in re.findall(r"<a href='([^']+)' download>", html):
        assert (ruta.parent / enlace).resolve().exists(), enlace


def test_contrato_v2_estricto_y_cada_null_con_motivo(reporte):
    ruta, _ = reporte
    for pid in productos.ids():
        texto = (ruta.parent / "productos" / pid / "producto.json").read_text(encoding="utf-8")
        paquete = json.loads(texto, parse_constant=lambda c: pytest.fail(f"constante no estándar {c}"))
        assert paquete["schema_version"] == contrato_producto.SCHEMA_VERSION_PRODUCTO
        nulos = []

        def recorrer(valor, ruta_json):
            if valor is None:
                nulos.append(ruta_json)
            elif isinstance(valor, dict):
                for clave, interno in valor.items():
                    if clave != "motivos_nulos":
                        recorrer(interno, f"{ruta_json}.{clave}")
            elif isinstance(valor, list):
                for indice, interno in enumerate(valor):
                    recorrer(interno, f"{ruta_json}[{indice}]")

        recorrer(paquete, "$")
        assert all(paquete["motivos_nulos"].get(n) for n in nulos)


def test_estado_no_depende_del_signo_del_rendimiento(corrida_sintetica, tmp_path):
    copia = tmp_path / corrida_sintetica.carpeta.name
    shutil.copytree(corrida_sintetica.carpeta, copia)
    original = contrato_producto.producto_desde_corrida(copia)["estado"]
    datos = json.loads((copia / "resultados.json").read_text(encoding="utf-8"))
    for fila in datos["metricas"]:
        if fila.get("cagr") is not None:
            fila["cagr"] = -abs(fila["cagr"])
    (copia / "resultados.json").write_text(json.dumps(datos), encoding="utf-8")
    assert contrato_producto.producto_desde_corrida(copia)["estado"] == original


def test_corrida_bloqueada_se_reporta_como_tal(tmp_path):
    carpeta = tmp_path / "20261113-000000_kivun_abc"
    carpeta.mkdir()
    (carpeta / "BLOQUEADA.md").write_text("# Corrida detenida\n\nMotivo: prueba\n", encoding="utf-8")
    paquete = contrato_producto.producto_desde_corrida(carpeta)
    assert paquete["estado"] == "corrida_bloqueada" and paquete["visualizable"] is False


def test_cambiar_de_pestana_no_simula(reporte):
    _, html = reporte
    script = html[html.rindex("var tabs = "):]
    assert "fetch" not in script and "XMLHttpRequest" not in script


def test_pendientes_consolidados_en_contrato_html_y_estado_actual(reporte):
    ruta, html = reporte
    registro = productos.pendientes()
    estado = (RAIZ / "docs" / "ESTADO_ACTUAL.md").read_text(encoding="utf-8")
    for pendiente in registro:
        assert pendiente["id"] in estado, pendiente["id"]
        if pendiente["estado"] == "resuelto":
            assert pendiente.get("evidencia") and pendiente.get("corrida"), pendiente["id"]
    for pid in productos.ids():
        paquete = json.loads((ruta.parent / "productos" / pid / "producto.json").read_text(encoding="utf-8"))
        esperados = {p["id"] for p in productos.pendientes(pid)}
        assert {p["id"] for p in paquete["pendientes"]} == esperados
        panel = _panel(html, pid)
        for identificador in esperados:
            assert f"<td>{identificador}</td>" in panel, (pid, identificador)


@pytest.mark.integracion
@pytest.mark.skipif(not CORRIDA_REAL.exists(), reason="corrida de referencia no disponible")
def test_costos_consistentes_en_html_contrato_y_exportaciones(tmp_path):
    destino = tmp_path / "reporte"
    ruta = api.reporte({"tavan": CORRIDA_REAL}, destino)
    paquete = json.loads((destino / "productos" / "tavan" / "producto.json").read_text(encoding="utf-8"))
    html = ruta.read_text(encoding="utf-8")
    with open(CORRIDA_REAL / "operaciones.csv", encoding="utf-8", newline="") as archivo:
        operaciones = list(csv.DictReader(archivo))
    with open(CORRIDA_REAL / "metricas.csv", encoding="utf-8", newline="") as archivo:
        metricas_csv = {(f["serie"], f["bloque"]): f for f in csv.DictReader(archivo)}
    for cartera in paquete["carteras"]:
        suma = sum(float(o["costo_usd"]) for o in operaciones if o["cartera"] == cartera["nombre"])
        exportado = float(metricas_csv[(cartera["nombre"], "completo")]["costos_usd"])
        assert suma == pytest.approx(exportado, rel=1e-9)
        assert cartera["metricas"]["costos_usd"] == pytest.approx(exportado, rel=1e-12)
        assert f"{exportado:,.0f} USD" in html
    assert "operaciones.csv sin columna costo_usd" not in html


@pytest.mark.integracion
@pytest.mark.skipif(not CORRIDA_REAL.exists(), reason="corrida de referencia no disponible")
def test_tavan_conserva_cifras_y_operaciones_de_la_corrida(tmp_path):
    paquete = contrato_producto.producto_desde_corrida(CORRIDA_REAL)
    with open(CORRIDA_REAL / "metricas.csv", encoding="utf-8", newline="") as archivo:
        metricas_csv = {(f["serie"], f["bloque"]): f for f in csv.DictReader(archivo)}
    with open(CORRIDA_REAL / "operaciones.csv", encoding="utf-8", newline="") as archivo:
        operaciones = list(csv.DictReader(archivo))
    for cartera in paquete["carteras"]:
        esperado = metricas_csv[(cartera["nombre"], "completo")]
        for clave in ("cagr", "sharpe", "drawdown_maximo", "volatilidad_anual"):
            assert cartera["metricas"][clave] == pytest.approx(float(esperado[clave]), rel=1e-12)
        assert cartera["operaciones"] == sum(1 for o in operaciones if o["cartera"] == cartera["nombre"])
        costos = sum(float(o["costo_usd"]) for o in operaciones if o["cartera"] == cartera["nombre"])
        assert costos == pytest.approx(cartera["metricas"]["costos_usd"], rel=1e-9)
    detalle = contrato_producto.detalle_desde_corrida(CORRIDA_REAL)
    assert set(detalle["carteras"]) == {c["nombre"] for c in paquete["carteras"]}


# --- KHATAR: importación del motor, convención sin normalizar y producto configurado sin corrida --------------------

def test_importar_pesos_anchos_senal_y_ejecucion(tmp_path):
    from pensionadas.calendario import sesiones_nyse
    from pensionadas.cartera import cargar_pesos_historicos, importar_pesos_anchos

    origen = tmp_path / "motor.csv"
    origen.write_text("Ticker,2019-12-31,2020-06-30\nAAA,0.50,0.0\nBBB,0.49,0.99\n", encoding="utf-8")
    destino = tmp_path / "largo.csv"
    import datetime

    resumen = importar_pesos_anchos(origen, destino, sesiones_nyse(datetime.date(2019, 1, 1), datetime.date(2020, 12, 31)), "prueba")
    assert resumen["fechas_senal"] == 2 and resumen["filas"] == 3
    texto = destino.read_text(encoding="utf-8")
    assert "AAA,2019-12-31,2020-01-02,0.50" in texto and "BBB,2020-06-30,2020-07-01,0.99" in texto
    assert "AAA,2020-06-30" not in texto
    cartera = cargar_pesos_historicos(destino, 0.70, 1e-6, "fraccion_patrimonio_motor_sin_normalizar")
    assert sum(cartera.pesos_por_fecha[datetime.date(2020, 1, 2)].values()) == pytest.approx(0.693)
    with pytest.raises(Exception, match="no 1"):
        cargar_pesos_historicos(destino, 0.70, 1e-6, "suma_1_sin_efectivo")
    origen.write_text("Ticker,2019-12-31\nAAA,0.60\nBBB,0.50\n", encoding="utf-8")
    otro = tmp_path / "otro.csv"
    importar_pesos_anchos(origen, otro, sesiones_nyse(datetime.date(2019, 1, 1), datetime.date(2020, 12, 31)), "prueba")
    with pytest.raises(Exception, match="> 1"):
        cargar_pesos_historicos(otro, 0.70, 1e-6, "fraccion_patrimonio_motor_sin_normalizar")


CONFIG_KHATAR = RAIZ / "config" / "khatar_historico.yaml"


@pytest.mark.integracion
@pytest.mark.skipif(not (RAIZ.parent / "referencias").exists(), reason="../referencias no disponible")
def test_khatar_configurado_sin_simular_y_sin_mezclar_con_tavan(corrida_sintetica, tmp_path):
    solo_tavan = api.reporte({"tavan": corrida_sintetica.carpeta}, tmp_path / "a")
    combinado = api.reporte({"tavan": corrida_sintetica.carpeta, "khatar": CONFIG_KHATAR}, tmp_path / "b")
    tavan_a = json.loads((tmp_path / "a" / "productos" / "tavan" / "producto.json").read_text(encoding="utf-8"))
    tavan_b = json.loads((tmp_path / "b" / "productos" / "tavan" / "producto.json").read_text(encoding="utf-8"))
    assert tavan_a == tavan_b
    khatar = json.loads((tmp_path / "b" / "productos" / "khatar" / "producto.json").read_text(encoding="utf-8"))
    assert khatar["estado"] == "motor_no_ejecutado" and khatar["visualizable"] is False
    assert khatar["carteras"] == [] and khatar["series"] is None and khatar["corrida"] is None
    entradas = khatar["entradas_motor"]
    assert len(entradas["fechas_ejecucion"]) == 38
    assert all(abs(v - 0.307) < 1e-4 for v in entradas["efectivo_objetivo"].values())
    assert entradas["control_comparativo"] is None and entradas["capa_tactica_adicional"] is None
    assert khatar["motivos_nulos"]["$.entradas_motor.control_comparativo"]
    html = combinado.read_text(encoding="utf-8")
    panel = _panel(html, "khatar")
    assert "Motor integrado: corrida pendiente" in panel and "entrada, no resultado" in panel
    assert "Gestión activa EXPERIMENTAL" not in panel and "Control sin gestión táctica" not in panel
    for enlace in re.findall(r"<a href='([^']+)' download>", panel):
        assert (combinado.parent / enlace).resolve().exists(), enlace
    assert solo_tavan.exists()
