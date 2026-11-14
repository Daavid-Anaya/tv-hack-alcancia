"""Carga y validación de la configuración de una corrida (YAML)."""

from __future__ import annotations

import dataclasses
import datetime
import hashlib
import json
import pathlib

import yaml

from pensionadas import productos

__all__ = [
    "Configuracion",
    "ErrorConfiguracion",
    "cargar_configuracion",
]

# Derivados del registro único src/pensionadas/productos.yaml (se conservan los nombres por compatibilidad).
PRODUCTOS = productos.nombres()
PRODUCTOS_CON_GESTION_ACTIVA = productos.con_gestion_activa()
SUMA_INVERTIDA_MANDATO = 0.70
# Convención de fechas de un historial de pesos (modo historica); debe declararse siempre.
CONVENCIONES_FECHAS = {
    "fecha_senal_explicita": "Cada fila trae fecha_senal y base_fecha; ejecución a retraso_sesiones de la señal.",
    "sesion_anterior_historica": (
        "Solo configuraciones históricas identificadas (TAVAN Experiment_1, KHATAR): la fecha del archivo es la de "
        "ejecución y la señal es la sesión anterior."
    ),
}
EFECTIVO_MANDATO = 0.30


class ErrorConfiguracion(ValueError):
    """Configuración inválida: la corrida no debe iniciar."""


@dataclasses.dataclass(frozen=True)
class Costos:
    """Modelo de costos por operación, en USD y puntos básicos."""

    comision_confirmada: bool
    comision_minima_usd: float
    comision_por_accion_usd: float
    spread_bps_por_lado: float


@dataclasses.dataclass(frozen=True)
class Ejecucion:
    """Reglas de ejecución simulada."""

    deslistado: str
    fracciones: bool
    max_sesiones_sin_cotizacion: int
    participacion_maxima: float | None
    retraso_sesiones: int
    tolerancia_peso: float
    ventana_volumen_sesiones: int


@dataclasses.dataclass(frozen=True)
class Configuracion:
    """Configuración efectiva y validada de una corrida."""

    archivo_cartera: pathlib.Path
    modo_cartera: str
    convencion_pesos: str
    archivo_eventos: pathlib.Path | None
    archivo_experimentos: pathlib.Path | None
    base_dias_efectivo: int
    benchmark: str
    benchmark_opcional: str | None
    capital_inicial_usd: float
    costos: Costos
    datos: dict
    efectivo_objetivo: float
    ejecucion: Ejecucion
    es_ejemplo: bool
    fin: datetime.date
    inicio: datetime.date
    nombre_corrida: str
    particion: dict
    peso_maximo_activo: float
    producto: str
    raiz: pathlib.Path
    regimenes: dict
    remuneracion_efectivo: str
    serie_control: str
    serie_efectivo: str
    suma_objetivo: float
    tolerancia_suma: float
    texto_original: str
    convencion_fechas: str = "no_aplica"
    archivo_ventas: pathlib.Path | None = None
    archivo_pesos_realizados: pathlib.Path | None = None
    archivo_fotografia: pathlib.Path | None = None
    comision_referencia_usd: float | None = None

    @property
    def nombre_producto(self) -> str:
        """Nombre canónico del producto."""
        return PRODUCTOS[self.producto]

    @property
    def gestion_activa_permitida(self) -> bool:
        """Solo productos con reglas activas aprobadas pueden habilitar la capa activa."""
        return self.producto in PRODUCTOS_CON_GESTION_ACTIVA

    def huella(self) -> str:
        """Devuelve un hash estable del contenido de la configuración."""
        return hashlib.sha256(self.texto_original.encode("utf-8")).hexdigest()

    def como_dict(self) -> dict:
        """Devuelve la configuración efectiva serializable."""
        crudo = dataclasses.asdict(self)
        return json.loads(json.dumps(crudo, default=str))


def _fecha(valor: object, campo: str) -> datetime.date:
    """Convierte un valor YAML en fecha o falla con un mensaje claro."""
    if isinstance(valor, datetime.date):
        return valor
    try:
        return datetime.date.fromisoformat(str(valor))
    except ValueError as error:
        mensaje = f"{campo}: fecha inválida '{valor}' (use AAAA-MM-DD)"
        raise ErrorConfiguracion(mensaje) from error


