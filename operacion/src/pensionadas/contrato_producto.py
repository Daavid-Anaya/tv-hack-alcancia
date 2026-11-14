"""Contrato común de producto v2 (`producto.json`), construido SOLO desde artefactos guardados de una corrida.

El mismo constructor sirve para corridas nuevas (lo llama `reporte.escribir` sobre su propia carpeta) y para
migrar corridas guardadas con el contrato v1 (`resultados.json` 1.0.0) sin volver a simular:

- Detalle por instrumento: `detalle_instrumentos.json` si existe; en corridas v1, se extrae del bloque JSON que el
  propio backend incrustó en `reporte.html` (`<script type='application/json' id='datos-detalle'>`).
- Estados de cumplimiento: «fuera de alcance» (v1) → «no aplica» con `responsabilidad_externa: true`.
- Rebalanceos usados: fechas de `cartera_usada.csv` dentro del bloque «completo».

Estados de producto (independientes del signo del rendimiento):
sin_motor · motor_no_ejecutado · corrida_bloqueada · completada_con_advertencias · completada.
Cada `null` lleva su motivo en `motivos_nulos` (ruta JSON → texto). Nunca se usa cero ni una cifra de ejemplo.
"""

from __future__ import annotations

import csv
import json
import pathlib

import yaml

from pensionadas import contratos, productos
from pensionadas.benchmarks import NOMBRE_KN

__all__ = [
    "SCHEMA_VERSION_PRODUCTO",
    "ESTADOS_PRODUCTO",
    "detalle_desde_corrida",
    "escribir",
    "producto_desde_corrida",
    "producto_configurado",
    "producto_sin_corrida",
]

SCHEMA_VERSION_PRODUCTO = "2.0.0"
ESTADOS_PRODUCTO = {
    "sin_motor": "sin motor",
    "motor_no_ejecutado": "configurado",
    "corrida_bloqueada": "corrida bloqueada",
    "completada_con_advertencias": "simulado con limitaciones",
    "completada": "simulado",
}
ESTADOS_REQUISITO = ("cumple verificado", "parcial", "no cumple", "no verificado", "no aplica")
ARCHIVOS_RESULTADO = (
    "resultados.json", "producto.json", "detalle_instrumentos.json", "metricas.csv", "alpha_beta.csv", "patrimonio.csv",
    "rendimientos.csv", "pesos.csv", "posiciones.csv", "operaciones.csv", "eventos.csv", "atribucion_por_accion.csv",
    "atribucion_por_accion_activa.csv", "conciliacion_atribucion.csv", "concentracion.csv", "cumplimiento.csv",
    "sensibilidad.csv", "activa_sin_senal.csv", "casos_historicos.csv", "regimenes.csv", "regimenes_estadisticas.csv",
    "regimenes_transiciones.csv", "kn_core_verificacion.json", "kn_core_verificacion_diaria.csv", "validaciones.csv",
    "resumen_estrategia.csv", "configuracion_efectiva.json", "configuracion_original.yaml", "manifiesto_corrida.json",
    "eventos_motor_usados.csv", "ventas_usadas.csv", "contraste_pesos_motor.csv", "contraste_fotografia_final.csv",
    "contraste_fotografia_relativos.csv",
)


NO_DECLARADO = "No declarado en la configuración del producto."

def _csv(ruta: pathlib.Path) -> list:
    """Filas de un CSV (lista vacía si no existe)."""
    if not ruta.exists() or ruta.stat().st_size == 0:
        return []
    with open(ruta, encoding="utf-8", newline="") as archivo:
        lineas = [linea for linea in archivo if not linea.startswith("#")]
    return list(csv.DictReader(lineas))


def detalle_desde_corrida(carpeta: pathlib.Path) -> dict | None:
    """Detalle por instrumento {carteras: {nombre: detalle}} desde el archivo v2 o desde el HTML v1 de la corrida."""
    carpeta = pathlib.Path(carpeta)
    archivo = carpeta / "detalle_instrumentos.json"
    if archivo.exists():
        return json.loads(archivo.read_text(encoding="utf-8"))
    html = carpeta / "reporte.html"
    if not html.exists():
        return None
    texto = html.read_text(encoding="utf-8")
    marca = "<script type='application/json' id='datos-detalle'>"
    inicio = texto.find(marca)
    if inicio < 0:
        return None
    fin = texto.index("</script>", inicio)
    crudo = json.loads(texto[inicio + len(marca): fin].replace("<\\/", "</"))
    return crudo if "carteras" in crudo else {"carteras": {"Control sin gestión táctica": crudo}}


def _cartera_tipo(nombre: str) -> str:
    """Tipo de cartera según su nombre canónico."""
    if nombre.startswith("Gestión activa EXPERIMENTAL") or nombre.startswith("Activa seleccionada"):
        return "activa_experimental"
    if nombre.startswith("Control"):
        return "control"
    for producto in productos.ids():
        cartera = productos.configuracion_producto(producto).get("cartera") or {}
        if nombre == cartera.get("nombre"):
            return cartera.get("tipo", "control")
    return "pasiva"


def _matriz_v2(filas: list) -> list:
    """Cumplimiento v1 → v2: «fuera de alcance» pasa a «no aplica» con responsabilidad externa."""
    salida = []
    for fila in filas:
        estado = "no aplica" if fila["estado"] == "fuera de alcance" else fila["estado"]
        salida.append({**fila, "estado": estado, "responsabilidad_externa": fila["id"] == "R13"})
    return salida


