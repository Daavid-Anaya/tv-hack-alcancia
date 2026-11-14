"""
Los cálculos de la Refinery -- paso 3 de 8: los cinco descriptores de la primera prueba, su
estandarización transversal y los tres puntajes que leen los experimentos.

Dos clases de cálculo viven aquí, como pide la plantilla:

1.  Lo que tiene un ajuste que un experimento puede barrer, aunque sea por acción: las ventanas
    12-1 y 6-1, la volatilidad semanal de tres años, la frecuencia de los fundamentales. Están
    aquí y no en el Curator porque cambiar un ajuste nunca debe costar una descarga.
2.  Lo que compara acciones entre sí en una fecha: el universo elegible, los z-scores, los pesos
    HRP de las señales y los puntajes compuestos.

**Una desviación deliberada del contrato de la plantilla.** La plantilla resuelve una función por
columna `r_*` sobre un panel diario con todas las filas del Curator. Con 7,743 acciones y 28 años
ese panel no cabe en memoria, así que la Refinery de esta estrategia hace dos pasadas: una por
archivo, que calcula lo que solo mira la historia de una acción y devuelve únicamente las filas
de las fechas de decisión (`momentum_en_fechas`, `adjuntar_fundamentales`); y otra transversal,
sobre ese panel chico (`universo_elegible`, `puntajes_compuestos`). `Data/refinery.py` las
orquesta.

**La definición es la de la primera prueba** (`Quality_Momentum_Primera_Prueba.pptx`), completada
con la metodología MSCI Quality de mayo de 2025 donde la primera prueba no precisa, y citada por
sección. Las correcciones del banco técnico entran donde arreglan un error medido en la base.

**Causalidad.** Todo valor en la fecha t usa solo información publicada antes de t: los
fundamentales, hasta el cierre del mes anterior; los precios, hasta t. Todo estadístico
transversal se calcula dentro de su fecha; ninguno se toma sobre el panel completo.

**Una excepción, con nombre.** `retornos_futuros` mira hacia adelante a propósito: es lo que el
coeficiente de información compara con la señal. Sale en un archivo aparte, que solo lee
`Data/analyzer.ipynb`, y ninguna columna `r_*` se calcula con él.
"""
import dataclasses

import numpy
import pandas
import scipy.cluster.hierarchy
import scipy.spatial.distance

SEMANAS_POR_ANO = 52
DIAS_HABILES_POR_ANO = 252
# El promedio de valor operado del Data Curator: 63 días de bolsa completos.
DIAS_VALOR_OPERADO = 63
# Un día con su unidad: sumar un entero suelto a una fecha datetime64 está deprecado en numpy 2.5.
UN_DIA = numpy.timedelta64(1, "D")

COLUMNAS_PANEL = [
    "main_identifier",
    "fecha",
    "fecha_cotizacion",
    "precio",
    "capitalizacion",
    "volumen_63d",
    "r_retorno_12_1",
    "r_retorno_6_1",
    "r_volatilidad_semanal_3a",
    "r_ra_12_1",
    "r_ra_6_1",
    "publicacion_trimestre",
    "r_roe",
    "r_apalancamiento",
    "publicacion_variabilidad",
    "r_variabilidad_utilidades",
]
COLUMNAS_PUBLICACION = [
    "f_fiscal_year",
    "f_fiscal_period",
    "f_filing_date",
]
COLUMNAS_TRIMESTRE = [
    "f_filing_date",
    "f_fiscal_year",
    "f_fiscal_period",
    "f_period_end_date",
    "r_roe",
    "r_apalancamiento",
    "c_earnings_per_share",
    "patrimonio_comun",
]
COLUMNAS_VARIABILIDAD = [
    "f_filing_date",
    "r_variabilidad_utilidades",
    "apalancamiento_anual",
]
COLUMNAS_NUMERO_TRIMESTRE = [
    "numero",
    "f_fiscal_year",
    "f_filing_date",
]

# Descriptor crudo, signo con el que entra (+1: más es mejor) y si es de Quality. El signo se
# aplica ANTES del HRP de señales, como pide la primera prueba.
DESCRIPTORES = {
    "r_z_roe": (
        "r_roe",
        1.0,
        True,
    ),
    "r_z_apalancamiento": (
        "r_apalancamiento",
        -1.0,
        True,
    ),
    "r_z_variabilidad": (
        "r_variabilidad_utilidades",
        -1.0,
        True,
    ),
    "r_z_ra_12_1": (
        "r_ra_12_1",
        1.0,
        False,
    ),
    "r_z_ra_6_1": (
        "r_ra_6_1",
        1.0,
        False,
    ),
}
COLUMNAS_QUALITY = [
    "r_z_roe",
    "r_z_apalancamiento",
    "r_z_variabilidad",
]
COLUMNAS_MOMENTUM = [
    "r_z_ra_12_1",
    "r_z_ra_6_1",
]
DESCRIPTORES_SIEMPRE_OBLIGATORIOS = [
    "r_roe",
    "r_apalancamiento",
    "r_ra_12_1",
    "r_ra_6_1",
]
PUNTAJES = {
    "r_puntaje_quality_momentum": list(DESCRIPTORES),
    "r_puntaje_quality": COLUMNAS_QUALITY,
    "r_puntaje_momentum": COLUMNAS_MOMENTUM,
}
CLASIFICACION = [
    "main_identifier",
    "current_sector",
    "clase_secundaria",
]
# Los horizontes del coeficiente de información, en meses, fijados antes de medirlo: seis es lo
# que un libro tiene cada acción entre dos rebalanceos; uno, tres y doce dan la curva alrededor.
COLUMNAS_FUTURAS = {
    1: "futuro_1m",
    3: "futuro_3m",
    6: "futuro_6m",
    12: "futuro_12m",
}
COLUMNAS_RETORNO_FUTURO = [
    "main_identifier",
    "fecha",
    "dia_de_operacion",
    *COLUMNAS_FUTURAS.values(),
]
COLUMNAS_SOSPECHOSOS = [
    "main_identifier",
    "m_date",
]
# Los saltos de un split sin ajustar caen cerca de ±log de estos múltiplos (D5).
MULTIPLOS_DE_SPLIT = (
    2,
    3,
    4,
    5,
    10,
)


