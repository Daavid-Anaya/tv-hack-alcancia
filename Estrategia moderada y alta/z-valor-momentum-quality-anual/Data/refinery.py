"""
Data Refinery -- paso 3 de 8, bloque 2 de 3. Los descriptores de la primera prueba y los puntajes
que leen los experimentos.

En palabras simples: lee cada archivo de Sharadar una vez, calcula lo que solo mira la historia de
esa acción, se queda con las fechas de decisión, y sobre ese panel chico hace lo transversal: el
universo de cada fecha, los z-scores, los pesos HRP de las señales y los tres puntajes.

    carpeta Sharadar/<ticker>.parquet     m_* + f_* + c_*          por acción, diario
            |
            v   pasada por archivo, en paralelo: ventanas, volatilidad, trimestres
    Data/Refinery/panel_senales.parquet   descriptores r_*         por acción y fecha de decisión
            |
            v   pasada transversal: universo, z-scores, HRP, puntajes
    Data/Refinery/panel_puntajes.parquet  + r_z_* + r_puntaje_*    universo elegible por fecha

La misma pasada por archivo escribe aparte `Data/Refinery/retornos_futuros.parquet`: el retorno de
cada acción después de cada fecha de decisión, que solo lee el coeficiente de información de
`Data/analyzer.ipynb`. Es información del futuro y por eso no entra a ningún panel. También escribe
`Data/Refinery/dias_sospechosos.parquet`: los días cuyo precio puede ser un error de la base (D5),
que el experimento cruza con sus posiciones antes de correr el motor.

**Se aparta del contrato de la plantilla a propósito.** La plantilla escribe un archivo por acción
con las mismas filas diarias que el Curator y más columnas. Con 7,743 acciones y 28 años eso no
cabe en memoria, y los experimentos solo leen las fechas de decisión; por eso la Refinery escribe
un panel por fecha de decisión. Los cálculos están en `Data/Refinery/custom_calculations.py`.

Corre después de `Universe/universe.ipynb`, porque une el sector del maestro que ese notebook
escribe y corrige el volumen de los splits que lista en `Universe/Volumen_Corregido.csv`, y antes de
`Data/analyzer.ipynb`. Sin maestro, hace la pasada por archivo y dice que se salta la transversal.

**El volumen contado dos veces se corrige aquí.** En los splits que el universo marca con el
criterio del ejemplo trabajado de KaxaNuk, el valor operado anterior al split viene multiplicado por
el factor: `custom_calculations.valor_operado_corregido` lo divide y recalcula el promedio de 63
días, que es lo que leen el filtro de liquidez y los pesos por volumen. Sin la lista, nada se
corrige, y la Refinery lo dice.

Desde la raíz:

    uv run python Data/refinery.py

Un archivo que falla no se descarta en silencio: su error queda en
`Data/Refinery/diagnostico_archivos.parquet`, por nombre. D1 es puerta: un archivo con un estado
financiero fechado antes de su publicación sale con error y sin panel.
"""
import concurrent.futures
import importlib
import os
import pathlib
import sys

import numpy
import pandas
import pyarrow.parquet

RAIZ = pathlib.Path(__file__).resolve().parents[1]
for carpeta in (RAIZ / "Data" / "Refinery", RAIZ / "Data"):
    if str(carpeta) not in sys.path:
        sys.path.insert(0, str(carpeta))
curator = importlib.import_module("curator")
custom_calculations = importlib.import_module("custom_calculations")

CARPETA_REFINERY = RAIZ / "Data" / "Refinery"
RUTA_MAESTRO = RAIZ / "Universe" / "Security_Master.csv"
RUTA_VOLUMEN_CORREGIDO = RAIZ / "Universe" / "Volumen_Corregido.csv"
RUTA_PANEL = CARPETA_REFINERY / "panel_senales.parquet"
RUTA_DIAGNOSTICO = CARPETA_REFINERY / "diagnostico_archivos.parquet"
RUTA_ELEGIBLES = CARPETA_REFINERY / "panel_elegibles.parquet"
RUTA_PUNTAJES = CARPETA_REFINERY / "panel_puntajes.parquet"
RUTA_PESOS = CARPETA_REFINERY / "pesos_senales.parquet"
RUTA_FUTUROS = CARPETA_REFINERY / "retornos_futuros.parquet"
RUTA_SOSPECHOSOS = CARPETA_REFINERY / "dias_sospechosos.parquet"
INICIO = "1999-01-01"
FIN = "2026-08-31"

