# LEER PRIMERO: entrega del módulo `operacion/`

Entrada breve para quien reciba el proyecto (persona o asistente de IA) sin el historial de conversaciones. Rutas relativas a `operacion/`, salvo indicación. Estado al **2026-11-14**.

## 1. Qué es y qué no es

**Es** un módulo de simulación histórica (backtest) y de reportes en USD para tres productos, comparados con **KN US Equity Core**. Con código y configuración locales:
- lee pesos de motores externos y precios locales;
- simula ejecuciones, costos, efectivo (política 70% invertido / 30% efectivo), dividendos, splits y eventos corporativos documentados;
- calcula métricas (CAGR, volatilidad, Sharpe, drawdown, alpha y beta frente a KN con IC 95%) y atribución por instrumento;
- escribe contratos JSON, CSV y un HTML de cuatro pestañas que funciona sin red ni servidor.

**No es:**
- No envía órdenes reales, no se conecta a brókers y no hace paper trading.
- No usa IA, agentes ni servicios de modelos para calcular nada. Este documento orienta el desarrollo y no es una dependencia de ejecución.
- **No genera stops ni señales hacia adelante.** TAVAN v63 y KIVUN *reproducen* las ventas por stop que el motor externo registró en su historial. Reproducir ventas históricas no equivale a poder generar stops nuevos en tiempo real: la regla del stop no está documentada (P06).
- No es una API HTTP. Ofrece funciones Python (`pensionadas.api`) y una CLI. Un servicio web tendría que construirse como adaptador alrededor de esas funciones (§5).

**Implementado frente a pendiente:** ver `src/pensionadas/pendientes.yaml`, que es la fuente única (estados `pendiente`, `parcial` y `resuelto`), resumido en [`docs/ESTADO_ACTUAL.md`](docs/ESTADO_ACTUAL.md).

## 2. Identidad de los productos

| Pestaña | Producto y versión vigente | Fuente | Corrida vigente |
|---|---|---|---|
| **TAVAN** \| Quality Momentum | Versión **v63**: reproducción de «**Volumen 63 días, stop 25 %**» | `../referencias/motor_quality_momentum/Estrategias_finales_tickers_y_pesos_historial.csv` → `config/tavan_v63_*` | `reports/20261114-113932_tavan_6e59f81295/` |
| **KIVUN** \| Trend Factor | Reproducción de «**Máxima diversificación, stop 20 %**» | `../referencias/motor_kivun/Estrategias_finales_tickers_y_pesos_historial.csv` → `config/kivun_*` | `reports/20261114-113847_kivun_54455035e0/` |
| **KHATAR** \| Riesgo Alternativo | Reproducción exploratoria del motor trend-vol-guard (19 ETF) | `../referencias/motor_khatar/motor_trend-vol-guard.csv` → `config/khatar_pesos_motor.csv` | `reports/20261114-093709_khatar_1b334fdc0f/` |
| **FLUJO** | Explicación técnica compartida del recorrido de datos; **no es una estrategia** | `src/pensionadas/flujo.yaml` | — |

**Versiones históricas (no mezclar):** las corridas TAVAN anteriores al 2026-11-14 (p. ej. `../reports/20261113-193040_tavan_36223de542/`) reproducen *otro* libro (Experiment_1, peso igual) con una capa EXPERIMENTAL EMA 50/200. Se conservan y se presentan con su propia ficha (`productos.yaml` → `versiones_anteriores`), pero ya **no pueden regenerarse** desde sus entradas, porque los libros fueron reemplazados (P14). TAVAN v63 no lleva EMA.

Las tres corridas vigentes cubren periodos que deben leerse por separado: TAVAN v63 y KIVUN van de 2015-12-01 a 2026-08-14 y KHATAR de 2008-01-02 a 2026-08-14. No compare métricas de periodos distintos ni haga un ranking de «ganadores».

## 3. Cómo revisar y ejecutar