@dataclasses.dataclass(frozen=True)
class Parametros:
    """
    Las decisiones del modelo en un solo lugar, para que cada corrida diga con qué se hizo.

    Los valores por omisión son los de la primera prueba, completados con la metodología MSCI
    Quality de mayo de 2025 donde la primera prueba no precisa:

    · universo: la primera prueba dice «acciones de EE. UU.». El índice padre de MSCI es large
      + mid; aquí, las mayores que suman 85 % de la capitalización de cada fecha, más precio y
      liquidez mínimos del banco técnico. La base casi no tiene micro ni nano caps, así que un
      universo large + mid es además el honesto.
    · fundamentales al cierre del mes anterior: MSCI revisa a fin de mayo y noviembre con datos
      de fin de abril y octubre (sección 3.1).
    · winsorización de Quality en los percentiles 5 y 95 antes del z-score (sección 2.2.1), y
      además el ±3 de la primera prueba sobre el z.
    · D/E del último año fiscal y variabilidad de cinco años fiscales (apéndice I). La variante
      trimestral (`frecuencia_fundamentales="trimestral"`) es una desviación de MSCI.
    · MSCI admite una empresa sin variabilidad si tiene ROE y D/E (apéndice II, caso 3); la
      primera prueba pide datos completos. Por omisión manda la primera prueba.
    · MSCI aplica un buffer de 20 % al número de acciones (sección 3.1.1); la primera prueba
      compra las 20 mejores sin buffer. Por omisión, sin buffer.
    """

    meses_rebalanceo: tuple[int, ...] = (5, 11)
    tolerancia_cotizacion_dias: int = 5
    rezago_publicacion_dias: int = 1
    meses_corte_fundamentales: int = 1
    antiguedad_maxima_trimestre_dias: int = 200
    antiguedad_maxima_anual_dias: int = 450
    frecuencia_fundamentales: str = "anual"
    anos_variabilidad_utilidades: int = 5
    minimo_anos_variabilidad: int = 5
    trimestres_variabilidad: int = 20
    minimo_trimestres_variabilidad: int = 20
    cobertura_minima: float = 0.90
    semanas_volatilidad: int = 156
    usar_retorno_total: bool = False
    cobertura_capitalizacion: float | None = 0.85
    top_capitalizacion: int | None = None
    precio_minimo: float = 5.0
    volumen_minimo_dolares: float = 3_000_000.0
    minimo_por_grupo: int = 10
    percentil_winsor_quality: float = 0.05
    limite_winsor: float = 3.0
    permitir_variabilidad_faltante: bool = False
    acciones_seleccionadas: int = 20
    buffer_seleccion: float = 0.0
    quality_por_sector: bool = True

    def __post_init__(self) -> None:
        recibida = self.frecuencia_fundamentales

        if recibida not in ("anual", "trimestral"):
            message = f"frecuencia_fundamentales debe ser 'anual' o 'trimestral', no {recibida!r}"

            raise ValueError(message)


@dataclasses.dataclass(frozen=True)
class Puntajes:
    """Los puntajes de cada acción elegible, y los pesos HRP de las señales en cada fecha."""

    panel: pandas.DataFrame
    pesos: pandas.DataFrame


@dataclasses.dataclass(frozen=True)
class SerieDiaria:
    """
    La historia diaria de una acción, ya preparada para medir ventanas sin volver a recorrerla:
    las fechas, la suma acumulada de log-retornos y el conteo acumulado de días con retorno.
    """

    dias: numpy.ndarray
    acumulado: numpy.ndarray
    conteo: numpy.ndarray
    semanal: pandas.Series
    cierre: numpy.ndarray
    capitalizacion: numpy.ndarray
    volumen: numpy.ndarray


@dataclasses.dataclass(frozen=True)
class Ventana:
    """La suma de log-retornos de una ventana y qué fracción de sus días hábiles cotizó."""

    suma: float
    cobertura: float


def adjuntar_fundamentales(
    panel: pandas.DataFrame,
    trimestres: pandas.DataFrame,
    variabilidad: pandas.DataFrame,
    parametros: Parametros,
) -> pandas.DataFrame:
    """
    El último estado financiero publicado hasta el corte, y nada posterior. Un reporte demasiado
    viejo (la empresa dejó de publicar) cuenta como ausente: arrastrarlo años daría una calidad
    que ya nadie podía observar.
    """
    corte = fecha_de_corte(panel["fecha"], parametros)
    con_corte = panel.assign(corte=corte.astype("datetime64[ns]"))
    ordenado = con_corte.sort_values("corte").reset_index(drop=True)
    trimestral = publicaciones_disponibles(
        trimestres,
        "publicacion_trimestre",
        ["r_roe", "r_apalancamiento"],
        parametros,
    )
    con_trimestre = unir_ultima_publicacion(ordenado, trimestral)
    edad_trimestre = (con_trimestre["corte"] - con_trimestre["publicacion_trimestre"]).dt.days
    trimestre_viejo = edad_trimestre > parametros.antiguedad_maxima_trimestre_dias
    con_trimestre.loc[trimestre_viejo, ["r_roe", "r_apalancamiento"]] = numpy.nan

    es_anual = parametros.frecuencia_fundamentales == "anual"
    antiguedad_maxima = (
        parametros.antiguedad_maxima_anual_dias
        if es_anual
        else parametros.antiguedad_maxima_trimestre_dias
    )
    publicaciones = publicaciones_disponibles(
        variabilidad,
        "publicacion_variabilidad",
        ["r_variabilidad_utilidades", "apalancamiento_anual"],
        parametros,
    )
    con_variabilidad = unir_ultima_publicacion(con_trimestre, publicaciones)
    edad = (con_variabilidad["corte"] - con_variabilidad["publicacion_variabilidad"]).dt.days
    variabilidad_vieja = edad > antiguedad_maxima
    vencidas = ["r_variabilidad_utilidades", "apalancamiento_anual"]
    con_variabilidad.loc[variabilidad_vieja, vencidas] = numpy.nan
    if es_anual:
        con_variabilidad["r_apalancamiento"] = con_variabilidad["apalancamiento_anual"]
    sin_auxiliares = con_variabilidad.drop(columns=["corte", "apalancamiento_anual"])
    resultado = sin_auxiliares.sort_values("fecha").reset_index(drop=True)

    return resultado


def dias_sospechosos(retornos: pandas.Series, ratio_split: pandas.Series) -> pandas.Series:
    """
    Los días en que el precio de una acción puede ser un error de la base, para la regla de D5 de
    `BLUEPRINT_1.md`. Son los que `saltos_erroneos` anula y, además, los saltos de más de 0.4 con
    forma de split, que D5 cuenta y `saltos_erroneos` deja pasar si no caen en día de split ni se
    revierten. Una caída real de 50 % también tiene forma de split, así que estos días no se
    anulan: solo se listan, para correr los libros con y sin las posiciones que los tienen.
    """
    extremo = retornos.abs() > 0.4
    con_forma = extremo & forma_de_split(retornos)
    anulados = saltos_erroneos(retornos, ratio_split)
    sospechosos = anulados | con_forma

    return sospechosos