COLUMNAS_DIARIAS = [
    "m_date",
    "m_close",
    "m_close_split_adjusted",
    "c_log_returns_dividend_and_split_adjusted",
    "c_split_ratio",
    "c_market_cap",
    "c_daily_traded_value",
    "c_daily_traded_value_sma_63d",
    "f_filing_date",
    "f_fiscal_year",
    "f_fiscal_period",
    "f_period_end_date",
    "fbs_stockholder_equity",
    "fbs_preferred_stock_value",
    "fbs_total_debt_including_capital_lease_obligations",
    "c_last_twelve_months_net_income",
    "c_earnings_per_share",
]
COLUMNAS_FECHA = (
    "m_date",
    "f_filing_date",
    "f_period_end_date",
)
COLUMNAS_TEXTO = ("f_fiscal_period",)


def diagnostico_archivo(datos: pandas.DataFrame, trimestres: pandas.DataFrame) -> dict:
    """
    Los diagnósticos de Fase 0 del banco técnico que se miden archivo por archivo, para que
    `Data/analyzer.ipynb` los resuma sin volver a leer la base: D1 publicación, D2
    reexpresiones, D3 retorno terminal y D5 eventos.
    """
    retornos = datos["c_log_returns_dividend_and_split_adjusted"]
    ratio = datos["c_split_ratio"]
    ratio_valido = ratio.where(ratio > 0)
    cambio = (ratio_valido / ratio_valido.shift(1)) - 1.0
    dia_de_split = cambio.abs() > 0.01
    extremo = retornos.abs() > 0.4
    tipo_split = extremo & custom_calculations.forma_de_split(retornos)
    siguiente = retornos.shift(-1)
    reversion = extremo & (siguiente.abs() > 0.4) & ((retornos + siguiente).abs() < 0.1)
    anulados = custom_calculations.saltos_erroneos(retornos, ratio)
    versiones = _versiones_por_trimestre(datos)
    publicacion = pandas.to_datetime(trimestres["f_filing_date"])
    cierre_del_periodo = pandas.to_datetime(trimestres["f_period_end_date"])
    rezago = (publicacion - cierre_del_periodo).dt.days
    mediana = rezago.median()
    filas = len(datos)
    suma_final = retornos.iloc[-21:].sum()
    estado_futuro = datos["f_filing_date"] > datos["m_date"]
    patrimonio_no_positivo = trimestres["patrimonio_comun"] <= 0

    return {
        "filas": filas,
        "primera_fecha": datos["m_date"].iloc[0] if filas else pandas.NaT,
        "ultima_fecha": datos["m_date"].iloc[-1] if filas else pandas.NaT,
        "filas_con_estado_futuro": int(estado_futuro.sum()),
        "trimestres": len(versiones),
        "trimestres_multiversion": int((versiones > 1).sum()),
        "rezago_mediano_dias": float(mediana) if len(rezago) else numpy.nan,
        "trimestres_patrimonio_no_positivo": int(patrimonio_no_positivo.sum()),
        "saltos_extremos": int(extremo.sum()),
        "saltos_tipo_split": int(tipo_split.sum()),
        "saltos_en_dia_de_split": int((extremo & dia_de_split).sum()),
        "saltos_revertidos": int(reversion.sum()),
        "retornos_anulados": int(anulados.sum()),
        "retorno_ultimos_21": float(suma_final) if filas >= 21 else numpy.nan,
        "precio_final": float(datos["m_close"].iloc[-1]) if filas else numpy.nan,
        "error": "",
    }


def leer_ticker(ruta: pathlib.Path) -> pandas.DataFrame:
    """
    Solo las columnas que usa la primera prueba, con un esquema igual para todos los archivos.
    Una columna vacía en un archivo viene con tipo null y se leería como objetos None; aquí se
    convierte a float64.
    """
    disponibles = set(pyarrow.parquet.ParquetFile(ruta).schema_arrow.names)
    presentes = [
        columna
        for columna in COLUMNAS_DIARIAS
        if columna in disponibles
    ]
    tabla = pyarrow.parquet.read_table(ruta, columns=presentes)
    crudos = tabla.to_pandas()
    normalizadas = {
        columna: _columna_normalizada(crudos, columna)
        for columna in COLUMNAS_DIARIAS
    }
    datos = pandas.DataFrame(normalizadas)
    ordenados = (
        datos.dropna(subset=["m_date"])
        .sort_values("m_date")
        .reset_index(drop=True)
    )

    return ordenados