def _reglas(tipo: str, experimento: dict | None) -> str:
    """Regla aplicada por tipo de cartera (texto para el usuario)."""
    if tipo == "control":
        return ("Pesos externos del motor en cada rebalanceo × 0.70; 30% de efectivo objetivo; deriva entre fechas; "
                "sin gestión táctica ni ventas por el límite de 20%.")
    if tipo == "activa_experimental":
        candidato = (experimento or {}).get("candidato") or {}
        parametros = candidato.get("parametros", {})
        return (f"Sobre los pesos externos: EMA({parametros.get('rapida')}) > EMA({parametros.get('lenta')}) mantiene o recompra al peso "
                "externo; si no, efectivo; sin señal válida, efectivo. EXPERIMENTAL: solo simulación.")
    return "Cartera pasiva."


def producto_desde_corrida(carpeta: pathlib.Path) -> dict:
    """Contrato v2 de un producto a partir de la carpeta de una corrida (v1 o v2), sin simular."""
    carpeta = pathlib.Path(carpeta)
    motivos = {}
    if (carpeta / "BLOQUEADA.md").exists():
        paquete = producto_sin_corrida(_producto_de_carpeta(carpeta))
        paquete.update({
            "estado": "corrida_bloqueada",
            "estado_etiqueta": ESTADOS_PRODUCTO["corrida_bloqueada"],
            "estado_motivo": (carpeta / "BLOQUEADA.md").read_text(encoding="utf-8").splitlines()[2][:400],
            "corrida": {"run_id": carpeta.name},
        })
        return paquete
    v1 = json.loads((carpeta / "resultados.json").read_text(encoding="utf-8"))
    product_id = v1["producto"]["id"]
    registro = productos.ficha(product_id, carpeta)
    advertencias = v1.get("advertencias", [])
    estado = "completada_con_advertencias" if advertencias else "completada"
    completo = v1["bloques"].get("completo") or [v1["curvas"]["fechas"][0], v1["curvas"]["fechas"][-1]]
    pesos_archivo = _csv(carpeta / "cartera_usada.csv")
    fechas_archivo = sorted({f["fecha_rebalanceo"] for f in pesos_archivo if "fecha_rebalanceo" in f})
    if (carpeta / "eventos_motor_usados.csv").exists():
        # Historial con eventos: el archivo usado lleva fecha registrada y de señal; la ejecución está en los eventos usados.
        # El archivo incluye los rebalanceos fuera del periodo (en_periodo = False).
        fechas_archivo = sorted({f["fecha_rebalanceo"] for f in _csv(carpeta / "eventos_motor_usados.csv") if f["tipo"] == "rebalanceo"})
    usados = [f for f in fechas_archivo if completo[0] <= f <= completo[1]]
    experimento = v1.get("experimento")
    metricas_completo = {m["serie"]: m for m in v1["metricas"] if m.get("bloque") == "completo"}
    regresion = {f["serie"]: f for f in v1.get("alpha_beta", [])}
    concentracion = {c["cartera"]: c for c in v1.get("concentracion", [])}
    capital = v1["parametros"]["capital_inicial_usd"]
    carteras = []
    for nombre, serie in v1["curvas"]["patrimonio_usd"].items():
        tipo = _cartera_tipo(nombre)
        if tipo == "pasiva" and nombre not in v1["efectivo"]:
            continue
        efectivo = v1["efectivo"].get(nombre, {})
        contribuciones = v1["contribuciones"].get("activa" if tipo == "activa_experimental" else "control")
        carteras.append({
            "id": tipo,
            "nombre": nombre,
            "tipo": tipo,
            "reglas": _reglas(tipo, experimento),
            "capital_inicial_usd": capital,
            "capital_final_usd": serie[-1],
            "metricas": metricas_completo.get(nombre),
            "alpha_beta_kn": regresion.get(nombre),
            "efectivo_cierre": efectivo.get("efectivo_fraccion", [None])[-1],
            "exposicion_cierre": efectivo.get("exposicion", [None])[-1],
            "concentracion": concentracion.get(nombre),
            "contribuciones": contribuciones,
            "operaciones": v1["operaciones"]["conteo_por_cartera"].get(nombre),
            "eventos": v1["eventos"]["conteo_por_cartera"].get(nombre),
        })
    referencias = [
        {"id": "kn" if n == NOMBRE_KN else "kn_efectivo" if n.startswith("KN/efectivo") else "opcional", "nombre": n,
         "tipo": "referencia teórica sin costos", "metricas": metricas_completo.get(n), "alpha_beta_kn": regresion.get(n)}
        for n in v1["curvas"]["patrimonio_usd"] if _cartera_tipo(n) == "pasiva" and n not in v1["efectivo"]
    ]
    kn_verificacion = None
    if (carpeta / "kn_core_verificacion.json").exists():
        kn_verificacion = json.loads((carpeta / "kn_core_verificacion.json").read_text(encoding="utf-8"))
    else:
        motivos["$.evidencia_tecnica.datos.kn_verificacion"] = "La corrida no guardó la verificación de KN."
    definicion = {}
    nombre_experimento = (v1["parametros"] or {}).get("archivo_experimentos")
    raiz = pathlib.Path(__file__).resolve().parents[2]
    if nombre_experimento and (raiz / "config" / nombre_experimento).exists():
        definicion = yaml.safe_load((raiz / "config" / nombre_experimento).read_text(encoding="utf-8"))
    casos = _csv(carpeta / "casos_historicos.csv")
    pendientes = sorted({c["ticker"] for c in casos if c.get("estado") == "pendiente"})
    con_pendiente = {}
    for caso in casos:
        if caso.get("estado") == "pendiente":
            con_pendiente.setdefault(caso["rebalanceo_entrada"], []).append(f"{caso['ticker']}: {caso['tratamiento']}")
    excluidos = [
        {"rebalanceo": fecha, "motivo": "; ".join(con_pendiente[fecha]) if fecha in con_pendiente else
         "Anterior al tramo continuo final sin casos pendientes (regla fija, no elegida por desempeño)."}
        for fecha in fechas_archivo if fecha not in usados
    ]
    sensibilidad = _csv(carpeta / "sensibilidad.csv")
    sin_senal = _csv(carpeta / "activa_sin_senal.csv")
    descargas = [a for a in ARCHIVOS_RESULTADO if (carpeta / a).exists() or a in ("producto.json", "detalle_instrumentos.json")]
    evidencia = {
        "hipotesis": [
            {"componente": "Motor de pesos (control)", **(registro.get("motor") or {}).get("hipotesis", {})},
            None,  # hipótesis de la capa activa: la declara el producto (evidencia.hipotesis_capa_activa)
        ],
        "motor": registro.get("motor"),
        "datos": {
            "version_datos": v1.get("version_datos"),
            "fuentes": NO_DECLARADO,
            "disponibilidad": NO_DECLARADO,
            "sesgos": NO_DECLARADO,
            "kn_verificacion": kn_verificacion,
        },
        "ejecucion": {
            "costos": f"Spread {v1['parametros']['costos']['spread_bps_por_lado']} pb por lado; comisión "
                      f"{v1['parametros']['costos']['comision_por_accion_usd']} USD/acción "
                      f"({'confirmada' if v1['parametros']['costos']['comision_confirmada'] else 'no confirmada'}).",
            "liquidez": f"Participación ≤ {v1['parametros']['ejecucion']['participacion_maxima']} del monto operado medio previo (control no verificado).",
            "efectivo": f"Remuneración {v1['parametros']['remuneracion_efectivo']}; 70/30 en rebalanceos externos (decisión interna).",
            "limites": NO_DECLARADO,
        },
        "particiones": v1["bloques"],
        "periodos_observados": NO_DECLARADO,
        "experimentos": [],
        "sensibilidad": sensibilidad,
        "descomposicion_exposicion": (experimento or {}).get("descomposicion_exposicion"),
        "metodologia_alpha": ("MCO de excesos diarios sobre DFF: (r_p − rf) = a + b (r_KN − rf) + e. Alpha anual = 252·a; "
                              "inferencia HAC Newey-West con floor(4(n/100)^(2/9)) rezagos. TE e IR con rendimientos activos, sin HAC."),
        "eventos": {},
        "conciliacion": {n: (c.get("contribuciones") or {}).get("conciliacion") for n, c in [(c["nombre"], c) for c in carteras]},
        "pruebas": "Pruebas de software con `uv run python -m pytest -q` desde operacion/ (registro en docs/RESULTADOS_VERIFICACION.md). No son validación financiera.",
        "reproducibilidad": f"Corrida determinista; mismos datos (versión {str(v1.get('version_datos'))[:16]}…) y configuración producen las mismas cifras.",
        "lab": NO_DECLARADO,
        "validaciones": v1["validaciones"],
        "casos_pendientes": pendientes,
        "rebalanceos_excluidos": excluidos,
    }
    paquete = {
        "schema_version": SCHEMA_VERSION_PRODUCTO,
        "product_id": product_id,
        "nombre": registro["nombre"],
        "etiqueta": registro["etiqueta"],
        "descripcion": registro["descripcion"],
        "fuente_descripcion": registro["fuente_descripcion"],
        "objetivo": registro.get("objetivo"),
        "estado": estado,
        "estado_etiqueta": ESTADOS_PRODUCTO[estado],
        "estado_motivo": (f"{len(advertencias)} advertencias en las validaciones de la corrida" if advertencias
                          else "Corrida completada sin advertencias"),
        "visualizable": True,
        "motor": registro.get("motor"),
        "configuracion": v1["parametros"],
        "restricciones": {
            "moneda": "USD (regla del reto)",
            "benchmark": "KN US Equity Core (regla del reto, ruta con código)",
            "limite_accion": "20% del patrimonio por acción (regla del reto)",
            "politica_efectivo": "70% invertido / 30% efectivo objetivo en rebalanceos (decisión interna, no regla del reto)",
            "universo": "US Equity y ETF de EE. UU. en USD (decisión interna, más estrecha que el reto)",
        },
        "benchmark": {"id": "KN_US_Equity_Core", "nombre": NOMBRE_KN, "fuente": "KN_US_Equity_Core_Returns_Daily.csv (serie publicada)"},
        "corrida": {
            "run_id": v1["run_id"],
            "periodo": {"inicio": completo[0], "fin": completo[1]},
            "rebalanceos_usados": len(usados),
            "rebalanceos_archivo": len(fechas_archivo),
            "cobertura": (f"{len(usados)} de {len(fechas_archivo)} rebalanceos del motor externo; pendientes: "
                          f"{', '.join(pendientes) or 'ninguno'}"),
            "version_datos": v1.get("version_datos"),
            "version_codigo": v1.get("version_codigo"),
            "schema_origen": v1.get("schema_version"),
            "generado": v1.get("generado"),
        },
        "carteras": carteras,
        "referencias": referencias,
        "series": {
            "fechas": v1["curvas"]["fechas"],
            "patrimonio_usd": v1["curvas"]["patrimonio_usd"],
            "efectivo_fraccion": {n: e["efectivo_fraccion"] for n, e in v1["efectivo"].items()},
        },
        "archivos": {
            "operaciones": "operaciones.csv", "eventos": "eventos.csv", "pesos": "pesos.csv", "posiciones": "posiciones.csv",
            "regimenes": "regimenes.csv", "detalle_instrumentos": "detalle_instrumentos.json",
        },
        "regimenes": v1.get("regimenes"),
        "cumplimiento": _matriz_v2(v1.get("cumplimiento", [])),
        "evidencia_tecnica": evidencia,
        "advertencias": advertencias,
        "limitaciones": ["Limitaciones no declaradas en la configuración del producto."],
        "anexos": {
            "configuracion_original": (carpeta / "configuracion_original.yaml").read_text(encoding="utf-8")
            if (carpeta / "configuracion_original.yaml").exists() else None,
            "manifiesto_sha256": v1["manifiesto"]["sha256"],
            "descargas": descargas,
            "decisiones": "docs/REGISTRO_DECISIONES.md",
            "erratas": "docs/RESULTADOS_VERIFICACION.md",
            "ejemplo_tecnico": productos.cargar().get("ejemplos_tecnicos", {}).get(product_id),
        },
        "activacion": productos.cargar()["activacion"],
        "pendientes": productos.pendientes(product_id),
    }
    contexto = {
        "resultado_anterior": str(definicion.get("resultado_anterior", "")).strip() or None,
        "posiciones_sin_senal": len(sin_senal),
        "rebalanceos_usados": len(usados),
        "rebalanceos_archivo": len(fechas_archivo),
        "pendientes_o_sin": ", ".join(pendientes) or "sin",
        "con_capa_activa": bool(experimento),
    }
    paquete = _aplicar_configuracion_producto(paquete, productos.configuracion_producto(product_id, carpeta), carpeta, contexto)
    if paquete["objetivo"] is None:
        motivos["$.objetivo"] = registro.get("motivo_objetivo")
    motivo_hipotesis = ((registro.get("motor") or {}).get("hipotesis") or {}).get("motivo_fecha")
    if motivo_hipotesis:
        motivos["$.motor.hipotesis.fecha_formulacion"] = motivo_hipotesis
        motivos["$.evidencia_tecnica.hipotesis[0].fecha_formulacion"] = motivo_hipotesis
    for indice, referencia in enumerate(referencias):
        if referencia["id"] == "kn":
            motivos[f"$.referencias[{indice}].alpha_beta_kn"] = "Es el benchmark: alpha 0 y beta 1 por definición; no se estima."
            motivos[f"$.referencias[{indice}].metricas.information_ratio"] = "Tracking error nulo frente a sí mismo: IR no definido."
    for indice, cartera in enumerate(paquete["carteras"]):
        if cartera["tipo"] in ("control", "reproduccion_historica") and not experimento:
            motivos[f"$.carteras[{indice}].contribuciones"] = "Sin registro de contribuciones en la corrida."
    if not experimento:
        motivos["$.evidencia_tecnica.hipotesis[1]"] = "La corrida no tiene capa táctica."
        motivos["$.evidencia_tecnica.experimentos[1]"] = "La corrida no tiene capa táctica."
        motivos["$.evidencia_tecnica.descomposicion_exposicion"] = "La corrida no tiene capa táctica."
    return _con_motivos(paquete, motivos)


