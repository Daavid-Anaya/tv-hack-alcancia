"""Lectura y validación del archivo de cartera (`ticker,peso`) y elegibilidad de instrumentos."""

from __future__ import annotations

import csv
import dataclasses
import math
import pathlib

import yaml

__all__ = [
    "Cartera",
    "CarteraHistorica",
    "ErrorCartera",
    "Instrumento",
    "cargar_cartera",
    "CONVENCIONES_PESOS",
    "cargar_pesos_historicos",
    "importar_pesos_anchos",
    "cargar_registro_instrumentos",
]


class ErrorCartera(ValueError):
    """El archivo de cartera es inválido; nada se normaliza silenciosamente."""


@dataclasses.dataclass(frozen=True)
class Instrumento:
    """Ficha de elegibilidad de un instrumento."""

    bolsa: str
    estado_verificacion: str
    exposicion_subyacente: str
    moneda: str
    nombre: str
    ticker: str
    tipo: str


@dataclasses.dataclass(frozen=True)
class Cartera:
    """Cartera estratégica: pesos sobre el patrimonio total; el resto es efectivo."""

    archivo: pathlib.Path
    instrumentos: tuple
    pesos: tuple
    tickers: tuple

    @property
    def peso_invertido(self) -> float:
        """Suma de pesos de activos."""
        return float(sum(self.pesos))

    def como_dict(self) -> dict:
        """Pesos por ticker."""
        return dict(zip(self.tickers, self.pesos))


def cargar_registro_instrumentos(lista_us_equity: pathlib.Path, registro_etf: pathlib.Path, catalogo: dict | None = None) -> dict:
    """Construye el registro de instrumentos elegibles: acciones del universo KN, ETF declarados y, si se da el
    catálogo actual, acciones comunes domésticas que cumplen `catalogo.elegibilidad_mandato` (inferencia actual,
    no point-in-time).
    """
    from pensionadas.catalogo import elegibilidad_mandato

    registro = {}
    with open(lista_us_equity, encoding="utf-8") as archivo:
        for fila in csv.DictReader(archivo):
            ticker = fila["ticker"].strip().upper()
            registro[ticker] = Instrumento(
                bolsa="EE. UU. (inferido del universo KN US Equity Core)",
                estado_verificacion="inferido: miembro histórico de KN US Equity Core",
                exposicion_subyacente="acción individual estadounidense",
                moneda="USD",
                nombre=ticker,
                ticker=ticker,
                tipo="US Equity",
            )
    etf = yaml.safe_load(pathlib.Path(registro_etf).read_text(encoding="utf-8")) or {}
    for ticker, ficha in (etf.get("etf") or {}).items():
        ticker = str(ticker).upper()
        moneda = str(ficha.get("moneda", "")).upper()
        if moneda != "USD":
            mensaje = f"Registro ETF: {ticker} declara moneda '{moneda}'; solo se admite USD"
            raise ErrorCartera(mensaje)
        registro[ticker] = Instrumento(
            bolsa=str(ficha.get("bolsa", "")),
            estado_verificacion=str(ficha.get("estado_verificacion", "pendiente")),
            exposicion_subyacente=str(ficha.get("exposicion_subyacente", "")),
            moneda=moneda,
            nombre=str(ficha.get("nombre", ticker)),
            ticker=ticker,
            tipo="ETF",
        )
    for ticker, ficha in (catalogo or {}).items():
        if ticker in registro or elegibilidad_mandato(ficha) is not None:
            continue
        registro[ticker] = Instrumento(
            bolsa=ficha.bolsa,
            estado_verificacion="inferido: catálogo Sharadar actual (domicilio U.S.A, acción común, USD); no point-in-time",
            exposicion_subyacente="acción individual estadounidense",
            moneda=ficha.moneda,
            nombre=ficha.nombre,
            ticker=ticker,
            tipo="US Equity",
        )
    return registro


