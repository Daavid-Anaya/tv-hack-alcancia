# Contratos de entradas y resultados

> **Metadatos adicionales (2026-11-14, no cambian los contratos):**
> - las corridas nuevas escriben `metadatos_corrida.json`, con rutas relativas a `operacion/`;
> - los reportes de `pensionadas reporte` escriben `metadatos_reporte.json` y `LEEME.txt`, con fecha, corridas de origen y estado **al generarse**;
> - el reporte vigente se consulta en `docs/indice_reportes.yaml`, que tiene exactamente uno vigente.
>
> Las corridas y los reportes anteriores no tienen estos archivos y no se modificaron.

Hay dos contratos.

| Contrato | Archivo | Versión | Alcance |
|---|---|---|---|
| **Producto (común)** | `producto.json` | **2.0.0** (`contrato_producto.SCHEMA_VERSION_PRODUCTO`) | Uno por producto (TAVAN, KIVUN, KHATAR), con o sin corrida. Es lo que consume el HTML y lo que debe consumir un frontend |
| Corrida | `resultados.json` | 1.0.0 (`contratos.SCHEMA_VERSION`) | Uno por corrida; se sigue escribiendo por compatibilidad y es la fuente del v2 |

Un cambio incompatible incrementa la versión mayor. FLUJO no es un producto y no tiene contrato.

## Entradas (roles explícitos en la configuración)

| Rol | Clave YAML | Esquema exigido | Unidades |
|---|---|---|---|
| Precios por instrumento | `datos.directorio_series` + `<TICKER>.parquet` | `datos.COLUMNAS` (esquema Data Curator/Sharadar) | USD; dividendos en acciones de hoy |
| Tasa | `datos.archivo_efectivo` | Parquet `m_date`, `rate` | tasa anual decimal, 7 días por semana |
| Benchmark | `datos.archivo_benchmark` | CSV `m_date`, `return` | rendimiento diario decimal |
| Calendario | `datos.calendario` | CSV `m_date` | sesiones NYSE |
| Pesos externos | `cartera.archivo` | CSV `ticker, fecha_rebalanceo, peso_objetivo` (suma 1 por fecha) | fracción del bloque invertido (× 0.70) |
| Eventos / escisiones | `cartera.archivo_eventos`, `datos.archivo_escisiones` | CSV con comentarios `#` | USD y acciones |
| Catálogo | `datos.catalogo` | Columnas de `catalogo.COLUMNAS` | — |
| Ficha del producto | `src/pensionadas/productos.yaml` | id, nombre, etiqueta, descripción, objetivo, motor | — |

## `producto.json` v2 (común a los tres productos)

| Campo | Contenido | Sin motor o sin corrida |
|---|---|---|
| `schema_version`, `product_id`, `nombre`, `etiqueta`, `descripcion`, `fuente_descripcion` | Identidad documentada | Igual |
| `objetivo` | Solo si está documentado | `null` + motivo |
| `estado`, `estado_etiqueta`, `estado_motivo`, `visualizable` | `sin_motor` (sin motor) · `motor_no_ejecutado` (configurado) · `corrida_bloqueada` · `completada_con_advertencias` (simulado con limitaciones) · `completada` (simulado). Se deriva de la existencia de la corrida, de `BLOQUEADA.md` y de las advertencias; **nunca del rendimiento** | `sin_motor`, `visualizable: false` |
| `motor` | id, versión, procedencia, hipótesis (texto, `fecha_formulacion`, `previa`) | `null` + motivo |
| `configuracion`, `restricciones`, `benchmark` | Configuración efectiva; reglas del reto y decisiones internas separadas; KN | `configuracion: null` |
| `corrida` | `run_id`, periodo, `rebalanceos_usados` / `rebalanceos_archivo`, cobertura, `version_datos`, `version_codigo`, `schema_origen` | `null` + motivo |
| `carteras[]` | `id`, `nombre`, `tipo` (`control` / `activa_experimental`), `reglas`, capital inicial y final, `metricas`, `alpha_beta_kn`, `efectivo_cierre`, `exposicion_cierre`, `concentracion`, `contribuciones`, conteos de operaciones y eventos | `[]` |
| `referencias[]` | KN y KN/efectivo con sus métricas | `[]` |
| `series` | `fechas`, `patrimonio_usd` por serie y `efectivo_fraccion` por cartera | `null` + motivo |
| `archivos` | Nombres de CSV y JSON grandes (operaciones, eventos, pesos, posiciones, regímenes, detalle) en la carpeta de la corrida | `null` |
| `regimenes` | Estadísticas | `null` |
| `cumplimiento[]` | R01-R13: `estado` ∈ {cumple verificado, parcial, no cumple, no verificado, no aplica}, evidencia, limitación, siguiente acción, `responsabilidad_externa`, página y origen | «no verificado», o «no aplica» con responsabilidad externa en R13 |
| `evidencia_tecnica` | Hipótesis, motor, datos y sesgos, ejecución, particiones, periodos observados, experimentos (incluidos los negativos), sensibilidad, descomposición, alpha, eventos, conciliación, pruebas, reproducibilidad, Lab, validaciones y rebalanceos excluidos | `null` + motivo |
| `advertencias`, `limitaciones`, `anexos`, `activacion` | Anexos: configuración original, manifiesto SHA-256, descargas que existen, decisiones, erratas y ejemplo técnico | Sin descargas; pasos de activación |
| `carteras[].nombre_en_archivos`, tipo `reproduccion_historica`, `anexos.alias_cartera`, `anexos.configuracion_producto` | Nombre con que la corrida guardó la cartera en sus CSV (si la configuración del producto la renombró) y explicación del alias. `reproduccion_historica`: pesos externos reproducidos sin capa propia, con reglas internas desconocidas (KHATAR) | Ausentes |
| `evidencia_tecnica.eventos_clasificacion`, `evidencia_tecnica.fuentes_externas` | Eventos confirmados con documento frente a abonos inferidos (conteo y USD); evidencia externa con enlace, documento, fechas, dato y lectura | Ausentes si el producto no declara registros |
| `pendientes[]` | Pendientes de `src/pensionadas/pendientes.yaml` que aplican al producto: `id`, `titulo`, `alcance`, `estado`, `detalle`, `corrida`, `siguiente_accion` (y `evidencia` si está resuelto). `estado` ∈ {`pendiente`, `parcial`, `resuelto`}; `parcial` (2026-11-14) es una ampliación compatible: sigue abierto, con avances verificados. **Todo estado distinto de `resuelto` es un pendiente abierto** | Igual |
| `supuestos` (opcional) | Supuestos explícitos no documentados por el motor externo (KHATAR: convención de pesos 0.99 × 0.70 sin normalizar, significado de las fechas, patrones inferidos). Presente solo si existen; no es un dato ausente | Ausente |
| `motivos_nulos` | Ruta JSON → motivo, para **cada** `null` | Siempre presente |

