"""Aísla la mezcla de señales y delega toda cifra de desempeño al motor del proyecto."""

import contextlib
import importlib.metadata
import json
import pathlib
import sys

import numpy
import pandas

RAIZ = pathlib.Path(__file__).resolve().parents[2]
CARPETA = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "Experiments"))

import backtest_engine  # noqa: E402
import portfolio_construction  # noqa: E402

MEZCLAS = {
    "quality_70_momentum_30": 0.70,
    "quality_50_momentum_50": 0.50,
    "quality_30_momentum_70": 0.30,
}
COSTOS = {
    "cash_reserve_percentage": 0.02,
    "commission_model": "per_share",
    "commission_cents": 0.005,
    "slippage_model": "basis_points",
    "slippage_basis_points": 5.0,
}
METRICAS = {
    "CAGR": "Annualized Return (CAGR)",
    "volatilidad": "Annualized Volatility",
    "Sharpe": "Portfolio Sharpe Ratio",
    "Sortino": "Portfolio Sortino Ratio",
    "caida_maxima": "Max Drawdown",
    "valor_final": "End Balance",
}
# El benchmark del motor es el índice KN US Equity Core (regla del dueño, 2026-11-13).
BENCHMARK = "KN_CORE"
VENTANAS = {
    "completa": ("2004-06-01", "2026-08-14"),
    "mitad_1": ("2004-06-01", "2015-06-01"),
    "mitad_2": ("2015-06-01", "2026-08-14"),
    "hasta_2025": ("2004-06-01", "2025-12-31"),
}


def comprobar(condicion: bool, message: str) -> None:
    """Detiene una etapa antes de que un error se convierta en un resultado plausible."""
    if not condicion:

        raise ValueError(message)


