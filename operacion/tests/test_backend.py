"""Pruebas de la versión con datos del Data Curator, KN como benchmark, EMA fija, cumplimiento y contrato JSON."""

import datetime
import json
import math
import pathlib
import types

import numpy as np
import polars as pl
import pytest

from conftest import construir_mercado, parametros
from pensionadas import benchmarks, calendario, catalogo, cumplimiento, datos, flujo, metricas
from pensionadas.motor import simular
from pensionadas.politicas import GestionActivaHistorica, PesosHistoricos


# --- Calendario NYSE -----------------------------------------------------------------------------------------

def test_calendario_feriados_y_cierres_extraordinarios():
    sesiones = set(calendario.sesiones_nyse(datetime.date(2001, 1, 1), datetime.date(2026, 12, 31)))
    cerrados = [
        datetime.date(2001, 9, 11), datetime.date(2004, 6, 11), datetime.date(2012, 10, 29), datetime.date(2018, 12, 5),
        datetime.date(2025, 1, 9), datetime.date(2024, 3, 29), datetime.date(2022, 6, 20), datetime.date(2026, 7, 3),
        datetime.date(2023, 1, 2), datetime.date(2021, 11, 25),
    ]
    for fecha in cerrados:
        assert fecha not in sesiones, fecha
    # Año Nuevo en sábado (2022-01-01): NYSE abre el viernes 31 de diciembre.
    assert datetime.date(2021, 12, 31) in sesiones
    assert len([d for d in sesiones if d.year == 2024]) == 252


def test_calendario_versionado_cubre_el_periodo(tmp_path):
    ruta = calendario.escribir_calendario(tmp_path / "c.csv", datetime.date(2020, 1, 1), datetime.date(2020, 12, 31))
    with pytest.raises(ValueError, match="no cubre"):
        calendario.cargar_calendario(ruta, datetime.date(2019, 6, 1), datetime.date(2020, 6, 1))


# --- Adaptador del esquema del Data Curator -------------------------------------------------------------------

def _parquet_curator(ruta: pathlib.Path, cierres: list, ajustados: list, split: dict, dividendos: dict, total: list) -> None:
    n = len(cierres)
    fechas = [datetime.date(2020, 1, 1) + datetime.timedelta(days=k) for k in range(n)]
    pl.DataFrame({
        "m_date": fechas,
        "m_close": cierres,
        "m_close_split_adjusted": ajustados,
        "m_close_dividend_and_split_adjusted": total,
        "m_open_split_adjusted": ajustados,
        "m_high_split_adjusted": ajustados,
        "m_low_split_adjusted": ajustados,
        "m_volume_split_adjusted": [1000] * n,
        "d_ex_dividend_date_dividend": [dividendos.get(k) for k in range(n)],
        "s_split_date_numerator": pl.Series([split.get(k, (None, None))[0] for k in range(n)], dtype=pl.Int64),
        "s_split_date_denominator": pl.Series([split.get(k, (None, None))[1] for k in range(n)], dtype=pl.Int64),
    }).write_parquet(ruta)


def test_adaptador_split_dividendo_y_rendimiento_total(tmp_path):
    """Caso AAPL simplificado: 4:1 y un dividendo publicado en acciones de hoy (0.205 = 0.82 / 4)."""
    ruta = tmp_path / "X.parquet"
    cierres = [400.0, 410.0, 102.5, 104.0]
    ajustados = [100.0, 102.5, 102.5, 104.0]
    _parquet_curator(ruta, cierres, ajustados, {2: (4, 1)}, {1: 0.205}, [1.0, 1.0, 1.0, 1.0])
    tabla = datos.leer_instrumento(ruta)
    assert tabla["dividendo"][1] == pytest.approx(0.82)
    assert tabla["split"].to_list() == [1.0, 1.0, 4.0, 1.0]
    assert tabla["apertura"][0] == pytest.approx(400.0)
    rt = tabla["rt"].to_numpy()
    assert rt[1] / rt[0] == pytest.approx((410 + 0.82) / 400)
    assert rt[2] / rt[1] == pytest.approx(4 * 102.5 / 410)
    assert rt[-1] == pytest.approx(104.0)


def test_adaptador_escision_y_discrepancia(tmp_path):
    ruta = tmp_path / "Y.parquet"
    # closeadj sube 0% el día 2 aunque el bruto cae 10%: hay una distribución no monetaria de 10 USD.
    _parquet_curator(ruta, [100.0, 100.0, 90.0], [100.0, 100.0, 90.0], {}, {}, [100.0, 100.0, 100.0])
    sin = datos.calidad_instrumento("Y", datos.leer_instrumento(ruta))
    assert [h["tipo"] for h in sin] == ["rendimiento_total_discrepante"]
    con = datos.calidad_instrumento("Y", datos.leer_instrumento(ruta, {datetime.date(2020, 1, 3): 10.0}))
    assert con == []