**Requisitos:** [uv](https://docs.astral.sh/uv/) (probado con 0.11.17) y Python ≥ 3.12 (probado con 3.14.5). Las dependencias están fijadas en `pyproject.toml` y `uv.lock`: polars, numpy, plotly, pyyaml y pytest.

**Todos los comandos se ejecutan desde la carpeta `operacion/`**:

```
C:\Proyectos\Excess-Return-on-Pensionadas-\operacion
```

En Windows con Application Control, use `uv run python -m …` (los `.exe` de `.venv` pueden estar bloqueados).

| Paso | Comando | ¿Necesita datos privados? |
|---|---|---|
| Instalar | `uv sync` | No (descarga de PyPI) |
| Ejemplo sintético de extremo a extremo | `uv run python examples/ejemplo_programatico.py` | No |
| Prueba mínima | `uv run python -m pytest -q -m "not integracion" -rs` | No (no debe omitir nada) |
| Pruebas de integración | `uv run python -m pytest -q -m integracion -rs` | Sí: `../referencias`, `../reports`, `reports/` (sin ellos se *omiten*, y una omisión no cuenta como aprobada) |
| Validar una configuración (no simula) | `uv run python -m pensionadas validar --config config/kivun_historico.yaml` | Sí |
| Ejecutar una corrida | `uv run python -m pensionadas correr --config config/kivun_historico.yaml` (también `config/tavan_v63_historico.yaml` y `config/khatar_historico_dbc_oficial.yaml`) | Sí; ~2 min; escribe `reports/<run_id>/`, nunca sobrescribe |
| Regenerar el HTML conjunto desde resultados guardados (no simula) | `uv run python -m pensionadas reporte --tavan reports/20261114-113932_tavan_6e59f81295 --kivun reports/20261114-113847_kivun_54455035e0 --khatar reports/20261114-093709_khatar_1b334fdc0f --destino reports/<carpeta_nueva>` | Solo las carpetas de corrida |
| Validar el diagrama FLUJO | `uv run python -m pensionadas flujo` | No |

**Reporte vigente:** [`docs/indice_reportes.yaml`](docs/indice_reportes.yaml), que es la fuente única con un solo `vigente`. Hoy es `reports/reporte_20261114_kivun_tavan63/index.html`. Se abre con doble clic.
- Para verlo, basta `index.html`.
- Para conservar las descargas, copie la **carpeta completa** (ver su `LEEME.md`).

Más comandos (importar historiales, KHATAR, auditoría de datos): [`docs/GUIA_USO.md`](docs/GUIA_USO.md).

## 4. Qué carpeta recibir

- **Para consultar resultados:** la carpeta del reporte vigente (`reports/reporte_20261114_kivun_tavan63/`) y, si se quieren los CSV completos, las tres carpetas de corrida de la tabla del §2.
- **Para ejecutar corridas nuevas:** `operacion/` completo **sin** `.venv/`, `.pytest_cache/` ni `__pycache__/` (se recrean con `uv sync`), más los datos de `../referencias/` (Time_Series, KN US Equity Core, DFF, catálogo y los CSV de los motores). Esos datos **no se versionan**, pueden estar sujetos a licencia (Sharadar/Data Curator, KN) y se entregan aparte, con autorización del responsable.
- No entregue credenciales ni entornos virtuales.

## 5. Cómo integrar un frontend

Guía detallada: [`docs/GUIA_INTEGRACION_FRONTEND.md`](docs/GUIA_INTEGRACION_FRONTEND.md). Contratos: [`docs/CONTRATO_RESULTADOS.md`](docs/CONTRATO_RESULTADOS.md).

**Funciones públicas** (`src/pensionadas/api.py`; errores: `ErrorConfiguracion`, `ErrorCartera`, `ErrorDatos`, `CorridaBloqueada`, `ErrorIntegridad`, `ErrorHistorial`):

```python
from pensionadas import api, contrato_producto
api.validar(ruta_configuracion) -> list                       # validaciones, sin simular
api.simular(ruta_configuracion) -> dict                       # salida en memoria, sin escribir
api.correr(ruta_configuracion, carpeta_reportes=None) -> api.ResultadoCorrida   # .carpeta .run_id .ruta_json .ruta_html .resumen .salida
api.reporte({"tavan": carpeta, "kivun": carpeta, "khatar": carpeta}, destino, vigente=False, motivo="") -> pathlib.Path
api.importar_eventos(origen, estrategia, reserva_motor, prefijo, nota_regla, ...) -> dict   # entradas normalizadas nuevas
api.auditar(directorio, destino, **opciones) -> dict
contrato_producto.producto_desde_corrida(carpeta) -> dict     # contrato v2 de una corrida guardada, sin simular
contrato_producto.producto_sin_corrida(product_id) -> dict    # producto sin corrida: todo dato de resultado es null con motivo
```

- **Ejecutar frente a consultar.** `api.correr` simula y escribe una corrida nueva, tarda minutos y necesita los datos. Un frontend normalmente solo **consulta** resultados guardados: el `productos/<pid>/producto.json` del reporte, o `contrato_producto.producto_desde_corrida(carpeta)`.
- **Contrato que consume el frontend:** `producto.json` v2, `schema_version` **2.0.0** (uno por producto; ejemplos en `reports/reporte_20261114_kivun_tavan63/productos/<pid>/producto.json`). Detalle por instrumento: `detalle_instrumentos.json`. Series largas: los CSV de la corrida (`operaciones.csv` con columna `motivo`, `eventos.csv`, `pesos.csv`, `posiciones.csv`, `eventos_motor_usados.csv`, `sensibilidad.csv`). `resultados.json` v1 es interno de cada corrida.
- **Valores ausentes:** cada `null` tiene su motivo en `motivos_nulos[ruta]`. Muéstrelo y nunca lo sustituya por cero. Use `estado` y `visualizable` para decidir la vista, y muestre `advertencias`, `supuestos` y `limitaciones` del contrato.
- **No recalcule fórmulas financieras ni extraiga datos del HTML.** El backend calcula todo y el frontend solo presenta.
- **Trazabilidad:** producto (`productos.yaml`) → configuración (`configuracion_original.yaml` y `configuracion_efectiva.json` en la corrida) → corrida (`run_id`, `metadatos_corrida.json`) → datos (`manifiesto_corrida.json`: SHA-256 de cada archivo de entrada, commit y cambios locales) → reporte (`metadatos_reporte.json`, `docs/indice_reportes.yaml`). Conserve esa cadena en cualquier API que construya.

## 6. Límites y decisiones pendientes

Resumen (detalle y estado en `src/pensionadas/pendientes.yaml` y [`docs/ESTADO_ACTUAL.md`](docs/ESTADO_ACTUAL.md)):
- **Supuestos financieros no confirmados:**
  - el momento de las ventas por stop y de los reajustes a 63 sesiones (supuesto conservador; resultados **exploratorios**, P06);
  - la regla del stop (P06);
  - las comisiones, que se modelan en 0 con sensibilidad a 0.005 USD por acción (P02);
  - el control de volumen (P03);
  - las escisiones aproximadas (P01);
  - los dividendos abonados en la fecha ex, porque los Parquet no traen fecha de pago (impacto por medir, P15);
  - la convención y las fechas de KHATAR (P07).
- **Archivos originales ya no disponibles:** el README, los libros y los z-valores del motor Quality Momentum (P14). Su evidencia figura como «observada anteriormente, no verificable de nuevo».
- **Corridas consultables pero no regenerables:** TAVAN Experiment_1 (p. ej. 193040) y anteriores.
- **Decisiones del usuario:**
  - elegibilidad de SHPG (P04), que limita TAVAN v63 y KIVUN a 2015-12-01 → 2026-08-14;
  - exposiciones de ETF de KHATAR (P13);
  - reemplazo de SPY en los ejemplos (P08).
- **Licencias:** precios Sharadar vía Data Curator, KN US Equity Core y los archivos de los motores. No se redistribuyen sin autorización.

## 7. Instrucción de entrada para otro asistente de IA

Bloque para copiar. Orienta el trabajo de desarrollo y **no** es una dependencia de ejecución del sistema:

```text
Lee primero este documento, las instrucciones aplicables del repositorio y el estado vigente. Inspecciona las interfaces reales antes de proponer cambios. No supongas que los componentes propuestos están implementados. Mantén separados los productos, las versiones de estrategia y las corridas. Para integrar un frontend, consume los contratos existentes y conserva la lógica financiera en el backend. No modifiques reglas, pesos, fechas, costos ni métricas como parte de una tarea visual. Verifica los cambios con las pruebas correspondientes y documenta cualquier modificación del contrato. No hagas commit, push ni operaciones reales sin autorización.
```
