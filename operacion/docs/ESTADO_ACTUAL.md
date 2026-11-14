# Estado actual del módulo `operacion/` (2026-11-14, integración de KIVUN y TAVAN v63)

Punto de partida de la próxima sesión. Entrada breve para quien reciba el proyecto: [`../LEER_PRIMERO.md`](../LEER_PRIMERO.md). Rutas relativas a `operacion/`. Los comandos se ejecutan desde `operacion/` con `uv run python -m …`, porque Windows Application Control bloquea los `.exe` de `.venv`.

## 1. Repositorio y cambios locales

- **Ruta:** `C:\Proyectos\Excess-Return-on-Pensionadas-` (módulo en `operacion/`). **Rama:** `operacion`.
- **Sin commit ni push.** `git status`:
  - `M .gitignore` y `M README.md` en la raíz;
  - sin versionar: `ACTUALIZACION_OPERACION_PLAN.md`, `INSTRUCCIONES_OPERACION.md` y todo `operacion/`.
- **Datos:**
  - viven en `../referencias/` (no versionados);
  - `../referencias/motor_quality_momentum/` fue **reemplazado por el usuario** el 2026-11-14 y solo contiene los dos CSV nuevos (P14);
  - las corridas históricas siguen en `../reports/`, intactas.

## 2. Respaldos