def test_adaptador_rechaza_esquema_distinto(tmp_path):
    ruta = tmp_path / "Z.parquet"
    pl.DataFrame({"m_date": [datetime.date(2020, 1, 1)], "m_close": [1.0]}).write_parquet(ruta)
    with pytest.raises(datos.ErrorDatos, match="faltan columnas"):
        datos.leer_instrumento(ruta)


# --- Métricas: tasa de referencia, TE/IR y regresión -------------------------------------------------------------

def test_sharpe_sortino_con_tasa_constante_calculados_a_mano():
    rf = np.full(200, 0.0001)
    rendimientos = np.where(np.arange(200) % 2 == 0, 0.003, -0.001)
    valores = 1000 * np.cumprod(1 + rendimientos)
    fechas = np.arange(np.datetime64("2020-01-01"), np.datetime64("2020-01-01") + np.timedelta64(200, "D")).astype("datetime64[D]")
    m = metricas.calcular(valores, 1000.0, fechas, rf)
    exceso = rendimientos - 0.0001
    assert m["sharpe"] == pytest.approx(exceso.mean() / exceso.std(ddof=1) * math.sqrt(252))
    bajista = math.sqrt(np.mean(np.minimum(exceso, 0) ** 2))
    assert m["sortino"] == pytest.approx(exceso.mean() / bajista * math.sqrt(252))


def test_tracking_error_e_ir_con_rendimientos_activos_e_ir_nulo_sin_te():
    generador = np.random.default_rng(1)
    r_b = generador.normal(0.0005, 0.01, 300)
    r_p = r_b + 0.0002 + generador.normal(0, 0.002, 300)
    fechas = np.arange(np.datetime64("2020-01-01"), np.datetime64("2020-01-01") + np.timedelta64(300, "D")).astype("datetime64[D]")
    p = 1000 * np.cumprod(1 + r_p)
    b = 1000 * np.cumprod(1 + r_b)
    m = metricas.calcular(p, 1000.0, fechas, np.zeros(300), b)
    activo = r_p - r_b
    assert m["tracking_error"] == pytest.approx(activo.std(ddof=1) * math.sqrt(252))
    assert m["information_ratio"] == pytest.approx(activo.mean() * 252 / m["tracking_error"])
    igual = metricas.calcular(b, 1000.0, fechas, np.zeros(300), b)
    assert math.isnan(igual["information_ratio"])


def test_regresion_recupera_alpha_y_beta_exactos():
    generador = np.random.default_rng(2)
    rf = np.full(400, 0.0001)
    r_b = generador.normal(0.0004, 0.01, 400)
    r_p = rf + 0.0002 + 0.7 * (r_b - rf)
    resultado = metricas.regresion_alpha_beta(r_p, r_b, rf)
    assert resultado["beta"] == pytest.approx(0.7)
    assert resultado["alpha_diario"] == pytest.approx(0.0002)


def test_mezcla_kn_efectivo_verificacion_independiente():
    """Base en el cierre previo al inicio (nivel[0]); rebalanceo al cierre de fin de mes; bucle explícito."""
    nivel = np.array([100.0, 101.0, 102.0, 99.0, 100.0, 103.0])
    marca = np.array([False, False, True, False, False, False])
    efectivo = np.array([0.0, 0.001, 0.001, 0.001, 0.001])
    obtenido = benchmarks.mezcla_serie(nivel, 1, 5, 1000.0, 0.3, marca, efectivo)
    unidades, caja = 700 / nivel[0], 300.0
    for paso, t in enumerate(range(1, 6)):
        caja *= 1 + efectivo[paso]
        total = unidades * nivel[t] + caja
        assert obtenido[paso] == pytest.approx(total)
        if marca[t]:
            unidades, caja = 0.7 * total / nivel[t], 0.3 * total


# --- Catálogo y elegibilidad -----------------------------------------------------------------------------------

def _ficha(**cambios):
    base = dict(bolsa="NYSE", categoria="Domestic Common Stock", deslistado=False, domicilio="Illinois; U.S.A", industria="",
                moneda="USD", nombre="X", permaticker="1", primera_fecha_precio="", relacionados="", sector="", tabla="SEP",
                ticker="X", ultima_fecha_precio="")
    base.update(cambios)
    return catalogo.Ficha(**base)


def test_elegibilidad_mandato_no_infiere_domicilio_por_usd():
    assert catalogo.elegibilidad_mandato(_ficha()) is None
    assert "pendiente" in catalogo.elegibilidad_mandato(_ficha(domicilio="United Kingdom"))
    assert "categoría" in catalogo.elegibilidad_mandato(_ficha(categoria="ETF"))
    assert catalogo.elegibilidad_mandato(None) == "ausente del catálogo"


