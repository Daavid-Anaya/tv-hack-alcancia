"""Pruebas de corrección del motor contable (casos calculables a mano)."""

from __future__ import annotations

import numpy as np
import pytest

from conftest import construir_mercado, parametros
from pensionadas import benchmarks
from pensionadas.motor import CorridaBloqueada, simular
from pensionadas.politicas import BuyAndHold, GestionActiva, RebalanceoMensual, fin_de_mes


def test_activos_planos_patrimonio_constante(mercado_plano):
    """Sin costos, sin interés y precios planos: el patrimonio no cambia."""
    resultado = simular(mercado_plano, RebalanceoMensual(np.array([0.4, 0.3]), fin_de_mes(mercado_plano.fechas)),
                        parametros(remunerar_efectivo=False), 1, 39)
    assert np.allclose(resultado.patrimonio, 1000.0)
    assert np.allclose(resultado.efectivo[0], 300.0)


def test_un_activo_retorno_conocido_y_deriva():
    """70% en un activo que sube 10%: patrimonio 1070 y peso derivado 77/107."""
    cierres = np.array([100.0, 100.0, 100.0, 110.0, 110.0])
    mercado = construir_mercado(cierres)
    resultado = simular(mercado, BuyAndHold(np.array([0.7])), parametros(remunerar_efectivo=False), 1, 4)
    assert resultado.patrimonio[-1] == pytest.approx(1070.0)
    assert resultado.pesos[-1, 0] == pytest.approx(770.0 / 1070.0)
    assert resultado.efectivo[-1] == pytest.approx(300.0)


def test_rebalanceo_con_comision_no_crea_capital():
    """Con spread de 10 pb el patrimonio cae exactamente por el costo y el efectivo concilia."""
    mercado = construir_mercado(np.full(10, 100.0))
    resultado = simular(mercado, BuyAndHold(np.array([0.7])), parametros(remunerar_efectivo=False, spread_bps=10), 1, 9)
    costo = 700.0 * 10 / 1e4
    assert resultado.costos.sum() == pytest.approx(costo)
    assert resultado.patrimonio[-1] == pytest.approx(1000.0 - costo)
    assert resultado.acciones[-1, 0] == pytest.approx(7.0)


def test_comision_por_accion_y_minima():
    """Comisión = max(mínima, por acción x cantidad)."""
    mercado = construir_mercado(np.full(5, 100.0))
    resultado = simular(mercado, BuyAndHold(np.array([0.7])),
                        parametros(remunerar_efectivo=False, comision_por_accion=0.01, comision_minima=1.0), 1, 4)
    assert resultado.costos.sum() == pytest.approx(1.0)


def test_acciones_enteras_y_efectivo_residual():
    """Sin fracciones se compra floor(700/300)=2 acciones y el residual queda conciliado en efectivo."""
    mercado = construir_mercado(np.full(5, 300.0))
    resultado = simular(mercado, BuyAndHold(np.array([0.7])), parametros(remunerar_efectivo=False, fracciones=False), 1, 4)
    assert resultado.acciones[-1, 0] == 2
    assert resultado.efectivo[-1] == pytest.approx(400.0)


def test_split_y_dividendo_sin_doble_conteo():
    """Split 2:1 y dividendo bruto: patrimonio = acciones*precio + efectivo + dividendo una sola vez."""
    cierres = np.array([100.0, 100.0, 100.0, 50.0, 50.0, 50.0])
    splits = np.array([1, 1, 1, 2, 1, 1], dtype=float)
    dividendos = np.array([0, 0, 0, 0, 0.5, 0], dtype=float)
    mercado = construir_mercado(cierres, splits=splits, dividendos=dividendos)
    resultado = simular(mercado, BuyAndHold(np.array([0.7])), parametros(remunerar_efectivo=False), 1, 5)
    assert resultado.acciones[-1, 0] == pytest.approx(14.0)
    assert resultado.dividendos.sum() == pytest.approx(7.0)
    assert resultado.patrimonio[-1] == pytest.approx(14 * 50 + 300 + 7)


