"""Políticas de cartera: buy-and-hold, rebalanceo mensual y gestión activa por señales."""

from __future__ import annotations

import numpy as np

__all__ = [
    "BuyAndHold",
    "GestionActiva",
    "GestionActivaHistorica",
    "PesosHistoricos",
    "RebalanceoMensual",
    "fin_de_mes",
]


def fin_de_mes(fechas: np.ndarray) -> np.ndarray:
    """Verdadero en la última sesión disponible de cada mes calendario."""
    meses = fechas.astype("datetime64[M]")
    marca = np.zeros(fechas.shape[0], dtype=bool)
    marca[:-1] = meses[1:] != meses[:-1]
    marca[-1] = True
    return marca


class BuyAndHold:
    """Compra los pesos estratégicos una vez y deja derivar; dividendos al efectivo."""

    def __init__(self, pesos: np.ndarray, nombre: str = "Pasivo buy-and-hold") -> None:
        """Guarda los pesos sobre el patrimonio total."""
        self.nombre = nombre
        self.pesos = np.asarray(pesos, dtype=float)

    def objetivos(self, indice: int, acciones: np.ndarray, inicial: bool) -> dict | None:
        """Solo opera en la compra inicial."""
        if inicial:
            return {c: float(p) for c, p in enumerate(self.pesos)}
        return None


class RebalanceoMensual:
    """Restablece los pesos estratégicos al cierre de la última sesión de cada mes."""

    def __init__(self, pesos: np.ndarray, marca_mes: np.ndarray, nombre: str = "Pasivo rebalanceado mensual") -> None:
        """Guarda pesos y calendario de rebalanceo."""
        self.marca_mes = marca_mes
        self.nombre = nombre
        self.pesos = np.asarray(pesos, dtype=float)

    def objetivos(self, indice: int, acciones: np.ndarray, inicial: bool) -> dict | None:
        """Pesos completos en la compra inicial y en cada fin de mes."""
        if inicial or self.marca_mes[indice]:
            return {c: float(p) for c, p in enumerate(self.pesos)}
        return None


class GestionActiva:
    """Capa táctica: cada activo alterna entre su peso estratégico y cero según una señal.

    Reglas:
    - Señal verdadera al cierre de t: mantener o recomprar hasta el peso estratégico.
    - Señal falsa: vender la posición completa; el efectivo liberado permanece en efectivo
      (no se redistribuye entre otros activos).
    - Cambios de señal se ejecutan en la siguiente apertura. En cada fin de mes, los activos
      con señal verdadera vuelven a su peso estratégico (exposición máxima 70% al rebalancear).
    - Señal no disponible (historia insuficiente) se trata como verdadera: se conserva el peso pasivo.
    """

    def __init__(self, pesos: np.ndarray, senal: np.ndarray, marca_mes: np.ndarray, nombre: str) -> None:
        """Recibe la matriz de señal (sesiones x activos) calculada solo con datos hasta cada cierre."""
        self.marca_mes = marca_mes
        self.nombre = nombre
        self.pesos = np.asarray(pesos, dtype=float)
        dentro = np.where(np.isnan(senal), 1.0, senal)
        self.dentro = dentro.astype(bool)

    def objetivos(self, indice: int, acciones: np.ndarray, inicial: bool) -> dict | None:
        """Pesos objetivo según el estado de la señal."""
        estado = self.dentro[indice]
        if inicial or self.marca_mes[indice]:
            return {c: float(self.pesos[c]) if estado[c] else 0.0 for c in range(self.pesos.size)}
        cambios = np.where(estado != self.dentro[indice - 1])[0]
        if cambios.size == 0:
            return None
        return {int(c): float(self.pesos[c]) if estado[c] else 0.0 for c in cambios}


