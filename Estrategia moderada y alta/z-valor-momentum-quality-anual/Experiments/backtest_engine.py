"""
Motor de backtest -- paso 5 de 8, el tercer módulo compartido. El único camino de un libro de pesos
a una cifra de desempeño, a través del KaxaNuk Backtest Engine.

En palabras simples: la simulación, corrida por el motor, con costos y sin mirar adelante.

Lo que hace este módulo, y nada más:

- **Escribe los precios que lee el motor** en `Data/Curator/Time_Series/`, un CSV por acción, solo
  con la fecha y las tres columnas de precio: `c_vwap` sin ajustar para la comisión (se cobra
  sobre el precio realmente pagado), `c_vwap_dividend_and_split_adjusted` para ejecutar y
  `m_close_dividend_and_split_adjusted` para valuar.
- **Reconcilia** cada posición con esos precios: una acción sin precio el día de operación no se
  puede comprar, y una corrida que tiene menos nombres de los que dicen los pesos sale con un
  resumen limpio igual. Esas posiciones se reportan por nombre y se sacan.
- **Escribe el archivo de pesos** en formato horizontal (`Ticker` y una columna por día de
  operación), cada columna sumando exactamente uno, y **lo relee** para la sección Verify.
- **Corre el motor** con la importación protegida: sin la licencia, todo lo demás corre y el
  backtest se salta diciendo por qué.
- **Verifica la corrida** antes de leer una cifra: una corrida truncada devuelve `success=True` y un
  resumen limpio sobre el pedazo que valuó.

Aquí no hay un segundo simulador, a propósito: uno que no coincidiera con el motor solo serviría
para elegir el número que más guste. La configuración usa los campos del ejemplo trabajado de
KaxaNuk, verificados en la versión 0.66.0 del motor y corridos en la 0.67.0, que es la instalada.
Desde la 0.67.0 el motor exige un archivo de benchmark: un archivo de precios más en
`Data/Curator/Time_Series/`. La base no trae ninguno, así que el experimento escribe el suyo.
"""
import datetime
import importlib.util
import pathlib

import numpy
import pandas
import pyarrow.parquet

import portfolio_construction

# find_spec de un nombre con punto falla si no existe el paquete padre, así que se pregunta primero
# por `kaxanuk`: sin licencia, todo lo demás tiene que poder correr.
MOTOR_INSTALADO = (
    importlib.util.find_spec("kaxanuk") is not None
    and importlib.util.find_spec("kaxanuk.backtest_engine") is not None
)
RAIZ = pathlib.Path(__file__).resolve().parents[1]
CARPETA_PRECIOS = RAIZ / "Data" / "Curator" / "Time_Series"
COLUMNAS_PRECIO = [
    "m_date",
    "c_vwap",
    "c_vwap_dividend_and_split_adjusted",
    "m_close_dividend_and_split_adjusted",
]
ESTADISTICAS_CITADAS = [
    "Annualized Return (CAGR)",
    "Annualized Volatility",
    "Portfolio Sharpe Ratio",
    "Max Drawdown",
    "Total Commissions",
    "Total Slippage Costs",
]
ESTADISTICAS_OPCIONALES = [
    "Alpha",
    "Information Ratio",
    "Tracking Error",
]