def cargar_cartera(
    ruta: pathlib.Path,
    registro: dict,
    suma_objetivo: float,
    tolerancia_suma: float,
    peso_maximo_activo: float,
) -> Cartera:
    """Lee un CSV o TXT delimitado con columnas `ticker,peso` y valida cada regla."""
    ruta = pathlib.Path(ruta)
    if not ruta.exists():
        mensaje = f"No existe el archivo de cartera: {ruta}"
        raise ErrorCartera(mensaje)
    texto = ruta.read_text(encoding="utf-8-sig")
    lineas = [linea for linea in texto.splitlines() if linea.strip() and not linea.lstrip().startswith("#")]
    if not lineas:
        raise ErrorCartera(f"El archivo de cartera está vacío: {ruta}")
    try:
        dialecto = csv.Sniffer().sniff(lineas[0], delimiters=",;\t|")
        delimitador = dialecto.delimiter
    except csv.Error:
        delimitador = ","
    lector = csv.DictReader(lineas, delimiter=delimitador)
    columnas = [c.strip().lower() for c in (lector.fieldnames or [])]
    if columnas != ["ticker", "peso"]:
        mensaje = f"Encabezado esperado 'ticker{delimitador}peso'; se encontró {lector.fieldnames}"
        raise ErrorCartera(mensaje)

    errores = []
    tickers = []
    pesos = []
    for numero, fila in enumerate(lector, start=2):
        valores = {k.strip().lower(): (v or "").strip() for k, v in fila.items() if k is not None}
        ticker = valores["ticker"].upper()
        texto_peso = valores["peso"].replace(" ", "")
        if not ticker:
            errores.append(f"línea {numero}: ticker vacío")
            continue
        try:
            peso = float(texto_peso)
        except ValueError:
            errores.append(f"línea {numero}: peso no numérico '{texto_peso}' para {ticker}")
            continue
        if not math.isfinite(peso):
            errores.append(f"línea {numero}: peso no finito para {ticker}")
        elif peso < 0:
            errores.append(f"línea {numero}: peso negativo {peso} para {ticker} (sin ventas en corto)")
        elif peso == 0:
            errores.append(f"línea {numero}: peso cero para {ticker}; elimine la fila")
        elif peso > peso_maximo_activo + 1e-12:
            errores.append(f"línea {numero}: {ticker} pesa {peso}, por encima del máximo {peso_maximo_activo}")
        if ticker in tickers:
            errores.append(f"línea {numero}: ticker duplicado {ticker}")
        if ticker not in registro:
            errores.append(
                f"línea {numero}: {ticker} no está en el registro de instrumentos elegibles "
                "(US Equity del universo KN o ETF declarado en USD)"
            )
        tickers.append(ticker)
        pesos.append(peso)

    if not errores:
        suma = sum(pesos)
        if abs(suma - suma_objetivo) > tolerancia_suma:
            errores.append(
                f"La suma de pesos es {suma:.10f}; debe ser {suma_objetivo} ± {tolerancia_suma}. "
                "No se normaliza automáticamente."
            )
    if errores:
        mensaje = "Cartera inválida:\n  - " + "\n  - ".join(errores)
        raise ErrorCartera(mensaje)

    return Cartera(
        archivo=ruta,
        instrumentos=tuple(registro[t] for t in tickers),
        pesos=tuple(pesos),
        tickers=tuple(tickers),
    )


@dataclasses.dataclass(frozen=True)
class CarteraHistorica:
    """Pesos objetivo por fecha de rebalanceo, ya escalados a fracción del patrimonio total."""

    archivo: pathlib.Path
    escala: float
    fechas: tuple
    pesos_por_fecha: dict
    tickers: tuple

    @property
    def peso_invertido(self) -> float:
        """Suma de pesos del primer rebalanceo (todas las fechas suman lo mismo)."""
        return float(sum(self.pesos_por_fecha[self.fechas[0]].values()))

    def en_periodo(self, desde, hasta) -> "CarteraHistorica":
        """Solo los rebalanceos con fecha dentro de [desde, hasta]."""
        fechas = tuple(f for f in self.fechas if desde <= f <= hasta)
        pesos = {f: self.pesos_por_fecha[f] for f in fechas}
        tickers = tuple(sorted({t for f in fechas for t in pesos[f]}))
        return CarteraHistorica(self.archivo, self.escala, fechas, pesos, tickers)