def procesar_archivo(tarea: tuple) -> dict:
    """
    Un archivo de principio a fin. Un archivo que falla no se descarta en silencio: su
    diagnóstico lleva el error, por nombre, y su panel sale vacío.
    """
    identificador = tarea[0]
    try:
        resultado = _procesar(tarea)
    except Exception as error:  # noqa: BLE001 - se registra por nombre, no se oculta
        resultado = {
            "panel": pandas.DataFrame(columns=custom_calculations.COLUMNAS_PANEL),
            "futuros": pandas.DataFrame(columns=custom_calculations.COLUMNAS_RETORNO_FUTURO),
            "sospechosos": pandas.DataFrame(columns=custom_calculations.COLUMNAS_SOSPECHOSOS),
            "diagnostico": {"error": f"{type(error).__name__}: {error}"},
        }
    resultado["diagnostico"]["main_identifier"] = identificador

    return resultado


def procesar_base(
    con_archivo: pandas.DataFrame,
    fechas: pandas.DatetimeIndex,
    parametros: "custom_calculations.Parametros",
    tasa_libre: pandas.Series | None,
    trabajadores: int | None,
    limite: int | None,
) -> dict[str, pandas.DataFrame]:
    """
    La pasada por archivo sobre toda la base, en paralelo. Cada proceso devuelve solo las filas
    de las fechas de decisión, así que la memoria no crece con la historia diaria.
    `trabajadores=1` corre en serie, útil para depurar.
    """
    carpeta_sharadar = pathlib.Path(curator.CARPETA_SHARADAR)
    correcciones = _correcciones_por_accion()
    todas = [
        (
            fila.main_identifier,
            carpeta_sharadar / f"{fila.archivo}.parquet",
            fechas,
            parametros,
            tasa_libre,
            correcciones.get(fila.main_identifier, []),
        )
        for fila in con_archivo.itertuples()
    ]
    tareas = todas if limite is None else todas[:limite]
    resultados = _ejecutar(tareas, trabajadores)
    paneles = [
        resultado["panel"]
        for resultado in resultados
        if not resultado["panel"].empty
    ]
    futuros = [
        resultado["futuros"]
        for resultado in resultados
        if not resultado["futuros"].empty
    ]
    diagnosticos = [
        resultado["diagnostico"]
        for resultado in resultados
    ]
    vacio = pandas.DataFrame(columns=custom_calculations.COLUMNAS_PANEL)
    panel = pandas.concat(paneles, ignore_index=True) if paneles else vacio
    sin_futuros = pandas.DataFrame(columns=custom_calculations.COLUMNAS_RETORNO_FUTURO)
    retornos_futuros = pandas.concat(futuros, ignore_index=True) if futuros else sin_futuros
    sospechosos = [
        resultado["sospechosos"]
        for resultado in resultados
        if not resultado["sospechosos"].empty
    ]
    sin_sospechosos = pandas.DataFrame(columns=custom_calculations.COLUMNAS_SOSPECHOSOS)
    dias = pandas.concat(sospechosos, ignore_index=True) if sospechosos else sin_sospechosos

    return {
        "panel": panel,
        "futuros": retornos_futuros,
        "sospechosos": dias,
        "diagnostico": pandas.DataFrame(diagnosticos),
    }