def fecha_de_corte(fechas: pandas.Series, parametros: Parametros) -> pandas.Series:
    """
    Cierre del mes anterior a cada fecha de decisión: fin de abril para mayo y de octubre para
    noviembre (MSCI, sección 3.1). Con cero meses, la fecha misma.
    """
    if parametros.meses_corte_fundamentales == 0:
        return fechas

    corte = fechas - pandas.offsets.MonthEnd(parametros.meses_corte_fundamentales)

    return corte


def fechas_decision(
    inicio: str,
    fin: str,
    meses: tuple[int, ...],
) -> pandas.DatetimeIndex:
    """Último día hábil de mayo y noviembre: el calendario de revisiones de MSCI (sección 3.1)."""
    cierres = pandas.date_range(
        inicio,
        fin,
        freq="BME",
    )
    en_meses = cierres.month.isin(meses)
    fechas = cierres[en_meses]

    return fechas


def forma_de_split(retornos: pandas.Series) -> pandas.Series:
    """Saltos a menos de 0.02 de ±log 2, 3, 4, 5 o 10: la forma de un split sin ajustar (D5)."""
    absolutos = retornos.abs()
    distancias = [
        (absolutos - numpy.log(multiplo)).abs()
        for multiplo in MULTIPLOS_DE_SPLIT
    ]
    minima = pandas.concat(distancias, axis=1).min(axis=1)
    forma = minima < 0.02

    return forma


def futuros_disponibles(
    futuros: pandas.DataFrame,
    fin_de_datos: pandas.Timestamp,
) -> pandas.DataFrame:
    """
    Los retornos futuros cuya ventana cabe en la base. Una ventana que termina después del último
    día de la base todavía no se conoce: queda vacía para todas las acciones de esa fecha, en vez
    de cortarse en el último día y parecer la de una acción dada de baja.
    """
    disponibles = futuros.copy()
    for meses, columna in COLUMNAS_FUTURAS.items():
        objetivo = disponibles["fecha"] + pandas.DateOffset(months=meses)
        disponibles[columna] = disponibles[columna].where(objetivo < fin_de_datos)

    return disponibles


def momentum_en_fechas(
    datos: pandas.DataFrame,
    fechas: pandas.DatetimeIndex,
    parametros: Parametros,
    tasa_libre: pandas.Series | None,
) -> pandas.DataFrame:
    """
    Precio, tamaño, liquidez y los dos descriptores de Momentum en cada fecha de decisión.

    Retorno 12-1 y 6-1 en meses calendario, excluyendo el último mes, en exceso de la tasa libre
    de riesgo, divididos entre la volatilidad anualizada de retornos semanales de tres años: la
    construcción de la primera prueba. Anualizar el numerador no cambiaría nada: el z-score es
    invariante a multiplicar todas las acciones por la misma constante.

    Una acción entra en una fecha solo si cotizó en los cinco días anteriores: así queda fuera lo
    que ya no existía, sin mirar cuándo va a dejar de existir.
    """
    retornos = retornos_diarios(datos, parametros)
    valores = retornos.to_numpy(dtype="float64")
    acumulado = numpy.concatenate([[0.0], numpy.nancumsum(valores)])
    con_retorno = ~numpy.isnan(valores)
    conteo = numpy.concatenate([[0], numpy.cumsum(con_retorno)])
    serie = SerieDiaria(
        dias=datos["m_date"].to_numpy().astype("datetime64[D]"),
        acumulado=acumulado,
        conteo=conteo,
        semanal=retornos_semanales(datos["m_date"], retornos),
        cierre=datos["m_close"].to_numpy(),
        capitalizacion=datos["c_market_cap"].to_numpy(),
        volumen=datos["c_daily_traded_value_sma_63d"].to_numpy(),
    )
    candidatas = [
        _momentum_en_fecha(
            serie,
            fecha,
            parametros,
            tasa_libre,
        )
        for fecha in fechas
    ]
    filas = [
        fila
        for fila in candidatas
        if fila is not None
    ]

    return pandas.DataFrame(filas)


def pesos_hrp_senales(matriz_z: pandas.DataFrame) -> pandas.Series:
    """
    HRP de López de Prado (2016) sobre las señales, no sobre el capital: distancia √(½(1 − ρ)),
    árbol jerárquico, cuasi-diagonalización y bisección recursiva.

    La correlación es transversal (entre señales, a través de las acciones de la fecha), como
    pide la primera prueba. Con z de varianza 1 la covarianza es la correlación, así que HRP solo
    castiga la redundancia entre señales. No mide poder predictivo: una señal ruidosa y poco
    correlacionada recibe más peso. Medido sobre la base, da a Quality 66 % en promedio, porque
    las dos señales de momentum son casi la misma.

    Cada partición multiplica los pesos de sus dos mitades por α y 1 − α, que dependen solo de las
    dos mitades; por eso el orden en que se recorren las particiones no cambia el resultado.
    """
    correlacion = matriz_z.corr()
    semidistancia = numpy.clip(
        0.5 * (1.0 - correlacion.to_numpy()),
        0.0,
        None,
    )
    distancia = numpy.sqrt(semidistancia)
    numpy.fill_diagonal(distancia, 0.0)
    condensada = scipy.spatial.distance.squareform(distancia, checks=False)
    enlace = scipy.cluster.hierarchy.linkage(condensada, method="single")
    hojas = scipy.cluster.hierarchy.leaves_list(enlace)
    orden = list(correlacion.columns[hojas])
    pesos = pandas.Series(1.0, index=orden)
    pendientes = [orden]
    while pendientes:
        grupo = pendientes.pop()
        if len(grupo) > 1:
            mitad = len(grupo) // 2
            izquierda = grupo[:mitad]
            derecha = grupo[mitad:]
            varianza_izquierda = varianza_grupo(correlacion, izquierda)
            varianza_derecha = varianza_grupo(correlacion, derecha)
            alfa = 1.0 - varianza_izquierda / (varianza_izquierda + varianza_derecha)
            pesos[izquierda] *= alfa
            pesos[derecha] *= 1.0 - alfa
            pendientes.append(izquierda)
            pendientes.append(derecha)
    ordenados = pesos.reindex(matriz_z.columns)

    return ordenados