def _leer_csv_comentado(ruta: pathlib.Path) -> list:
    """Filas de un CSV de configuración con líneas de comentario `#`."""
    if not ruta.exists():
        return []
    lineas = [linea for linea in ruta.read_text(encoding="utf-8").splitlines() if linea.strip() and not linea.startswith("#")]

    return list(csv.DictReader(lineas))


def _clasificar_eventos(carpeta: pathlib.Path, declarados: list) -> dict:
    """
    Separa los eventos de la corrida: confirmados con documento primario, declarados sin documento e inferidos.

    Solo cuenta como confirmado un evento con estado `confirmado_documento_primario`. Un evento declarado cuya referencia
    no se pudo consultar sigue siendo inferido.
    """
    claves = {(c["ticker"], c["fecha"]): c for c in declarados}
    resumen = {"declarados": [], "confirmados": 0, "inferidos": {"dividendos": 0, "dividendos_usd": 0.0, "splits": 0}}
    for evento in _csv(carpeta / "eventos.csv"):
        declarado = claves.get((evento["ticker"], evento["fecha"]))
        if declarado:
            resumen["declarados"].append({
                "ticker": evento["ticker"], "fecha": evento["fecha"], "tipo": declarado["tipo"],
                "valor_inferido": declarado["valor_inferido"], "valor_oficial": declarado["valor_oficial"],
                "estado": declarado["estado"], "tratamiento": declarado["tratamiento"],
                "abono_en_corrida": evento.get("detalle"), "monto_usd": float(evento["monto_usd"] or 0.0),
            })
        if declarado and declarado["estado"].startswith("confirmado"):
            resumen["confirmados"] += 1
        elif evento["tipo"] == "split":
            resumen["inferidos"]["splits"] += 1
        else:
            resumen["inferidos"]["dividendos"] += 1
            resumen["inferidos"]["dividendos_usd"] += float(evento["monto_usd"] or 0.0)
    resumen["texto"] = (
        f"{resumen['confirmados']} eventos confirmados con documento primario; "
        f"{resumen['inferidos']['dividendos']} abonos INFERIDOS del adjusted_close "
        f"({resumen['inferidos']['dividendos_usd']:,.0f} USD), no verificados como dividendos oficiales; "
        f"{resumen['inferidos']['splits']} splits inferidos de los datos sin documento consultado. Los abonos se acreditan en "
        "la fecha ex, no en la de pago."
    )

    return resumen