def configuracion_del_motor(
    nombre: str,
    carpeta_libro: pathlib.Path,
    carpeta_resultados: pathlib.Path,
    ventana: tuple[datetime.date, datetime.date],
    costos: dict,
    benchmark: str,
) -> object:
    """
    La configuración del motor (una `kaxanuk.backtest_engine.entities.Configuration`), con los
    campos y valores del ejemplo trabajado de KaxaNuk, verificados en 0.66.0 y corridos en 0.67.0.

    El benchmark es obligatorio desde la 0.67.0: el nombre, sin `.csv`, de un archivo de precios
    de `CARPETA_PRECIOS`.

    `commission_cents` no se lee como su nombre. En la 0.66.0, 0.1 cobró cerca de 0.083 USD por
    acción. En la 0.67.0, 0.005 cobró 0.0050 USD por acción real, sin ajustar, medido con
    `Total_commissions` contra las acciones de `orders_df` en dos libros de prueba
    (`Experiments/Experiment_1/JOURNAL_1.md`). Con otra versión del motor, se vuelve a medir
    antes de congelar un valor.
    """
    import kaxanuk.backtest_engine.entities

    inicio, fin = ventana
    campos = {
        "initial_capital": 1_000_000,
        "start_date": inicio,
        "end_date": fin,
        "market_data_input_format": "csv",
        "portfolio_input_format": "csv",
        "input_market_data_directory": str(CARPETA_PRECIOS),
        "input_portfolio_directory": str(carpeta_libro),
        "portfolio_name": nombre,
        "backtest_results_output_directory": str(carpeta_resultados),
        "user_column_date": "m_date",
        "user_column_commission_price": "c_vwap",
        "user_column_trade_execution_price": "c_vwap_dividend_and_split_adjusted",
        "user_column_mark_to_market_price": "m_close_dividend_and_split_adjusted",
        "benchmark_file_name": benchmark,
        "rebalance_date_handling": "next_trading_day",
        "delisted_position_handling": "sell_at_last_price",
        **costos,
    }
    configuracion = kaxanuk.backtest_engine.entities.Configuration(**campos)

    return configuracion


def correr_motor(
    configuracion: object,
    carpeta_libro: pathlib.Path,
    ruta_env: pathlib.Path | None,
) -> object:
    """
    Una corrida con `main()`, que devuelve un `BacktestResult` (`success`, `error`, `data`). La
    licencia se lee de un `.env` con `load_config_env`; nunca se escribe en el notebook ni se
    imprime.
    """
    import kaxanuk.backtest_engine
    import kaxanuk.backtest_engine.input_handlers

    if ruta_env is not None:
        kaxanuk.backtest_engine.load_config_env(str(ruta_env))
    manejadores = kaxanuk.backtest_engine.input_handlers
    precios = manejadores.CsvInput(input_dir=str(CARPETA_PRECIOS))
    pesos = manejadores.CsvPortfolioInputHandler(str(carpeta_libro))
    resultado = kaxanuk.backtest_engine.main(
        configuration=configuracion,
        input_handlers=[precios],
        portfolio_handlers=[pesos],
        logger_level=20,
        logger_file=None,
        launch_dashboard=False,
        dashboard_port=8050,
    )

    return resultado


def escribir_archivo_de_pesos(
    libro: pandas.DataFrame,
    carpeta: pathlib.Path,
    nombre: str,
) -> pathlib.Path:
    """
    El archivo de pesos horizontal: `Ticker` y una columna por día de operación, cada columna
    sumando exactamente uno. La reserva de efectivo que paga la comisión la aparta el motor
    (`cash_reserve_percentage`).

    Horizontal y no vertical porque en la 0.67.0 el formato vertical pide una primera columna
    llamada `date_column`, aunque su documentación dice `date`. El horizontal se detecta igual en
    la 0.66.0 y en la 0.67.0.

    Los pesos van en decimal fijo, con doce cifras: un peso diminuto escrito en notación
    científica (un optimizador deja 3e-17 donde quiso decir cero) hace que el motor rechace el
    archivo entero antes de calcular nada.
    """
    carpeta.mkdir(parents=True, exist_ok=True)
    por_fecha = libro.pivot_table(
        index="operacion",
        columns="main_identifier",
        values="peso",
        aggfunc="sum",
    ).fillna(0.0)
    normalizado = por_fecha.div(por_fecha.sum(axis=1), axis=0)
    horizontal = normalizado.T
    horizontal.columns = horizontal.columns.strftime("%Y-%m-%d")
    horizontal.index.name = "Ticker"
    ruta = carpeta / f"{nombre}.csv"
    horizontal.to_csv(ruta, float_format="%.12f")

    return ruta


