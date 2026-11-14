"""Calendario de sesiones de la Bolsa de Nueva York (NYSE) generado por reglas documentadas.

Fuente de las reglas: NYSE Rule 7.2 (feriados) y la página oficial de horarios y feriados
(https://www.nyse.com/markets/hours-calendars). Los cierres extraordinarios se listan uno por uno con su
motivo. Los cierres anticipados (media sesión) no se modelan: la sesión existe y cotiza.

Uso: generar `config/calendario_sesiones.csv` una vez (`pensionadas calendario`) y cargar ese archivo en
cada corrida. Las fechas de KN Core y de la mayoría de los Parquet solo sirven de contraste: la ausencia
de datos de un instrumento no prueba que el mercado estuviera cerrado.
"""

from __future__ import annotations

import datetime
import pathlib

import polars as pl

__all__ = [
    "CIERRES_EXTRAORDINARIOS",
    "cargar_calendario",
    "escribir_calendario",
    "feriados_nyse",
    "sesiones_nyse",
]

# Cierres no recurrentes de NYSE desde 1998, con su motivo (fuente: avisos de NYSE recogidos en su historial
# de cierres; ver https://www.nyse.com/markets/hours-calendars).
CIERRES_EXTRAORDINARIOS = {
    datetime.date(2001, 9, 11): "Ataques del 11 de septiembre",
    datetime.date(2001, 9, 12): "Ataques del 11 de septiembre",
    datetime.date(2001, 9, 13): "Ataques del 11 de septiembre",
    datetime.date(2001, 9, 14): "Ataques del 11 de septiembre",
    datetime.date(2004, 6, 11): "Duelo nacional, expresidente Ronald Reagan",
    datetime.date(2007, 1, 2): "Duelo nacional, expresidente Gerald Ford",
    datetime.date(2012, 10, 29): "Huracán Sandy",
    datetime.date(2012, 10, 30): "Huracán Sandy",
    datetime.date(2018, 12, 5): "Duelo nacional, expresidente George H. W. Bush",
    datetime.date(2025, 1, 9): "Duelo nacional, expresidente Jimmy Carter",
}


def _pascua(anio: int) -> datetime.date:
    """Domingo de Pascua (algoritmo anónimo gregoriano de Meeus/Jones/Butcher)."""
    a = anio % 19
    b, c = divmod(anio, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = (h + l - 7 * m + 114) % 31 + 1
    return datetime.date(anio, mes, dia)


def _enesimo_dia(anio: int, mes: int, dia_semana: int, n: int) -> datetime.date:
    """n-ésimo día de la semana (0 = lunes) del mes; n = -1 para el último."""
    if n > 0:
        primero = datetime.date(anio, mes, 1)
        desplazamiento = (dia_semana - primero.weekday()) % 7
        return primero + datetime.timedelta(days=desplazamiento + 7 * (n - 1))
    siguiente = datetime.date(anio + (mes == 12), mes % 12 + 1, 1)
    ultimo = siguiente - datetime.timedelta(days=1)
    return ultimo - datetime.timedelta(days=(ultimo.weekday() - dia_semana) % 7)


def _observado(fecha: datetime.date) -> datetime.date | None:
    """Regla de observancia NYSE: sábado -> viernes previo, domingo -> lunes siguiente."""
    if fecha.weekday() == 5:
        return fecha - datetime.timedelta(days=1)
    if fecha.weekday() == 6:
        return fecha + datetime.timedelta(days=1)
    return fecha


def feriados_nyse(anio: int) -> dict:
    """Feriados regulares de NYSE en el año, {fecha: nombre}.

    Año Nuevo en sábado no se observa el viernes previo (NYSE Rule 7.2: el viernes 31 de diciembre es
    cierre de año). Juneteenth se observa desde 2022.
    """
    feriados = {}
    anio_nuevo = datetime.date(anio, 1, 1)
    if anio_nuevo.weekday() == 6:
        feriados[anio_nuevo + datetime.timedelta(days=1)] = "Año Nuevo (observado)"
    elif anio_nuevo.weekday() < 5:
        feriados[anio_nuevo] = "Año Nuevo"
    feriados[_enesimo_dia(anio, 1, 0, 3)] = "Martin Luther King Jr."
    feriados[_enesimo_dia(anio, 2, 0, 3)] = "Washington (Presidents Day)"
    feriados[_pascua(anio) - datetime.timedelta(days=2)] = "Viernes Santo"
    feriados[_enesimo_dia(anio, 5, 0, -1)] = "Memorial Day"
    if anio >= 2022:
        feriados[_observado(datetime.date(anio, 6, 19))] = "Juneteenth"
    feriados[_observado(datetime.date(anio, 7, 4))] = "Independencia"
    feriados[_enesimo_dia(anio, 9, 0, 1)] = "Labor Day"
    feriados[_enesimo_dia(anio, 11, 3, 4)] = "Acción de Gracias"
    feriados[_observado(datetime.date(anio, 12, 25))] = "Navidad"
    return feriados


def sesiones_nyse(desde: datetime.date, hasta: datetime.date) -> list:
    """Días hábiles de NYSE entre `desde` y `hasta` (inclusive)."""
    cerrados = dict(CIERRES_EXTRAORDINARIOS)
    for anio in range(desde.year, hasta.year + 1):
        cerrados.update(feriados_nyse(anio))
    salida = []
    dia = desde
    while dia <= hasta:
        if dia.weekday() < 5 and dia not in cerrados:
            salida.append(dia)
        dia += datetime.timedelta(days=1)
    return salida


def escribir_calendario(ruta: pathlib.Path, desde: datetime.date, hasta: datetime.date) -> pathlib.Path:
    """Escribe el calendario de sesiones en CSV (`m_date`)."""
    ruta = pathlib.Path(ruta)
    pl.DataFrame({"m_date": sesiones_nyse(desde, hasta)}).write_csv(ruta)
    return ruta


def cargar_calendario(ruta: pathlib.Path, desde: datetime.date, hasta: datetime.date) -> pl.Series:
    """Lee el calendario versionado y devuelve las sesiones del intervalo; error si no lo cubre."""
    tabla = pl.read_csv(ruta, try_parse_dates=True)
    fechas = tabla["m_date"]
    if fechas.is_duplicated().any() or not fechas.is_sorted():
        mensaje = f"{ruta}: calendario con fechas duplicadas o desordenadas"
        raise ValueError(mensaje)
    if fechas.min() > desde or fechas.max() < hasta:
        mensaje = f"{ruta}: el calendario ({fechas.min()} a {fechas.max()}) no cubre {desde} a {hasta}"
        raise ValueError(mensaje)
    return fechas.filter(fechas.is_between(desde, hasta))