class PesosHistoricos:
    """Reproduce rebalanceos dados: en cada fecha, pesos del archivo y cero para lo que sale.

    `senales` mapea el índice de la sesión de señal (la sesión anterior a la fecha de
    rebalanceo) a {columna: peso sobre el patrimonio total}. Entre rebalanceos no hay
    operaciones: los pesos derivan y los dividendos se acumulan en efectivo.
    """

    MOTIVO_VENTA = "venta registrada por el motor (stop)"

    def __init__(self, senales: dict, n_activos: int, nombre: str = "Control sin gestión táctica",
                 ventas: dict | None = None, orden_rebalanceo: dict | None = None) -> None:
        """Guarda el calendario de pesos objetivo y, opcionalmente, las ventas registradas fuera de rebalanceo.

        `ventas`: índice de señal -> [{"columnas": [...], "orden": fecha_registrada, "detalle": texto}]. Una venta es un
        objetivo PARCIAL (peso 0 solo en sus columnas): las demás posiciones no se tocan.
        `orden_rebalanceo`: índice de señal -> fecha registrada del rebalanceo; si un rebalanceo y una venta comparten
        la señal, se aplican en el orden de su fecha registrada y la instrucción posterior prevalece, con incidencia.
        """
        self.n_activos = n_activos
        self.nombre = nombre
        self.senales = senales
        self.ventas = ventas or {}
        self.orden_rebalanceo = orden_rebalanceo or {}
        self._motivos = {}
        self._incidencias = {}

    def es_completo(self, indice: int) -> bool:
        """Verdadero si la señal es un rebalanceo completo (reemplaza órdenes pendientes anteriores)."""
        return indice in self.senales

    def motivos(self, indice: int) -> dict:
        """Motivo por columna de las órdenes de esa señal (para el libro de operaciones)."""
        return self._motivos.get(indice, {})

    def incidencias(self, indice: int) -> list:
        """Instrucciones reemplazadas por otra posterior en la misma señal (nunca se descartan en silencio)."""
        return self._incidencias.get(indice, [])

    def objetivos(self, indice: int, acciones: np.ndarray, inicial: bool) -> dict | None:
        """Pesos objetivo completos en cada rebalanceo; ceros parciales en cada venta registrada."""
        if indice not in self.senales and indice not in self.ventas:
            return None
        instrucciones = []
        if indice in self.senales:
            instrucciones.append((str(self.orden_rebalanceo.get(indice, "")), "rebalanceo", self.senales[indice]))
        for venta in self.ventas.get(indice, []):
            instrucciones.append((str(venta["orden"]), "venta", venta))
        instrucciones.sort(key=lambda x: x[0])
        resultado = {}
        motivos = {}
        origen = {}
        incidencias = []
        for orden, tipo, contenido in instrucciones:
            if tipo == "rebalanceo":
                salen = {int(c): 0.0 for c in np.where(acciones > 0)[0] if int(c) not in contenido}
                nuevo = {**salen, **{int(c): float(w) for c, w in contenido.items()}}
                for columna, peso in resultado.items():
                    # Una instrucción anterior de la misma señal nunca desaparece en silencio: si el rebalanceo pide
                    # lo mismo, queda absorbida (una sola orden); si pide otra cosa, queda reemplazada.
                    incidencias.append({"columna": columna, "reemplazada": origen[columna], "por": f"rebalanceo registrado {orden}",
                                        "tipo": "orden_absorbida" if nuevo.get(columna) == peso else "orden_reemplazada"})
                resultado = nuevo
                motivos = {}  # el libro usa los motivos estándar de rebalanceo
                origen = {c: f"rebalanceo registrado {orden}" for c in nuevo}
                continue
            for columna in contenido["columnas"]:
                columna = int(columna)
                if columna in resultado:
                    incidencias.append({"columna": columna, "reemplazada": origen[columna], "por": f"venta registrada {orden}",
                                        "tipo": "orden_absorbida" if resultado[columna] == 0.0 else "orden_reemplazada"})
                resultado[columna] = 0.0
                motivos[columna] = self.MOTIVO_VENTA
                origen[columna] = f"venta registrada {orden}"
        self._motivos[indice] = motivos
        if incidencias:
            self._incidencias[indice] = incidencias
        return resultado


class GestionActivaHistorica:
    """Capa táctica EXPERIMENTAL sobre los pesos históricos externos.

    - En cada rebalanceo externo: los activos del archivo con señal verdadera van a su peso externo;
      los de señal falsa quedan en 0; lo que sale del archivo se vende.
    - Entre rebalanceos: si la señal de un activo vigente se apaga, se vende completo y el efectivo
      queda en efectivo; si se enciende, se recompra hasta su peso externo sobre el patrimonio de ese día.
    - No se fuerzan compras para restaurar 70%; sin apalancamiento ni cortos.
    - Señal no disponible (NaN: calentamiento de la EMA o activo sin historia suficiente): con
      `sin_senal_en_efectivo=True` el activo queda en efectivo hasta tener señal válida; con False (protocolo
      anterior de 16 candidatos) se trataba como verdadera. El control no usa esta clase.
    - Las acciones recibidas por eventos corporativos se tratan como en el control: se venden en el siguiente rebalanceo.
    - El límite de 20% por acción no genera órdenes: los objetivos nunca superan el peso externo y los excesos por
      deriva se registran en la auditoría de concentración.
    """

    def __init__(self, senales_pesos: dict, senal: np.ndarray, nombre: str, sin_senal_en_efectivo: bool = False) -> None:
        """Guarda pesos externos por sesión de señal y la matriz de señal táctica."""
        valor_sin_senal = 0.0 if sin_senal_en_efectivo else 1.0
        self.dentro = np.where(np.isnan(senal), valor_sin_senal, senal).astype(bool)
        self.nombre = nombre
        self.senales_pesos = senales_pesos
        self.vigentes = {}

    def objetivos(self, indice: int, acciones: np.ndarray, inicial: bool) -> dict | None:
        """Pesos objetivo según rebalanceo externo y cambios de señal."""
        estado = self.dentro[indice]
        if indice in self.senales_pesos:
            nuevos = self.senales_pesos[indice]
            self.vigentes = dict(nuevos)
            objetivo = {int(c): (float(w) if estado[c] else 0.0) for c, w in nuevos.items()}
            for c in np.where(acciones > 0)[0]:
                objetivo.setdefault(int(c), 0.0)
            return objetivo
        previo = self.dentro[indice - 1]
        cambios = [c for c in self.vigentes if estado[c] != previo[c]]
        if not cambios:
            return None
        return {int(c): (float(self.vigentes[c]) if estado[c] else 0.0) for c in cambios}