def escribir_benchmark(resultado: object, nombre: str) -> pathlib.Path:
    """
    El valor diario neto de una corrida (`Total_Portfolio_Value`, con la reserva de efectivo),
    escrito como archivo de precios en `CARPETA_PRECIOS`, para que el motor lo lea como benchmark
    de los demás libros. El motor toma los retornos diarios del benchmark de su columna de
    valuación.

    Es un índice de retorno total, porque el libro se valúa con precios ajustados por dividendos,
    llevado a 100 el primer día. Las tres columnas de precio llevan el mismo valor: nadie compra
    este archivo, así que la comisión que implicaría su `c_vwap` no se usa.
    """
    registro = resultado.data["Register_df"]
    valor = registro["Total_Portfolio_Value"]
    indice = (100.0 * valor / valor.iloc[0]).round(6)
    fechas = pandas.DatetimeIndex(registro.index)
    precios = pandas.DataFrame(
        {
            "m_date": fechas.strftime("%Y-%m-%d"),
            "c_vwap": indice.to_numpy(),
            "c_vwap_dividend_and_split_adjusted": indice.to_numpy(),
            "m_close_dividend_and_split_adjusted": indice.to_numpy(),
        }
    )
    ruta = CARPETA_PRECIOS / f"{nombre}.csv"
    precios.to_csv(ruta, index=False)

    return ruta


def escribir_datos_de_mercado(
    archivos: dict[str, str],
    carpeta_parquet: str,
    desde: pandas.Timestamp,
) -> dict[str, numpy.ndarray]:
    """
    Un CSV por acción en `Data/Curator/Time_Series/`, desde `desde`. `archivos` da el archivo de
    Sharadar de cada `main_identifier`. Devuelve las fechas con precio de cada acción, para
    reconciliar sin volver a leer.
    """
    CARPETA_PRECIOS.mkdir(parents=True, exist_ok=True)
    origen = pathlib.Path(carpeta_parquet)
    fechas_por_identificador: dict[str, numpy.ndarray] = {}
    for identificador, archivo in archivos.items():
        precios = _precios_desde(origen / f"{archivo}.parquet", desde)
        if not precios.empty:
            fechas_por_identificador[identificador] = _escribir_precios(precios, identificador)

    return fechas_por_identificador


def excluir_posiciones(libro: pandas.DataFrame, excluidas: pandas.DataFrame) -> pandas.DataFrame:
    """
    El libro sin las posiciones `excluidas`, identificadas por `fecha` y `main_identifier`, con el
    peso de cada fecha repartido entre las demás en proporción a su peso, como en `reconciliar`.
    Es la segunda corrida de la regla de D5 de `BLUEPRINT_1.md`.
    """
    llaves = excluidas[["fecha", "main_identifier"]].drop_duplicates()
    marcado = libro.merge(
        llaves,
        on=["fecha", "main_identifier"],
        how="left",
        indicator=True,
    )
    restantes = marcado[marcado["_merge"] == "left_only"].drop(columns="_merge")
    pesos = restantes["peso"] / restantes.groupby("fecha")["peso"].transform("sum")
    reponderado = restantes.assign(peso=pesos)

    return reponderado.reset_index(drop=True)


def huecos_al_rebalancear(
    libro: pandas.DataFrame,
    fechas_por_identificador: dict[str, numpy.ndarray],
) -> pandas.DataFrame:
    """
    Las posiciones que el motor rechazaría por falta de precio. En cada rebalanceo, el motor revisa
    que toda posición que toca tenga precio ese día: las que compra o conserva, y las que vende.
    Una que se vende después de dejar de cotizar se vende a su último precio
    (`sell_at_last_price`); una que solo tiene un hueco y vuelve a cotizar no tiene salida, y el
    motor detiene la corrida. Se listan por nombre antes de correr.

    El día de cada rebalanceo es el primer día con precio en alguna acción desde la operación, que
    es lo que hace `next_trading_day`.
    """
    todas = list(fechas_por_identificador.values())
    calendario = numpy.unique(numpy.concatenate(todas))
    operaciones = sorted(libro["operacion"].unique())
    tenencias = libro.groupby("operacion")["main_identifier"].apply(set)
    filas = []
    anteriores: set[str] = set()
    for operacion in operaciones:
        actuales = tenencias[operacion]
        dia = _primer_dia_de_bolsa(calendario, pandas.Timestamp(operacion))
        for identificador in sorted(actuales | anteriores):
            motivo = _motivo_de_hueco(
                fechas_por_identificador.get(identificador),
                dia,
                identificador in actuales,
            )
            if motivo:
                filas.append(
                    {
                        "operacion": pandas.Timestamp(operacion),
                        "dia_de_bolsa": pandas.Timestamp(dia),
                        "main_identifier": identificador,
                        "motivo": motivo,
                    }
                )
        anteriores.clear()
        anteriores.update(actuales)
    columnas = [
        "operacion",
        "dia_de_bolsa",
        "main_identifier",
        "motivo",
    ]
    huecos = pandas.DataFrame(filas, columns=columnas)

    return huecos