def test_interes_del_efectivo_act360():
    """Efectivo 300 al 3.6% Act/360 un día = 0.03 USD."""
    mercado = construir_mercado(np.full(3, 100.0), tasa=0.036)
    resultado = simular(mercado, BuyAndHold(np.array([0.7])), parametros(), 1, 2)
    assert resultado.intereses[1] == pytest.approx(300 * 0.036 / 360)


def test_senal_al_cierre_se_ejecuta_en_la_apertura_siguiente():
    """La compra se ejecuta a la apertura de t+1 (precio distinto del cierre de t)."""
    cierres = np.array([100.0, 100.0, 100.0, 100.0])
    aperturas = np.array([100.0, 100.0, 120.0, 100.0])
    mercado = construir_mercado(cierres, aperturas)
    senal = np.array([[0.0], [1.0], [1.0], [1.0]])
    politica = GestionActiva(np.array([0.7]), senal, np.zeros(4, dtype=bool), "prueba")
    resultado = simular(mercado, politica, parametros(remunerar_efectivo=False), 1, 3)
    assert resultado.operaciones[0]["fecha_ejecucion"] == str(mercado.fechas[2])
    assert resultado.operaciones[0]["precio_usd"] == pytest.approx(120.0)


def test_modificar_futuro_no_cambia_decisiones_pasadas():
    """Cambiar precios después de t no altera posiciones ni patrimonio hasta t."""
    rng = np.random.default_rng(7)
    cierres = 100 * np.cumprod(1 + rng.normal(0, 0.01, (60, 2)), axis=0)
    mercado = construir_mercado(cierres)
    alterado = construir_mercado(np.vstack([cierres[:40], cierres[40:] * 3]))
    pesos = np.array([0.35, 0.35])
    a = simular(mercado, RebalanceoMensual(pesos, fin_de_mes(mercado.fechas)), parametros(), 1, 59)
    b = simular(alterado, RebalanceoMensual(pesos, fin_de_mes(alterado.fechas)), parametros(), 1, 59)
    assert np.allclose(a.patrimonio[:39], b.patrimonio[:39])
    assert np.allclose(a.acciones[:39], b.acciones[:39])


def test_deslistado_bloquea_la_corrida():
    """Si la serie termina antes del fin, la corrida se bloquea (no se vende al último cierre)."""
    cierres = np.array([[100.0], [100.0], [100.0], [np.nan], [np.nan]])
    mercado = construir_mercado(cierres)
    with pytest.raises(CorridaBloqueada, match="Posible deslistado"):
        simular(mercado, BuyAndHold(np.array([0.7])), parametros(), 1, 4)


def test_precio_ausente_difiere_la_orden_y_valua_al_ultimo_cierre():
    """Sin apertura en t+1 la orden se difiere; la valuación usa el último cierre válido."""
    cierres = np.array([[100.0, 10.0], [100.0, 10.0], [np.nan, 10.0], [100.0, 10.0], [100.0, 10.0]])
    mercado = construir_mercado(cierres)
    resultado = simular(mercado, BuyAndHold(np.array([0.35, 0.35])), parametros(remunerar_efectivo=False), 2, 4)
    tipos = [e["tipo"] for e in resultado.eventos]
    assert "orden_diferida" in tipos
    assert resultado.acciones[0, 0] == 0
    assert resultado.acciones[1, 0] > 0


def test_no_cotiza_al_inicio_bloquea():
    """No se rellenan precios anteriores al listado."""
    cierres = np.array([[np.nan], [np.nan], [100.0], [100.0]])
    with pytest.raises(CorridaBloqueada, match="no cotiza"):
        simular(construir_mercado(cierres), BuyAndHold(np.array([0.7])), parametros(), 1, 3)


