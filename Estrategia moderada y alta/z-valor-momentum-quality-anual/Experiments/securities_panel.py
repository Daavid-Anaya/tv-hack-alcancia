"""
Panel de valores -- pasos 4 a 6 de 8, el primero de los cuatro módulos que comparte todo
experimento. Lee lo que escribió la Refinery, siempre de la misma forma.

En palabras simples: un solo cargador, para que todo experimento mida el mismo universo de la
misma manera. Un notebook que lee el panel a su modo ya rompió la comparación antes de escribir la
regla.

Dos paneles, los dos por fecha de decisión (último día hábil de mayo y noviembre):

- `elegibles`: todo el universo elegible de cada fecha (85 % de la capitalización, precio y
  liquidez), con o sin descriptores completos. El libro de mercado lo necesita entero.
- `puntajes`: las elegibles con los cinco descriptores, con sus z-scores y los tres puntajes.

No nombra ninguna columna de la estrategia: las columnas llegan como argumento desde la celda de
configuración del notebook. Una señal declarada aquí se volvería el valor por omisión de todo
experimento posterior sin que nadie lo decidiera. Una columna que no existe se nombra en el error.

Lee también las **exclusiones**: los nombres de las filas bloqueantes de `Universe/Data_Issues.csv`,
que ningún libro puede tener. Se leen del registro, nunca se escriben a mano en un notebook.
"""
import pathlib

import pandas

RAIZ = pathlib.Path(__file__).resolve().parents[1]
CARPETA_REFINERY = RAIZ / "Data" / "Refinery"
RUTAS = {
    "elegibles": CARPETA_REFINERY / "panel_elegibles.parquet",
    "puntajes": CARPETA_REFINERY / "panel_puntajes.parquet",
}
RUTA_REGISTRO = RAIZ / "Universe" / "Data_Issues.csv"
SEVERIDAD_BLOQUEANTE = "bloqueante"
LLAVES = [
    "fecha",
    "main_identifier",
]


def cargar_panel(nombre: str, columnas: list[str]) -> pandas.DataFrame:
    """Uno de los dos paneles, con las llaves y solo las columnas pedidas."""
    ruta = RUTAS[nombre]

    if not ruta.exists():
        message = f"No existe {ruta}: corre antes Data/refinery.py"

        raise FileNotFoundError(message)

    panel = pandas.read_parquet(ruta)
    faltan = [
        columna
        for columna in columnas
        if columna not in panel.columns
    ]

    if faltan:
        message_columnas = f"El panel {nombre!r} no trae las columnas {faltan}"

        raise KeyError(message_columnas)

    seleccion = panel[[*LLAVES, *columnas]].reset_index(drop=True)

    return seleccion


def excluidas_del_registro() -> list[str]:
    """
    Los nombres que ningún libro puede tener: los de las filas bloqueantes de
    `Universe/Data_Issues.csv`. Una fila bloqueante es una etiqueta hasta que una etapa la lee; esta
    es esa etapa, y cada experimento la llama en su sección 0.
    """
    if not RUTA_REGISTRO.exists():
        message = f"No existe {RUTA_REGISTRO}: corre antes Universe/universe.ipynb"

        raise FileNotFoundError(message)

    registro = pandas.read_csv(RUTA_REGISTRO)

    if "severidad" not in registro.columns:
        message_severidad = f"{RUTA_REGISTRO} no trae 'severidad': vuelve a correr el universo"

        raise KeyError(message_severidad)

    bloqueantes = registro["severidad"] == SEVERIDAD_BLOQUEANTE
    nombres = registro.loc[bloqueantes, "main_identifier"]
    excluidas = sorted(nombres.unique())

    return excluidas


def matriz(panel: pandas.DataFrame, columna: str) -> pandas.DataFrame:
    """Una matriz `fechas x valores` de una columna del panel."""
    ancho = panel.pivot_table(
        index="fecha",
        columns="main_identifier",
        values=columna,
    )

    return ancho