JSON estricto: sin NaN ni Infinity; ningún dato ausente se publica como cero ni con cifras de ejemplo. El detalle por instrumento va aparte, en `detalle_instrumentos.json` (`{"carteras": {nombre: {fechas, tickers: {ticker: {precio, operaciones, eventos, causal, retro}}}}}`).

## `resultados.json` v1 (por corrida)

Campos:
- `schema_version`, `run_id`, `generado`;
- `producto` (`etiqueta_visual` = etiqueta del registro, p. ej. «TAVAN | Quality Momentum»);
- `version_codigo`, `version_datos`, `parametros`, `convenciones`, `advertencias`, `validaciones`, `bloques`;
- `resumen`, `metricas`, `alpha_beta`, `curvas`, `efectivo`, `operaciones` (conteos), `eventos`;
- `contribuciones`, `regimenes`, `experimento`, `concentracion`, `cumplimiento`, `manifiesto` y `valores_nulos`.

Cada corrida escribe además los CSV:
- `metricas`, `alpha_beta`, `patrimonio`, `rendimientos`, `pesos`, `posiciones`;
- `operaciones` y `eventos` (columna `cartera`);
- `atribucion_por_accion*`, `concentracion`, `cumplimiento`, `sensibilidad`, `activa_sin_senal`, `casos_historicos`, `regimenes*`.

## Compatibilidad y conversión v1 → v2

`contrato_producto.producto_desde_corrida(carpeta)` construye el v2 **solo desde archivos guardados**, sin simular. Lo usan tanto las corridas nuevas como las guardadas.

| v2 | Fuente en una corrida v1 |
|---|---|
| `carteras`, `referencias`, `series` | `resultados.json` (`curvas`, `efectivo`, `metricas`, `alpha_beta`, `concentracion`, `contribuciones`) |
| `corrida.rebalanceos_*` | Fechas de `cartera_usada.csv` dentro del bloque «completo» |
| `cumplimiento` | `resultados.json.cumplimiento`; «fuera de alcance» → «no aplica» + `responsabilidad_externa: true` |
| `evidencia_tecnica` | `sensibilidad.csv`, `casos_historicos.csv`, `activa_sin_senal.csv`, `kn_core_verificacion.json`, el YAML del experimento (`config/`) y la ficha del producto |
| `detalle_instrumentos.json` | Si no existe (corridas anteriores a 2026-11-13 noche): se extrae del bloque `<script type='application/json' id='datos-detalle'>` que el backend incrustó en `reporte.html` |
| Estado `corrida_bloqueada` | Presencia de `BLOQUEADA.md` |

Las carpetas de corridas guardadas no se modifican: los v2 migrados se escriben en la carpeta del reporte (`productos/<pid>/`).

## Producto con motor integrado y sin corrida (`motor_no_ejecutado`)

`contrato_producto.producto_configurado(config.yaml)` construye el v2 desde la configuración y las entradas normalizadas. Intenta la preparación de la corrida (validación y carga de datos, **sin simular**) para registrar el bloqueo real. Mantiene `carteras: []`, `series: null` y `corrida: null`, cada uno con su motivo, y agrega `entradas_motor`:

| Campo | Contenido |
|---|---|
| `convencion`, `convencion_texto`, `formula` | Convención declarada y transformación aplicada |
| `fechas_senal`, `fechas_ejecucion` | Señales del motor y sesión de ejecución |
| `pesos_patrimonio`, `efectivo_objetivo` | Pesos objetivo × 0.70 por ejecución y efectivo resultante. Son entradas, no resultados |
| `tickers_riesgo`, `tickers_defensivos`, `patrones` | Patrones observados en los pesos (inferidos) |
| `elegibilidad` | Exposición subyacente, si no es acción estadounidense, y si hay serie local |
| `sin_serie_de_precios`, `bloqueo_validacion`, `posiciones_bloqueadas` | Bloqueo concreto |
| `control_comparativo`, `capa_tactica_adicional` | `null`, con su motivo |

El generador acepta una configuración YAML en lugar de una carpeta de corrida: `pensionadas reporte --khatar config/khatar_historico.yaml`.
