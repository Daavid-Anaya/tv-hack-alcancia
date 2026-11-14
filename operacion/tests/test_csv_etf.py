"""Pruebas del lector de precios CSV (csv_ohlcv_ajustado), de las discrepancias revisadas y de la matriz de KHATAR."""

import datetime
import pathlib

import numpy as np
import polars as pl
import pytest

from pensionadas import calendario, cumplimiento, datos
from pensionadas.corrida import _cargar_revisadas

RAIZ = pathlib.Path(__file__).resolve().parents[1]


def _serie_csv(ruta: pathlib.Path, eventos: dict) -> pl.DataFrame:
    """
    Serie sintética con precios brutos a 2 decimales y adjusted_close ajustado hacia atrás.

    eventos: {índice: ("split", razón) | ("dividendo", monto)}.
    """
    fechas = calendario.sesiones_nyse(datetime.date(2020, 1, 2), datetime.date(2020, 12, 31))[:200]
    generador = np.random.default_rng(7)
    cierre = [100.0]
    for indice in range(1, len(fechas)):
        precio = cierre[-1] * (1 + generador.normal(0, 0.01))
        evento = eventos.get(indice)
        if evento and evento[0] == "split":
            precio = precio / evento[1]
        if evento and evento[0] == "dividendo":
            precio = precio - evento[1]
        cierre.append(round(precio, 2))
    cierre = np.array(cierre)
    factor = np.ones(len(fechas))
    for indice in range(len(fechas) - 1, 0, -1):
        evento = eventos.get(indice)
        paso = 1.0
        if evento and evento[0] == "split":
            paso = 1 / evento[1]
        if evento and evento[0] == "dividendo":
            paso = 1 - evento[1] / cierre[indice - 1]
        factor[indice - 1] = factor[indice] * paso
    marco = pl.DataFrame({
        "date": fechas,
        "open": np.round(cierre * 0.999, 2),
        "high": np.round(cierre * 1.01, 2),
        "low": np.round(cierre * 0.99, 2),
        "close": cierre,
        "volume": np.full(len(fechas), 1_000_000),
        "adjusted_close": np.round(cierre * factor, 4),
    })
    marco.write_csv(ruta)

    return marco


def test_csv_infiere_split_y_dividendo_sin_duplicar(tmp_path):
    ruta = tmp_path / "ETF.csv"
    _serie_csv(ruta, {60: ("split", 2), 120: ("dividendo", 0.80)})
    tabla = datos.leer_instrumento_csv(ruta)
    splits = tabla.filter(pl.col("split") != 1)
    assert splits["split"].to_list() == [2.0]
    assert splits["m_date"].to_list() == [tabla["m_date"][60]]
    dividendos = tabla.filter(pl.col("dividendo") > 0)
    assert dividendos.height == 1
    assert dividendos["m_date"][0] == tabla["m_date"][120]
    assert dividendos["dividendo"][0] == pytest.approx(0.80, rel=0.01)
    # El rendimiento total propio (cierre bruto + eventos) coincide con el ajustado: nada se cuenta dos veces.
    propio = tabla["rt"].to_numpy()
    ajustado = tabla["rt_sharadar"].to_numpy()
    assert np.max(np.abs(propio / propio[0] / (ajustado / ajustado[0]) - 1)) < 1e-3


def test_csv_rechaza_esquema_distinto_y_dos_fuentes(tmp_path):
    ruta = tmp_path / "XYZ.csv"
    pl.DataFrame({"date": [datetime.date(2020, 1, 2)], "close": [1.0]}).write_csv(ruta)
    with pytest.raises(datos.ErrorDatos):
        datos.leer_instrumento_csv(ruta)
    (tmp_path / "XYZ.parquet").write_bytes(b"")
    with pytest.raises(datos.ErrorDatos, match="no se mezclan"):
        datos.ruta_serie(tmp_path, "XYZ")