CONVENCIONES_PESOS = {
    "peso_bloque_invertido_suma_1": (
        "Historial con eventos importado por `pensionadas importar-eventos`: peso_bloque_invertido = peso_motor ÷ (1 − "
        "reserva del motor), que suma 1 por rebalanceo; se multiplica por la escala (0.70) una sola vez."
    ),
    "suma_1_sin_efectivo": "Pesos del bloque invertido que suman 1 por fecha, sin efectivo; se multiplican por la escala (0.70).",
    "fraccion_patrimonio_motor_sin_normalizar": (
        "SUPUESTO no documentado: pesos sobre el patrimonio total del motor; suman ≤ 1 por fecha y el faltante se "
        "conserva como efectivo (no consta si es una reserva intencional del motor o redondeo). Se multiplican por la "
        "escala (0.70) una sola vez, sin normalizar: con sumas de 0.99 quedan 69.3% invertido y 30.7% de efectivo."
    ),
}


def cargar_pesos_historicos(
    ruta: pathlib.Path, escala: float, tolerancia: float, convencion: str = "suma_1_sin_efectivo"
) -> CarteraHistorica:
    """Lee `ticker,fecha_rebalanceo,peso_objetivo` (líneas `#` = comentarios de procedencia).

    Convenciones (`CONVENCIONES_PESOS`): con `suma_1_sin_efectivo` una fecha cuya suma no sea 1 se rechaza; con
    `fraccion_patrimonio_motor_sin_normalizar` se rechaza una suma mayor que 1. Cada peso se multiplica por `escala`
    (0.70) una sola vez; nunca se normaliza ni se elimina una fila.
    """
    import datetime

    if convencion not in CONVENCIONES_PESOS:
        mensaje = f"Convención de pesos desconocida: {convencion}"
        raise ErrorCartera(mensaje)
    ruta = pathlib.Path(ruta)
    if not ruta.exists():
        raise ErrorCartera(f"No existe el archivo de pesos históricos: {ruta}")
    errores = []
    pesos = {}
    with open(ruta, encoding="utf-8-sig") as archivo:
        lineas = [linea for linea in archivo if not linea.startswith("#")]
        lector = csv.DictReader(lineas)
        faltan = {"ticker", "fecha_rebalanceo", "peso_objetivo"} - set(lector.fieldnames or [])
        if faltan:
            raise ErrorCartera(f"{ruta.name}: faltan columnas {sorted(faltan)}")
        for numero, fila in enumerate(lector, start=2):
            ticker = (fila["ticker"] or "").strip().upper()
            try:
                fecha = datetime.date.fromisoformat(fila["fecha_rebalanceo"].strip())
                peso = float(fila["peso_objetivo"])
            except ValueError:
                errores.append(f"línea {numero}: fecha o peso inválido")
                continue
            if not math.isfinite(peso) or peso <= 0:
                errores.append(f"línea {numero}: peso no positivo o no finito para {ticker}")
            if ticker in pesos.setdefault(fecha, {}):
                errores.append(f"línea {numero}: {ticker} duplicado en {fecha}")
            pesos[fecha][ticker] = peso
    for fecha, cartera in pesos.items():
        suma = sum(cartera.values())
        if convencion == "suma_1_sin_efectivo" and abs(suma - 1.0) > tolerancia:
            errores.append(f"{fecha}: los pesos suman {suma:.10f}, no 1; convención ambigua, no se transforma")
        if convencion == "fraccion_patrimonio_motor_sin_normalizar" and suma > 1.0 + tolerancia:
            errores.append(f"{fecha}: los pesos suman {suma:.10f} > 1; no puede ser fracción del patrimonio del motor")
    if errores:
        raise ErrorCartera("Pesos históricos inválidos:\n  - " + "\n  - ".join(errores[:50]))
    escalados = {f: {t: w * escala for t, w in c.items()} for f, c in pesos.items()}
    fechas = tuple(sorted(escalados))
    tickers = tuple(sorted({t for c in escalados.values() for t in c}))
    return CarteraHistorica(ruta, escala, fechas, escalados, tickers)


