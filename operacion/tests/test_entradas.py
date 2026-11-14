"""Validación de configuración, cartera, indicadores, regímenes y métricas."""

from __future__ import annotations

import pathlib

import numpy as np
import pytest

from pensionadas import indicadores, metricas, regimenes
from pensionadas.cartera import ErrorCartera, Instrumento, cargar_cartera
from pensionadas.config import ErrorConfiguracion, cargar_configuracion

RAIZ = pathlib.Path(__file__).resolve().parents[1]  # operacion/
# Datos fuera del módulo, en la raíz del repositorio (rutas ../referencias/ de las configuraciones).
REFERENCIAS = RAIZ.parent / "referencias"
REGISTRO = {
    t: Instrumento("x", "x", "x", "USD", t, t, "US Equity") for t in ("AAA", "BBB", "CCC")
}


def _cartera(tmp_path: pathlib.Path, texto: str):
    """Escribe y carga una cartera temporal."""
    ruta = tmp_path / "c.csv"
    ruta.write_text(texto, encoding="utf-8")
    return cargar_cartera(ruta, REGISTRO, 0.70, 1e-6, 0.70)


def test_cartera_valida(tmp_path):
    cartera = _cartera(tmp_path, "ticker,peso\nAAA,0.42\nBBB,0.28\n")
    assert cartera.peso_invertido == pytest.approx(0.70)


def test_cartera_txt_punto_y_coma(tmp_path):
    cartera = _cartera(tmp_path, "ticker;peso\nAAA;0.40\nCCC;0.30\n")
    assert cartera.tickers == ("AAA", "CCC")


@pytest.mark.parametrize("texto, mensaje", [
    ("ticker,peso\nAAA,0.5\nBBB,0.5\n", "debe ser 0.7"),
    ("ticker,peso\nAAA,0.8\nBBB,-0.1\n", "negativo"),
    ("ticker,peso\nAAA,0.35\nAAA,0.35\n", "duplicado"),
    ("ticker,peso\nAAA,0.35\nZZZ,0.35\n", "no está en el registro"),
    ("ticker,peso\nAAA,abc\nBBB,0.7\n", "no numérico"),
    ("simbolo,peso\nAAA,0.7\n", "Encabezado"),
    ("ticker,peso\nAAA,nan\nBBB,0.7\n", "no finito"),
])
def test_cartera_invalida(tmp_path, texto, mensaje):
    with pytest.raises(ErrorCartera, match=mensaje):
        _cartera(tmp_path, texto)


def _yaml(tmp_path: pathlib.Path, cambios: str) -> pathlib.Path:
    """Copia la configuración de ejemplo con reemplazos de texto."""
    texto = (RAIZ / "config" / "tavan_ejemplo.yaml").read_text(encoding="utf-8")
    for viejo, nuevo in (linea.split("=>") for linea in cambios.splitlines() if linea):
        texto = texto.replace(viejo, nuevo)
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    for carpeta in ("config",):
        (tmp_path / carpeta).mkdir(exist_ok=True)
    ruta = tmp_path / "config" / "x.yaml"
    texto = texto.replace("../referencias/", str(REFERENCIAS).replace("\\", "/") + "/")
    texto = texto.replace("config/etf_elegibles.yaml", str(RAIZ / "config" / "etf_elegibles.yaml").replace("\\", "/"))
    for archivo in ("experimentos.yaml", "calendario_sesiones.csv", "escisiones.csv"):
        texto = texto.replace(f"config/{archivo}", str(RAIZ / "config" / archivo).replace("\\", "/"))
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def requiere_datos(funcion):
    """Prueba de INTEGRACIÓN: necesita los datos privados de ../referencias/ (se omite si faltan)."""
    omitir = pytest.mark.skipif(not REFERENCIAS.exists(), reason="../referencias/ no disponible")

    return pytest.mark.integracion(omitir(funcion))