def refinar(
    parametros: "custom_calculations.Parametros | None" = None,
    tasa_libre: pandas.Series | None = None,
    trabajadores: int | None = None,
    limite: int | None = None,
) -> dict[str, pandas.DataFrame]:
    """
    Las dos pasadas, y los seis archivos de la Refinery. Devuelve lo que escribió, para que un
    notebook pueda seguir sin volver a leerlo.
    """
    usados = parametros if parametros is not None else custom_calculations.Parametros()
    semilla = pandas.read_csv(curator.RUTA_SEMILLA)
    archivos = curator.archivos_disponibles(curator.CARPETA_SHARADAR)
    revisada = curator.revisar_contra_semilla(semilla, archivos)
    con_archivo = revisada[revisada["tiene_archivo"]]
    fechas = custom_calculations.fechas_decision(
        INICIO,
        FIN,
        usados.meses_rebalanceo,
    )
    base = procesar_base(
        con_archivo,
        fechas,
        usados,
        tasa_libre,
        trabajadores,
        limite,
    )
    corregidas = len(_correcciones_por_accion())
    print(f"Acciones con el volumen corregido en algún split: {corregidas}")
    CARPETA_REFINERY.mkdir(parents=True, exist_ok=True)
    base["panel"].to_parquet(RUTA_PANEL)
    base["diagnostico"].to_parquet(RUTA_DIAGNOSTICO)
    con_error = base["diagnostico"]["error"] != ""
    errores = int(con_error.sum())
    print(f"Panel: {base['panel'].shape} · archivos con error: {errores}")
    ultimas = pandas.to_datetime(base["diagnostico"].loc[~con_error, "ultima_fecha"])
    fin_de_datos = pandas.Timestamp(ultimas.max())
    futuros = custom_calculations.futuros_disponibles(base["futuros"], fin_de_datos)
    futuros.to_parquet(RUTA_FUTUROS)
    print(f"Retornos futuros: {futuros.shape} · último día de la base: {fin_de_datos.date()}")
    base["sospechosos"].to_parquet(RUTA_SOSPECHOSOS)
    print(f"Días sospechosos (D5): {len(base['sospechosos'])}")

    if not RUTA_MAESTRO.exists():
        print("Sin Universe/Security_Master.csv: se salta la pasada transversal.")
        print("Corre antes Universe/universe.ipynb.")

        return base

    maestro = pandas.read_csv(RUTA_MAESTRO)
    elegibles = custom_calculations.universo_elegible(
        base["panel"],
        maestro,
        usados,
    )
    puntajes = custom_calculations.puntajes_compuestos(elegibles, usados)
    elegibles.to_parquet(RUTA_ELEGIBLES)
    puntajes.panel.to_parquet(RUTA_PUNTAJES)
    puntajes.pesos.to_parquet(RUTA_PESOS)
    cobertura = reporte_de_cobertura(puntajes.panel)
    con_puntaje = puntajes.panel["fecha"].nunique()
    minima = cobertura.min().round(3)
    print(f"Fechas con puntaje: {con_puntaje} · cobertura mínima por columna:")
    print(minima.to_string())
    salida = {
        **base,
        "elegibles": elegibles,
        "puntajes": puntajes.panel,
        "pesos": puntajes.pesos,
    }

    return salida


def reporte_de_cobertura(puntajes: pandas.DataFrame) -> pandas.DataFrame:
    """Cobertura de cada columna `r_*` por fecha, para que una columna vacía no pase de largo."""
    columnas = [
        columna
        for columna in puntajes.columns
        if columna.startswith("r_")
    ]
    presentes = puntajes[columnas].notna()
    cobertura = presentes.groupby(puntajes["fecha"]).mean()

    return cobertura


def _columna_normalizada(crudos: pandas.DataFrame, columna: str) -> pandas.Series:
    """Una columna con su tipo (fecha, texto o float64); vacía si el archivo no la trae."""
    vacia = pandas.Series(numpy.nan, index=crudos.index)
    valores = crudos.get(columna, vacia)

    if columna in COLUMNAS_FECHA:
        return pandas.to_datetime(valores, errors="coerce")

    if columna in COLUMNAS_TEXTO:
        return valores

    numericos = pandas.to_numeric(valores, errors="coerce").astype("float64")

    return numericos


def _correcciones_por_accion() -> dict[str, list[dict]]:
    """
    Los splits con el volumen contado dos veces que `Universe/universe.ipynb` escribe, por acción:
    la fecha del split y su factor. Sin el archivo, ninguna, y lo dice.
    """
    if not RUTA_VOLUMEN_CORREGIDO.exists():
        print("Sin Universe/Volumen_Corregido.csv: no se corrige el volumen.")

        return {}

    lista = pandas.read_csv(RUTA_VOLUMEN_CORREGIDO, parse_dates=["fecha"])
    por_accion = {
        identificador: [
            {"fecha": numpy.datetime64(fila.fecha, "ns"), "factor": float(fila.factor)}
            for fila in grupo.itertuples()
        ]
        for identificador, grupo in lista.groupby("main_identifier")
    }

    return por_accion