def importar_pesos_anchos(origen: pathlib.Path, destino: pathlib.Path, sesiones: list, descripcion: str) -> dict:
    """Convierte un archivo de motor en formato ancho (`Ticker`, una columna por fecha de señal) al formato largo.

    Reglas (sin interpretar ni ejecutar el contenido):
    - Cada columna es la fecha de la SEÑAL (cierre con el que el motor calculó los pesos). Debe ser sesión NYSE.
    - fecha_rebalanceo = primera sesión NYSE posterior a la señal (ejecución en su apertura: solo información
      disponible entonces).
    - peso_objetivo = valor del archivo sin transformar; los ceros (activo fuera de cartera) no generan fila.
    - Se rechazan valores no numéricos, negativos o no finitos y fechas duplicadas.
    El destino lleva comentarios `#` con origen, SHA-256 y reglas. Devuelve un resumen para la procedencia.
    """
    import datetime
    import hashlib

    origen = pathlib.Path(origen)
    contenido = origen.read_bytes()
    with open(origen, encoding="utf-8-sig", newline="") as archivo:
        filas = list(csv.reader(archivo))
    encabezado = filas[0]
    if encabezado[0].strip().lower() != "ticker":
        mensaje = f"{origen.name}: la primera columna debe ser Ticker"
        raise ErrorCartera(mensaje)
    fechas = [datetime.date.fromisoformat(f.strip()) for f in encabezado[1:]]
    if len(set(fechas)) != len(fechas):
        raise ErrorCartera(f"{origen.name}: fechas de señal duplicadas")
    conjunto = set(sesiones)
    errores = [f"{f} no es sesión NYSE" for f in fechas if f not in conjunto]
    ordenadas = sorted(conjunto)
    salida = []
    for fila in filas[1:]:
        ticker = fila[0].strip().upper()
        for fecha, valor in zip(fechas, fila[1:]):
            try:
                peso = float(valor)
            except ValueError:
                errores.append(f"{ticker} {fecha}: valor no numérico «{valor}»")
                continue
            if not math.isfinite(peso) or peso < 0:
                errores.append(f"{ticker} {fecha}: peso negativo o no finito")
                continue
            if peso == 0:
                continue
            siguiente = next((s for s in ordenadas if s > fecha), None)
            if siguiente is None:
                errores.append(f"{fecha}: sin sesión posterior en el calendario")
                continue
            salida.append((ticker, fecha, siguiente, valor.strip()))
    if errores:
        raise ErrorCartera("Archivo del motor inválido:\n  - " + "\n  - ".join(errores[:50]))
    sha = hashlib.sha256(contenido).hexdigest()
    destino = pathlib.Path(destino)
    with open(destino, "w", encoding="utf-8", newline="") as archivo:
        archivo.write(f"# {descripcion}\n")
        archivo.write(f"# Origen: {origen.name} (SHA-256 {sha}); archivo original intacto.\n")
        archivo.write("# Generado por pensionadas.cartera.importar_pesos_anchos (pensionadas importar-pesos).\n")
        archivo.write("# fecha_senal = columna del archivo; fecha_rebalanceo = siguiente sesión NYSE (ejecución en su apertura).\n")
        archivo.write("# peso_objetivo = valor original sin transformar (fracción del patrimonio del motor); ceros omitidos.\n")
        escritor = csv.writer(archivo)
        escritor.writerow(["ticker", "fecha_senal", "fecha_rebalanceo", "peso_objetivo"])
        for ticker, fecha, siguiente, valor in sorted(salida, key=lambda x: (x[1], x[0])):
            escritor.writerow([ticker, fecha.isoformat(), siguiente.isoformat(), valor])
    return {
        "origen": origen.name,
        "sha256": sha,
        "fechas_senal": len(fechas),
        "primera_senal": fechas[0].isoformat(),
        "ultima_senal": fechas[-1].isoformat(),
        "tickers": sorted({t for t, *_ in salida}),
        "filas": len(salida),
    }