| Respaldo | Cuándo | Contenido |
|---|---|---|
| `C:\Proyectos\respaldos_pensionadas\20261114_111505_antes_kivun_tavan63\` | Antes de integrar KIVUN y TAVAN v63 | `operacion/` sin `.venv` ni `reports/`, archivos de la raíz, `INVENTARIO_SHA256.txt`, `REFERENCIAS_NO_COPIADAS.txt` (hash de corridas y reportes; tamaño y fecha de los datos), `verificar_conservacion.py`, `comparar_con_linea_base.py` |
| `C:\Proyectos\respaldos_pensionadas\20261114_102103_antes_p2_p5\` | Antes de P2-P5 | Igual, más `linea_base/` (contratos de TAVAN 193040, KHATAR 093709 y 212729, KIVUN y un sintético) |

## 3. Decisiones vigentes

| Decisión | Referencia |
|---|---|
| Solo USD; KN US Equity Core como benchmark principal | `INSTRUCCIONES_OPERACION.md` §1.1; D40 |
| 70% invertido / 30% de efectivo objetivo en cada rebalanceo, con deriva entre fechas | D1, D13, D20, D43 |
| **KIVUN = «Máxima diversificación, stop 20 %»; TAVAN = «Volumen 63 días, stop 25 %» (v63)**, cada uno desde su carpeta y su estrategia exacta | D72 |
| Pesos: peso del motor ÷ 0.98 (reserva del motor) × 0.70, una sola vez | D73 |
| Fechas explícitas por fila; rebalanceos de junio y diciembre con regla documentada (observada, no verificable de nuevo); reajustes a 63 sesiones y stops con supuesto conservador | D74 |
| Ventas registradas = objetivos parciales; prioridades y órdenes reemplazadas, absorbidas u obsoletas registradas | D75 |
| Periodo 2015-12-01 a 2026-08-14 en ambas variantes, decidido por sus propios bloqueos (solo SHPG, P04) | D76 |
| Versiones de TAVAN separadas por archivo de cartera (Experiment_1 + EMA = histórico) | D77 |
| Dividendos en fecha ex; fecha de pago ausente en los datos | D79, P15 |
| Cuatro pestañas: TAVAN, KIVUN, KHATAR y FLUJO; sin IA en los cálculos; no sobrescribir datos, corridas ni reportes | D48, D44, D62 |
| Sin commit, push, pull, merge ni operaciones reales | Instrucción del usuario |

## 4. Arquitectura (cambios de esta sesión)

Base: [`ARQUITECTURA_BACKEND.md`](ARQUITECTURA_BACKEND.md). Cambios nuevos:
- **`src/pensionadas/eventos_motor.py`** (nuevo):
  - `importar_historial_eventos` filtra una estrategia por nombre exacto, valida la reserva y escribe `config/<prefijo>_{rebalanceos,ventas,pesos_realizados_motor,fotografia_final,procedencia}.csv` sin sobrescribir;
  - `cargar_historial_eventos` exige `fecha_senal` y `base_fecha`.
- **Interfaces:** CLI `importar-eventos` y `api.importar_eventos`.
- **`config.py`:** `cartera.convencion_fechas` es obligatoria en modo histórico (`fecha_senal_explicita` o `sesion_anterior_historica`). También agrega `archivo_ventas`, `archivo_pesos_realizados`, `archivo_fotografia` y `costos.comision_referencia_usd` (solo sensibilidad).
- **`motor.py` / `politicas.py`:**
  - objetivos parciales y motivo por orden (`operaciones.motivo` = «venta registrada por el motor (stop)»);
  - eventos `orden_reemplazada`, `orden_absorbida`, `orden_obsoleta_cancelada` y `orden_sin_posicion`.
- **`historico.py`:**
  - tenencia hasta la venta registrada;
  - controles `ventas_registradas_motor` y `salidas_de_cartera` ampliado;
  - contrastes con los pesos realizados y la fotografía final (diagnóstico);
  - sensibilidad adicional: fechas alternativas y comisión de 0.005 USD.
- **Nuevos archivos de corrida:** `eventos_motor_usados.csv`, `ventas_usadas.csv` y `contraste_*.csv`.
- **`productos.py` / `productos.yaml`:** `versiones_anteriores` por archivo de cartera. `ficha` y `configuracion_producto` aceptan la carpeta de la corrida o el archivo de cartera.

## 5. Reporte vigente y corridas

**Reporte vigente** (fuente única: [`indice_reportes.yaml`](indice_reportes.yaml)): `reports/reporte_20261114_kivun_tavan63/index.html` (con `LEEME.md`). Se verificó sin red en Edge headless, con DNS y proxy bloqueados:
- 4 pestañas y 22 gráficos dibujados;
- información al pasar el cursor;
- selector de instrumento con triángulos de compras y ventas;
- 91 enlaces de descarga existentes;
- ninguna petición iniciada por la página.

| Producto | Corrida vigente | Periodo | Conservadas |
|---|---|---|---|
| TAVAN v63 | `reports/20261114-113932_tavan_6e59f81295/` (`config/tavan_v63_historico.yaml`) | 2015-12-01 a 2026-08-14; 43 de 89 rebalanceos | Intermedias 113330 y 113700. Versión histórica: `../reports/20261113-193040_tavan_36223de542/` y anteriores, no regenerables (P14) |
| KIVUN | `reports/20261114-113847_kivun_54455035e0/` (`config/kivun_historico.yaml`) | 2015-12-01 a 2026-08-14; 22 de 45 rebalanceos | Intermedias 113222 y 113619 |
| KHATAR | `reports/20261114-093709_khatar_1b334fdc0f/` (sin cambios) | 2008-01-02 a 2026-08-14 | 212729 |

## 6. Estado por producto (resultados EXPLORATORIOS; periodos distintos no son comparables)

- **TAVAN v63** («Volumen 63 días, stop 25 %»):
  - CAGR 15.93%, volatilidad 17.85%, Sharpe 0.79, drawdown −24.64%;
  - alpha frente a KN 4.28% [−2.21%, 10.77%] y beta 0.75;
  - costos 23,081 USD; efectivo medio 31.7%;
  - límite de 20%: 9 sesiones por encima (MU 23.0%, por deriva);
  - 58 ventas registradas en el periodo, de las cuales 1 fue absorbida por el rebalanceo posterior (CF, 2023-06-01).
- **KIVUN** («Máxima diversificación, stop 20 %»):
  - CAGR 10.81%, volatilidad 12.32%, Sharpe 0.71, drawdown −19.00%;
  - alpha 2.28% [−2.40%, 6.96%] y beta 0.49;
  - costos 21,697 USD; efectivo medio 34.8%;
  - máximo por acción 19.95%;
  - 67 ventas registradas: 66 ejecutadas y 1 sin posición.
- **KN US Equity Core, mismo periodo:** CAGR 14.82%, Sharpe 0.73, drawdown −33.91% (teórico, sin costos).
- **Contrastes** (diagnóstico, no prueba de disponibilidad):
  - los pesos realizados del motor se reproducen mejor valuando al cierre de la fecha registrada (49 de 55 stops en KIVUN y 36 de 42 en TAVAN v63; error mediano ≈ 0.14-0.16 pp);
  - la fotografía del 2026-08-14 es la deriva a mercado del último evento (error ≤ 0.17 pp).
- **Sensibilidad** (`sensibilidad.csv`; con fechas alternativas y comisión de 0.005 USD):

  | Escenario | TAVAN v63 | KIVUN |
  |---|---|---|
  | Fechas alternativas, CAGR | 15.23% | 10.83% |
  | Comisión 0.005 USD | 15.91% | 10.80% |

- **KHATAR:** sin cambios (METODOLOGIA §14).

## 7. Pendientes

Fuente única: `src/pensionadas/pendientes.yaml`. Aquí solo se clasifican.

| Tipo | Id | Resumen |
|---|---|---|
| **Datos** | P01 | Escisiones valoradas aproximadamente |
| Datos | P03 | Control de volumen no verificado |
| Datos | P11 | Tramo 2004-06-01 a 2013-11-29 sin correr (TAVAN y KIVUN) |
| Datos | P12 (parcial) | Procedencia de los CSV de los ETF de KHATAR |
| Datos | P14 | README, libros y z-valores del motor Quality Momentum reemplazados: evidencia observada, no verificable de nuevo; corridas Experiment_1 no regenerables |
| Datos | P15 | Fecha de pago de dividendos vacía en los Parquet; abonos en fecha ex; impacto por medir |
| **Supuestos** | P02 | Comisiones no confirmadas |
| Supuestos | P06 (parcial) | Momento y regla de los stops, momento de los reajustes a 63 sesiones y adquisiciones según el motor (KIVUN y TAVAN v63) |
| Supuestos | P07 | Convención y fechas de KHATAR |
| Supuestos | P10 | Sin hipótesis previa fechada ni datos no observados |
| **Decisiones del usuario** | P04 | Elegibilidad de SHPG (limita TAVAN v63 y KIVUN a 2015-12-01) |
| Decisiones del usuario | P13 | Exposiciones de ETF de KHATAR |
| Decisiones del usuario | P08 | Reemplazo de SPY en los ejemplos |
| **Otros** | P05 | Integración del Investment Lab |
| Otros | P09 | Accesibilidad manual |

Resueltos: **R01**, **R02**, **R03** y **R04** (detalle en el YAML).

## 8. Documentos desactualizados (pendiente explícito para otra sesión)

Por decisión del usuario (prioridades del 2026-11-14), en esta sesión solo se actualizaron:
- este documento;
- `REGISTRO_DECISIONES.md` (D72-D79);
- `src/pensionadas/pendientes.yaml`;
- `indice_reportes.yaml`;
- `GUIA_USO.md`;
- `../LEER_PRIMERO.md`;
- `operacion/README.md` y el `README.md` raíz (solo enlace y tabla de productos).

**Quedan desactualizados; vale lo de arriba:**

| Documento | Qué no refleja |
|---|---|
| `METODOLOGIA.md` | Falta la sección de historiales con eventos (D73-D75). §1 y §2 no describen los objetivos parciales ni las prioridades; §9 describe solo la convención «sesión anterior». La fuente vigente es D72-D79 y el código |
| `AUDITORIA_DATOS.md` | No inventaría `Estrategias_finales_*` (hashes en `config/*_procedencia.csv`), ni el reemplazo de `motor_quality_momentum` ni las fechas de pago vacías |
| Diagrama FLUJO (`src/pensionadas/flujo.yaml`, `FLUJO_OPERACION*.md`) | No tiene nodo de importación de eventos ni de ventas fuera de rebalanceo (sigue en la versión 4) |
| `RESULTADOS_VERIFICACION.md` | Sin la entrada de esta sesión (las cifras están en §6 de este documento) |
| `CONTRATO_RESULTADOS.md`, `ALTA_PRODUCTO.md`, `CUMPLIMIENTO_RETO.md`, `ARQUITECTURA_BACKEND.md`, `GUIA_INTEGRACION_FRONTEND.md` | Describen KIVUN «sin motor» y TAVAN con EMA. Los archivos nuevos de corrida y los eventos de orden no están documentados ahí |

Contradicciones previas que siguen vigentes: `AUDITORIA_ARQUITECTURA.md` §1-15 (anterior a P2-P5), `METODOLOGIA.md` §1, §3-§6, §8, §10 y §11 (SPY, protocolo de 16 candidatos), y `../INSTRUCCIONES_OPERACION.md` («KIVUN: en preparación»). Prevalecen D47-D79 y este documento.

## 9. Pruebas realmente ejecutadas (2026-11-14, tras las corridas finales)

| Comprobación | Resultado |
|---|---|
| Mínima (`-m "not integracion" -rs`) | 102 aprobadas, 0 omitidas (incluye 17 de `tests/test_eventos_motor.py`) |
| Integración (`-m integracion -rs`) | 24 aprobadas, 0 omitidas (con datos) |
| `pensionadas flujo` | Diagrama consistente con el código (sin nodos nuevos; ver §8) |
| `comparar_con_linea_base.py` | Sin diferencias financieras: TAVAN 193040, KHATAR 093709 y 212729. Sintético: solo cambia el texto del control `salidas_de_cartera` |
| `verificar_conservacion.py` (respaldo 111505) | 850 corridas y reportes previos idénticos; `referencias/` sin cambios desde el respaldo |
| HTML vigente sin red (Edge headless; DNS y proxy bloqueados; registro de red) | 4 pestañas y 22 gráficos dibujados, información al pasar el cursor, selector de instrumento con triángulos, sin errores JS, 91 descargas relativas existentes, 0 peticiones de la página |
| Transferencia | Ejemplo sintético y regeneración del HTML desde resultados guardados en una carpeta temporal (contratos idénticos); enlaces de `LEER_PRIMERO.md` existentes |

No probado: instalación desde cero; lector de pantalla (P09). Nota: `pensionadas reporte` con destino fuera de `reports/` imprime «→ generado (indice_reportes.yaml)», pero no registra nada en el índice (comprobado).

## 10. Próximo paso

1. Actualizar los documentos de §8.
2. Obtener del autor del motor la regla del stop y el momento de stops y reajustes (P06).
3. Decidir SHPG (P04).
4. Correr el tramo 2004-2013 como verificación (P11).