def posiciones_sospechosas(
    libro: pandas.DataFrame,
    sospechosos: pandas.DataFrame,
    fin: pandas.Timestamp,
) -> pandas.DataFrame:
    """
    Cada posición con un día sospechoso de D5 (`Data/Refinery/dias_sospechosos.parquet`) entre su
    día de operación y el siguiente rebalanceo del libro, o el fin de la ventana para el último.
    Es la lista de la regla de D5 de `BLUEPRINT_1.md`: se reporta por nombre, y con ella se
    escribe la segunda corrida.
    """
    operaciones = sorted(libro["operacion"].unique())
    hasta = [
        *operaciones[1:],
        fin,
    ]
    pares = zip(
        operaciones,
        hasta,
        strict=True,
    )
    siguientes = dict(pares)
    con_ventana = libro.assign(hasta=libro["operacion"].map(siguientes))
    cruzadas = con_ventana.merge(sospechosos, on="main_identifier")
    desde_operacion = cruzadas["m_date"] >= cruzadas["operacion"]
    hasta_siguiente = cruzadas["m_date"] <= cruzadas["hasta"]
    marcadas = cruzadas[desde_operacion & hasta_siguiente]
    resumen = marcadas.groupby(
        [
            "fecha",
            "operacion",
            "main_identifier",
        ],
        as_index=False,
    ).agg(
        dias_sospechosos=("m_date", "size"),
        primer_dia=("m_date", "min"),
    )

    return resumen


def reconciliar(
    libro: pandas.DataFrame,
    fechas_por_identificador: dict[str, numpy.ndarray],
    tolerancia_dias: int,
) -> dict[str, pandas.DataFrame]:
    """
    Cada posición del libro contra los precios que tendrá el motor. Las que no tienen precio en
    los días siguientes a la operación se reportan por nombre y se sacan, y el peso de la fecha se
    reparte entre las demás en proporción a su peso. Casi siempre son empresas adquiridas justo en
    la fecha de decisión. Devuelve `limpio` y `excluidas`.
    """
    operacion = portfolio_construction.fecha_de_operacion(libro["fecha"])
    posiciones = libro.assign(operacion=operacion)
    razones: dict[int, str] = {}
    for indice, fila in posiciones.iterrows():
        razon = _razon_sin_precio(
            fila,
            fechas_por_identificador,
            tolerancia_dias,
        )
        if razon:
            razones[indice] = razon
    indices = list(razones)
    motivos = list(razones.values())
    excluidas = posiciones.loc[indices].assign(razon=motivos)
    limpio = posiciones.drop(index=indices)
    pesos = limpio["peso"] / limpio.groupby("fecha")["peso"].transform("sum")
    reponderado = limpio.assign(peso=pesos)

    return {
        "limpio": reponderado.reset_index(drop=True),
        "excluidas": excluidas.reset_index(drop=True),
    }