def _renombrar(valor: object, previos: list, nombre: str) -> object:
    """Sustituye en textos y claves el nombre con que la corrida guardó la cartera."""
    if isinstance(valor, str):
        for previo in previos:
            valor = valor.replace(previo, nombre)
        return valor
    if isinstance(valor, list):
        return [_renombrar(v, previos, nombre) for v in valor]
    if isinstance(valor, dict):
        return {_renombrar(k, previos, nombre): _renombrar(v, previos, nombre) for k, v in valor.items()}

    return valor


def renombrar_detalle(detalle: dict | None, product_id: str, carpeta: pathlib.Path | None = None) -> dict | None:
    """Aplica al detalle por instrumento el nombre de cartera de la configuración del producto (de la versión de la corrida)."""
    configuracion = productos.configuracion_producto(product_id, carpeta)
    cartera = configuracion.get("cartera") or {}
    if not detalle or not cartera.get("nombres_previos"):
        return detalle
    carteras = {
        (cartera["nombre"] if nombre in cartera["nombres_previos"] else nombre): datos
        for nombre, datos in detalle["carteras"].items()
    }

    return {**detalle, "carteras": carteras}


def _aplicar_configuracion_producto(paquete: dict, configuracion: dict, carpeta: pathlib.Path, contexto: dict) -> dict:
    """
    Textos, nombre de cartera, supuestos, matriz y evidencia declarados para ESTE producto (sin heredar de otros).

    Los marcadores `{clave}` se sustituyen con `contexto` (valores calculados de la corrida). Las entradas con
    `requiere_experimento: true` solo se incluyen si la corrida tiene capa activa (si no, su lugar queda en null, con su
    motivo, como antes).
    """
    raiz = pathlib.Path(__file__).resolve().parents[2]
    configuracion = productos.formatear(configuracion, contexto)
    carpeta_cartera = configuracion.get("cartera") or {}
    previos = list(carpeta_cartera.get("nombres_previos") or [])
    nombre = carpeta_cartera.get("nombre")
    if nombre:
        archivos = {c["nombre"]: c["nombre"] for c in paquete["carteras"]}
        paquete = _renombrar(paquete, previos, nombre)
        renombradas = [original for original in archivos if original in previos]
        for cartera, original in zip(paquete["carteras"], archivos):
            if original in previos:
                cartera["nombre_en_archivos"] = original
            if original in previos or original == nombre:
                cartera.update(
                    tipo=carpeta_cartera.get("tipo", cartera["tipo"]),
                    id=carpeta_cartera.get("tipo", cartera["id"]),
                    reglas=" ".join(str(carpeta_cartera.get("reglas", cartera["reglas"])).split()),
                )
        if renombradas:
            paquete["anexos"]["alias_cartera"] = (
                f"La corrida {paquete['corrida']['run_id']} guardó la cartera como «{previos[0]}» en sus archivos (CSV y "
                f"JSON), que no se reescriben; el contrato y el HTML la muestran como «{nombre}», porque se desconocen las "
                "reglas internas del motor y no es un control sin gestión."
            )
    evidencia = paquete["evidencia_tecnica"]
    declarada = configuracion.get("evidencia") or {}
    for clave in ("datos", "ejecucion"):
        evidencia[clave].update({k: " ".join(str(v).split()) for k, v in (declarada.get(clave) or {}).items()})
    for clave in ("periodos_observados", "lab"):
        if clave in declarada:
            evidencia[clave] = " ".join(str(declarada[clave]).split())
    if declarada.get("hipotesis_capa_activa") and contexto.get("con_capa_activa"):
        evidencia["hipotesis"][1] = dict(declarada["hipotesis_capa_activa"])
    if "experimentos" in declarada:
        evidencia["experimentos"] = [
            ({k: v for k, v in item.items() if k != "requiere_experimento"}
             if contexto.get("con_capa_activa") or not item.get("requiere_experimento") else None)
            for item in declarada["experimentos"]
        ]
    if "eventos" in declarada:
        evidencia["eventos"] = {k: " ".join(str(v).split()) for k, v in declarada["eventos"].items()}
    if configuracion.get("archivo_eventos_confirmados"):
        confirmados = _leer_csv_comentado(raiz / configuracion["archivo_eventos_confirmados"])
        evidencia["eventos_clasificacion"] = _clasificar_eventos(carpeta, confirmados)
        evidencia["eventos"]["clasificacion"] = evidencia["eventos_clasificacion"]["texto"]
    if configuracion.get("archivo_evidencia"):
        evidencia["fuentes_externas"] = _leer_csv_comentado(raiz / configuracion["archivo_evidencia"])
    paquete["restricciones"].update({k: " ".join(str(v).split()) for k, v in (configuracion.get("restricciones") or {}).items()})
    if configuracion.get("supuestos"):
        paquete["supuestos"] = [" ".join(str(s).split()) for s in configuracion["supuestos"]]
    if configuracion.get("limitaciones"):
        paquete["limitaciones"] = [" ".join(str(s).split()) for s in configuracion["limitaciones"]]
    for viejo, nuevo in (configuracion.get("reemplazos_texto") or {}).items():
        paquete["cumplimiento"] = _renombrar(paquete["cumplimiento"], [viejo], nuevo)
        evidencia["hipotesis"] = _renombrar(evidencia["hipotesis"], [viejo], nuevo)
    filas = configuracion.get("cumplimiento") or {}
    for fila in paquete["cumplimiento"]:
        if fila["id"] in filas:
            fila.update({k: " ".join(str(v).split()) for k, v in filas[fila["id"]].items()})
    paquete["anexos"].update(configuracion.get("anexos") or {})
    paquete["anexos"]["configuracion_producto"] = productos.ficha(paquete["product_id"], carpeta).get("configuracion_producto")

    return paquete