def publicaciones_disponibles(
    tabla: pandas.DataFrame,
    nombre_fecha: str,
    valores: list[str],
    parametros: Parametros,
) -> pandas.DataFrame:
    """
    Cada publicación con la fecha desde la que se podía usar: la de publicación más el rezago,
    porque un reporte del día t puede salir después del cierre. Una tabla vacía sale vacía pero
    con tipo de fecha, para que la unión no falle.
    """
    renombrada = tabla.rename(columns={"f_filing_date": nombre_fecha})
    publicaciones = renombrada.reindex(columns=[nombre_fecha, *valores])
    fechas = pandas.to_datetime(publicaciones[nombre_fecha])
    publicaciones[nombre_fecha] = fechas.astype("datetime64[ns]")
    for valor in valores:
        publicaciones[valor] = pandas.to_numeric(publicaciones[valor], errors="coerce")
    completas = publicaciones.dropna(subset=[nombre_fecha])
    rezago = pandas.Timedelta(parametros.rezago_publicacion_dias, unit="D")
    con_disponible = completas.assign(disponible=completas[nombre_fecha] + rezago)
    ordenadas = con_disponible.sort_values("disponible")
    columnas = [
        "disponible",
        nombre_fecha,
        *valores,
    ]

    return ordenadas[columnas]


def puntaje_compuesto(grupo: pandas.DataFrame, pesos: pandas.Series) -> pandas.Series:
    """
    Z = Σ w·z. Si falta la variabilidad (solo con `permitir_variabilidad_faltante`), el puntaje
    se reparte entre las señales presentes: Σ w·z sobre ellas, dividido entre sus w.
    """
    valores = grupo[list(pesos.index)]
    presentes = valores.notna()
    suma = (valores.fillna(0.0) * pesos).sum(axis=1)
    peso_presente = (presentes * pesos).sum(axis=1)
    puntaje = suma / peso_presente

    return puntaje


def puntajes_compuestos(elegibles: pandas.DataFrame, parametros: Parametros) -> Puntajes:
    """
    Los tres puntajes que leen los experimentos, sobre la misma población por fecha:
    `r_puntaje_quality_momentum` (las cinco señales), `r_puntaje_quality` (las tres de Quality) y
    `r_puntaje_momentum` (las dos de Momentum, que con HRP pesan 50/50). Cada uno con sus pesos
    HRP calculados dentro de la fecha. Junto a los pesos de cada fecha va la correlación de
    Spearman entre Quality y Momentum, como diagnóstico: informa, no decide.
    """
    puntajes = puntajes_z(elegibles, parametros)
    columnas_z = list(DESCRIPTORES)
    minimo = max(parametros.acciones_seleccionadas, parametros.minimo_por_grupo)
    resultados = [
        _puntajes_en_fecha(
            grupo,
            fecha,
            columnas_z,
        )
        for fecha, grupo in puntajes.groupby("fecha")
        if len(grupo.dropna(subset=columnas_z)) >= minimo
    ]
    bloques = [
        resultado["bloque"]
        for resultado in resultados
    ]
    registros = [
        resultado["registro"]
        for resultado in resultados
    ]
    panel = pandas.concat(bloques, ignore_index=True) if bloques else pandas.DataFrame()
    resultado_final = Puntajes(
        panel=panel,
        pesos=pandas.DataFrame(registros),
    )

    return resultado_final


def puntajes_z(elegibles: pandas.DataFrame, parametros: Parametros) -> pandas.DataFrame:
    """
    Los cinco z-scores orientados, sobre una sola población por fecha.

    La primera prueba exige datos completos en los dos factores, así que la regla se aplica
    ANTES de estandarizar: las cinco señales se miden sobre las mismas empresas. Quality se
    estandariza dentro de (fecha, current_sector); Momentum dentro de la fecha.

    `current_sector` es el sector de hoy, no el de cada fecha: estandarizar el pasado con él es
    un look-ahead con nombre, que esta base no permite corregir. `quality_por_sector=False` es el
    MSCI Quality estándar (sin sector) y cambia en promedio 32 % del top 20.
    """
    obligatorios = list(DESCRIPTORES_SIEMPRE_OBLIGATORIOS)
    if not parametros.permitir_variabilidad_faltante:
        obligatorios.append("r_variabilidad_utilidades")
    completos = elegibles.dropna(subset=obligatorios).copy()
    for nombre, (descriptor, signo, es_quality) in DESCRIPTORES.items():
        percentil = parametros.percentil_winsor_quality if es_quality else 0.0
        por_sector = es_quality and parametros.quality_por_sector
        grupos = ["fecha", "current_sector"] if por_sector else ["fecha"]
        estandarizado = completos.groupby(grupos)[descriptor].transform(
            z_winsorizado,
            limite=parametros.limite_winsor,
            minimo=parametros.minimo_por_grupo,
            percentil=percentil,
        )
        completos[nombre] = signo * estandarizado
    requeridos = [
        nombre
        for nombre in DESCRIPTORES
        if nombre != "r_z_variabilidad"
    ]
    if not parametros.permitir_variabilidad_faltante:
        requeridos.append("r_z_variabilidad")
    con_puntaje = completos.dropna(subset=requeridos).reset_index(drop=True)

    return con_puntaje


def rendimiento_libre_de_riesgo(
    tasa_libre: pandas.Series | None,
    inicio: pandas.Timestamp,
    fin: pandas.Timestamp,
) -> float:
    """
    Rendimiento acumulado de la tasa libre de riesgo en (inicio, fin]. La base no la trae: sin
    ella el exceso es cero y la corrida queda como aproximada. La serie esperada es la tasa de
    T-bills a 3 meses, anualizada, en decimal, con índice de fechas.
    """
    if tasa_libre is None:
        return 0.0

    en_ventana = (tasa_libre.index > inicio) & (tasa_libre.index <= fin)
    ventana = tasa_libre[en_ventana].dropna()
    factores = 1.0 + ventana / DIAS_HABILES_POR_ANO
    rendimiento = float(factores.prod() - 1.0)

    return rendimiento


def retornos_diarios(datos: pandas.DataFrame, parametros: Parametros) -> pandas.Series:
    """
    Log-retorno diario del precio ajustado por splits, o del retorno total si se pide, sin los
    días que son errores de la base. La primera prueba habla de desempeño de precio, como MSCI;
    el retorno total es la desviación del banco técnico y queda como opción.
    """
    if parametros.usar_retorno_total:
        retornos = datos["c_log_returns_dividend_and_split_adjusted"]
    else:
        retornos = _log_retornos_de_precio(datos["m_close_split_adjusted"])
    anulados = saltos_erroneos(retornos, datos["c_split_ratio"])
    limpios = retornos.mask(anulados)

    return limpios