def test_benchmark_mezcla_verificacion_independiente():
    """70/30 rebalanceado a fin de mes: cálculo independiente con bucle explícito."""
    rng = np.random.default_rng(3)
    cierres = 100 * np.cumprod(1 + rng.normal(0, 0.01, 90))
    mercado = construir_mercado(cierres, tasa=0.05)
    marca = fin_de_mes(mercado.fechas)
    efectivo = benchmarks.tasa_diaria(mercado, 1, 89, 360, True)
    obtenido = benchmarks.mezcla_con_efectivo(mercado, 0, 1, 89, 1000.0, 0.3, marca, efectivo)
    unidades = 700 / cierres[1]
    caja = 300.0
    for paso, sesion in enumerate(range(1, 90)):
        if paso > 0:
            caja *= 1 + 0.05 / 360
        total = unidades * cierres[sesion] + caja
        assert obtenido[paso] == pytest.approx(total)
        if marca[sesion]:
            unidades, caja = 0.7 * total / cierres[sesion], 0.3 * total


def test_gestion_activa_no_redistribuye_efectivo():
    """Al salir de un activo, el efectivo liberado no se compra en el otro."""
    cierres = np.full((8, 2), 100.0)
    mercado = construir_mercado(cierres)
    senal = np.ones((8, 2))
    senal[3:, 0] = 0
    politica = GestionActiva(np.array([0.35, 0.35]), senal, np.zeros(8, dtype=bool), "prueba")
    resultado = simular(mercado, politica, parametros(remunerar_efectivo=False), 1, 7)
    assert resultado.acciones[-1, 0] == 0
    assert resultado.acciones[-1, 1] == pytest.approx(3.5)
    assert resultado.efectivo[-1] == pytest.approx(650.0)


def test_repeticion_determinista():
    """Mismos datos y configuración: mismos resultados."""
    rng = np.random.default_rng(11)
    cierres = 100 * np.cumprod(1 + rng.normal(0, 0.01, (80, 3)), axis=0)
    mercado = construir_mercado(cierres)
    pesos = np.array([0.3, 0.2, 0.2])
    a = simular(mercado, RebalanceoMensual(pesos, fin_de_mes(mercado.fechas)), parametros(spread_bps=5), 1, 79)
    b = simular(mercado, RebalanceoMensual(pesos, fin_de_mes(mercado.fechas)), parametros(spread_bps=5), 1, 79)
    assert np.array_equal(a.patrimonio, b.patrimonio)


def test_racha_sin_cotizacion_excedida_detiene_la_corrida():
    """Más de max_sin_cotizacion sesiones seguidas sin dato: la corrida se detiene."""
    cierres = np.array([[100.0], [100.0], [np.nan], [np.nan], [np.nan], [100.0]])
    mercado = construir_mercado(cierres)
    with pytest.raises(CorridaBloqueada, match="sin cotización"):
        simular(mercado, BuyAndHold(np.array([0.7])), parametros(max_sin_cotizacion=2), 1, 5)
    resultado = simular(mercado, BuyAndHold(np.array([0.7])), parametros(max_sin_cotizacion=3), 1, 5)
    assert resultado.patrimonio[-1] == pytest.approx(1000.0)


def test_no_opera_con_precio_arrastrado():
    """Una orden de un día sin cotización no se ejecuta al cierre arrastrado: espera a la apertura real."""
    cierres = np.array([[100.0], [100.0], [np.nan], [np.nan], [130.0]])
    aperturas = np.array([[100.0], [100.0], [np.nan], [np.nan], [125.0]])
    resultado = simular(construir_mercado(cierres, aperturas), BuyAndHold(np.array([0.7])), parametros(remunerar_efectivo=False), 2, 4)
    assert len(resultado.operaciones) == 1
    assert resultado.operaciones[0]["precio_usd"] == pytest.approx(125.0)
    assert resultado.operaciones[0]["fecha_ejecucion"] == str(resultado.fechas[-1])