def test_discrepancias_revisadas_exigen_motivo_y_fuente(tmp_path):
    ruta = tmp_path / "revisadas.csv"
    ruta.write_text("# comentario\nticker,fecha,motivo,fuente\nGLD,2008-09-16,motivo,https://ejemplo\n", encoding="utf-8")
    assert ("GLD", "2008-09-16") in _cargar_revisadas(ruta)
    ruta.write_text("ticker,fecha,motivo,fuente\nGLD,2008-09-16,,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="sin motivo"):
        _cargar_revisadas(ruta)


def test_discrepancias_revisadas_del_repositorio_tienen_fuente():
    revisadas = _cargar_revisadas(RAIZ / "config" / "discrepancias_revisadas.csv")
    assert set(revisadas) == {("GLD", "2008-09-16"), ("GLD", "2008-09-18"), ("GLD", "2008-10-07")}


def test_concentracion_solo_etf_no_aplica_limite_por_accion():
    class Resultado:
        nombre = "Control sin gestión táctica"
        tickers = ["TLT", "GLD"]
        pesos = np.array([[0.25, 0.10], [0.15, 0.30]])

    fechas = np.array([datetime.date(2020, 1, 2), datetime.date(2020, 1, 3)])
    auditoria = cumplimiento.auditar_concentracion(Resultado, fechas, {"TLT": "ETF", "GLD": "ETF"}, 0.3)
    assert auditoria["acciones_en_cartera"] == 0
    assert auditoria["sesiones_con_exceso"] == 0
    assert auditoria["peso_instrumento_maximo"] == pytest.approx(0.30)
    assert auditoria["ticker_instrumento_maximo"] == "GLD"
    assert auditoria["sesiones_instrumento_sobre_limite"] == 2


CORRIDA_KHATAR = RAIZ / "reports" / "20261113-212729_khatar_ac5cbc42fb"


@pytest.mark.integracion
@pytest.mark.skipif(not CORRIDA_KHATAR.exists(), reason="corrida de KHATAR no disponible")
def test_contrato_khatar_desde_corrida_sin_textos_de_tavan():
    import json

    from pensionadas.contrato_producto import producto_desde_corrida

    paquete = producto_desde_corrida(CORRIDA_KHATAR)
    assert paquete["estado"] == "completada_con_advertencias"
    assert paquete["corrida"]["rebalanceos_usados"] == paquete["corrida"]["rebalanceos_archivo"] == 38
    cartera = paquete["carteras"][0]
    assert len(paquete["carteras"]) == 1
    assert cartera["nombre"] == "KHATAR — reproducción de pesos históricos"
    assert cartera["tipo"] == "reproduccion_historica"
    assert cartera["nombre_en_archivos"] == "Control sin gestión táctica"
    assert "no añadimos ninguna capa táctica propia" in cartera["reglas"].lower()
    sin_alias = {k: v for k, v in paquete.items() if k not in ("anexos", "carteras")}
    assert "Control sin gestión táctica" not in json.dumps(sin_alias, ensure_ascii=False)
    assert "Control sin gestión táctica" in paquete["anexos"]["alias_cartera"]
    assert list(paquete["series"]["patrimonio_usd"])[0] == cartera["nombre"]
    clasificacion = paquete["evidencia_tecnica"]["eventos_clasificacion"]
    assert len(clasificacion["declarados"]) == 9
    assert clasificacion["confirmados"] == 3
    assert clasificacion["inferidos"]["splits"] == 6
    assert clasificacion["inferidos"]["dividendos"] == 1758
    assert "INFERIDOS" in clasificacion["texto"]
    xlf = next(e for e in clasificacion["declarados"] if e["ticker"] == "XLF")
    assert xlf["tipo"] == "distribucion_en_especie" and xlf["tratamiento"].startswith("efectivo_equivalente")
    assert any("0.99" in s and "redondeo" in s for s in paquete["supuestos"])
    texto = json.dumps(paquete["evidencia_tecnica"], ensure_ascii=False) + json.dumps(paquete["limitaciones"], ensure_ascii=False)
    for ajeno in ("16 candidatos", "Sharadar (176", "ANDV", "closeadj; aproximado"):
        assert ajeno not in texto, ajeno
    matriz = {f["id"]: f["estado"] for f in paquete["cumplimiento"]}
    assert matriz["R07"] == "no verificado" and matriz["R08"] == "no verificado"


def test_otros_productos_no_heredan_la_configuracion_de_khatar():
    import json

    from pensionadas import productos
    from pensionadas.contrato_producto import producto_sin_corrida

    assert productos.configuracion_producto("kivun")["producto"] == "kivun"
    assert productos.configuracion_producto("tavan")["producto"] == "tavan"
    assert productos.configuracion_producto("khatar")["producto"] == "khatar"
    for otro in ("tavan", "kivun"):
        declarado = json.dumps(productos.configuracion_producto(otro), ensure_ascii=False)
        for propio in ("KHATAR — reproducción", "trend-vol-guard", "XLRE", "0.99"):
            assert propio not in declarado, (otro, propio)
    texto = json.dumps(producto_sin_corrida("kivun"), ensure_ascii=False)
    for propio in ("KHATAR — reproducción", "0.99", "trend-vol-guard", "XLRE"):
        assert propio not in texto, propio
    codigo = "".join((RAIZ / "src" / "pensionadas" / m).read_text(encoding="utf-8") for m in ("contrato_producto.py", "cumplimiento.py", "cli.py", "presentacion.py"))
    assert '!= "tavan"' not in codigo and '== "tavan"' not in codigo


def test_distribucion_grande_inferida_bloquea_si_no_esta_declarada(tmp_path):
    import types

    from pensionadas.corrida import _distribuciones_grandes

    fechas = np.array(["2016-09-16", "2016-09-19", "2016-09-20"], dtype="datetime64[D]")
    mercado = types.SimpleNamespace(
        tickers=["XLF", "AAA"],
        rutas={"XLF.csv": tmp_path / "XLF.csv", "AAA.parquet": tmp_path / "AAA.parquet"},
        dividendo=np.array([[0.0, 0.0], [4.43, 9.0], [0.0, 0.0]]),
        cierre=np.array([[23.61, 50.0], [19.31, 41.0], [19.32, 41.0]]),
        fechas=fechas,
    )
    sin_declarar = _distribuciones_grandes(mercado, None)
    assert [(h["ticker"], h["fecha"], h.get("revisada")) for h in sin_declarar] == [("XLF", "2016-09-19", None)]
    declarados = tmp_path / "eventos.csv"
    declarados.write_text(
        "# c\nticker,fecha,tipo,tratamiento\nXLF,2016-09-19,distribucion_en_especie,efectivo_equivalente\n", encoding="utf-8"
    )
    con_declaracion = _distribuciones_grandes(mercado, declarados)
    assert con_declaracion[0]["revisada"].startswith("distribucion_en_especie")


def test_evidencia_externa_trazable():
    import csv

    lineas = [l for l in (RAIZ / "config" / "evidencia_etf.csv").read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
    filas = list(csv.DictReader(lineas))
    for fila in filas:
        assert fila["lectura"] in ("documento_primario_leido", "fuente_secundaria_leida", "referencia_no_consultada"), fila
        assert fila["dato"] and fila["fecha_consulta"], fila
        if fila["lectura"] != "referencia_no_consultada":
            assert fila["url"].startswith("https://") and fila["documento"] and fila["fecha_documento"], fila
    comprobaciones = {(f["ticker"], f["comprobacion"]) for f in filas}
    eventos = [l for l in (RAIZ / "config" / "eventos_etf_confirmados.csv").read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
    for evento in csv.DictReader(eventos):
        assert any(evento["ticker"] in t.split(";") and c == evento["referencia"] for t, c in comprobaciones), evento
        primarias = [f for f in filas if evento["ticker"] in f["ticker"].split(";") and f["comprobacion"] == evento["referencia"] and f["lectura"] == "documento_primario_leido"]
        assert (evento["estado"] == "confirmado_documento_primario") == bool(primarias), evento
        assert evento["estado"] in ("confirmado_documento_primario", "inferido_sin_documento"), evento


CORRIDA_DBC_OFICIAL = RAIZ / "reports" / "20261114-093709_khatar_1b334fdc0f"


@pytest.mark.integracion
@pytest.mark.skipif(not (CORRIDA_KHATAR.exists() and CORRIDA_DBC_OFICIAL.exists()), reason="corridas de KHATAR no disponibles")
def test_corrida_con_importes_oficiales_de_dbc_solo_cambia_esos_abonos():
    anterior = pl.read_csv(CORRIDA_KHATAR / "eventos.csv")
    nueva = pl.read_csv(CORRIDA_DBC_OFICIAL / "eventos.csv")
    unido = anterior.join(nueva, on=["fecha", "ticker", "tipo"], suffix="_nueva")
    assert unido.height == anterior.height == nueva.height
    distintos = unido.filter((pl.col("monto_usd") - pl.col("monto_usd_nueva")).abs() > 1e-9)
    assert sorted(zip(distintos["ticker"], distintos["fecha"])) == [("DBC", "2024-12-23"), ("DBC", "2025-12-22")]
    assert "1.11582 USD/acción" in distintos.filter(pl.col("fecha") == "2024-12-23")["detalle_nueva"][0]
    assert pl.read_csv(CORRIDA_KHATAR / "operaciones.csv")["cantidad"].to_list() == pl.read_csv(CORRIDA_DBC_OFICIAL / "operaciones.csv")["cantidad"].to_list()


@pytest.mark.integracion
@pytest.mark.skipif(not CORRIDA_DBC_OFICIAL.exists(), reason="corrida de KHATAR con DBC oficial no disponible")
def test_corrida_con_nombre_nuevo_no_declara_alias_y_usa_reglas_del_producto():
    from pensionadas.contrato_producto import producto_desde_corrida

    paquete = producto_desde_corrida(CORRIDA_DBC_OFICIAL)
    cartera = paquete["carteras"][0]
    assert cartera["nombre"] == "KHATAR — reproducción de pesos históricos"
    assert cartera["tipo"] == "reproduccion_historica"
    assert "nombre_en_archivos" not in cartera
    assert "alias_cartera" not in paquete["anexos"]
    assert cartera["reglas"].startswith("Reproduce los pesos históricos")