# --- Capa activa: señal NaN en efectivo; control intacto ------------------------------------------------------------

def test_senal_nan_queda_en_efectivo_en_la_activa_y_no_cambia_el_control():
    mercado = construir_mercado(np.full((12, 1), 100.0))
    senales = {0: {0: 0.7}}
    senal = np.full((12, 1), np.nan)
    activa = simular(mercado, GestionActivaHistorica(senales, senal, "A", sin_senal_en_efectivo=True),
                     parametros(remunerar_efectivo=False), 1, 11)
    control = simular(mercado, PesosHistoricos(senales, 1), parametros(remunerar_efectivo=False), 1, 11)
    assert activa.acciones[-1, 0] == 0
    assert control.acciones[-1, 0] > 0
    anterior = simular(mercado, GestionActivaHistorica(senales, senal, "B"), parametros(remunerar_efectivo=False), 1, 11)
    assert anterior.acciones[-1, 0] > 0


# --- Concentración y límite de 20% ----------------------------------------------------------------------------------

def test_deriva_por_encima_de_20_por_ciento_se_registra_sin_vender():
    cierres = np.column_stack([np.linspace(100, 400, 30), np.full(30, 100.0)])
    mercado = construir_mercado(cierres)
    resultado = simular(mercado, PesosHistoricos({0: {0: 0.18, 1: 0.52}}, 2), parametros(remunerar_efectivo=False), 1, 29)
    auditoria = cumplimiento.auditar_concentracion(resultado, mercado.fechas[1:30], {"A0": "US Equity", "A1": "ETF"}, 0.18)
    assert auditoria["sesiones_con_exceso"] > 0
    assert auditoria["ticker_peso_maximo"] == "A0"
    assert all(e["ticker"] == "A0" for e in auditoria["excesos"])
    assert len([o for o in resultado.operaciones if o["lado"] == "venta"]) == 0


# --- Diagrama ----------------------------------------------------------------------------------------------------

def test_diagrama_consistente_con_el_codigo():
    assert flujo.validar(flujo.cargar()) == []


def test_diagrama_detecta_funcion_inexistente():
    definicion = flujo.cargar()
    definicion["nodos"][0] = {**definicion["nodos"][0], "funciones": ["funcion_que_no_existe"]}
    assert any("funcion_que_no_existe" in e for e in flujo.validar(definicion))


# --- Extremo a extremo sobre el fixture sintético, sin datos licenciados ------------------------------------------

def test_corrida_sintetica_extremo_a_extremo(tmp_path):
    from pensionadas import api, ejemplo_sintetico

    ruta = ejemplo_sintetico.crear(tmp_path / "fixture")
    resultado = api.correr(ruta, tmp_path / "reports")
    documento = json.loads(resultado.ruta_json.read_text(encoding="utf-8"))
    assert documento["schema_version"]
    assert documento["run_id"] == resultado.run_id
    assert {"resumen", "curvas", "alpha_beta", "cumplimiento", "concentracion", "manifiesto"} <= set(documento)
    assert [f["id"] for f in documento["cumplimiento"]] == [f"R{k:02d}" for k in range(1, 14)]
    assert {f["estado"] for f in documento["cumplimiento"]} <= set(cumplimiento.ESTADOS)
    series = documento["curvas"]["patrimonio_usd"]
    assert any(n.startswith("KN US Equity Core") for n in series)
    assert any(n.startswith("Gestión activa EXPERIMENTAL") for n in series)
    assert "Control sin gestión táctica" in series
    def rechazar(constante):
        raise AssertionError(f"constante no estándar en el JSON: {constante}")

    json.loads(resultado.ruta_json.read_text(encoding="utf-8"), parse_constant=rechazar)
    html = resultado.ruta_html.read_text(encoding="utf-8")
    import re as _re

    assert "role='tablist'" in html
    assert _re.findall(r"<button role='tab'[^>]*>([^<]+)</button>", html) == [
        "TAVAN | Quality Momentum", "KIVUN | Trend Factor", "KHATAR | Riesgo Alternativo", "FLUJO"]
    assert (resultado.carpeta / "detalle_instrumentos.json").exists()
    assert (resultado.carpeta / "productos" / "tavan" / "producto.json").exists()
    # Sin recursos externos necesarios para funcionar: ningún script, hoja de estilo ni fetch remoto.
    import re

    assert not re.search(r"<script[^>]+src=", html)
    assert not re.search(r"<link[^>]+href=['\"]https?:", html)
    assert "fetch(" not in html.split("</script>")[-2][-6000:]
    conciliacion = resultado.salida["por_accion"]["atribucion"]["conciliacion"]
    assert conciliacion["aprobada"]
