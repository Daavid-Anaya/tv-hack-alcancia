"""
Historiales de motores externos con eventos (rebalanceos completos y ventas registradas fuera de rebalanceo).

Formato de origen admitido (CSV UTF-8, con o sin BOM): `estrategia, fecha_operacion, tipo, ticker, nombre, sector, peso`.
Cada evento es una cartera completa del motor que suma 1 e incluye una fila `EFECTIVO`:
- `tipo = rebalanceo`: pesos objetivo del motor sobre su patrimonio (bloque invertido = 1 − reserva del motor).
- `tipo = venta por stop: A[, B]`: el motor vendió A (y B); las demás filas son pesos REALIZADOS tras la deriva y
  solo sirven para verificar, nunca como objetivos.

El importador NO transforma la estrategia: filtra una estrategia por su nombre exacto, separa rebalanceos y ventas,
calcula el peso dentro del bloque invertido (peso_motor ÷ (1 − reserva)), asigna a cada fila una fecha de señal
explícita con su base (`regla_documentada` o `supuesto_conservador`) y escribe archivos nuevos (nunca sobrescribe).
El escalamiento a la política 70/30 se aplica una sola vez al cargar (`cargar_historial_eventos`).
"""

from __future__ import annotations

import csv
import dataclasses
import datetime
import hashlib
import math
import pathlib

__all__ = [
    "BASES_FECHA",
    "ErrorHistorial",
    "HistorialEventos",
    "cargar_historial_eventos",
    "importar_historial_eventos",
]

EFECTIVO = "EFECTIVO"
PREFIJO_VENTA = "venta por stop:"
BASES_FECHA = {
    "regla_documentada": "señal al cierre de la sesión anterior a la fecha registrada; ejecución en la apertura de la fecha registrada",
    "supuesto_conservador": "información disponible al cierre de la fecha registrada; ejecución en la siguiente apertura válida",
}


class ErrorHistorial(ValueError):
    """Historial del motor inválido o ambiguo: no se importa ni se simula."""


@dataclasses.dataclass(frozen=True)
class HistorialEventos:
    """Rebalanceos y ventas de un historial con fecha de señal explícita, ya escalados a fracción del patrimonio."""

    archivo: pathlib.Path
    archivo_ventas: pathlib.Path | None
    escala: float
    fechas: tuple
    pesos_por_fecha: dict
    tickers: tuple
    senal_por_fecha: dict
    base_por_fecha: dict
    registrada_por_fecha: dict
    ventas: tuple

    @property
    def peso_invertido(self) -> float:
        """Suma de pesos del primer rebalanceo."""
        return float(sum(self.pesos_por_fecha[self.fechas[0]].values()))

    def en_periodo(self, desde: datetime.date, hasta: datetime.date) -> "HistorialEventos":
        """Rebalanceos y ventas con fecha de ejecución dentro de [desde, hasta]."""
        fechas = tuple(f for f in self.fechas if desde <= f <= hasta)
        pesos = {f: self.pesos_por_fecha[f] for f in fechas}
        tickers = tuple(sorted({t for f in fechas for t in pesos[f]}))
        ventas = tuple(v for v in self.ventas if desde <= v["fecha_ejecucion"] <= hasta)

        return dataclasses.replace(
            self,
            fechas=fechas,
            pesos_por_fecha=pesos,
            tickers=tickers,
            senal_por_fecha={f: self.senal_por_fecha[f] for f in fechas},
            base_por_fecha={f: self.base_por_fecha[f] for f in fechas},
            registrada_por_fecha={f: self.registrada_por_fecha[f] for f in fechas},
            ventas=ventas,
        )

    def fin_tenencia(self, fecha: datetime.date, ticker: str, siguiente: datetime.date) -> datetime.date:
        """Última fecha en que `ticker`, comprado en el rebalanceo `fecha`, debe cotizar: su venta registrada o el siguiente rebalanceo."""
        ventas = [v["fecha_ejecucion"] for v in self.ventas if v["ticker"] == ticker and fecha < v["fecha_ejecucion"] <= siguiente]

        return min(ventas) if ventas else siguiente


