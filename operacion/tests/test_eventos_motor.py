"""Historiales con eventos (KIVUN y TAVAN v63): importación, escalamiento, fechas, ventas parciales y prioridades.

Todas las pruebas usan datos sintéticos (sin ../referencias); la última parte, marcada `integracion`, lee los archivos
reales si existen.
"""

from __future__ import annotations

import datetime
import pathlib

import numpy as np
import pytest

from conftest import construir_mercado, parametros
from pensionadas.eventos_motor import ErrorHistorial, cargar_historial_eventos, importar_historial_eventos
from pensionadas.motor import simular
from pensionadas.politicas import PesosHistoricos

RAIZ = pathlib.Path(__file__).resolve().parents[1]
REFERENCIAS = RAIZ.parent / "referencias"
D = datetime.date


def _sesiones() -> list:
    """Días hábiles de lunes a viernes de 2020 (calendario sintético; 2020-06-01 es lunes)."""
    dia = D(2020, 1, 1)
    salida = []
    while dia.year == 2020:
        if dia.weekday() < 5:
            salida.append(dia)
        dia += datetime.timedelta(days=1)
    return salida


ORIGEN = """estrategia,fecha_operacion,tipo,ticker,nombre,sector,peso
"A, stop 20 %",2020-06-01,rebalanceo,AAA,a,x,0.588
"A, stop 20 %",2020-06-01,rebalanceo,BBB,b,x,0.392
"A, stop 20 %",2020-06-01,rebalanceo,EFECTIVO,efectivo,,0.02
"A, stop 20 %",2020-07-15,venta por stop: BBB,AAA,a,x,0.61
"A, stop 20 %",2020-07-15,venta por stop: BBB,EFECTIVO,efectivo,,0.39
"A, stop 20 %",2020-09-01,rebalanceo,AAA,a,x,0.49
"A, stop 20 %",2020-09-01,rebalanceo,BBB,b,x,0.49
"A, stop 20 %",2020-09-01,rebalanceo,EFECTIVO,efectivo,,0.02
"B, stop 25 %",2020-06-01,rebalanceo,CCC,c,x,0.98
"B, stop 25 %",2020-06-01,rebalanceo,EFECTIVO,efectivo,,0.02
"""


def _importar(tmp_path: pathlib.Path, estrategia: str = "A, stop 20 %", prefijo: str = "a") -> dict:
    """Importa una estrategia del origen sintético."""
    origen = tmp_path / "origen.csv"
    if not origen.exists():
        origen.write_text(ORIGEN, encoding="utf-8-sig")
    return importar_historial_eventos(origen, estrategia, 0.02, tmp_path / prefijo, _sesiones(), (6, 12), "nota de prueba")


def test_separa_estrategias_por_nombre_exacto_sin_eventos_cruzados(tmp_path):
    resumen_a = _importar(tmp_path)
    resumen_b = _importar(tmp_path, "B, stop 25 %", "b")
    assert resumen_a["rebalanceos"] == 2 and resumen_a["ventas"] == 1
    assert resumen_b["rebalanceos"] == 1 and resumen_b["ventas"] == 0
    texto_b = (tmp_path / "b_rebalanceos.csv").read_text(encoding="utf-8")
    assert "AAA" not in texto_b and "BBB" not in texto_b and "CCC" in texto_b
    assert not (tmp_path / "b_ventas.csv").read_text(encoding="utf-8").split("\n", 1)[1].strip().count("BBB")
    with pytest.raises(ErrorHistorial, match="nombre exacto"):
        _importar(tmp_path, "a, stop 20 %", "c")


def test_no_sobrescribe_importaciones_ni_toca_el_original(tmp_path):
    _importar(tmp_path)
    original = (tmp_path / "origen.csv").read_bytes()
    with pytest.raises(ErrorHistorial, match="No se sobrescriben"):
        _importar(tmp_path)
    assert (tmp_path / "origen.csv").read_bytes() == original


def test_columnas_inequivocas_y_escalamiento_una_sola_vez(tmp_path):
    _importar(tmp_path)
    texto = (tmp_path / "a_rebalanceos.csv").read_text(encoding="utf-8")
    encabezado = [linea for linea in texto.splitlines() if not linea.startswith("#")][0]
    assert encabezado == "ticker,fecha_registrada,fecha_senal,base_fecha,peso_motor,peso_bloque_invertido"
    historial = cargar_historial_eventos(tmp_path / "a_rebalanceos.csv", tmp_path / "a_ventas.csv", 0.70, 1e-5, _sesiones(), 1)
    primero = historial.pesos_por_fecha[historial.fechas[0]]
    # 0.588 / 0.98 = 0.6 del bloque -> 0.42 del patrimonio; nunca 0.588 x 0.70 ni 0.6 sin escalar.
    assert primero["AAA"] == pytest.approx(0.42) and primero["BBB"] == pytest.approx(0.28)
    assert sum(primero.values()) == pytest.approx(0.70)