def _producto_de_carpeta(carpeta: pathlib.Path) -> str:
    """Producto de una carpeta de corrida por su nombre (<fecha>_<producto>_<hash>)."""
    partes = carpeta.name.split("_")
    if len(partes) > 2 and partes[1] in productos.ids():
        return partes[1]
    mensaje = f"No se reconoce el producto de la carpeta {carpeta.name} (se espera <fecha>_<producto>_<hash>)"
    raise ValueError(mensaje)


def producto_sin_corrida(product_id: str) -> dict:
    """Plantilla completa de un producto sin motor o sin corrida: todo dato de resultado es null con motivo."""
    registro = productos.ficha(product_id)
    sin_motor = registro.get("motor") is None
    estado = "sin_motor" if sin_motor else "motor_no_ejecutado"
    motivo = ("Sin resultados: pendiente de integrar y ejecutar el motor" if sin_motor
              else "Motor disponible; sin corrida asociada a este reporte")
    requisitos = yaml.safe_load((pathlib.Path(__file__).with_name("reto_wealthtech.yaml")).read_text(encoding="utf-8"))["requisitos"]
    matriz = []
    for identificador, requisito in requisitos.items():
        externo = identificador == "R13"
        matriz.append({
            "id": identificador,
            "requisito": requisito["requisito"],
            "pagina": requisito["pagina"],
            "origen": requisito["origen"],
            "estado": "no aplica" if externo else "no verificado",
            "evidencia": "Responsabilidad externa al módulo operativo (empresa, pitch, cliente, regulación)." if externo
            else "Depende de una corrida del producto; no existe.",
            "limitacion": motivo,
            "siguiente_accion": "A cargo del equipo de negocio." if externo else "Completar los pasos de activación y correr.",
            "responsabilidad_externa": externo,
        })
    paquete = {
        "schema_version": SCHEMA_VERSION_PRODUCTO,
        "product_id": product_id,
        "nombre": registro["nombre"],
        "etiqueta": registro["etiqueta"],
        "descripcion": registro["descripcion"],
        "fuente_descripcion": registro["fuente_descripcion"],
        "objetivo": registro.get("objetivo"),
        "estado": estado,
        "estado_etiqueta": ESTADOS_PRODUCTO[estado],
        "estado_motivo": motivo,
        "visualizable": False,
        "motor": registro.get("motor"),
        "configuracion": None,
        "restricciones": {
            "moneda": "USD (regla del reto)",
            "benchmark": "KN US Equity Core (regla del reto, ruta con código)",
            "limite_accion": "20% del patrimonio por acción (regla del reto)",
            "politica_efectivo": "70% invertido / 30% efectivo objetivo en rebalanceos (decisión interna, no regla del reto)",
            "universo": "US Equity y ETF de EE. UU. en USD (decisión interna, más estrecha que el reto)",
        },
        "benchmark": {"id": "KN_US_Equity_Core", "nombre": NOMBRE_KN, "fuente": "KN_US_Equity_Core_Returns_Daily.csv (serie publicada)"},
        "corrida": None,
        "carteras": [],
        "referencias": [],
        "series": None,
        "archivos": None,
        "regimenes": None,
        "cumplimiento": matriz,
        "evidencia_tecnica": None,
        "advertencias": [],
        "limitaciones": [motivo],
        "anexos": {
            "configuracion_original": None,
            "manifiesto_sha256": None,
            "descargas": [],
            "decisiones": "docs/REGISTRO_DECISIONES.md",
            "erratas": None,
            "ejemplo_tecnico": productos.cargar().get("ejemplos_tecnicos", {}).get(product_id),
        },
        "activacion": productos.cargar()["activacion"],
        "pendientes": productos.pendientes(product_id),
    }
    motivos = {
        "$.objetivo": registro.get("motivo_objetivo"),
        "$.motor": registro.get("motivo_motor") if sin_motor else None,
        "$.configuracion": motivo,
        "$.corrida": motivo,
        "$.series": motivo,
        "$.archivos": motivo,
        "$.regimenes": motivo,
        "$.evidencia_tecnica": motivo,
        "$.anexos.configuracion_original": motivo,
        "$.anexos.manifiesto_sha256": motivo,
        "$.anexos.erratas": "Sin corridas: no hay erratas.",
    }
    return _con_motivos(paquete, {k: v for k, v in motivos.items() if v})