def retornos_futuros(
    datos: pandas.DataFrame,
    fechas: pandas.DatetimeIndex,
    parametros: Parametros,
) -> pandas.DataFrame:
    """
    El retorno de cada acción después de cada fecha de decisión, a 1, 3, 6 y 12 meses, para el
    coeficiente de información de `Data/analyzer.ipynb`. Es información del futuro por
    construcción: sale en su propio archivo, que ningún experimento lee, y no toca ninguna
    columna `r_*`.

    Retorno total, con dividendos, porque es lo que gana una posición; la señal se mide en precio,
    como en MSCI. Los días que son errores de la base se anulan como en la señal y cuentan como
    cero. La ventana empieza al cierre del día de operación, no en la decisión: un retorno que
    nadie pudo comprar no es de la señal.
    """
    total = dataclasses.replace(parametros, usar_retorno_total=True)
    retornos = retornos_diarios(datos, total)
    valores = retornos.to_numpy(dtype="float64")
    acumulado = numpy.concatenate([[0.0], numpy.nancumsum(valores)])
    dias = datos["m_date"].to_numpy().astype("datetime64[D]")
    candidatas = [
        _futuro_en_fecha(
            dias,
            acumulado,
            fecha,
        )
        for fecha in fechas
    ]
    filas = [
        fila
        for fila in candidatas
        if fila is not None
    ]
    futuros = pandas.DataFrame(filas, columns=COLUMNAS_RETORNO_FUTURO[1:])

    return futuros


def retornos_semanales(fechas: pandas.Series, retornos: pandas.Series) -> pandas.Series:
    """Log-retornos semanales, semanas cerradas en viernes, solo semanas con cotización."""
    indice = pandas.DatetimeIndex(fechas)
    serie = pandas.Series(
        retornos.to_numpy(),
        index=indice,
    )
    agrupado = serie.resample("W-FRI")
    semanal = agrupado.sum(min_count=1)
    dias = agrupado.count()
    con_cotizacion = semanal[dias > 0].dropna()

    return con_cotizacion


def saltos_erroneos(retornos: pandas.Series, ratio_split: pandas.Series) -> pandas.Series:
    """
    Los días cuyo retorno es un error de la base, no un movimiento del precio.

    Dos formas medidas sobre la base completa: un salto de |log r| > 0.4 el mismo día en que
    cambia el ratio de split (el ajuste falló: 285 casos en 62 archivos), y un salto que se
    revierte al día siguiente (un precio mal registrado: 1,732 casos). Se anula el día, no la
    acción: excluir la acción entera por un error de 2024 sería decidir su universo de 2010 con
    información del futuro. Un ratio en cero o vacío no marca un día de split.
    """
    ratio_valido = ratio_split.where(ratio_split > 0)
    cambio = (ratio_valido / ratio_valido.shift(1)) - 1.0
    dia_de_split = cambio.abs() > 0.01
    extremo = retornos.abs() > 0.4
    siguiente = retornos.shift(-1)
    revierte = extremo & (siguiente.abs() > 0.4) & ((retornos + siguiente).abs() < 0.1)
    anulados = (extremo & dia_de_split) | revierte | revierte.shift(1, fill_value=False)

    return anulados


def tabla_anual(trimestres: pandas.DataFrame, parametros: Parametros) -> pandas.DataFrame:
    """
    Los dos descriptores de año fiscal, fechados en la publicación del cierre fiscal (Q4): la
    desviación estándar del crecimiento anual del BPA en los últimos cinco años fiscales, y el
    D/E del último año fiscal (MSCI, apéndice I).

    El BPA de la base ya está en la base de acciones de hoy para toda la historia (AAPL 2013:
    0.268 = 7.51 / 28), así que el crecimiento se calcula directo: los dos extremos comparten
    base y el ajuste se cancela. Corregir por el split de la ventana, como proponía el banco
    técnico, ajustaría dos veces.

    El crecimiento usa |BPA anterior|: una empresa que pasa de pérdida a ganancia no desaparece
    del universo; sale con variabilidad alta, que es lo que el descriptor castiga. Un año fiscal
    ausente cuenta como hueco, no se salta.
    """
    cierres = trimestres[trimestres["f_fiscal_period"] == "Q4"]

    if cierres.empty:
        return pandas.DataFrame(columns=COLUMNAS_VARIABILIDAD)

    ordenados = cierres.sort_values("f_filing_date")
    unicos = ordenados.drop_duplicates("f_fiscal_year", keep="first")
    por_ano = unicos.set_index(unicos["f_fiscal_year"].astype(int))
    primero = por_ano.index.min()
    ultimo = por_ano.index.max()
    completos = por_ano.reindex(range(primero, ultimo + 1))
    bpa = completos["c_earnings_per_share"]
    anterior = bpa.shift(1)
    crecimiento = (bpa - anterior) / anterior.abs()
    crecimiento_valido = crecimiento.where(anterior != 0)
    ventana = crecimiento_valido.rolling(
        parametros.anos_variabilidad_utilidades,
        min_periods=parametros.minimo_anos_variabilidad,
    )
    completos["r_variabilidad_utilidades"] = ventana.std()
    completos["apalancamiento_anual"] = completos["r_apalancamiento"]
    publicados = completos.dropna(subset=["f_filing_date"]).reset_index(drop=True)

    return publicados[COLUMNAS_VARIABILIDAD]


