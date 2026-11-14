"""
Data Curator -- paso 3 de 8, bloque 1 de 3. En esta estrategia no descarga: valida.

Las series ya están curadas: una carpeta de Sharadar con un parquet por ticker (7,747 archivos,
9.4 GB), con las columnas `m_*`, `f_*`, `fbs_*`, `fis_*` y `c_*` del KaxaNuk Data Curator. Copiarla
dentro del repositorio duplicaría 9.4 GB sin cambiar un solo dato, así que este bloque hace la
parte del Curator que sí importa aquí: decir dónde están las series y cuáles de las acciones de la
semilla tienen archivo y cuáles no.

La ruta sale de la variable de entorno `SHARADAR_PARQUET_DIR` y, si no existe, de la constante de
abajo, que es la de esta máquina. La lista de Sharadar (`tickers_bulk.csv`) sale de
`SHARADAR_TICKERS_CSV`. Ninguna es una credencial.

**Lo que esta carpeta no tiene, y por qué importa.** Los archivos coinciden con la etiqueta
`scalemarketcap` de Sharadar: casi ninguna micro ni nano cap, aunque sí empresas quebradas. Esa
etiqueta es un solo dato por empresa, fijado al final de su historia, así que la base se eligió
con información del futuro. La semilla lista las 17,029 acciones comunes de EE. UU.; las que no
tienen archivo son la lista a descargar con el Curator para cerrar ese hueco, y
`Universe/Data_Issues.csv` las registra.

Los precios que lee el motor de backtest se escriben en `Data/Curator/Time_Series/`, un CSV por
acción, desde `Experiments/backtest_engine.py`: es la carpeta que la plantilla le da al Curator, y
el motor valúa todo desde una sola carpeta.

Se corre así, desde la raíz:

    uv run python Data/curator.py
"""
import os
import pathlib
import sys

import pandas

RAIZ = pathlib.Path(__file__).resolve().parents[1]
CARPETA_SHARADAR = os.environ.get(
    "SHARADAR_PARQUET_DIR",
    "Data/Local/Sharadar_parquet",
)
RUTA_TICKERS = os.environ.get(
    "SHARADAR_TICKERS_CSV",
    "Data/Local/tickers_bulk.csv",
)
CARPETA_TIME_SERIES = RAIZ / "Data" / "Curator" / "Time_Series"
RUTA_SEMILLA = RAIZ / "Universe" / "Investable_Universe.csv"


def archivos_disponibles(carpeta: str) -> dict[str, str]:
    """
    El archivo de cada `main_identifier`. Sharadar escribe con punto los tickers de clase
    (BRK.B) y la carpeta con guion (BRK-B); sin traducirlo, 40 acciones pierden sus datos en
    silencio.
    """
    nombres = [
        nombre.removesuffix(".parquet")
        for nombre in os.listdir(carpeta)
        if nombre.endswith(".parquet")
    ]
    archivo_por_identificador = {
        nombre.replace("-", "."): nombre
        for nombre in nombres
    }

    return archivo_por_identificador


def main() -> int:
    """Cuenta qué acciones de la semilla tienen series y cuáles no."""
    if not os.path.isdir(CARPETA_SHARADAR):
        print("No existe la carpeta de series: define SHARADAR_PARQUET_DIR con su ruta.")

        return 1

    semilla = pandas.read_csv(RUTA_SEMILLA)
    archivos = archivos_disponibles(CARPETA_SHARADAR)
    revisada = revisar_contra_semilla(semilla, archivos)
    identificadores = set(semilla["main_identifier"])
    fuera = sorted(set(archivos) - identificadores)
    con_archivo = int(revisada["tiene_archivo"].sum())
    sin_archivo = len(revisada) - con_archivo
    print(f"Acciones en la semilla: {len(semilla)}")
    print(f"Con archivo de series: {con_archivo}")
    print(f"Sin archivo (por descargar): {sin_archivo}")
    print(f"Archivos que no están en la semilla: {len(fuera)} {fuera[:10]}")

    return 0


def revisar_contra_semilla(semilla: pandas.DataFrame, archivos: dict[str, str]) -> pandas.DataFrame:
    """Cada fila de la semilla con su archivo, o sin él."""
    revisada = semilla[["main_identifier"]].copy()
    revisada["archivo"] = revisada["main_identifier"].map(archivos)
    revisada["tiene_archivo"] = revisada["archivo"].notna()

    return revisada


if __name__ == "__main__":
    sys.exit(main())