def _con_motivos(paquete: dict, motivos: dict) -> dict:
    """Convierte a JSON estricto y asigna un motivo a cada null (explícito o genérico por no finito/ausente)."""
    nulos_no_finitos = []
    limpio = contratos.a_json(paquete, "$", nulos_no_finitos)
    todos = {}

    def recorrer(valor: object, ruta: str) -> None:
        """Registra cada null con el motivo más específico disponible."""
        if valor is None:
            if ruta in motivos:
                todos[ruta] = motivos[ruta]
            elif ruta in nulos_no_finitos:
                todos[ruta] = "No calculable: valor no finito (muestra insuficiente o denominador cero)."
            else:
                todos[ruta] = "No disponible en los artefactos de la corrida o no aplica a este elemento."
        elif isinstance(valor, dict):
            for clave, interno in valor.items():
                recorrer(interno, f"{ruta}.{clave}")
        elif isinstance(valor, list):
            for indice, interno in enumerate(valor):
                recorrer(interno, f"{ruta}[{indice}]")

    recorrer(limpio, "$")
    limpio["motivos_nulos"] = todos
    return limpio


def escribir(paquete: dict, destino: pathlib.Path, detalle: dict | None = None) -> pathlib.Path:
    """Escribe `producto.json` (y `detalle_instrumentos.json` si hay detalle) en `destino`."""
    destino = pathlib.Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / "producto.json"
    ruta.write_text(json.dumps(paquete, ensure_ascii=False, allow_nan=False, indent=1), encoding="utf-8")
    if detalle is not None:
        nulos = []
        (destino / "detalle_instrumentos.json").write_text(
            json.dumps(contratos.a_json(detalle, "$", nulos), ensure_ascii=False, allow_nan=False, separators=(",", ":")),
            encoding="utf-8",
        )
    return ruta