def test_fechas_explicitas_regla_documentada_y_supuesto_conservador(tmp_path):
    _importar(tmp_path)
    historial = cargar_historial_eventos(tmp_path / "a_rebalanceos.csv", tmp_path / "a_ventas.csv", 0.70, 1e-5, _sesiones(), 1)
    # Junio, primera sesión del mes: regla documentada (señal en la sesión anterior, ejecución en la fecha registrada).
    assert historial.fechas[0] == D(2020, 6, 1)
    assert historial.senal_por_fecha[D(2020, 6, 1)] == D(2020, 5, 29)
    assert historial.base_por_fecha[D(2020, 6, 1)] == "regla_documentada"
    # Septiembre (fuera de junio y diciembre): supuesto conservador, ejecución en la sesión siguiente.
    assert historial.base_por_fecha[D(2020, 9, 2)] == "supuesto_conservador"
    assert historial.senal_por_fecha[D(2020, 9, 2)] == D(2020, 9, 1)
    venta = historial.ventas[0]
    assert venta["ticker"] == "BBB" and venta["fecha_senal"] == D(2020, 7, 15) and venta["fecha_ejecucion"] == D(2020, 7, 16)


def test_carga_rechaza_archivo_sin_fecha_senal(tmp_path):
    ruta = tmp_path / "pesos.csv"
    ruta.write_text("ticker,fecha_rebalanceo,peso_objetivo\nAAA,2020-06-01,1\n", encoding="utf-8")
    with pytest.raises(ErrorHistorial, match="convención de fechas debe ser explícita"):
        cargar_historial_eventos(ruta, None, 0.70, 1e-5, _sesiones(), 1)


def test_fecha_registrada_en_feriado_usa_la_ultima_sesion_previa(tmp_path):
    origen = tmp_path / "origen.csv"
    origen.write_text(ORIGEN.replace("2020-09-01", "2020-09-05"), encoding="utf-8-sig")  # sábado
    resumen = importar_historial_eventos(origen, "A, stop 20 %", 0.02, tmp_path / "f", _sesiones(), (6, 12), "nota")
    assert resumen["fechas_registradas_no_sesion"] == ["2020-09-05"]
    historial = cargar_historial_eventos(tmp_path / "f_rebalanceos.csv", tmp_path / "f_ventas.csv", 0.70, 1e-5, _sesiones(), 1)
    assert historial.senal_por_fecha[D(2020, 9, 7)] == D(2020, 9, 4)


def test_rechaza_reserva_distinta_y_pesos_negativos(tmp_path):
    origen = tmp_path / "origen.csv"
    origen.write_text(ORIGEN.replace("0.392", "0.402").replace(",0.02\n\"A, stop 20 %\",2020-07", ",0.01\n\"A, stop 20 %\",2020-07"),
                      encoding="utf-8-sig")
    with pytest.raises(ErrorHistorial, match="reserva del motor"):
        importar_historial_eventos(origen, "A, stop 20 %", 0.02, tmp_path / "r", _sesiones(), (6, 12), "nota")
    origen.write_text(ORIGEN.replace("0.392", "-0.392"), encoding="utf-8-sig")
    with pytest.raises(ErrorHistorial, match="negativo"):
        importar_historial_eventos(origen, "A, stop 20 %", 0.02, tmp_path / "n", _sesiones(), (6, 12), "nota")