def test_limite_de_participacion_usa_volumen_previo():
    """Orden <= 5% del monto medio de las sesiones previas; el volumen del día de ejecución no cuenta."""
    sesiones = 8
    mercado = construir_mercado(np.full(sesiones, 100.0))
    mercado.monto_operado[:] = 2000.0
    mercado.monto_operado[2] = 1e12
    resultado = simular(mercado, BuyAndHold(np.array([0.7])),
                        parametros(remunerar_efectivo=False, participacion_maxima=0.05, ventana_volumen=1), 2, sesiones - 1)
    primera = resultado.operaciones[0]
    assert primera["fecha_ejecucion"] == str(mercado.fechas[2])
    assert primera["cantidad"] == pytest.approx(1.0)
    # Al día siguiente el volumen del día 2 ya es conocido y se completa el objetivo de 7 acciones.
    assert resultado.operaciones[1]["fecha_ejecucion"] == str(mercado.fechas[3])
    assert sum(o["cantidad"] for o in resultado.operaciones) == pytest.approx(7.0)
    assert any(e["tipo"] == "orden_limitada_volumen" for e in resultado.eventos)


def test_truncar_elimina_el_futuro():
    mercado = construir_mercado(np.arange(1.0, 11.0))
    corto = mercado.truncar(5)
    assert corto.fechas.size == 6 and corto.cierre.shape[0] == 6
    assert mercado.max_sesiones_sin_cotizacion(0, 9)[0] == 0


def test_pesos_historicos_venden_lo_que_sale_y_no_tocan_instrumentos_sin_cotizar():
    """Rebalanceos dados: lo que sale se vende; un instrumento no tenido y sin precio no genera órdenes."""
    from pensionadas.politicas import PesosHistoricos

    cierres = np.array([
        [100.0, 50.0, np.nan],
        [100.0, 50.0, np.nan],
        [100.0, 50.0, np.nan],
        [100.0, 50.0, 20.0],
        [100.0, 50.0, 20.0],
    ])
    mercado = construir_mercado(cierres)
    senales = {0: {0: 0.70}, 2: {1: 0.35, 2: 0.35}}
    resultado = simular(mercado, PesosHistoricos(senales, 3), parametros(remunerar_efectivo=False), 1, 4, cobertura_completa=False)
    assert resultado.acciones[0, 0] == pytest.approx(7.0)
    assert resultado.acciones[-1, 0] == 0
    assert resultado.acciones[-1, 1] == pytest.approx(7.0)
    assert resultado.acciones[-1, 2] == pytest.approx(17.5)
    assert not any(e["tipo"] == "orden_diferida" for e in resultado.eventos)
    assert np.isfinite(resultado.pesos).all()


def test_deslistado_con_posicion_abierta_bloquea_en_modo_historico():
    from pensionadas.politicas import PesosHistoricos

    cierres = np.array([[100.0], [100.0], [100.0], [np.nan], [np.nan]])
    with pytest.raises(CorridaBloqueada, match="posición abierta"):
        simular(construir_mercado(cierres), PesosHistoricos({0: {0: 0.7}}, 1), parametros(), 1, 4, cobertura_completa=False)