def tabla_trimestral(datos: pandas.DataFrame) -> pandas.DataFrame:
    """
    Una fila por trimestre fiscal, con los valores del día en que se publicó.

    La base repite cada estado financiero en todos los días desde su `f_filing_date`
    (`f_accepted_date` viene vacía en toda la base). De cada trimestre se conserva la primera
    publicación: usar una versión corregida posterior sería look-ahead.

    ROE y D/E comparten denominador, y con patrimonio común ≤ 0 los dos cambian de signo: una
    empresa que pierde dinero saldría con ROE positivo y, tras invertir el signo, como la menos
    apalancada. Por eso patrimonio ≤ 0 es un dato ausente antes de dividir.

    El ROE es el de la primera prueba y de MSCI (apéndice I): utilidad de 12 meses entre el
    patrimonio común actual. Es lo mismo que BPA de 12 meses entre valor en libros por acción,
    porque las acciones se cancelan.
    """
    con_estado = datos.dropna(subset=["f_filing_date", "f_fiscal_year"])

    if con_estado.empty:
        return pandas.DataFrame(columns=COLUMNAS_TRIMESTRE)

    publicaciones = con_estado.drop_duplicates(COLUMNAS_PUBLICACION, keep="first")
    trimestres = (
        publicaciones.sort_values("f_filing_date")
        .drop_duplicates(["f_fiscal_year", "f_fiscal_period"], keep="first")
        .reset_index(drop=True)
    )
    preferentes = trimestres["fbs_preferred_stock_value"].fillna(0.0)
    patrimonio_comun = trimestres["fbs_stockholder_equity"] - preferentes
    patrimonio_positivo = patrimonio_comun.where(patrimonio_comun > 0)
    deuda = trimestres["fbs_total_debt_including_capital_lease_obligations"]
    utilidad = trimestres["c_last_twelve_months_net_income"]
    con_razones = trimestres.assign(
        patrimonio_comun=patrimonio_comun,
        r_roe=utilidad / patrimonio_positivo,
        r_apalancamiento=deuda / patrimonio_positivo,
    )

    return con_razones[COLUMNAS_TRIMESTRE]


def tabla_variabilidad(trimestres: pandas.DataFrame, parametros: Parametros) -> pandas.DataFrame:
    """La tabla de variabilidad (y del D/E anual) según la frecuencia elegida."""
    if parametros.frecuencia_fundamentales == "trimestral":
        return variabilidad_trimestral(trimestres, parametros)

    return tabla_anual(trimestres, parametros)


def unir_ultima_publicacion(
    base: pandas.DataFrame,
    publicaciones: pandas.DataFrame,
) -> pandas.DataFrame:
    """La última publicación ya disponible en cada corte, y ninguna posterior."""
    unida = pandas.merge_asof(
        base,
        publicaciones,
        left_on="corte",
        right_on="disponible",
        direction="backward",
    )

    return unida.drop(columns="disponible")


def universo_elegible(
    panel: pandas.DataFrame,
    maestro: pandas.DataFrame,
    parametros: Parametros,
) -> pandas.DataFrame:
    """
    El universo de cada fecha con lo que se sabía en esa fecha: las mayores por capitalización
    hasta cubrir 85 % (o las N mayores), luego precio y liquidez mínimos. Nunca `isdelisted` ni
    `lastpricedate`: filtrar con ellos es saber quién va a quebrar.

    Por capitalización acumulada, y no por percentil, porque a la base le faltan las micro y nano:
    un percentil sobre una población truncada cambia de significado con el tiempo; el 85 % de la
    capitalización casi no, porque las que faltan pesan poco. Sin clase secundaria, para no contar
    dos veces una misma empresa (GOOG y GOOGL).
    """
    datos = panel.merge(
        maestro[CLASIFICACION],
        on="main_identifier",
        how="left",
        validate="many_to_one",
    )
    secundaria = datos["clase_secundaria"].fillna(False).astype(bool)
    validas = datos[~secundaria & datos["capitalizacion"].gt(0)].copy()
    ordenadas = validas.sort_values(
        ["fecha", "capitalizacion"],
        ascending=[True, False],
    )
    por_fecha = ordenadas.groupby("fecha")["capitalizacion"]
    acumulada = por_fecha.cumsum()
    total = por_fecha.transform("sum")
    ordenadas["rango_capitalizacion"] = por_fecha.cumcount() + 1
    ordenadas["cobertura_previa"] = (acumulada - ordenadas["capitalizacion"]) / total
    sin_limite = pandas.Series(True, index=ordenadas.index)
    limite_cobertura = parametros.cobertura_capitalizacion
    por_cobertura = (
        sin_limite
        if limite_cobertura is None
        else ordenadas["cobertura_previa"] < limite_cobertura
    )
    limite_top = parametros.top_capitalizacion
    por_top = (
        sin_limite
        if limite_top is None
        else ordenadas["rango_capitalizacion"] <= limite_top
    )
    filtro = (
        por_cobertura
        & por_top
        & (ordenadas["precio"] >= parametros.precio_minimo)
        & (ordenadas["volumen_63d"] >= parametros.volumen_minimo_dolares)
    )
    elegibles = ordenadas[filtro].reset_index(drop=True)

    return elegibles


def valor_operado_corregido(
    datos: pandas.DataFrame,
    correcciones: list[dict],
) -> pandas.DataFrame:
    """
    El valor operado de una acción con el volumen contado dos veces corregido. Para cada split que
    `Universe/Volumen_Corregido.csv` lista para la acción, el valor operado diario anterior al
    split se divide entre su factor, como lo corrige el ejemplo trabajado de KaxaNuk, Golden Flow;
    luego el promedio de 63 días se recalcula como lo calcula el Data Curator, una media de 63 días
    de bolsa completos, así que fuera de los días corregidos sale idéntico al del archivo. Sin
    correcciones, devuelve los datos tal como llegaron.
    """
    if not correcciones:
        return datos

    divisores = [
        numpy.where(
            datos["m_date"] < correccion["fecha"],
            correccion["factor"],
            1.0,
        )
        for correccion in correcciones
    ]
    divisor = numpy.prod(divisores, axis=0)
    valor = datos["c_daily_traded_value"] / divisor
    promedio = valor.rolling(DIAS_VALOR_OPERADO, min_periods=DIAS_VALOR_OPERADO).mean()
    corregidos = datos.assign(
        c_daily_traded_value=valor,
        c_daily_traded_value_sma_63d=promedio,
    )

    return corregidos


def variabilidad_trimestral(
    trimestres: pandas.DataFrame,
    parametros: Parametros,
) -> pandas.DataFrame:
    """
    La variante trimestral: desviación estándar del crecimiento interanual del BPA de 12 meses,
    medido en cada trimestre, sobre los últimos 20 trimestres.

    Es la misma cantidad que la anual, muestreada cuatro veces más seguido. Los 20 crecimientos
    se traslapan, así que no son cuatro veces más información que los cinco anuales: medido sobre
    la base, la persistencia de la señal es igual (0.92 contra 0.91) y el top 20 coincide en 79 %.
    """
    extraido = trimestres["f_fiscal_period"].str.extract(r"Q([1-4])")[0]
    numero = pandas.to_numeric(extraido, errors="coerce")
    con_numero = trimestres.assign(numero=numero).dropna(subset=COLUMNAS_NUMERO_TRIMESTRE)

    if con_numero.empty:
        return pandas.DataFrame(columns=COLUMNAS_VARIABILIDAD)

    ano = con_numero["f_fiscal_year"].astype(int)
    trimestre = con_numero["numero"].astype(int)
    ordenada = con_numero.assign(indice=ano * 4 + trimestre - 1).sort_values("f_filing_date")
    unica = (
        ordenada.drop_duplicates("indice", keep="first")
        .set_index("indice")
        .sort_index()
    )
    primero = unica.index.min()
    ultimo = unica.index.max()
    serie = unica.reindex(range(primero, ultimo + 1))
    bpa = serie["c_earnings_per_share"]
    anterior = bpa.shift(4)
    crecimiento = (bpa - anterior) / anterior.abs()
    crecimiento_valido = crecimiento.where(anterior != 0)
    ventana = crecimiento_valido.rolling(
        parametros.trimestres_variabilidad,
        min_periods=parametros.minimo_trimestres_variabilidad,
    )
    serie["r_variabilidad_utilidades"] = ventana.std()
    publicados = serie.dropna(subset=["f_filing_date"]).reset_index(drop=True)

    return publicados.reindex(columns=COLUMNAS_VARIABILIDAD)