def test_venta_parcial_no_rebalancea_las_demas_posiciones():
    """Precio de A sube: la venta de B no lleva A a su peso; el efectivo de B queda en efectivo."""
    cierres = np.array([[100.0, 50.0]] * 3 + [[150.0, 50.0]] * 4)
    mercado = construir_mercado(cierres)
    politica = PesosHistoricos({0: {0: 0.35, 1: 0.35}}, 2, ventas={3: [{"columnas": [1], "orden": "2020-01-04", "detalle": "stop"}]})
    resultado = simular(mercado, politica, parametros(remunerar_efectivo=False), 1, 6, cobertura_completa=False)
    assert resultado.acciones[-1, 0] == pytest.approx(3.5)  # A intacta (con fracciones), pese a su deriva
    assert resultado.acciones[-1, 1] == 0
    ventas = [o for o in resultado.operaciones if o["lado"] == "venta"]
    assert [o["ticker"] for o in ventas] == [mercado.tickers[1]]
    assert ventas[0]["motivo"] == PesosHistoricos.MOTIVO_VENTA
    assert ventas[0]["fecha_senal"] == str(mercado.fechas[3]) and ventas[0]["fecha_ejecucion"] == str(mercado.fechas[4])
    assert resultado.efectivo[-1] == pytest.approx(1000.0 - 350.0 - 350.0 + 350.0)


def test_venta_sin_posicion_queda_registrada_sin_operar():
    mercado = construir_mercado(np.full((5, 2), 100.0))
    politica = PesosHistoricos({0: {0: 0.70}}, 2, ventas={2: [{"columnas": [1], "orden": "2020-01-03", "detalle": "stop"}]})
    resultado = simular(mercado, politica, parametros(remunerar_efectivo=False), 1, 4, cobertura_completa=False)
    assert any(e["tipo"] == "orden_sin_posicion" for e in resultado.eventos)
    assert not [o for o in resultado.operaciones if o["lado"] == "venta"]


@pytest.mark.parametrize("orden_venta, vende", [("2020-01-02", False), ("2020-01-04", True)])
def test_coincidencia_de_stop_y_rebalanceo_prevalece_la_instruccion_posterior(orden_venta, vende):
    """Misma señal: si la venta se registró antes que el rebalanceo, el rebalanceo la reemplaza; si después, se vende.

    En ambos casos queda un evento `orden_reemplazada`: ninguna instrucción se descarta en silencio.
    """
    mercado = construir_mercado(np.full((6, 2), 100.0))
    politica = PesosHistoricos(
        {0: {0: 0.35, 1: 0.35}, 2: {0: 0.35, 1: 0.35}}, 2,
        ventas={2: [{"columnas": [1], "orden": orden_venta, "detalle": "stop"}]},
        orden_rebalanceo={0: "2020-01-01", 2: "2020-01-03"},
    )
    resultado = simular(mercado, politica, parametros(remunerar_efectivo=False), 1, 5, cobertura_completa=False)
    assert bool(resultado.acciones[-1, 1] == 0) is vende
    assert any(e["tipo"] == "orden_reemplazada" for e in resultado.eventos)
    assert len([o for o in resultado.operaciones if o["lado"] == "venta"]) == (1 if vende else 0)


def test_rebalanceo_completo_cancela_orden_diferida_obsoleta():
    """Una compra diferida (sin apertura) que el siguiente rebalanceo ya no pide se cancela con evento, no se ejecuta."""
    cierres = np.full((7, 2), 100.0)
    aperturas = cierres.copy()
    aperturas[2:4, 1] = np.nan
    mercado = construir_mercado(cierres, aperturas)
    politica = PesosHistoricos({1: {0: 0.35, 1: 0.35}, 2: {0: 0.70}}, 2)
    resultado = simular(mercado, politica, parametros(remunerar_efectivo=False), 1, 6, cobertura_completa=False)
    assert resultado.acciones[-1, 1] == 0
    assert any(e["tipo"] == "orden_obsoleta_cancelada" for e in resultado.eventos)


def test_conciliacion_con_ventas_registradas():
    cierres = np.array([[100.0, 50.0], [100.0, 50.0], [110.0, 40.0], [120.0, 30.0], [120.0, 30.0]])
    mercado = construir_mercado(cierres)
    politica = PesosHistoricos({0: {0: 0.35, 1: 0.35}}, 2, ventas={2: [{"columnas": [1], "orden": "x", "detalle": "stop"}]})
    resultado = simular(mercado, politica, parametros(remunerar_efectivo=False, spread_bps=10), 1, 4, cobertura_completa=False)
    valor = resultado.acciones[-1] @ cierres[-1]
    assert resultado.patrimonio[-1] == pytest.approx(valor + resultado.efectivo[-1])


def test_sin_ventas_la_politica_es_identica_a_la_anterior():
    """Sin ventas ni orden, objetivos idénticos al comportamiento previo (lo que sale a 0, el resto a su peso)."""
    politica = PesosHistoricos({0: {1: 0.7}}, 3)
    assert politica.objetivos(0, np.array([5.0, 0.0, 0.0]), False) == {0: 0.0, 1: 0.7}
    assert politica.objetivos(1, np.zeros(3), False) is None