def _patrones_motor(senales: dict, riesgo: list, defensivos: list) -> dict:
    """Patrones observables en los pesos del motor (inferidos de los datos, no reglas documentadas).

    `senales`: {fecha_senal: {ticker: peso_motor}}. Peso pleno = máximo observado de un activo de riesgo.
    """
    pleno = max(w for c in senales.values() for t, w in c.items() if t in riesgo)
    filas = []
    for fecha, cartera in sorted(senales.items()):
        pesos_riesgo = [cartera.get(t, 0.0) for t in riesgo]
        activos = [w for w in pesos_riesgo if w > 0]
        filas.append({
            "fecha_senal": fecha,
            "riesgo_total": sum(pesos_riesgo),
            "defensivo_total": sum(cartera.get(t, 0.0) for t in defensivos),
            "riesgo_en_cero": sum(1 for w in pesos_riesgo if w == 0),
            "riesgo_a_medio_peso": sum(1 for w in pesos_riesgo if abs(w - pleno / 2) < 1e-6),
            "riesgo_a_peso_pleno": sum(1 for w in pesos_riesgo if abs(w - pleno) < 1e-6),
            "escalado_global": bool(activos) and max(activos) < pleno - 1e-6,
            "suma_motor": sum(cartera.values()),
        })
    return {
        "peso_pleno_riesgo": pleno,
        "nota": ("Inferido de los datos: cada activo de riesgo toma 0, medio peso o peso pleno (patrón de filtro de "
                 "tendencia) y en algunas fechas todos se reducen proporcionalmente (patrón de control de volatilidad); el "
                 "resto va por partes iguales a los ETF del Tesoro. No hay reglas documentadas que lo confirmen."),
        "por_fecha": filas,
    }