@requiere_datos
@pytest.mark.parametrize("cambio, mensaje", [
    ("moneda: USD=>moneda: MXN", "USD"),
    ("producto: tavan=>producto: kivun", "gestión activa deshabilitada"),
    ("producto: tavan=>producto: khatar", "gestión activa deshabilitada"),
    ("producto: tavan=>producto: sikun", "desconocido"),
    ("suma_objetivo: 0.70=>suma_objetivo: 0.90", "debe ser 1"),
    ("max_sesiones_sin_cotizacion: 5=>antiguedad_maxima_sesiones: 5", "reemplazado"),
    ("participacion_maxima: 0.05=>participacion_maxima: 1.5", "participacion_maxima"),
    ("objetivo: 0.30=>objetivo: 0.10", "debe ser 1"),
    ("retraso_sesiones: 1=>retraso_sesiones: 0", "retraso"),
    ("prueba: [2020-01-01=>prueba: [2019-06-01", "solapa"),
    ("deslistado: bloquear=>deslistado: vender_ultimo_cierre", "deslistado"),
])
def test_configuracion_rechazada(tmp_path, cambio, mensaje):
    with pytest.raises(ErrorConfiguracion, match=mensaje):
        cargar_configuracion(_yaml(tmp_path, cambio))


@requiere_datos
def test_configuracion_ejemplo_valida():
    configuracion = cargar_configuracion(RAIZ / "config" / "tavan_ejemplo.yaml")
    assert configuracion.suma_objetivo + configuracion.efectivo_objetivo == pytest.approx(1.0)


def test_sma_y_ema_conocidas():
    serie = np.arange(1.0, 11.0)
    assert indicadores.sma(serie, 3)[2] == pytest.approx(2.0)
    assert np.isnan(indicadores.sma(serie, 3)[1])
    plana = np.full(50, 7.0)
    assert indicadores.ema(plana, 10)[-1] == pytest.approx(7.0)


def test_indicadores_causales():
    """Alterar el futuro no cambia indicadores pasados."""
    rng = np.random.default_rng(1)
    serie = 100 * np.cumprod(1 + rng.normal(0, 0.01, 400))
    alterada = serie.copy()
    alterada[300:] *= 2
    for funcion in (lambda x: indicadores.sma(x, 50), lambda x: indicadores.ema(x, 30),
                    lambda x: indicadores.macd(x, 12, 26, 9), lambda x: indicadores.rsi(x, 14),
                    lambda x: indicadores.adx(x * 1.01, x * 0.99, x, 14)):
        a = funcion(serie)[:300]
        b = funcion(alterada)[:300]
        assert np.allclose(a, b, equal_nan=True)


def test_regimen_confirmacion():
    crudo = np.array([1, 1, -1, 1, -1, -1, -1, 0], dtype=float)
    salida = regimenes.confirmar(crudo, 3)
    assert list(salida) == [1, 1, 1, 1, 1, 1, -1, -1]


def test_regimen_retrospectivo_usa_futuro_y_lo_declara():
    serie = np.concatenate([np.linspace(100, 200, 200), np.linspace(200, 100, 200)])
    etiqueta = regimenes.regimen_retrospectivo(serie, {"retro_umbral_giro": 0.15, "retro_umbral_lateral_anual": 0.10})
    assert etiqueta[100] == regimenes.ALCISTA
    assert etiqueta[300] == regimenes.BAJISTA
    assert regimenes.puntos_de_giro(serie, 0.15) == [0, 199, 399]


def test_retraso_de_deteccion_desde_el_pico():
    """El retraso se mide desde el pico retrospectivo hasta la primera etiqueta bajista causal."""
    fechas = np.arange(np.datetime64("2020-01-01"), np.datetime64("2020-01-01") + np.timedelta64(10, "D")).astype("datetime64[D]")
    retro = np.array([1, 1, -1, -1, -1, -1, 1, 1, 1, 1], dtype=float)
    causal = np.array([1, 1, 1, 1, -1, -1, -1, 1, 1, 1], dtype=float)
    estad = regimenes.estadisticas(fechas, causal, retro)
    assert estad["retraso_mediano_sesiones"] == 2
    assert estad["episodios_bajistas_no_detectados"] == 0


