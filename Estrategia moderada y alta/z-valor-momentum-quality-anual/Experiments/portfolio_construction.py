"""
Construcción de cartera -- paso 4 de 8, el segundo módulo compartido. Convierte un puntaje en un
libro: qué acciones, con cuánto peso, y en qué día se opera.

En palabras simples: cuánto de qué, y cada cuánto se cambia de opinión.

Tres piezas, ninguna con una columna de la estrategia escrita adentro:

- **Selección por puntaje:** las N mayores de cada fecha por la columna que se le pase, con el
  buffer de MSCI (sección 3.1.1) si se pide. Con buffer 0 es el top N de la primera prueba.
- **Pesos:** peso igual (1/N), peso por capitalización, peso escalonado por el lugar en el
  puntaje y peso proporcional a una columna elevada a un exponente, con tope opcional por acción.
  Todos suman exactamente uno en cada fecha; un libro que suma menos tendría que pagar la
  diferencia en un instrumento de efectivo, y la base no trae ninguno.
- **El día de operación:** el día hábil siguiente a la decisión. La selección usa el precio, la
  capitalización y la liquidez del cierre del día de decisión, así que operar ese mismo día
  usaría información que solo existe al cierre.

El HRP sobre las acciones que pide la primera prueba es un método de la librería KaxaNuk
Portfolio Construction; cuando esté instalada, entra aquí con la misma forma que el peso igual.
"""
import math

import pandas

# Holgura numérica al comparar un peso con su tope: un peso fijado en el tope puede quedar arriba
# por redondeo de punto flotante.
TOLERANCIA_DEL_TOPE = 1e-12


def fecha_de_operacion(fechas: pandas.Series) -> pandas.Series:
    """
    El día hábil siguiente a la decisión. Si es feriado, el motor lo mueve al próximo día con
    cotización (`rebalance_date_handling = "next_trading_day"`).
    """
    operacion = fechas + pandas.offsets.BDay(1)

    return operacion


def pesos_escalonados(
    seleccion: pandas.DataFrame,
    proporciones: list[float],
    tamano_de_grupo: int,
) -> pandas.DataFrame:
    """
    Pesos por el lugar en el puntaje que dejó `seleccionar_top`: la acción de `rango` r cae en el
    grupo (r − 1) // `tamano_de_grupo` y pesa en la proporción de su grupo. Si la reconciliación
    sacó una acción, las demás conservan su proporción y cada fecha vuelve a sumar uno.
    """
    libro = seleccion[["fecha", "main_identifier"]].copy()
    grupos = (seleccion["rango"] - 1) // tamano_de_grupo
    por_grupo = dict(enumerate(proporciones))
    brutos = grupos.map(por_grupo)

    if brutos.isna().any():
        message = "Hay acciones con un rango fuera de los grupos que dan las proporciones"

        raise ValueError(message)

    libro["peso"] = brutos / brutos.groupby(seleccion["fecha"]).transform("sum")

    return libro


def pesos_iguales(seleccion: pandas.DataFrame) -> pandas.DataFrame:
    """1/N entre las acciones elegidas en cada fecha."""
    libro = seleccion[["fecha", "main_identifier"]].copy()
    libro["peso"] = 1.0 / libro.groupby("fecha")["main_identifier"].transform("count")

    return libro


def pesos_por_capitalizacion(universo: pandas.DataFrame) -> pandas.DataFrame:
    """Cada acción en proporción a su capitalización en la fecha."""
    libro = universo[["fecha", "main_identifier", "capitalizacion"]].copy()
    total = libro.groupby("fecha")["capitalizacion"].transform("sum")
    libro["peso"] = libro["capitalizacion"] / total

    return libro[["fecha", "main_identifier", "peso"]]