def _sha256(ruta: pathlib.Path) -> str:
    """SHA-256 de un archivo."""
    return hashlib.sha256(pathlib.Path(ruta).read_bytes()).hexdigest()


def _leer_origen(origen: pathlib.Path, estrategia: str) -> list:
    """Filas de una sola estrategia (nombre exacto); rechaza columnas faltantes, nombres ausentes o ambiguos."""
    with open(origen, encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        faltan = {"estrategia", "fecha_operacion", "tipo", "ticker", "peso"} - set(lector.fieldnames or [])
        if faltan:
            mensaje = f"{origen.name}: faltan columnas {sorted(faltan)}"
            raise ErrorHistorial(mensaje)
        filas = list(lector)
    nombres = sorted({f["estrategia"] for f in filas})
    if estrategia not in nombres:
        parecidos = [n for n in nombres if n.strip().lower() == estrategia.strip().lower()]
        mensaje = (f"{origen.name}: no existe la estrategia «{estrategia}» con ese nombre exacto. Disponibles: {nombres}"
                   + (f". Coincide sin distinguir mayúsculas o espacios con {parecidos}: no se elige automáticamente." if parecidos else ""))
        raise ErrorHistorial(mensaje)

    return [f for f in filas if f["estrategia"] == estrategia]


def _sesion_anterior(sesiones: list, fecha: datetime.date) -> datetime.date:
    """Sesión del calendario inmediatamente anterior a `fecha`."""
    anteriores = [s for s in sesiones if s < fecha]
    if not anteriores:
        mensaje = f"{fecha}: sin sesión anterior en el calendario"
        raise ErrorHistorial(mensaje)

    return anteriores[-1]


NOTA_NO_SESION = (
    "; la fecha registrada no es sesión NYSE (feriado o fin de semana): la información solo puede usar datos hasta la "
    "última sesión anterior y se ejecuta en la siguiente apertura válida"
)


def _senal_conservadora(sesiones: list, fecha: datetime.date) -> datetime.date:
    """Supuesto conservador: señal al cierre de la fecha registrada o, si no es sesión, de la última sesión anterior."""
    if fecha in set(sesiones):
        return fecha

    return _sesion_anterior(sesiones, fecha)


def _es_regla_documentada(fecha: datetime.date, sesiones_mes: dict, meses: tuple) -> bool:
    """Rebalanceo en la primera sesión de un mes con señal documentada (p. ej., junio y diciembre)."""
    return fecha.month in meses and sesiones_mes.get((fecha.year, fecha.month)) == fecha


def importar_historial_eventos(
    origen: pathlib.Path,
    estrategia: str,
    reserva_motor: float,
    prefijo: pathlib.Path,
    sesiones: list,
    meses_regla_documentada: tuple,
    nota_regla: str,
    archivo_eventos_corporativos: pathlib.Path | None = None,
    fotografia: pathlib.Path | None = None,
    copias: tuple = (),
) -> dict:
    """
    Importa UNA estrategia de un historial con eventos y escribe entradas normalizadas nuevas junto a `prefijo`.

    Archivos (se rechaza la importación si alguno ya existe; los originales no se modifican):
    - `<prefijo>_rebalanceos.csv`: ticker, fecha_registrada, fecha_senal, base_fecha, peso_motor, peso_bloque_invertido.
    - `<prefijo>_ventas.csv`: fecha_registrada, fecha_senal, base_fecha, ticker_vendido, tipo_original.
    - `<prefijo>_pesos_realizados_motor.csv`: filas de los eventos de venta (pesos realizados; solo verificación).
    - `<prefijo>_fotografia_final.csv`: la fotografía de cartera de la misma estrategia, si se da `fotografia`.
    - `<prefijo>_procedencia.csv`: por evento, sumas originales, bloque invertido, peso en patrimonio y efectivo.

    Fechas: un rebalanceo en la primera sesión de un mes de `meses_regla_documentada` usa la regla documentada
    (señal en la sesión anterior); todo lo demás (otros rebalanceos y todas las ventas) usa el supuesto conservador
    (señal al cierre de la fecha registrada). Ningún evento recibe «sesión anterior» por omisión.
    """
    origen = pathlib.Path(origen)
    prefijo = pathlib.Path(prefijo)
    if not 0 <= reserva_motor < 1:
        mensaje = f"reserva_motor debe estar en [0, 1): {reserva_motor}"
        raise ErrorHistorial(mensaje)
    destinos = {clave: prefijo.with_name(f"{prefijo.name}_{clave}.csv")
                for clave in ("rebalanceos", "ventas", "pesos_realizados_motor", "fotografia_final", "procedencia")}
    existentes = [str(r) for r in destinos.values() if r.exists()]
    if existentes:
        mensaje = f"No se sobrescriben entradas normalizadas existentes: {existentes}"
        raise ErrorHistorial(mensaje)
    filas = _leer_origen(origen, estrategia)
    sesiones = sorted(sesiones)
    conjunto = set(sesiones)
    sesiones_mes = {}
    for sesion in sesiones:
        sesiones_mes.setdefault((sesion.year, sesion.month), sesion)
    eventos = {}
    errores = []
    for numero, fila in enumerate(filas, start=2):
        try:
            fecha = datetime.date.fromisoformat(fila["fecha_operacion"].strip())
            peso = float(fila["peso"])
        except ValueError:
            errores.append(f"fila {numero}: fecha o peso inválido")
            continue
        if not math.isfinite(peso) or peso < 0:
            errores.append(f"fila {numero}: peso negativo o no finito ({peso}); posiciones cortas o apalancamiento no admitidos")
        evento = eventos.setdefault(fecha, {"tipo": fila["tipo"].strip(), "pesos": {}, "texto": {}})
        if evento["tipo"] != fila["tipo"].strip():
            errores.append(f"{fecha}: más de un tipo de evento en la misma fecha")
        ticker = fila["ticker"].strip().upper()
        if ticker in evento["pesos"]:
            errores.append(f"{fecha}: {ticker} duplicado")
        evento["pesos"][ticker] = peso
        evento["texto"][ticker] = fila["peso"].strip()
    tolerancia = 1e-5
    procedencia = []
    rebalanceos = []
    ventas = []
    realizados = []
    salidas_sin_registro = []
    no_sesion = []
    anterior = None
    for fecha in sorted(eventos):
        evento = eventos[fecha]
        es_sesion = fecha in conjunto
        if not es_sesion:
            no_sesion.append(fecha.isoformat())
        pesos = evento["pesos"]
        suma = sum(pesos.values())
        invertido = sum(w for t, w in pesos.items() if t != EFECTIVO)
        posiciones = [t for t in pesos if t != EFECTIVO]
        if EFECTIVO not in pesos:
            errores.append(f"{fecha}: sin fila {EFECTIVO}")
        if abs(suma - 1.0) > tolerancia:
            errores.append(f"{fecha}: la cartera suma {suma:.8f}, no 1")
        es_rebalanceo = evento["tipo"] == "rebalanceo"
        es_venta = evento["tipo"].startswith(PREFIJO_VENTA)
        if not es_rebalanceo and not es_venta:
            errores.append(f"{fecha}: tipo de evento desconocido «{evento['tipo']}»")
            continue
        fila_procedencia = {
            "fecha_registrada": fecha.isoformat(),
            "tipo_original": evento["tipo"],
            "posiciones": len(posiciones),
            "suma_motor": round(suma, 8),
            "suma_invertida_motor": round(invertido, 8),
            "efectivo_motor": round(pesos.get(EFECTIVO, float("nan")), 8),
        }
        if es_rebalanceo:
            margen = len(posiciones) * 5e-7 + 1e-9
            if abs(invertido - (1 - reserva_motor)) > margen:
                errores.append(
                    f"{fecha}: rebalanceo con {invertido:.8f} invertido; se esperaba {1 - reserva_motor:.4f} ± {margen:.1e} "
                    "(reserva del motor). La convención no se verifica: no se transforma."
                )
            documentada = es_sesion and _es_regla_documentada(fecha, sesiones_mes, tuple(meses_regla_documentada))
            base = "regla_documentada" if documentada else "supuesto_conservador"
            senal = _sesion_anterior(sesiones, fecha) if documentada else _senal_conservadora(sesiones, fecha)
            bloque = {t: pesos[t] / (1 - reserva_motor) for t in posiciones}
            suma_bloque = sum(bloque.values())
            for ticker in sorted(posiciones):
                rebalanceos.append({
                    "ticker": ticker,
                    "fecha_registrada": fecha.isoformat(),
                    "fecha_senal": senal.isoformat(),
                    "base_fecha": base,
                    "peso_motor": evento["texto"][ticker],
                    "peso_bloque_invertido": repr(bloque[ticker]),
                })
            fila_procedencia.update({
                "fecha_senal": senal.isoformat(),
                "base_fecha": base,
                "suma_bloque_invertido": round(suma_bloque, 8),
                "peso_patrimonio_invertido_tras_x070": round(0.70 * suma_bloque, 8),
                "efectivo_resultante_objetivo": round(1 - 0.70 * suma_bloque, 8),
                "nota": "pesos objetivo del motor" + ("" if es_sesion else NOTA_NO_SESION),
            })
        else:
            vendidos = [t.strip().upper() for t in evento["tipo"][len(PREFIJO_VENTA):].split(",") if t.strip()]
            if anterior is None:
                errores.append(f"{fecha}: venta antes del primer rebalanceo")
            else:
                previos = {t for t in anterior if t != EFECTIVO}
                for ticker in vendidos:
                    if ticker not in previos:
                        errores.append(f"{fecha}: se registra la venta de {ticker}, que no estaba en la cartera previa")
                    if ticker in pesos:
                        errores.append(f"{fecha}: {ticker} vendido sigue en la cartera del evento")
                nuevos = set(posiciones) - previos
                if nuevos:
                    errores.append(f"{fecha}: aparecen tickers en una venta: {sorted(nuevos)}")
                for ticker in sorted(previos - set(vendidos) - set(posiciones)):
                    salidas_sin_registro.append({"fecha_registrada": fecha.isoformat(), "ticker": ticker})
            for ticker in vendidos:
                ventas.append({
                    "fecha_registrada": fecha.isoformat(),
                    "fecha_senal": _senal_conservadora(sesiones, fecha).isoformat(),
                    "base_fecha": "supuesto_conservador",
                    "ticker_vendido": ticker,
                    "tipo_original": evento["tipo"],
                })
            for ticker in sorted(pesos):
                realizados.append({"fecha_registrada": fecha.isoformat(), "tipo_original": evento["tipo"], "ticker": ticker,
                                   "peso_motor": evento["texto"][ticker]})
            fila_procedencia.update({
                "fecha_senal": _senal_conservadora(sesiones, fecha).isoformat(),
                "base_fecha": "supuesto_conservador",
                "suma_bloque_invertido": "",
                "peso_patrimonio_invertido_tras_x070": "",
                "efectivo_resultante_objetivo": "",
                "nota": "pesos realizados tras la deriva (no objetivos); solo se vende lo registrado" + ("" if es_sesion else NOTA_NO_SESION),
            })
        procedencia.append(fila_procedencia)
        anterior = pesos
    if errores:
        mensaje = "Historial del motor inválido:\n  - " + "\n  - ".join(errores[:50])
        raise ErrorHistorial(mensaje)
    documentados = set()
    if archivo_eventos_corporativos is not None:
        lineas = [linea for linea in pathlib.Path(archivo_eventos_corporativos).read_text(encoding="utf-8").splitlines()
                  if linea.strip() and not linea.startswith("#")]
        documentados = {f["ticker"].strip().upper() for f in csv.DictReader(lineas)}
    for salida in salidas_sin_registro:
        salida["evento_corporativo_documentado"] = salida["ticker"] in documentados
    sha = _sha256(origen)
    identicas = [{"ruta": str(c), "sha256": _sha256(c), "identica": _sha256(c) == sha} for c in copias]
    cabecera = [
        f"Estrategia (nombre exacto): {estrategia}",
        f"Origen: {origen.resolve()} (SHA-256 {sha}); archivo original intacto.",
        *[f"Copia comparada: {c['ruta']} (SHA-256 {c['sha256']}; {'idéntica' if c['identica'] else 'DISTINTA'}); no se usa." for c in identicas],
        "Generado por pensionadas.eventos_motor.importar_historial_eventos (pensionadas importar-eventos).",
        f"peso_motor = valor original; peso_bloque_invertido = peso_motor / (1 - {reserva_motor}) (reserva del motor); "
        "el escalamiento x 0.70 se aplica una sola vez al cargar.",
        f"base_fecha regla_documentada: {BASES_FECHA['regla_documentada']}. Fuente: {nota_regla}",
        f"base_fecha supuesto_conservador: {BASES_FECHA['supuesto_conservador']}.",
    ]
    _escribir(destinos["rebalanceos"], cabecera, rebalanceos)
    _escribir(destinos["ventas"], cabecera, ventas)
    _escribir(destinos["pesos_realizados_motor"], cabecera + ["Pesos REALIZADOS de los eventos de venta: solo para verificar."], realizados)
    _escribir(destinos["procedencia"], cabecera, procedencia)
    fotografia_resumen = None
    if fotografia is not None:
        with open(fotografia, encoding="utf-8-sig", newline="") as archivo:
            propias = [f for f in csv.DictReader(archivo) if f["estrategia"] == estrategia]
        filas_foto = [{"fecha": f["fecha"], "ticker": f["ticker"].strip().upper(), "peso_motor": f["peso"].strip()} for f in propias]
        _escribir(destinos["fotografia_final"], [
            f"Fotografía de la estrategia {estrategia}: {pathlib.Path(fotografia).resolve()} (SHA-256 {_sha256(fotografia)}).",
            "Pesos a mercado del motor (incluye EFECTIVO); comprobación independiente, no objetivo.",
        ], filas_foto)
        fotografia_resumen = {"filas": len(filas_foto), "suma": round(sum(float(f["peso_motor"]) for f in filas_foto), 8),
                              "fecha": sorted({f["fecha"] for f in filas_foto})}
    rebalanceos_fechas = sorted({r["fecha_registrada"] for r in rebalanceos})

    return {
        "estrategia": estrategia,
        "origen": str(origen.resolve()),
        "sha256": sha,
        "copias": identicas,
        "rebalanceos": len(rebalanceos_fechas),
        "primer_rebalanceo": rebalanceos_fechas[0] if rebalanceos_fechas else None,
        "ultimo_rebalanceo": rebalanceos_fechas[-1] if rebalanceos_fechas else None,
        "rebalanceos_regla_documentada": len({r["fecha_registrada"] for r in rebalanceos if r["base_fecha"] == "regla_documentada"}),
        "eventos_venta": len({v["fecha_registrada"] for v in ventas}),
        "ventas": len(ventas),
        "salidas_sin_venta_registrada": salidas_sin_registro,
        "fechas_registradas_no_sesion": no_sesion,
        "tickers": len({r["ticker"] for r in rebalanceos}),
        "fotografia": fotografia_resumen,
        "archivos": {k: str(v) for k, v in destinos.items() if v.exists()},
    }


def _escribir(ruta: pathlib.Path, cabecera: list, filas: list) -> None:
    """CSV nuevo con comentarios `#` de procedencia."""
    with open(ruta, "x", encoding="utf-8", newline="") as archivo:
        for linea in cabecera:
            archivo.write(f"# {linea}\n")
        if not filas:
            return
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)