def varianza_grupo(correlacion: pandas.DataFrame, miembros: list[str]) -> float:
    """Varianza de un grupo con pesos de varianza inversa; con z de varianza 1 son iguales."""
    submatriz = correlacion.loc[miembros, miembros].to_numpy()
    inversa = 1.0 / numpy.diag(submatriz)
    pesos = inversa / inversa.sum()
    varianza = float(pesos @ submatriz @ pesos)

    return varianza


def ventana_de_retornos(
    dias: numpy.ndarray,
    acumulado: numpy.ndarray,
    conteo: numpy.ndarray,
    inicio: pandas.Timestamp,
    fin: pandas.Timestamp,
) -> Ventana:
    """
    Suma de log-retornos con fecha en (inicio, fin] y su cobertura de días hábiles. Sumar 231
    filas no es sumar 11 meses: las suspensiones acortan la ventana en silencio, y más en las
    acciones estresadas. Con feriados, una serie completa da cerca de 0.96 de cobertura.
    """
    dia_inicio = numpy.datetime64(inicio.date(), "D")
    dia_fin = numpy.datetime64(fin.date(), "D")
    posicion_inicio = numpy.searchsorted(
        dias,
        dia_inicio,
        side="right",
    )
    posicion_fin = numpy.searchsorted(
        dias,
        dia_fin,
        side="right",
    )
    suma = acumulado[posicion_fin] - acumulado[posicion_inicio]
    observados = conteo[posicion_fin] - conteo[posicion_inicio]
    esperados = numpy.busday_count(dia_inicio + UN_DIA, dia_fin + UN_DIA)
    cobertura = observados / esperados if esperados > 0 else 0.0
    ventana = Ventana(
        suma=float(suma),
        cobertura=float(cobertura),
    )

    return ventana


def z_winsorizado(
    valores: pandas.Series,
    limite: float,
    minimo: int,
    percentil: float,
) -> pandas.Series:
    """
    z-score dentro del grupo. Si `percentil` > 0, primero los valores crudos se llevan a los
    percentiles `percentil` y 1 − `percentil` (MSCI, sección 2.2.1). Después el z se recorta en
    ±`limite` y se re-estandariza (primera prueba), para que cada señal llegue al HRP con
    varianza 1. Medido sobre la base, ese ±3 recorta 0.7–2.1 % de los z de Quality después del
    5-95. Un grupo con menos de `minimo` datos no se estandariza.
    """
    vacio = pandas.Series(numpy.nan, index=valores.index)

    if valores.notna().sum() < minimo:
        return vacio

    acotados = _acotar_percentiles(valores, percentil)
    desviacion = acotados.std(ddof=0)

    if not desviacion > 0:
        return vacio

    recortado = ((acotados - acotados.mean()) / desviacion).clip(-limite, limite)
    desviacion_final = recortado.std(ddof=0)

    if not desviacion_final > 0:
        return vacio

    estandarizado = (recortado - recortado.mean()) / desviacion_final

    return estandarizado


def _acotar_percentiles(valores: pandas.Series, percentil: float) -> pandas.Series:
    """Los valores crudos llevados a los percentiles `percentil` y 1 − `percentil`."""
    if percentil <= 0:
        return valores

    piso = valores.quantile(percentil)
    techo = valores.quantile(1.0 - percentil)
    acotados = valores.clip(piso, techo)

    return acotados


def _futuro_en_fecha(
    dias: numpy.ndarray,
    acumulado: numpy.ndarray,
    fecha: pandas.Timestamp,
) -> dict | None:
    """
    Los retornos futuros de una fecha, o nada si la acción todavía no cotizaba en ella o ya no
    cotiza después. Cada ventana va del cierre del día de operación al cierre del primer día
    hábil posterior a la fecha más h meses; si la acción deja de cotizar antes, hasta su último
    precio, que es a donde la vende el motor.
    """
    dia = numpy.datetime64(fecha.date(), "D")
    operacion = numpy.searchsorted(
        dias,
        dia,
        side="right",
    )

    if operacion == 0 or operacion >= len(dias):
        return None

    ultimo = len(dias) - 1
    fila = {
        "fecha": fecha,
        "dia_de_operacion": pandas.Timestamp(dias[operacion]),
    }
    for meses, columna in COLUMNAS_FUTURAS.items():
        objetivo = fecha + pandas.DateOffset(months=meses)
        posicion = numpy.searchsorted(
            dias,
            numpy.datetime64(objetivo.date(), "D"),
            side="right",
        )
        cierre = min(posicion, ultimo)
        suma = acumulado[cierre + 1] - acumulado[operacion + 1]
        fila[columna] = float(numpy.expm1(suma))

    return fila


def _log_retornos_de_precio(ajustado: pandas.Series) -> pandas.Series:
    """Log-retorno diario de un precio ajustado; un precio no positivo deja el día vacío."""
    cierre = ajustado.where(ajustado > 0)
    retornos = numpy.log(cierre).diff()

    return retornos