def revisar_archivo_de_pesos(
    ruta: pathlib.Path,
    operaciones: pandas.Series,
    excluidas: list[str],
) -> list[str]:
    """
    Un archivo de pesos releído del disco contra el libro que lo escribió: una columna por día de
    operación del libro, cada una sumando uno, ningún peso negativo y ningún nombre que el
    registro del universo excluye. Devuelve los problemas en palabras; una lista vacía es un
    archivo sano. Lo usa la sección Verify de cada experimento.
    """
    if not ruta.exists():
        return [f"{ruta.name}: no existe"]

    pesos = pandas.read_csv(ruta, index_col="Ticker")
    dias = pandas.to_datetime(operaciones)
    textos = dias.dt.strftime("%Y-%m-%d")
    esperadas = sorted(textos.unique())
    problemas = []

    if sorted(pesos.columns) != esperadas:
        problemas.append(
            f"{ruta.name}: {len(pesos.columns)} columnas para {len(esperadas)} días de operación"
        )

    sumas = pesos.sum(axis=0)
    suman_uno = numpy.allclose(
        sumas,
        1.0,
        atol=1e-6,
    )

    if not suman_uno:
        problemas.append(f"{ruta.name}: una columna no suma uno")

    negativos = pesos < 0

    if negativos.to_numpy().any():
        problemas.append(f"{ruta.name}: pesos negativos")

    tenidas = set(pesos.index[(pesos > 0).any(axis=1)])
    bloqueadas = set(excluidas)
    prohibidas = sorted(tenidas & bloqueadas)

    if prohibidas:
        problemas.append(f"{ruta.name}: tiene nombres que el registro bloquea: {prohibidas}")

    return problemas


def tabla_de_resultados(resultados: dict, verificaciones: dict[str, dict]) -> pandas.DataFrame:
    """
    Las cifras que cita una estrategia, tal como el motor las entrega en `portfolio_stats`. Una
    corrida que no pasó la verificación aparece con su razón y sin cifras: se excluye por nombre,
    no se borra.
    """
    filas = {
        nombre: _fila_de_resultado(resultado, verificaciones[nombre])
        for nombre, resultado in resultados.items()
    }
    tabla = pandas.DataFrame(filas).T

    return tabla


def verificar_corrida(
    resultado: object,
    ventana: tuple[datetime.date, datetime.date],
    benchmark: str,
) -> dict:
    """
    Las fechas que el motor VALUÓ contra las pedidas, antes de leer una sola métrica, con la regla
    del ejemplo trabajado: al menos 99 % de los días de bolsa valuados y no más de cinco sin valuar
    al final. Es una regla propia, no una cifra con fuente.

    Los días pedidos son los que cotiza el benchmark dentro de la ventana, es decir, el calendario
    de la bolsa. Contra los días hábiles de lunes a viernes, los feriados de bolsa (unos nueve al
    año) harían fallar cualquier corrida completa: un año valuado entero da 252 de 260.
    """
    if not resultado.success:
        return {
            "valida": False,
            "razon": f"el motor falló: {resultado.error}",
        }

    datos = resultado.data
    valuados = len(datos["Register_df"])
    calendario = _dias_de_mercado(benchmark, ventana)
    esperados = len(calendario)
    ultimo = pandas.Timestamp(datos["end_date"]).date()
    dia_ultimo = numpy.datetime64(ultimo, "D")
    sin_valuar_al_final = int((calendario > dia_ultimo).sum())
    cobertura = valuados / esperados if esperados else 0.0
    valida = cobertura >= 0.99 and sin_valuar_al_final <= 5
    detalle = f"valuó hasta {ultimo}, {cobertura:.1%} de los días de bolsa"
    razon = "" if valida else f"truncada: {detalle}"
    inicio_valuado = pandas.Timestamp(datos["start_date"]).date()

    return {
        "valida": bool(valida),
        "razon": razon,
        "inicio_valuado": inicio_valuado,
        "fin_valuado": ultimo,
        "dias_valuados": valuados,
        "dias_de_bolsa_pedidos": esperados,
        "sin_valuar_al_final": sin_valuar_al_final,
    }