def _filas(ruta: pathlib.Path) -> list:
    """Filas de un CSV con comentarios `#`."""
    with open(ruta, encoding="utf-8-sig", newline="") as archivo:
        lineas = [linea for linea in archivo if not linea.startswith("#")]

    return list(csv.DictReader(lineas))


def cargar_historial_eventos(
    ruta: pathlib.Path,
    ruta_ventas: pathlib.Path | None,
    escala: float,
    tolerancia: float,
    sesiones: list,
    retraso: int,
) -> HistorialEventos:
    """
    Carga las entradas normalizadas: exige `fecha_senal` y `base_fecha` en cada fila (sin «sesión anterior» por omisión).

    `peso_bloque_invertido` debe sumar 1 por rebalanceo (± `tolerancia`); se multiplica por `escala` (0.70) una sola
    vez. La fecha de ejecución es la sesión `retraso` posiciones después de la señal en el calendario.
    """
    ruta = pathlib.Path(ruta)
    filas = _filas(ruta)
    requeridas = {"ticker", "fecha_registrada", "fecha_senal", "base_fecha", "peso_bloque_invertido"}
    faltan = requeridas - set(filas[0] if filas else {})
    if faltan:
        mensaje = f"{ruta.name}: faltan columnas {sorted(faltan)}; la convención de fechas debe ser explícita en cada fila"
        raise ErrorHistorial(mensaje)
    sesiones = sorted(sesiones)
    posicion = {s: i for i, s in enumerate(sesiones)}

    def ejecucion(senal: datetime.date, contexto: str) -> datetime.date:
        """Sesión de ejecución a `retraso` sesiones de la señal."""
        if senal not in posicion or posicion[senal] + retraso >= len(sesiones):
            mensaje = f"{contexto}: fecha de señal {senal} fuera del calendario o sin sesión de ejecución posterior"
            raise ErrorHistorial(mensaje)
        return sesiones[posicion[senal] + retraso]

    errores = []
    pesos = {}
    senales = {}
    bases = {}
    registradas = {}
    for fila in filas:
        if fila["base_fecha"] not in BASES_FECHA:
            errores.append(f"{fila['fecha_registrada']} {fila['ticker']}: base_fecha desconocida «{fila['base_fecha']}»")
            continue
        senal = datetime.date.fromisoformat(fila["fecha_senal"])
        fecha = ejecucion(senal, f"{ruta.name} {fila['fecha_registrada']}")
        peso = float(fila["peso_bloque_invertido"])
        if not math.isfinite(peso) or peso <= 0:
            errores.append(f"{fecha} {fila['ticker']}: peso no positivo")
        ticker = fila["ticker"].strip().upper()
        if ticker in pesos.setdefault(fecha, {}):
            errores.append(f"{fecha}: {ticker} duplicado")
        pesos[fecha][ticker] = peso
        if senales.setdefault(fecha, senal) != senal:
            errores.append(f"{fecha}: dos fechas de señal para la misma ejecución")
        bases[fecha] = fila["base_fecha"]
        registradas[fecha] = datetime.date.fromisoformat(fila["fecha_registrada"])
    for fecha, cartera in pesos.items():
        suma = sum(cartera.values())
        if abs(suma - 1.0) > tolerancia:
            errores.append(f"{fecha}: peso_bloque_invertido suma {suma:.10f}, no 1")
    ventas = []
    if ruta_ventas is not None:
        for fila in _filas(pathlib.Path(ruta_ventas)):
            if fila.get("base_fecha") not in BASES_FECHA or not fila.get("fecha_senal"):
                errores.append(f"venta {fila.get('fecha_registrada')}: fecha_senal y base_fecha explícitas obligatorias")
                continue
            senal = datetime.date.fromisoformat(fila["fecha_senal"])
            ventas.append({
                "ticker": fila["ticker_vendido"].strip().upper(),
                "fecha_registrada": datetime.date.fromisoformat(fila["fecha_registrada"]),
                "fecha_senal": senal,
                "fecha_ejecucion": ejecucion(senal, f"venta {fila['fecha_registrada']}"),
                "base_fecha": fila["base_fecha"],
                "tipo_original": fila["tipo_original"],
            })
    if errores:
        mensaje = "Entradas normalizadas inválidas:\n  - " + "\n  - ".join(errores[:50])
        raise ErrorHistorial(mensaje)
    escalados = {f: {t: w * escala for t, w in c.items()} for f, c in pesos.items()}
    fechas = tuple(sorted(escalados))

    return HistorialEventos(
        archivo=ruta,
        archivo_ventas=pathlib.Path(ruta_ventas) if ruta_ventas is not None else None,
        escala=escala,
        fechas=fechas,
        pesos_por_fecha=escalados,
        tickers=tuple(sorted({t for c in escalados.values() for t in c})),
        senal_por_fecha=senales,
        base_por_fecha=bases,
        registrada_por_fecha=registradas,
        ventas=tuple(sorted(ventas, key=lambda v: (v["fecha_registrada"], v["ticker"]))),
    )