def _requerir(diccionario: dict, clave: str, contexto: str) -> object:
    """Obtiene una clave obligatoria."""
    if clave not in diccionario:
        mensaje = f"Falta el campo obligatorio '{contexto}.{clave}'"
        raise ErrorConfiguracion(mensaje)
    return diccionario[clave]


def _no_negativo(valor: object, campo: str) -> float:
    """Valida un número finito no negativo."""
    try:
        numero = float(valor)
    except (TypeError, ValueError) as error:
        mensaje = f"{campo}: se esperaba un número, se recibió '{valor}'"
        raise ErrorConfiguracion(mensaje) from error
    if not numero >= 0 or numero == float("inf"):
        mensaje = f"{campo}: debe ser finito y no negativo, se recibió {valor}"
        raise ErrorConfiguracion(mensaje)
    return numero


def cargar_configuracion(ruta: str | pathlib.Path) -> Configuracion:
    """Lee el YAML, valida cada campo y devuelve la configuración efectiva."""
    ruta = pathlib.Path(ruta).resolve()
    if not ruta.exists():
        mensaje = f"No existe el archivo de configuración: {ruta}"
        raise ErrorConfiguracion(mensaje)
    texto = ruta.read_text(encoding="utf-8")
    try:
        crudo = yaml.safe_load(texto) or {}
    except yaml.YAMLError as error:
        mensaje = f"{ruta.name}: YAML inválido ({error})"
        raise ErrorConfiguracion(mensaje) from error
    raiz = _raiz_proyecto(ruta)

    producto = str(_requerir(crudo, "producto", "")).strip().lower()
    if producto not in PRODUCTOS:
        mensaje = f"Producto desconocido '{producto}'. Admitidos: {sorted(PRODUCTOS)}"
        raise ErrorConfiguracion(mensaje)

    moneda = str(_requerir(crudo, "moneda", "")).strip().upper()
    if moneda != "USD":
        mensaje = f"Moneda '{moneda}' rechazada: todas las estrategias operan exclusivamente en USD."
        raise ErrorConfiguracion(mensaje)

    capital = _no_negativo(_requerir(crudo, "capital_inicial_usd", ""), "capital_inicial_usd")
    if capital <= 0:
        raise ErrorConfiguracion("capital_inicial_usd debe ser positivo")

    cartera = _requerir(crudo, "cartera", "")
    suma_objetivo = _no_negativo(_requerir(cartera, "suma_objetivo", "cartera"), "cartera.suma_objetivo")
    tolerancia_suma = _no_negativo(cartera.get("tolerancia_suma", 1e-6), "cartera.tolerancia_suma")
    peso_maximo = _no_negativo(cartera.get("peso_maximo_activo", suma_objetivo), "cartera.peso_maximo_activo")

    efectivo = _requerir(crudo, "efectivo", "")
    efectivo_objetivo = _no_negativo(_requerir(efectivo, "objetivo", "efectivo"), "efectivo.objetivo")
    if abs(efectivo_objetivo + suma_objetivo - 1.0) > 1e-9:
        mensaje = (
            f"efectivo.objetivo ({efectivo_objetivo}) + cartera.suma_objetivo ({suma_objetivo}) "
            "debe ser 1. No se normaliza automáticamente."
        )
        raise ErrorConfiguracion(mensaje)
    if abs(suma_objetivo - SUMA_INVERTIDA_MANDATO) > 1e-12 or abs(efectivo_objetivo - EFECTIVO_MANDATO) > 1e-12:
        mensaje = (
            f"El mandato fija {SUMA_INVERTIDA_MANDATO:.0%} invertido y {EFECTIVO_MANDATO:.0%} de efectivo para "
            f"todos los productos; se recibió {suma_objetivo} / {efectivo_objetivo}."
        )
        raise ErrorConfiguracion(mensaje)
    remuneracion = str(efectivo.get("remuneracion", "dff")).lower()
    if remuneracion not in {"dff", "cero"}:
        raise ErrorConfiguracion("efectivo.remuneracion debe ser 'dff' o 'cero'")
    base_dias = int(efectivo.get("base_dias", 360))
    if base_dias not in {360, 365}:
        raise ErrorConfiguracion("efectivo.base_dias debe ser 360 o 365")

    fechas = _requerir(crudo, "fechas", "")
    inicio = _fecha(_requerir(fechas, "inicio", "fechas"), "fechas.inicio")
    fin = _fecha(_requerir(fechas, "fin", "fechas"), "fechas.fin")
    if fin <= inicio:
        raise ErrorConfiguracion("fechas.fin debe ser posterior a fechas.inicio")

    particion = {}
    anterior_fin = None
    gestion_habilitada = bool((crudo.get("gestion_activa", {}) or {}).get("habilitada", False))
    bloques_particion = ("calibracion", "validacion", "prueba")
    if not crudo.get("particion") and not gestion_habilitada:
        bloques_particion = ()
    for bloque in bloques_particion:
        par = _requerir(crudo.get("particion", {}), bloque, "particion")
        desde = _fecha(par[0], f"particion.{bloque}[0]")
        hasta = _fecha(par[1], f"particion.{bloque}[1]")
        if hasta <= desde:
            raise ErrorConfiguracion(f"particion.{bloque}: fin anterior al inicio")
        if anterior_fin is not None and desde <= anterior_fin:
            raise ErrorConfiguracion(f"particion.{bloque}: se solapa con el bloque anterior")
        if desde < inicio or hasta > fin:
            raise ErrorConfiguracion(f"particion.{bloque}: fuera de fechas.inicio/fin")
        particion[bloque] = (desde, hasta)
        anterior_fin = hasta

    ejecucion_crudo = crudo.get("ejecucion", {})
    retraso = int(ejecucion_crudo.get("retraso_sesiones", 1))
    if retraso < 1:
        raise ErrorConfiguracion(
            "ejecucion.retraso_sesiones debe ser >= 1: una señal al cierre no se ejecuta en ese cierre"
        )
    deslistado = str(ejecucion_crudo.get("deslistado", "bloquear"))
    if deslistado != "bloquear":
        raise ErrorConfiguracion(
            "ejecucion.deslistado: solo 'bloquear' está definido; no hay tratamiento aprobado de deslistados"
        )
    if "antiguedad_maxima_sesiones" in ejecucion_crudo:
        raise ErrorConfiguracion(
            "ejecucion.antiguedad_maxima_sesiones fue reemplazado por max_sesiones_sin_cotizacion (detiene la corrida)"
        )
    max_sin_cotizacion = int(ejecucion_crudo.get("max_sesiones_sin_cotizacion", 5))
    if max_sin_cotizacion < 0:
        raise ErrorConfiguracion("ejecucion.max_sesiones_sin_cotizacion debe ser >= 0")
    participacion = ejecucion_crudo.get("participacion_maxima", 0.05)
    if participacion is not None:
        participacion = _no_negativo(participacion, "ejecucion.participacion_maxima")
        if not 0 < participacion <= 1:
            raise ErrorConfiguracion("ejecucion.participacion_maxima debe estar en (0, 1] o ser null")
    ventana_volumen = int(ejecucion_crudo.get("ventana_volumen_sesiones", 20))
    if ventana_volumen < 1:
        raise ErrorConfiguracion("ejecucion.ventana_volumen_sesiones debe ser >= 1")
    ejecucion = Ejecucion(
        deslistado=deslistado,
        fracciones=bool(ejecucion_crudo.get("fracciones", False)),
        max_sesiones_sin_cotizacion=max_sin_cotizacion,
        participacion_maxima=participacion,
        retraso_sesiones=retraso,
        tolerancia_peso=_no_negativo(ejecucion_crudo.get("tolerancia_peso", 0.001), "ejecucion.tolerancia_peso"),
        ventana_volumen_sesiones=ventana_volumen,
    )

    costos_crudo = crudo.get("costos", {})
    costos = Costos(
        comision_confirmada=bool(costos_crudo.get("comision_confirmada", False)),
        comision_minima_usd=_no_negativo(costos_crudo.get("comision_minima_usd", 0), "costos.comision_minima_usd"),
        comision_por_accion_usd=_no_negativo(
            costos_crudo.get("comision_por_accion_usd", 0), "costos.comision_por_accion_usd"
        ),
        spread_bps_por_lado=_no_negativo(costos_crudo.get("spread_bps_por_lado", 5), "costos.spread_bps_por_lado"),
    )

    datos = dict(_requerir(crudo, "datos", ""))
    for clave in ("directorio_series", "lista_us_equity", "registro_etf"):
        ruta_dato = (raiz / str(_requerir(datos, clave, "datos"))).resolve()
        if not ruta_dato.exists():
            mensaje = f"datos.{clave}: no existe {ruta_dato}"
            raise ErrorConfiguracion(mensaje)
        datos[clave] = ruta_dato
    # Entradas con rol explícito (no se deducen de un glob ni de un ticker): calendario, tasa y benchmark.
    # Predeterminados con rutas absolutas derivadas de la carpeta de datos configurada (no del usuario ni de la
    # raíz del repositorio): la carpeta `referencias/` es la madre de `directorio_series`.
    series = pathlib.Path(datos["directorio_series"])
    predeterminados = {
        "archivo_benchmark": str(series.parent / "Copia de KN_US_Equity_Core" / "KN_US_Equity_Core_Returns_Daily.csv"),
        "archivo_efectivo": str(series / "DFF.parquet"),
        "calendario": "config/calendario_sesiones.csv",
    }
    for clave, valor in predeterminados.items():
        crudo_valor = datos.get(clave)
        if crudo_valor is None or str(crudo_valor).upper() in {"SPY", ""}:
            crudo_valor = valor
        ruta_dato = (raiz / str(crudo_valor)).resolve()
        if not ruta_dato.is_file():
            mensaje = f"datos.{clave}: no existe {ruta_dato}"
            raise ErrorConfiguracion(mensaje)
        datos[clave] = ruta_dato
    for clave in ("archivo_escisiones", "catalogo", "archivo_discrepancias_revisadas", "archivo_eventos_confirmados", "archivo_dividendos_oficiales"):
        if datos.get(clave):
            ruta_dato = (raiz / str(datos[clave])).resolve()
            if not ruta_dato.is_file():
                mensaje = f"datos.{clave}: no existe {ruta_dato}"
                raise ErrorConfiguracion(mensaje)
            datos[clave] = ruta_dato
    metricas_crudo = crudo.get("metricas", {}) or {}
    for clave in ("tasa_referencia", "objetivo_sortino"):
        valor = str(metricas_crudo.get(clave, "dff")).lower()
        if valor != "dff":
            mensaje = f"metricas.{clave}: solo 'dff' está definido (la remuneración del efectivo es un concepto aparte)"
            raise ErrorConfiguracion(mensaje)

    modo = str(cartera.get("modo", "estatica"))
    if modo not in {"estatica", "historica"}:
        raise ErrorConfiguracion("cartera.modo debe ser 'estatica' o 'historica'")
    convencion = "suma_1_sin_efectivo"
    if modo == "historica":
        from pensionadas.cartera import CONVENCIONES_PESOS

        convencion = str(cartera.get("convencion_origen", ""))
        if convencion not in CONVENCIONES_PESOS:
            raise ErrorConfiguracion(
                f"cartera.convencion_origen debe declararse ({', '.join(CONVENCIONES_PESOS)}) para escalar los pesos "
                "históricos por cartera.suma_objetivo; con otra convención consulte antes de transformar."
            )
    archivo_cartera = (raiz / str(_requerir(cartera, "archivo", "cartera"))).resolve()
    convencion_fechas = "no_aplica"
    archivos_verificacion = {}
    if modo == "historica":
        convencion_fechas = str(cartera.get("convencion_fechas", ""))
        if convencion_fechas not in CONVENCIONES_FECHAS:
            mensaje = (
                f"cartera.convencion_fechas debe declararse ({', '.join(CONVENCIONES_FECHAS)}): la fecha de señal de cada "
                "evento no se supone por omisión. 'sesion_anterior_historica' solo para configuraciones históricas identificadas."
            )
            raise ErrorConfiguracion(mensaje)
        for clave in ("archivo_ventas", "archivo_pesos_realizados", "archivo_fotografia"):
            if cartera.get(clave):
                ruta_archivo = (raiz / str(cartera[clave])).resolve()
                if not ruta_archivo.is_file():
                    raise ErrorConfiguracion(f"cartera.{clave}: no existe {ruta_archivo}")
                archivos_verificacion[clave] = ruta_archivo
        if archivos_verificacion.get("archivo_ventas") and convencion_fechas != "fecha_senal_explicita":
            raise ErrorConfiguracion("cartera.archivo_ventas requiere convencion_fechas: fecha_senal_explicita")
    referencia_comision = costos_crudo.get("comision_referencia_usd")
    if referencia_comision is not None:
        referencia_comision = _no_negativo(referencia_comision, "costos.comision_referencia_usd")
    archivo_eventos = None
    if cartera.get("archivo_eventos"):
        archivo_eventos = (raiz / str(cartera["archivo_eventos"])).resolve()
        if not archivo_eventos.exists():
            raise ErrorConfiguracion(f"No existe el archivo de eventos corporativos: {archivo_eventos}")
    gestion = crudo.get("gestion_activa", {}) or {}
    archivo_experimentos = None
    if gestion.get("habilitada", False):
        if producto not in PRODUCTOS_CON_GESTION_ACTIVA:
            mensaje = (
                f"{PRODUCTOS[producto]}: gestión activa deshabilitada; no hay reglas activas aprobadas para este "
                "producto. Use gestion_activa.habilitada: false (solo pasivos y benchmarks)."
            )
            raise ErrorConfiguracion(mensaje)
        archivo_experimentos = (raiz / str(_requerir(gestion, "archivo_experimentos", "gestion_activa"))).resolve()
        if not archivo_experimentos.exists():
            raise ErrorConfiguracion(f"No existe {archivo_experimentos}")

    benchmark = crudo.get("benchmark", {}) or {}
    principal = str(benchmark.get("principal", "KN_US_Equity_Core"))
    if principal != "KN_US_Equity_Core":
        mensaje = (
            f"benchmark.principal '{principal}': la ruta con código del reto usa KN US Equity Core; "
            "SPY solo puede declararse como benchmark.opcional"
        )
        raise ErrorConfiguracion(mensaje)
    opcional = benchmark.get("opcional")
    return Configuracion(
        archivo_cartera=archivo_cartera,
        modo_cartera=modo,
        convencion_pesos=convencion,
        archivo_eventos=archivo_eventos,
        archivo_experimentos=archivo_experimentos,
        base_dias_efectivo=base_dias,
        benchmark=principal,
        benchmark_opcional=str(opcional) if opcional else None,
        capital_inicial_usd=capital,
        costos=costos,
        datos=datos,
        efectivo_objetivo=efectivo_objetivo,
        ejecucion=ejecucion,
        es_ejemplo=bool(crudo.get("es_ejemplo", False)),
        fin=fin,
        inicio=inicio,
        nombre_corrida=str(crudo.get("nombre_corrida", "corrida")),
        particion=particion,
        peso_maximo_activo=peso_maximo,
        producto=producto,
        raiz=raiz,
        regimenes=dict(crudo.get("regimenes", {}) or {}),
        remuneracion_efectivo=remuneracion,
        serie_control=str(benchmark.get("control", "KN_US_Equity_Core")),
        serie_efectivo=str(datos.get("serie_efectivo", "DFF")),
        suma_objetivo=suma_objetivo,
        tolerancia_suma=tolerancia_suma,
        texto_original=texto,
        convencion_fechas=convencion_fechas,
        archivo_ventas=archivos_verificacion.get("archivo_ventas"),
        archivo_pesos_realizados=archivos_verificacion.get("archivo_pesos_realizados"),
        archivo_fotografia=archivos_verificacion.get("archivo_fotografia"),
        comision_referencia_usd=referencia_comision,
    )


def _raiz_proyecto(ruta: pathlib.Path) -> pathlib.Path:
    """Busca hacia arriba la carpeta con pyproject.toml; si no hay, usa la del YAML."""
    for carpeta in [ruta.parent, *ruta.parents]:
        if (carpeta / "pyproject.toml").exists():
            return carpeta
    return ruta.parent