def _ejecutar(tareas: list[tuple], trabajadores: int | None) -> list[dict]:
    """
    Las tareas en paralelo, o en serie con un solo trabajador. En Jupyter sobre Windows las
    funciones tienen que vivir en un módulo importable, como este, para que los procesos hijos
    las encuentren.
    """
    if trabajadores == 1:
        return [
            procesar_archivo(tarea)
            for tarea in tareas
        ]

    with concurrent.futures.ProcessPoolExecutor(max_workers=trabajadores) as ejecutor:
        resultados = list(
            ejecutor.map(
                procesar_archivo,
                tareas,
                chunksize=32,
            )
        )

    return resultados


def _panel_de_accion(
    momentum: pandas.DataFrame,
    trimestres: pandas.DataFrame,
    variabilidad: pandas.DataFrame,
    parametros: "custom_calculations.Parametros",
    identificador: str,
) -> pandas.DataFrame:
    """Las filas de una acción en las fechas de decisión, con sus fundamentales y su nombre."""
    if momentum.empty:
        return pandas.DataFrame(columns=custom_calculations.COLUMNAS_PANEL)

    con_fundamentales = custom_calculations.adjuntar_fundamentales(
        momentum,
        trimestres,
        variabilidad,
        parametros,
    )
    con_identificador = con_fundamentales.assign(main_identifier=identificador)
    panel = con_identificador.reindex(columns=custom_calculations.COLUMNAS_PANEL)

    return panel


def _procesar(tarea: tuple) -> dict:
    """
    El trabajo de un archivo, sin atrapar errores: `procesar_archivo` los registra. D1 es puerta,
    no solo medida: un estado financiero antes de su publicación es un error.
    """
    identificador, ruta, fechas, parametros, tasa_libre, correcciones = tarea
    leidos = leer_ticker(ruta)
    datos = custom_calculations.valor_operado_corregido(leidos, correcciones)
    trimestres = custom_calculations.tabla_trimestral(datos)
    diagnostico = diagnostico_archivo(datos, trimestres)
    futuras = diagnostico["filas_con_estado_futuro"]

    if futuras > 0:
        message = f"{futuras} filas con un estado financiero antes de su publicación"

        raise ValueError(message)

    variabilidad = custom_calculations.tabla_variabilidad(trimestres, parametros)
    momentum = custom_calculations.momentum_en_fechas(
        datos,
        fechas,
        parametros,
        tasa_libre,
    )
    panel = _panel_de_accion(
        momentum,
        trimestres,
        variabilidad,
        parametros,
        identificador,
    )
    futuros = custom_calculations.retornos_futuros(
        datos,
        fechas,
        parametros,
    )
    con_identificador = futuros.assign(main_identifier=identificador)
    retornos_futuros = con_identificador.reindex(
        columns=custom_calculations.COLUMNAS_RETORNO_FUTURO,
    )
    marcados = custom_calculations.dias_sospechosos(
        datos["c_log_returns_dividend_and_split_adjusted"],
        datos["c_split_ratio"],
    )
    sospechosos = datos.loc[marcados, ["m_date"]].assign(main_identifier=identificador)

    return {
        "panel": panel,
        "futuros": retornos_futuros,
        "sospechosos": sospechosos.reindex(columns=custom_calculations.COLUMNAS_SOSPECHOSOS),
        "diagnostico": diagnostico,
    }


def _versiones_por_trimestre(datos: pandas.DataFrame) -> pandas.Series:
    """Cuántas publicaciones tiene cada trimestre fiscal: más de una es una reexpresión."""
    con_estado = datos.dropna(subset=["f_filing_date", "f_fiscal_year"])
    versiones = con_estado.drop_duplicates(custom_calculations.COLUMNAS_PUBLICACION)
    por_trimestre = versiones.groupby(["f_fiscal_year", "f_fiscal_period"]).size()

    return por_trimestre


if __name__ == "__main__":
    nucleos = os.cpu_count() or 2
    refinar(trabajadores=max(1, nucleos - 1))