def producto_configurado(ruta_config: pathlib.Path) -> dict:
    """Producto con motor integrado y configuración validable, pero sin corrida (no simula).

    Intenta la preparación de la corrida (validaciones y carga de datos, sin simular) para registrar el bloqueo
    concreto si lo hay. Incluye las entradas normalizadas del motor como ENTRADAS, nunca como resultados.
    """
    from pensionadas import corrida
    from pensionadas.cartera import CONVENCIONES_PESOS, cargar_pesos_historicos, cargar_registro_instrumentos
    from pensionadas.config import cargar_configuracion

    ruta_config = pathlib.Path(ruta_config)
    configuracion = cargar_configuracion(ruta_config)
    pid = configuracion.producto
    base = producto_sin_corrida(pid)
    cartera = cargar_pesos_historicos(
        configuracion.archivo_cartera, configuracion.suma_objetivo, configuracion.tolerancia_suma, configuracion.convencion_pesos
    )
    try:
        corrida.preparar(configuracion)
        bloqueo = None
    except Exception as error:  # Se registra el bloqueo real; no se simula nada.
        bloqueo = str(error)
    directorio = pathlib.Path(configuracion.datos["directorio_series"])
    from pensionadas.datos import ruta_serie

    sin_serie = sorted(t for t in cartera.tickers if ruta_serie(directorio, t) is None)
    with open(configuracion.archivo_cartera, encoding="utf-8") as archivo:
        filas_csv = list(csv.DictReader(linea for linea in archivo if not linea.startswith("#")))
    senal_de = {f["fecha_rebalanceo"]: f.get("fecha_senal", "") for f in filas_csv}
    senales = {}
    for fila in filas_csv:
        senales.setdefault(fila.get("fecha_senal") or fila["fecha_rebalanceo"], {})[fila["ticker"]] = float(fila["peso_objetivo"])
    registro_etf = yaml.safe_load(pathlib.Path(configuracion.datos["registro_etf"]).read_text(encoding="utf-8"))["etf"]
    registro = cargar_registro_instrumentos(configuracion.datos["lista_us_equity"], configuracion.datos["registro_etf"])
    defensivos = [t for t in cartera.tickers if "Tesoro" in str(registro_etf.get(t, {}).get("exposicion_subyacente", ""))]
    riesgo = [t for t in cartera.tickers if t not in defensivos]
    elegibilidad = []
    for ticker in cartera.tickers:
        exposicion = str(registro_etf.get(ticker, {}).get("exposicion_subyacente", ""))
        elegibilidad.append({
            "ticker": ticker,
            "tipo": registro[ticker].tipo if ticker in registro else "no registrado",
            "nombre": registro_etf.get(ticker, {}).get("nombre"),
            "exposicion_subyacente": exposicion or None,
            "fuera_de_us_equity": not any(x in exposicion for x in ("acciones estadounidenses", "REIT")),
            "serie_local": ticker not in sin_serie,
        })
    maximo = max(max(c.values()) for c in cartera.pesos_por_fecha.values())
    efectivo = {str(f): 1 - sum(c.values()) for f, c in cartera.pesos_por_fecha.items()}
    if sin_serie:
        estado_motivo = (
            f"Motor integrado y configurado; corrida no ejecutada: faltan series de precios de {len(sin_serie)} de "
            f"{len(cartera.tickers)} ETF en Time_Series ({', '.join(sin_serie)})."
        )
    elif bloqueo:
        estado_motivo = "Motor integrado y configurado; la validación bloquea la corrida: " + bloqueo.splitlines()[0]
    else:
        estado_motivo = "Motor integrado y validado; sin corrida asociada a este reporte."
    matriz = []
    for fila in base["cumplimiento"]:
        nueva = dict(fila)
        if fila["id"] == "R02":
            nueva.update(estado="parcial", evidencia="Configuración en USD; los ETF figuran en el catálogo con moneda USD y bolsa de EE. UU.",
                         limitacion="Sin corrida: resultados en USD no verificados.")
        if fila["id"] == "R03":
            nueva.update(estado="parcial", evidencia="Los ETF del motor están declarados en config/etf_elegibles.yaml con su exposición subyacente.",
                         limitacion="EFA y EEM invierten fuera de EE. UU.; GLD y DBC no son acciones; exposición pendiente de contrastar "
                                    "con prospectos y de decisión del mandato (P13).")
        if fila["id"] == "R04":
            nueva.update(estado="no aplica", evidencia=f"Solo ETF (el límite es por acción individual); peso objetivo máximo de un ETF: {maximo:.2%}.",
                         limitacion="Sin corrida: exposición realizada no medida.")
        if fila["id"] == "R07":
            nueva.update(evidencia="El archivo no documenta hipótesis; la táctica solo se observa en los pesos.")
        matriz.append(nueva)
    paquete = {k: v for k, v in base.items() if k != "motivos_nulos"}
    paquete.update({
        "estado": "motor_no_ejecutado",
        "estado_etiqueta": ESTADOS_PRODUCTO["motor_no_ejecutado"],
        "estado_motivo": estado_motivo,
        "visualizable": False,
        "configuracion": configuracion.como_dict(),
        "corrida": None,
        "cumplimiento": matriz,
        "entradas_motor": {
            "convencion": configuracion.convencion_pesos,
            "convencion_texto": CONVENCIONES_PESOS[configuracion.convencion_pesos],
            "formula": f"peso_patrimonio = {configuracion.suma_objetivo} × peso_motor; efectivo = 1 − Σ peso_patrimonio",
            "fechas_ejecucion": [str(f) for f in cartera.fechas],
            "fechas_senal": [senal_de.get(str(f), "") for f in cartera.fechas],
            "pesos_patrimonio": {str(f): c for f, c in cartera.pesos_por_fecha.items()},
            "efectivo_objetivo": efectivo,
            "tickers_riesgo": riesgo,
            "tickers_defensivos": defensivos,
            "patrones": _patrones_motor(senales, riesgo, defensivos),
            "elegibilidad": elegibilidad,
            "sin_serie_de_precios": sin_serie,
            "bloqueo_validacion": bloqueo.splitlines()[0] if bloqueo else None,
            "posiciones_bloqueadas": (bloqueo or "").count("\n  - "),
            "control_comparativo": None,
            "capa_tactica_adicional": None,
        },
        "limitaciones": [
            estado_motivo,
            "Los pesos del motor ya incluyen la táctica de tendencia y volatilidad: no se agrega la EMA de TAVAN ni otra capa.",
            "Sin política comparable en el archivo: no se fabrica un control sin gestión táctica.",
            "Exposición subyacente de los ETF declarada por conocimiento general; pendiente de contrastar con prospectos.",
        ],
    })
    anexos = dict(base["anexos"])
    anexos.update({
        "configuracion_original": ruta_config.read_text(encoding="utf-8"),
        "manifiesto_sha256": {
            ruta_config.name: _sha256(ruta_config),
            pathlib.Path(configuracion.archivo_cartera).name: _sha256(configuracion.archivo_cartera),
            "motor_trend-vol-guard.csv (origen, ../referencias/motor_khatar)": (productos.ficha(pid).get("motor") or {}).get("sha256_origen"),
        },
        "erratas": None,
    })
    paquete["anexos"] = anexos
    motivos = {
        "$.objetivo": productos.ficha(pid).get("motivo_objetivo"),
        "$.motor.version": (productos.ficha(pid).get("motor") or {}).get("motivo_version"),
        "$.motor.hipotesis.texto": "El archivo no documenta hipótesis.",
        "$.motor.hipotesis.fecha_formulacion": "El archivo no documenta hipótesis ni fecha de formulación.",
        "$.corrida": estado_motivo,
        "$.series": estado_motivo,
        "$.archivos": estado_motivo,
        "$.regimenes": estado_motivo,
        "$.evidencia_tecnica": estado_motivo,
        "$.anexos.erratas": "Sin corridas: no hay erratas.",
        "$.entradas_motor.control_comparativo": "El archivo no contiene una política comparable sin gestión táctica; no se fabrica.",
        "$.entradas_motor.capa_tactica_adicional": "La táctica ya está en los pesos del motor; no se agrega ninguna capa.",
        "$.entradas_motor.bloqueo_validacion": "La validación no encontró bloqueos.",
    }
    return _con_motivos(paquete, motivos)


def _sha256(ruta: pathlib.Path) -> str:
    """SHA-256 de un archivo."""
    import hashlib

    return hashlib.sha256(pathlib.Path(ruta).read_bytes()).hexdigest()