def pesos_proporcionales(
    seleccion: pandas.DataFrame,
    columna: str,
    exponente: float,
    tope: float | None,
) -> pandas.DataFrame:
    """
    Pesos en proporción a `columna` elevada a `exponente`: 1 es proporcional, 0.5 la raíz, que
    suaviza la diferencia entre la mayor y las demás. Con `tope`, ninguna acción pasa de él, y lo
    que sobra se reparte entre las demás en proporción a su peso.
    """
    valores = seleccion[columna]

    faltantes = valores.isna()
    no_positivos = valores <= 0

    if faltantes.any() or no_positivos.any():
        message = f"`{columna}` tiene que ser positiva en todas las acciones elegidas"

        raise ValueError(message)

    libro = seleccion[["fecha", "main_identifier"]].copy()
    brutos = valores**exponente
    libro["peso"] = brutos / brutos.groupby(seleccion["fecha"]).transform("sum")

    if tope is None:
        return libro

    libro["peso"] = libro.groupby("fecha")["peso"].transform(_con_tope, tope=tope)

    return libro


def seleccionar_top(
    panel: pandas.DataFrame,
    columna: str,
    cantidad: int,
    buffer: float,
) -> pandas.DataFrame:
    """
    Las `cantidad` mayores de cada fecha por `columna`. Con buffer b, entran primero las de rango
    ≤ n·(1 − b); luego, en orden, las que ya estaban con rango ≤ n·(1 + b); y si faltan, las
    siguientes por puntaje.
    """
    con_puntaje = panel.dropna(subset=[columna])
    selecciones = []
    anteriores: set[str] = set()
    for fecha, grupo in con_puntaje.groupby("fecha"):
        elegidos = _elegir(
            grupo,
            columna,
            cantidad,
            buffer,
            anteriores,
        )
        con_fecha = elegidos.assign(fecha=fecha)
        selecciones.append(con_fecha[["fecha", "main_identifier", columna, "rango"]])
        anteriores.clear()
        anteriores.update(elegidos["main_identifier"])
    seleccion = pandas.concat(selecciones, ignore_index=True)

    return seleccion


def _con_tope(pesos: pandas.Series, tope: float) -> pandas.Series:
    """
    Los pesos de una fecha sin ninguno arriba de `tope`. Cada vuelta fija en el tope a las que lo
    alcanzan y reparte el resto entre las demás en proporción a su peso; termina cuando ninguna lo
    pasa. Con n acciones, n · tope tiene que llegar a uno, o no hay forma de sumar uno.
    """
    if tope * len(pesos) < 1 - TOLERANCIA_DEL_TOPE:
        message = f"Con {len(pesos)} acciones, un tope de {tope} no alcanza a sumar uno"

        raise ValueError(message)

    if not (pesos > tope + TOLERANCIA_DEL_TOPE).any():
        return pesos

    en_tope = pesos >= tope - TOLERANCIA_DEL_TOPE
    libres = pesos[~en_tope]
    restante = 1.0 - tope * en_tope.sum()
    repartidos = libres / libres.sum() * restante
    fijados = pandas.Series(tope, index=pesos.index[en_tope])
    siguientes = pandas.concat([fijados, repartidos]).reindex(pesos.index)

    return _con_tope(siguientes, tope)


def _elegir(
    grupo: pandas.DataFrame,
    columna: str,
    cantidad: int,
    buffer: float,
    anteriores: set[str],
) -> pandas.DataFrame:
    """Las elegidas de una fecha, con o sin buffer."""
    ordenado = grupo.sort_values(columna, ascending=False).reset_index(drop=True)
    ordenado["rango"] = range(1, len(ordenado) + 1)

    if buffer <= 0 or not anteriores:
        return ordenado.head(cantidad)

    prioridad = ordenado[ordenado["rango"] <= int(cantidad * (1.0 - buffer))]
    tope = math.ceil(cantidad * (1.0 + buffer))
    fuera_de_prioridad = ~ordenado.index.isin(prioridad.index)
    dentro_del_tope = ordenado[(ordenado["rango"] <= tope) & fuera_de_prioridad]
    ya_estaban = dentro_del_tope[dentro_del_tope["main_identifier"].isin(anteriores)]
    primeros = pandas.concat([prioridad, ya_estaban]).head(cantidad)
    faltan = max(cantidad - len(primeros), 0)
    sin_elegir = ordenado[~ordenado.index.isin(primeros.index)]
    elegidos = pandas.concat([primeros, sin_elegir.head(faltan)])

    return elegidos