def test_metricas_contra_calculo_independiente():
    rng = np.random.default_rng(5)
    rend = rng.normal(0.0004, 0.01, 500)
    valores = 1000 * np.cumprod(1 + rend)
    fechas = np.arange(np.datetime64("2020-01-01"), np.datetime64("2020-01-01") + np.timedelta64(500, "D")).astype("datetime64[D]")
    m = metricas.calcular(valores, 1000.0, fechas, np.zeros(500), valores)
    assert m["volatilidad_anual"] == pytest.approx(np.std(rend, ddof=1) * np.sqrt(252))
    assert m["sharpe"] == pytest.approx(rend.mean() / rend.std(ddof=1) * np.sqrt(252))
    assert m["beta"] == pytest.approx(1.0)
    assert m["tracking_error"] == pytest.approx(0.0, abs=1e-12)
    pico = np.maximum.accumulate(np.concatenate([[1000], valores]))
    assert m["drawdown_maximo"] == pytest.approx((np.concatenate([[1000], valores]) / pico - 1).min())


def test_metricas_muestra_insuficiente():
    fechas = np.arange(np.datetime64("2020-01-01"), np.datetime64("2020-01-11", "D")).astype("datetime64[D]")
    m = metricas.calcular(np.full(10, 1000.0), 1000.0, fechas, np.zeros(10))
    assert "nota" in m and "cagr" not in m


@requiere_datos
@pytest.mark.parametrize("producto", ["kivun", "khatar"])
def test_kivun_khatar_aceptan_cartera_externa_sin_gestion_activa(producto):
    configuracion = cargar_configuracion(RAIZ / "config" / f"{producto}_ejemplo.yaml")
    assert configuracion.producto == producto
    assert not configuracion.gestion_activa_permitida
    assert configuracion.archivo_experimentos is None
    assert configuracion.suma_objetivo == pytest.approx(0.70)


@requiere_datos
def test_mandato_70_30_obligatorio(tmp_path):
    with pytest.raises(ErrorConfiguracion, match="mandato"):
        cargar_configuracion(_yaml(tmp_path, "suma_objetivo: 0.70=>suma_objetivo: 0.80\nobjetivo: 0.30=>objetivo: 0.20"))


def test_voto_de_cartera_normaliza_por_bloque_invertido():
    """Pesos 0.42/0.28 (suman 0.70): alcista + bajista = (0.42 - 0.28)/0.70 = 0.2 -> lateral."""
    pesos = np.array([0.42, 0.28])
    codigos = np.array([[1.0, -1.0], [1.0, 0.0], [-1.0, -1.0], [1.0, np.nan]])
    salida = regimenes.agregar(codigos, pesos)
    assert list(salida) == [regimenes.LATERAL, regimenes.ALCISTA, regimenes.BAJISTA, regimenes.ALCISTA]


def test_transiciones_de_regimen():
    fechas = np.arange(np.datetime64("2020-01-01"), np.datetime64("2020-01-01") + np.timedelta64(6, "D")).astype("datetime64[D]")
    filas = regimenes.transiciones(fechas, np.array([np.nan, 1, 1, 0, 0, -1], dtype=float))
    assert [(f["fecha"], f["desde"], f["hacia"]) for f in filas] == [
        ("2020-01-02", "sin etiqueta", "alcista"), ("2020-01-04", "alcista", "lateral"), ("2020-01-06", "lateral", "bajista"),
    ]
    assert filas[1]["sesiones_en_previo"] == 2


def test_regresion_alpha_beta_recupera_parametros_conocidos():
    """Datos simulados con alpha diario 0.0002 y beta 0.7: los IC 95% HAC deben contenerlos."""
    rng = np.random.default_rng(42)
    n = 3000
    rf = np.full(n, 0.0001)
    benchmark = rf + rng.normal(0.0003, 0.01, n)
    cartera = rf + 0.0002 + 0.7 * (benchmark - rf) + rng.normal(0, 0.003, n)
    r = metricas.regresion_alpha_beta(cartera, benchmark, rf)
    assert r["beta_ic95_inf"] < 0.7 < r["beta_ic95_sup"]
    assert r["alpha_anual_ic95_inf"] < 0.0002 * 252 < r["alpha_anual_ic95_sup"]
    assert 0.8 < r["r2"] < 1
    assert r["n"] == n and r["rezagos_nw"] == int(np.floor(4 * (n / 100) ** (2 / 9)))
    corta = metricas.regresion_alpha_beta(cartera[:10], benchmark[:10], rf[:10])
    assert "no disponible" in corta["nota"]