def construir() -> list[str]:
    """Estandariza las familias sin usar rendimientos posteriores a cada decisión."""
    diagnosticos = CARPETA / "Diagnosticos"
    diagnosticos.mkdir(parents=True, exist_ok=True)
    panel = pandas.read_parquet(RAIZ / "Data/Refinery/panel_puntajes.parquet")
    maestro = pandas.read_csv(RAIZ / "Universe/Security_Master.csv")
    comprobar(
        not panel.duplicated(["fecha", "main_identifier"]).any(),
        "Llaves repetidas en el panel",
    )
    comprobar(
        panel.main_identifier.isin(maestro.main_identifier).all(),
        "El panel contiene llaves ausentes del maestro",
    )
    columnas = ["r_puntaje_quality", "r_puntaje_momentum"]
    grupos = panel.groupby("fecha")[columnas]
    desvios = grupos.transform("std")
    datos_finitos = numpy.isfinite(panel[columnas]).to_numpy()
    dispersion_positiva = desvios.gt(0).to_numpy()
    comprobar(
        datos_finitos.all() and dispersion_positiva.all(),
        "Puntajes ausentes o bloques sin dispersión",
    )
    estandarizados = (panel[columnas] - grupos.transform("mean")) / desvios
    normalizados = panel.assign(
        r_bloque_quality=estandarizados[columnas[0]],
        r_bloque_momentum=estandarizados[columnas[1]],
    )
    escalas = normalizados.groupby("fecha")[["r_bloque_quality", "r_bloque_momentum"]]
    comprobar(
        numpy.allclose(escalas.mean(), 0.0)
        and numpy.allclose(escalas.std(), 1.0),
        "La estandarización por fecha falló",
    )
    normalizados.to_parquet(diagnosticos / "panel_bloques.parquet", index=False)
    selecciones = {}
    for nombre, proporcion in MEZCLAS.items():
        puntajes = normalizados.assign(
            r_mezcla=proporcion * normalizados.r_bloque_quality
            + (1.0 - proporcion) * normalizados.r_bloque_momentum,
        )
        ordenados = puntajes.sort_values(
            [
                "fecha",
                "r_mezcla",
                "main_identifier",
            ],
            ascending=[
                True,
                False,
                True,
            ],
        )
        primeros = ordenados.groupby("fecha").head(20)
        elegidos = primeros.copy()
        elegidos["rango"] = elegidos.groupby("fecha").cumcount() + 1
        cantidades = elegidos.groupby("fecha").size()
        cantidades_validas = cantidades.eq(20).all()
        comprobar(cantidades_validas, "Top incompleto")
        selecciones[nombre] = elegidos
        elegidos.to_csv(diagnosticos / f"seleccion_{nombre}.csv", index=False)
    identificadores = set()
    for seleccion in selecciones.values():
        identificadores.update(seleccion.main_identifier)
    fechas = {}
    for identificador in sorted(identificadores):
        archivo = backtest_engine.CARPETA_PRECIOS / f"{identificador}.csv"
        comprobar(archivo.exists(), f"Faltan precios existentes de {identificador}")
        precios = pandas.read_csv(archivo, usecols=["m_date"])
        convertidas = pandas.to_datetime(precios.m_date).to_numpy()
        fechas[identificador] = convertidas.astype("datetime64[D]")
    problemas = pandas.read_csv(RAIZ / "Universe/Data_Issues.csv")
    bloqueados = problemas.loc[problemas.severidad.eq("bloqueo"), "main_identifier"]
    nombres = [
        "control_hrp",
        *MEZCLAS,
    ]
    destino = CARPETA / "Portfolio"
    destino.mkdir(parents=True, exist_ok=True)
    control = pandas.read_csv(RAIZ / "Experiments/Experiment_1/Portfolio/quality_momentum.csv")
    control.to_csv(destino / "control_hrp.csv", index=False)
    for nombre, seleccion in selecciones.items():
        libro = portfolio_construction.pesos_iguales(seleccion)
        reconciliado = backtest_engine.reconciliar(
            libro,
            fechas,
            5,
        )
        limpio = reconciliado["limpio"]
        comprobar(
            not limpio.main_identifier.isin(bloqueados).any(),
            f"Nombre bloqueado en {nombre}",
        )
        reconciliado["excluidas"].to_csv(
            diagnosticos / f"exclusiones_{nombre}.csv",
            index=False,
        )
        huecos = backtest_engine.huecos_al_rebalancear(limpio, fechas)
        huecos.to_csv(diagnosticos / f"huecos_{nombre}.csv", index=False)
        comprobar(huecos.empty, f"Huecos de precios en {nombre}; revisar antes del motor")
        backtest_engine.escribir_archivo_de_pesos(
            limpio,
            destino,
            nombre,
        )

    return nombres