def _momentum_en_fecha(
    serie: SerieDiaria,
    fecha: pandas.Timestamp,
    parametros: Parametros,
    tasa_libre: pandas.Series | None,
) -> dict | None:
    """Una fila del panel, o nada si la acción no cotizaba en los días previos a la fecha."""
    dia = numpy.datetime64(fecha.date(), "D")
    ultima = numpy.searchsorted(
        serie.dias,
        dia,
        side="right",
    ) - 1

    if ultima < 0:
        return None

    rezago = (dia - serie.dias[ultima]).astype(int)

    if rezago > parametros.tolerancia_cotizacion_dias:
        return None

    fin = fecha - pandas.DateOffset(months=1)
    retorno_12 = _retorno_en_exceso(
        serie,
        fecha,
        12,
        fin,
        parametros,
        tasa_libre,
    )
    retorno_6 = _retorno_en_exceso(
        serie,
        fecha,
        6,
        fin,
        parametros,
        tasa_libre,
    )
    volatilidad = _volatilidad_semanal(
        serie.semanal,
        fecha,
        parametros,
    )
    volatilidad_valida = volatilidad if volatilidad > 0 else numpy.nan
    fila = {
        "fecha": fecha,
        "fecha_cotizacion": pandas.Timestamp(serie.dias[ultima]),
        "precio": serie.cierre[ultima],
        "capitalizacion": serie.capitalizacion[ultima],
        "volumen_63d": serie.volumen[ultima],
        "r_retorno_12_1": retorno_12,
        "r_retorno_6_1": retorno_6,
        "r_volatilidad_semanal_3a": volatilidad,
        "r_ra_12_1": retorno_12 / volatilidad_valida,
        "r_ra_6_1": retorno_6 / volatilidad_valida,
    }

    return fila


def _puntajes_en_fecha(
    grupo: pandas.DataFrame,
    fecha: pandas.Timestamp,
    columnas_z: list[str],
) -> dict:
    """Los tres puntajes de una fecha, y el registro de sus pesos HRP."""
    completos = grupo.dropna(subset=columnas_z)
    bloque = grupo.copy()
    registro = {
        "fecha": fecha,
        "acciones_con_puntaje": len(grupo),
    }
    for nombre, columnas in PUNTAJES.items():
        pesos = pesos_hrp_senales(completos[columnas])
        bloque[nombre] = puntaje_compuesto(bloque, pesos)
        for senal, peso in pesos.items():
            registro[nombre + "|" + senal] = peso
    quality = completos[COLUMNAS_QUALITY].mean(axis=1)
    momentum = completos[COLUMNAS_MOMENTUM].mean(axis=1)
    registro["rho_quality_momentum"] = quality.corr(momentum, method="spearman")

    return {
        "bloque": bloque,
        "registro": registro,
    }


def _retorno_en_exceso(
    serie: SerieDiaria,
    fecha: pandas.Timestamp,
    meses: int,
    fin: pandas.Timestamp,
    parametros: Parametros,
    tasa_libre: pandas.Series | None,
) -> float:
    """
    El retorno simple de (fecha − meses, fin] menos la tasa libre, o vacío si la ventana no
    cotizó al menos la cobertura mínima de sus días hábiles.
    """
    inicio = fecha - pandas.DateOffset(months=meses)
    ventana = ventana_de_retornos(
        serie.dias,
        serie.acumulado,
        serie.conteo,
        inicio,
        fin,
    )

    if ventana.cobertura < parametros.cobertura_minima:
        return numpy.nan

    libre = rendimiento_libre_de_riesgo(
        tasa_libre,
        inicio,
        fin,
    )
    retorno = numpy.expm1(ventana.suma) - libre

    return retorno


def _volatilidad_semanal(
    semanal: pandas.Series,
    fecha: pandas.Timestamp,
    parametros: Parametros,
) -> float:
    """
    Volatilidad anualizada de las semanas cerradas en los tres años anteriores a la fecha, o
    vacía si cotizaron menos de 90 % de ellas.
    """
    inicio = fecha - pandas.Timedelta(parametros.semanas_volatilidad, unit="W")
    en_ventana = (semanal.index > inicio) & (semanal.index <= fecha)
    ventana = semanal[en_ventana]
    minimo = parametros.cobertura_minima * parametros.semanas_volatilidad

    if len(ventana) < minimo:
        return numpy.nan

    desviacion = ventana.std(ddof=1)
    volatilidad = float(desviacion * numpy.sqrt(SEMANAS_POR_ANO))

    return volatilidad


def puntaje_acotado(
    elegibles: pandas.DataFrame,
    pesos: pandas.DataFrame,
    parametros: Parametros,
) -> pandas.DataFrame:
    """Acota ambas familias en la población original y aplica el HRP del control sin ajustarlo."""
    obligatorios = list(DESCRIPTORES_SIEMPRE_OBLIGATORIOS)
    if not parametros.permitir_variabilidad_faltante:
        obligatorios.append("r_variabilidad_utilidades")
    completos = elegibles.dropna(subset=obligatorios).copy()
    for nombre, (descriptor, signo, es_quality) in DESCRIPTORES.items():
        percentil = parametros.percentil_winsor_quality
        por_sector = es_quality and parametros.quality_por_sector
        grupos = ["fecha", "current_sector"] if por_sector else ["fecha"]
        estandarizado = completos.groupby(grupos)[descriptor].transform(
            z_winsorizado,
            limite=parametros.limite_winsor,
            minimo=parametros.minimo_por_grupo,
            percentil=percentil,
        )
        completos[nombre] = signo * estandarizado
    requeridos = [
        nombre
        for nombre in DESCRIPTORES
        if nombre != "r_z_variabilidad"
    ]
    if not parametros.permitir_variabilidad_faltante:
        requeridos.append("r_z_variabilidad")
    con_puntaje = completos.dropna(subset=requeridos).reset_index(drop=True)

    por_fecha = pesos.set_index("fecha", verify_integrity=True)
    columnas = [
        "r_puntaje_quality_momentum|" + senal
        for senal in DESCRIPTORES
    ]
    bloques = []
    for fecha, grupo in con_puntaje.groupby("fecha"):
        minimo = max(parametros.acciones_seleccionadas, parametros.minimo_por_grupo)
        if len(grupo.dropna(subset=list(DESCRIPTORES))) < minimo:
            continue
        if fecha not in por_fecha.index:
            message = f"Faltan los pesos del control en {fecha}"

            raise ValueError(message)

        ponderaciones = por_fecha.loc[fecha, columnas].copy()
        ponderaciones.index = list(DESCRIPTORES)
        if ponderaciones.isna().any() or abs(ponderaciones.sum() - 1.0) > 1e-9:
            message = f"Pesos del control inválidos en {fecha}"

            raise ValueError(message)

        bloque = grupo.copy()
        bloque["r_puntaje_quality_momentum_acotado"] = puntaje_compuesto(
            bloque,
            ponderaciones,
        )
        bloques.append(bloque)
    resultado = pandas.concat(bloques, ignore_index=True) if bloques else con_puntaje

    return resultado