@pytest.mark.integracion
@pytest.mark.skipif(not (REFERENCIAS / "Time_Series").exists(), reason="sin ../referencias")
def test_configuracion_historica_exige_convencion_de_fechas(tmp_path):
    from pensionadas.config import ErrorConfiguracion, cargar_configuracion

    texto = (RAIZ / "config" / "kivun_historico.yaml").read_text(encoding="utf-8")
    texto = texto.replace("../referencias/", (RAIZ.parent / "referencias").as_posix() + "/")
    texto = texto.replace(" config/", f" {(RAIZ / 'config').as_posix()}/")
    sin_convencion = tmp_path / "sin.yaml"
    sin_convencion.write_text(texto.replace("  convencion_fechas: fecha_senal_explicita\n", ""), encoding="utf-8")
    with pytest.raises(ErrorConfiguracion, match="convencion_fechas"):
        cargar_configuracion(sin_convencion)


def test_textos_de_producto_propios_sin_herencia():
    import json

    from pensionadas import productos

    kivun = json.dumps(productos.configuracion_producto("kivun"), ensure_ascii=False)
    tavan = json.dumps(productos.configuracion_producto("tavan"), ensure_ascii=False)
    assert "Máxima diversificación, stop 20 %" in kivun and "Volumen 63" not in kivun
    assert "Volumen 63 días, stop 25 %" in tavan and "stop 20 %" not in tavan
    for texto in (kivun, tavan):
        for ajeno in ("16 candidatos", "trend-vol-guard", "XLRE", "0.99"):
            assert ajeno not in texto
    assert "EMA 50/200" not in kivun


def test_corridas_antiguas_de_tavan_usan_su_version(tmp_path):
    """Una corrida con los libros de Experiment_1 se presenta con la ficha y los textos anteriores, no con v63."""
    import json

    from pensionadas import productos

    carpeta = tmp_path / "20261113-000000_tavan_x"
    carpeta.mkdir()
    (carpeta / "resultados.json").write_text(json.dumps({"parametros": {
        "archivo_cartera": r"C:\x\libros\Experiment_1\quality_momentum\pesos_por_rebalanceo.csv"}}), encoding="utf-8")
    assert productos.ficha("tavan", carpeta)["configuracion_producto"] == "config/tavan_producto.yaml"
    assert productos.ficha("tavan", carpeta)["motor"]["id"] == "quality_momentum (Experiment_1)"
    assert productos.ficha("tavan")["configuracion_producto"] == "config/tavan_v63_producto.yaml"
    assert productos.configuracion_producto("tavan", carpeta).get("cartera") is None


@pytest.mark.integracion
@pytest.mark.skipif(not REFERENCIAS.exists(), reason="sin ../referencias")
@pytest.mark.parametrize("carpeta, estrategia, prefijo", [
    ("motor_kivun", "Máxima diversificación, stop 20 %", "kivun"),
    ("motor_quality_momentum", "Volumen 63 días, stop 25 %", "tavan_v63"),
])
def test_entradas_normalizadas_reales(carpeta, estrategia, prefijo):
    """Las entradas en config/ salen del archivo real indicado, con su estrategia y hash, y suman 1 por rebalanceo."""
    import hashlib

    origen = REFERENCIAS / carpeta / "Estrategias_finales_tickers_y_pesos_historial.csv"
    texto = (RAIZ / "config" / f"{prefijo}_rebalanceos.csv").read_text(encoding="utf-8")
    assert f"Estrategia (nombre exacto): {estrategia}" in texto
    assert hashlib.sha256(origen.read_bytes()).hexdigest() in texto
    assert str(origen.resolve()) in texto
    from pensionadas import calendario

    sesiones = calendario.cargar_calendario(RAIZ / "config" / "calendario_sesiones.csv", D(1997, 1, 2), D(2026, 12, 31)).to_list()
    historial = cargar_historial_eventos(RAIZ / "config" / f"{prefijo}_rebalanceos.csv", RAIZ / "config" / f"{prefijo}_ventas.csv",
                                         0.70, 1e-5, sesiones, 1)
    assert all(abs(sum(p.values()) - 0.70) < 1e-5 for p in historial.pesos_por_fecha.values())
    otro = "Volumen 63" if prefijo == "kivun" else "Máxima diversificación"
    assert otro not in texto