def ejecutar(nombres: list[str]) -> None:
    """Ejecuta una corrida cada vez y conserva únicamente resúmenes con cobertura verificada."""
    if not backtest_engine.MOTOR_INSTALADO:
        print("Motor ausente: se completó la preparación y se omite el desempeño.", flush=True)

        return

    comprobar(
        importlib.metadata.version("kaxanuk-backtest-engine") == "0.67.0",
        "Cambió la versión del motor; detener antes de comparar",
    )
    destino = CARPETA / "Backtest"
    destino.mkdir(exist_ok=True)
    registros = []
    for nombre in nombres:
        leido = pandas.read_csv(CARPETA / "Portfolio" / f"{nombre}.csv")
        base = leido.set_index("Ticker")
        for ventana, limites in VENTANAS.items():
            corrida = f"{nombre}_{ventana}"
            carpeta_corrida = destino / corrida
            carpeta_corrida.mkdir(exist_ok=True)
            resumen = carpeta_corrida / "verificado.json"
            if resumen.exists():
                contenido = resumen.read_text(encoding="utf-8")
                registros.append(json.loads(contenido))
                continue
            fechas = pandas.to_datetime(base.columns)
            en_rango = (fechas >= limites[0]) & (fechas <= limites[1])
            antes_corte = fechas < "2015-06-01" if ventana == "mitad_1" else True
            permitidas = en_rango & antes_corte
            pesos = base.loc[:, permitidas]
            activos = pesos.loc[pesos.gt(0).any(axis=1)]
            ruta_pesos = CARPETA / "Portfolio" / f"{corrida}.csv"
            activos.to_csv(ruta_pesos, float_format="%.12f")
            verificar_pesos(ruta_pesos)
            dias = (
                pandas.Timestamp(limites[0]).date(),
                pandas.Timestamp(limites[1]).date(),
            )
            configuracion = backtest_engine.configuracion_del_motor(
                corrida,
                CARPETA / "Portfolio",
                carpeta_corrida,
                dias,
                COSTOS,
                BENCHMARK,
            )
            print(f"Inicio {corrida}", flush=True)
            with (
                (carpeta_corrida / "motor.log").open("w", encoding="utf-8") as registro,
                contextlib.redirect_stdout(registro),
                contextlib.redirect_stderr(registro),
            ):
                resultado = backtest_engine.correr_motor(
                    configuracion,
                    CARPETA / "Portfolio",
                    RAIZ / "Config" / ".env",
                )
            verificacion = backtest_engine.verificar_corrida(
                resultado,
                dias,
                BENCHMARK,
            )
            if not verificacion["valida"]:
                (carpeta_corrida / "rechazada.json").write_text(
                    json.dumps(verificacion, default=str),
                    encoding="utf-8",
                )
                comprobar(False, f"Corrida inválida: {corrida}; no se publica desempeño")
            estadisticas = resultado.data["portfolio_stats"]
            fila = {
                "libro": nombre,
                "ventana": ventana,
                "valida": True,
                "dias_valuados": verificacion["dias_valuados"],
                "dias_esperados": verificacion["dias_de_bolsa_pedidos"],
            }
            for columna, clave in METRICAS.items():
                fila[columna] = float(estadisticas[clave])
            resultado.data["Daily_Weights"].to_parquet(carpeta_corrida / "pesos_diarios.parquet")
            if "Register_df" in resultado.data:
                resultado.data["Register_df"].to_parquet(carpeta_corrida / "patrimonio.parquet")
            resumen.write_text(json.dumps(fila, indent=2), encoding="utf-8")
            registros.append(fila)
            pandas.DataFrame(registros).to_csv(destino / "resumen.csv", index=False)
            print(f"Fin {corrida}: Sharpe={fila['Sharpe']:.4f}", flush=True)
    pandas.DataFrame(registros).to_csv(destino / "resumen.csv", index=False)


def main() -> None:
    """Mantiene aisladas las salidas y permite preparar sin cargar credenciales."""
    nombres = construir()
    for nombre in nombres:
        verificar_pesos(CARPETA / "Portfolio" / f"{nombre}.csv")
    print("Verify de señales, llaves, precios y pesos completado.", flush=True)
    if "--preparar" not in sys.argv:
        bloqueo = CARPETA / "motor.lock"
        # En Windows no se borra un archivo abierto: el candado se crea y se cierra antes de correr.
        bloqueo.open("x", encoding="utf-8").close()
        try:
            ejecutar(nombres)
        except Exception as error:
            print(
                f"Motor interrumpido ({type(error).__name__}); no se publica desempeño.",
                flush=True,
            )
            sys.exit(1)
        finally:
            bloqueo.unlink()


def verificar_pesos(ruta: pathlib.Path) -> None:
    """Relee el archivo que consumirá el motor y exige inversión completa sin cortos."""
    pesos = pandas.read_csv(ruta).set_index("Ticker")
    duplicados = pesos.index.duplicated().any()
    valores_finitos = numpy.isfinite(pesos).to_numpy()
    valores_positivos = pesos.ge(0).to_numpy()
    sumas = pesos.sum()
    fechas = pandas.to_datetime(pesos.columns)
    comprobar(not duplicados, f"Llaves repetidas en {ruta.name}")
    comprobar(valores_finitos.all(), f"Pesos ausentes en {ruta.name}")
    comprobar(valores_positivos.all(), f"Pesos negativos en {ruta.name}")
    comprobar(numpy.allclose(sumas, 1.0), f"Pesos no suman uno en {ruta.name}")
    comprobar(fechas.is_monotonic_increasing, "Fechas desordenadas")


if __name__ == "__main__":
    main()