def test_evento_corporativo_mixto_convierte_posicion_sin_venta_ficticia():
    """Fusión: 7 acciones -> 7 x 5 USD + 7 x 0.75 = 5.25 acciones del adquirente (5 enteras + 0.25 en efectivo)."""
    from pensionadas.politicas import PesosHistoricos

    cierres = np.array([[100.0, 40.0], [100.0, 40.0], [100.0, 40.0], [np.nan, 40.0], [np.nan, 42.0]])
    mercado = construir_mercado(cierres)
    evento = {"columna": 0, "sesion": 3, "efectivo_por_accion": 5.0, "columna_recibida": 1, "acciones_por_accion": 0.75,
              "ticker": "A0", "ticker_recibido": "A1"}
    resultado = simular(mercado, PesosHistoricos({0: {0: 0.70}}, 2), parametros(remunerar_efectivo=False, fracciones=False), 1, 4,
                        cobertura_completa=False, eventos_corporativos=[evento])
    assert resultado.acciones[-1, 0] == 0
    assert resultado.acciones[-1, 1] == 5
    assert len(resultado.operaciones) == 1
    corporativo = [e for e in resultado.eventos if e["tipo"] == "evento_corporativo"][0]
    assert corporativo["monto_usd"] == pytest.approx(7 * 5.0 + 0.25 * 40.0)
    assert resultado.efectivo[-1] == pytest.approx(300.0 + 7 * 5.0 + 0.25 * 40.0)
    assert resultado.patrimonio[-1] == pytest.approx(resultado.efectivo[-1] + 5 * 42.0)


def test_deslistado_con_evento_documentado_no_bloquea():
    from pensionadas.politicas import PesosHistoricos

    cierres = np.array([[100.0], [100.0], [100.0], [np.nan], [np.nan]])
    evento = {"columna": 0, "sesion": 3, "efectivo_por_accion": 101.0, "columna_recibida": None, "acciones_por_accion": 0.0, "ticker": "A0"}
    resultado = simular(construir_mercado(cierres), PesosHistoricos({0: {0: 0.7}}, 1), parametros(remunerar_efectivo=False), 1, 4,
                        cobertura_completa=False, eventos_corporativos=[evento])
    assert resultado.patrimonio[-1] == pytest.approx(300 + 7 * 101)


def test_sharpe_de_sensibilidad_usa_dff_aun_sin_remunerar_el_efectivo():
    """El escenario 'efectivo cero' cambia lo que gana la caja, no la tasa libre de riesgo del Sharpe."""
    from types import SimpleNamespace

    from pensionadas import corrida, metricas

    rng = np.random.default_rng(11)
    cierres = 100 * np.cumprod(1 + rng.normal(0.0004, 0.01, 120))
    mercado = construir_mercado(cierres, tasa=0.05)
    inicio, fin = 1, 119
    configuracion = SimpleNamespace(
        base_dias_efectivo=360, capital_inicial_usd=1000.0, remuneracion_efectivo="dff",
        costos=SimpleNamespace(comision_minima_usd=0.0, comision_por_accion_usd=0.0, spread_bps_por_lado=0.0),
        ejecucion=SimpleNamespace(fracciones=True, max_sesiones_sin_cotizacion=5, participacion_maxima=None,
                                  ventana_volumen_sesiones=20, retraso_sesiones=1, tolerancia_peso=0.0),
    )
    sesion = SimpleNamespace(configuracion=configuracion, mercado=mercado, mercado_cartera=mercado, inicio=inicio, fin=fin)
    sesiones = fin - inicio + 1
    referencia = 1000.0 * cierres[inicio: fin + 1] / cierres[inicio]
    grid = {"spread_bps": [], "efectivo": ["dff", "cero"], "retraso_sesiones": []}
    filas = corrida._sensibilidad_politicas(sesion, {"BH": BuyAndHold(np.array([0.7]))}, grid, referencia,
                                            {"completo": (0, sesiones - 1)})
    sharpe = {f["valor"]: f["sharpe"] for f in filas}

    sin_interes = simular(mercado, BuyAndHold(np.array([0.7])), parametros(remunerar_efectivo=False), inicio, fin)
    dff = benchmarks.tasa_diaria(mercado, inicio, fin, 360, True)
    esperado = metricas.calcular(sin_interes.patrimonio, 1000.0, mercado.fechas[inicio: fin + 1], dff, referencia)["sharpe"]
    assert sharpe["cero"] == pytest.approx(esperado)
    assert sharpe["cero"] < sharpe["dff"]