def _dias_de_mercado(
    benchmark: str,
    ventana: tuple[datetime.date, datetime.date],
) -> numpy.ndarray:
    """Los días con precio del benchmark dentro de la ventana: el calendario de la bolsa."""
    inicio, fin = ventana
    fechas = pandas.read_csv(CARPETA_PRECIOS / f"{benchmark}.csv", usecols=["m_date"])
    convertidas = pandas.to_datetime(fechas["m_date"])
    dias = convertidas.to_numpy().astype("datetime64[D]")
    desde = numpy.datetime64(inicio, "D")
    hasta = numpy.datetime64(fin, "D")
    en_ventana = (dias >= desde) & (dias <= hasta)
    calendario = numpy.sort(dias[en_ventana])

    return calendario


def _escribir_precios(precios: pandas.DataFrame, identificador: str) -> numpy.ndarray:
    """El CSV de precios de una acción; devuelve sus fechas con precio."""
    fechas = precios["m_date"].to_numpy().astype("datetime64[D]")
    como_texto = precios.assign(m_date=precios["m_date"].dt.strftime("%Y-%m-%d"))
    como_texto.to_csv(CARPETA_PRECIOS / f"{identificador}.csv", index=False)

    return fechas


def _fila_de_resultado(resultado: object, verificacion: dict) -> dict:
    """Una fila de la tabla de resultados: la verificación y, si pasó, las cifras del motor."""
    fila = {
        "valida": verificacion["valida"],
        "razon": verificacion.get("razon", ""),
    }

    if not verificacion["valida"]:
        return fila

    estadisticas = resultado.data["portfolio_stats"]
    citadas = {
        clave: estadisticas[clave]
        for clave in ESTADISTICAS_CITADAS
    }
    opcionales = {
        clave: estadisticas.get(clave)
        for clave in ESTADISTICAS_OPCIONALES
    }

    return {
        **fila,
        **citadas,
        **opcionales,
    }


def _motivo_de_hueco(
    dias: numpy.ndarray | None,
    dia: numpy.datetime64,
    se_conserva: bool,
) -> str:
    """Por qué el motor rechazaría una posición en un rebalanceo, o texto vacío si no."""
    if dias is None:
        return "sin archivo de precios"

    if dia in dias:
        return ""

    if dias.max() < dia:
        return "dejó de cotizar y el libro la conserva" if se_conserva else ""

    return "sin precio ese día, aunque cotiza después"


def _precios_desde(ruta: pathlib.Path, desde: pandas.Timestamp) -> pandas.DataFrame:
    """Las tres columnas de precio de una acción, desde una fecha, sin filas vacías."""
    tabla = pyarrow.parquet.read_table(ruta, columns=COLUMNAS_PRECIO)
    crudos = tabla.to_pandas()
    con_fecha = crudos.assign(m_date=pandas.to_datetime(crudos["m_date"]))
    recientes = con_fecha[con_fecha["m_date"] >= desde]
    precios = recientes.dropna().sort_values("m_date")

    return precios


def _primer_dia_de_bolsa(
    calendario: numpy.ndarray,
    operacion: pandas.Timestamp,
) -> numpy.datetime64:
    """El primer día del calendario desde la operación, o la operación si ya no hay ninguno."""
    dia = numpy.datetime64(operacion.date(), "D")
    posicion = numpy.searchsorted(
        calendario,
        dia,
        side="left",
    )

    if posicion >= len(calendario):
        return dia

    return calendario[posicion]


def _razon_sin_precio(
    fila: pandas.Series,
    fechas_por_identificador: dict[str, numpy.ndarray],
    tolerancia_dias: int,
) -> str:
    """Por qué una posición no se puede comprar, o texto vacío si sí se puede."""
    dias = fechas_por_identificador.get(fila["main_identifier"])
    sin_precio = f"sin precio en los {tolerancia_dias} días siguientes a la operación"

    if dias is None:
        return "sin archivo de precios"

    dia = numpy.datetime64(fila["operacion"].date(), "D")
    siguiente = numpy.searchsorted(
        dias,
        dia,
        side="left",
    )

    if siguiente >= len(dias):
        return sin_precio

    espera = (dias[siguiente] - dia).astype(int)

    if espera > tolerancia_dias:
        return sin_precio

    return ""
