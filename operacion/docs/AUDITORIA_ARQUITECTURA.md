# Auditoría de arquitectura del módulo `operacion/` (2026-11-14)

**Alcance.** Inspección del código, la configuración, la documentación y las salidas. Se ejecutaron solo comprobaciones que no alteran datos ni resultados (§9). **Ningún archivo de código, configuración, datos, corrida, reporte o contrato se modificó.** Solo cambió documentación (§1).

**Marcas:** **[C]** comprobado (por inspección del archivo o por ejecución, según se indica); **[I]** inferido, sin verificación completa.

Este documento tiene tres partes:
- **1. Limpieza documental realizada**;
- **2-8. Hallazgos pendientes** (diagnóstico, mapa, hallazgos, información, ejecución, transferencia, prácticas);
- **10-14. Cambios de arquitectura o código propuestos para aprobación.**

---

## Diagnóstico ejecutivo

1. **Un programador puede instalar, probar y ejecutar el módulo sin conocer la conversación.**
   - Existen CLI y API, contratos versionados y una prueba sintética de extremo a extremo. Sin `../referencias` ni `../reports` pasan 80 pruebas (§9) **[C]**.
   - El HTML se genera desde contratos guardados, sin simular **[C]**.
2. **No se observaron red ni IA en la ejecución comprobada** (pruebas sintéticas, validación de configuraciones reales y diagrama), con un gancho de auditoría que bloqueaba la red. El único subproceso es `git` de solo lectura **[C]**. Una corrida completa con datos reales no se ejecutó en esta auditoría, porque implicaría un backtest nuevo: para ese recorrido la evidencia es estática **[I]**.
3. **Riesgos principales de mantenimiento:**
   - `operacion/` no está versionado **[C]**;
   - la identidad de producto está repetida en código y YAML;
   - los textos predeterminados del código describen TAVAN **[C]**;
   - hay ciclos entre módulos resueltos con importaciones diferidas, y la API depende de la CLI **[C]**;
   - las salidas de corrida guardan rutas absolutas del equipo **[C]**;
   - abundan los reportes intermedios, y el vigente solo se identifica por documentación **[C]**.
4. **No hace falta reescribir.** Bastan pocas correcciones localizadas (§10). El motor, la contabilidad, las métricas y los contratos se conservan (§14).

---

## 1. Limpieza documental realizada

**Respaldo previo.** Copia de los 25 Markdown con SHA-256, en la carpeta temporal de la sesión de trabajo (fuera del repositorio): `respaldo_md_20261114/` y `respaldo_md_20261114_hashes.txt`. Inventario inicial y final de `operacion/` y de la raíz con SHA-256 (§9).

### 1.1 Inventario y clasificación

| Clase | Documentos |
|---|---|
| Instrucciones vigentes (raíz, las descubren las herramientas) | `INSTRUCCIONES_OPERACION.md`, `ACTUALIZACION_OPERACION_PLAN.md`, `README.md` |
| Entrada y guías | `operacion/README.md`, `docs/GUIA_USO.md`, `docs/GUIA_INTEGRACION_FRONTEND.md`, `docs/ALTA_PRODUCTO.md` |
| Especificaciones y metodología | `docs/ARQUITECTURA_BACKEND.md`, `docs/CONTRATO_RESULTADOS.md`, `docs/ESTRUCTURA_HTML.md`, `docs/FLUJO_OPERACION.md` (+ `FLUJO_OPERACION_tabla.md`, generado), `docs/METODOLOGIA.md`, `docs/RETO_WEALTHTECH.md` |
| Estado y pendientes | `docs/ESTADO_ACTUAL.md` (resumen) y `src/pensionadas/pendientes.yaml` (fuente) |
| Decisiones y evidencia | `docs/REGISTRO_DECISIONES.md`, `docs/RESULTADOS_VERIFICACION.md`, `docs/AUDITORIA_DATOS.md`, `docs/REFERENCIAS_METODOLOGICAS.md`, `docs/CUMPLIMIENTO_RETO.md` (instantánea de TAVAN), `docs/EVIDENCIA_REQUERIDA_HISTORICO.md`, `docs/SOLICITUD_AUTOR_MOTOR_KHATAR.md`, y los manifiestos `docs/manifiesto_datos.csv` y `docs/cobertura_time_series.csv` (intactos) |
| Superados (archivados) | `DIAGNOSTICO_FASE0.md`, `SOLICITUD_PRECIOS_MOTOR.md`, `RETO_WEALTHTECH.md` de la raíz |

### 1.2 Movimientos y cambios

| Documento | Ubicación anterior | Nueva ubicación | Acción | Motivo |
|---|---|---|---|---|
| `DIAGNOSTICO_FASE0.md` | `operacion/docs/` | `operacion/docs/historico/` | Archivado (sin editar) | Diagnóstico inicial superado por D1-D66; nadie lo referenciaba |
| `SOLICITUD_PRECIOS_MOTOR.md` | `operacion/docs/` | `operacion/docs/historico/` | Archivado (sin editar) | ASN y EQR resueltos (R02); SHPG es decisión de mandato (P04) |
| `RETO_WEALTHTECH.md` | raíz | `operacion/docs/historico/RETO_WEALTHTECH_raiz_20261113.md` | Archivado (sin editar) | Duplicado de `docs/RETO_WEALTHTECH.md`, con rutas locales del usuario; se actualizaron sus referencias |
| `historico/README.md` | — | `operacion/docs/historico/` | Nuevo | Índice del archivo: motivo y documento sustituto |
| `README.md` (raíz) | raíz | raíz | Actualizado | Dirige a `operacion/`, al reporte vigente y al reto vigente |
| `operacion/README.md` | `operacion/` | `operacion/` | Reescrito | Entrada principal: estado real de KHATAR, prueba mínima comprobada, índice y orden de lectura; los comandos detallados se enlazan |
| `ESTADO_ACTUAL.md` | `docs/` | `docs/` | Reescrito | Resume y enlaza `pendientes.yaml`; tabla de reportes y corridas con estado; discrepancias del YAML registradas sin corregirlo |
| `GUIA_USO.md` | `docs/` | `docs/` | Actualizado | Sección KHATAR vigente; corregidas una ruta absoluta y un `cd` a la raíz equivocada; lista real de archivos por corrida (SHA-256, no md5) |
| `GUIA_INTEGRACION_FRONTEND.md` | `docs/` | `docs/` | Actualizado | `producto.json` v2 como contrato principal; `nombre_en_archivos`; datos de KHATAR; evidencia acotada sobre red; comandos enlazados a GUIA_USO (se quitó la copia) |
| `ARQUITECTURA_BACKEND.md` | `docs/` | `docs/` | Actualizado | Dependencias reales con ciclos diferidos; rol actual de `reporte.py`; configuración por producto; frontend sobre v2; excepciones de rutas |
| `METODOLOGIA.md` | `docs/` | `docs/` | Nota añadida | Guía de vigencia por sección; el contenido histórico no se reescribe |
| `CUMPLIMIENTO_RETO.md` | `docs/` | `docs/` | Nota añadida | Dónde está la matriz vigente por producto |
| `EVIDENCIA_REQUERIDA_HISTORICO.md` | `docs/` | `docs/` | Nota añadida | Sección B parcialmente superada; la sección A sigue como evidencia |
| `FLUJO_OPERACION.md` | `docs/` | `docs/` | Corregido | La versión de `flujo.yaml` es 3, no 2 |
| `REGISTRO_DECISIONES.md` | `docs/` | `docs/` | Marcas + D67 | D3, D31, D50 y D58 marcadas como reemplazadas o corregidas; D67 registra esta consolidación |
| `INSTRUCCIONES_OPERACION.md` | raíz | raíz | Actualizado | Alcance real de KHATAR, P13 pendiente, convención de pesos por producto, configuración por producto, índice; notas «Superado» en §1, §4.1, §6 y §14 sin borrar el texto original |
| `ACTUALIZACION_OPERACION_PLAN.md` | raíz | raíz | Actualizado | Sección de vigencia (cuatro pestañas, «no aplica», ASN y EQR, rutas, reto); notas en §6 y en el criterio 7 |
| `AUDITORIA_ARQUITECTURA.md` | — | `docs/` | Nuevo | Este documento |

**Sin fusiones de archivos.** Las guías se hicieron complementarias quitando las secciones duplicadas en vez de unir archivos:
- `README` → instalación, prueba mínima e índice;
- `GUIA_USO` → comandos;
- `GUIA_INTEGRACION_FRONTEND` → consumo de contratos.

**Fuentes principales por tema:**

| Tema | Fuente principal |
|---|---|
| Estado y reporte vigente | `ESTADO_ACTUAL.md` (pendientes: `pendientes.yaml`) |
| Comandos | `GUIA_USO.md` |
| Contratos | `CONTRATO_RESULTADOS.md` |
| HTML | `ESTRUCTURA_HTML.md` |
| Metodología | `METODOLOGIA.md` (§13 y §14) |
| Decisiones | `REGISTRO_DECISIONES.md` |
| Evidencia | `RESULTADOS_VERIFICACION.md` y `AUDITORIA_DATOS.md` |
| Alta de producto | `ALTA_PRODUCTO.md` |
| Diagrama | `src/pensionadas/flujo.yaml` |

**Conflictos documentados, no resueltos** (decisiones del usuario o cambios del YAML no autorizados):
- discrepancias de `pendientes.yaml` (P07 cita solo la corrida 212729; P09 cita un reporte antiguo; P12 usa el estado `parcial`, no documentado), en `ESTADO_ACTUAL.md`;
- P13 sigue sin decidir.

---

## 2. Mapa de carpetas y dependencias reales

### 2.1 Carpetas [C]

```text
Excess-Return-on-Pensionadas-/            (rama operacion; operacion/ sin versionar)
├── README.md, INSTRUCCIONES_OPERACION.md, ACTUALIZACION_OPERACION_PLAN.md
├── referencias/        datos y bibliografía (no versionados; .gitignore)
├── reports/            34 corridas históricas + auditorías + reporte_20261113_productos (no versionado)
└── operacion/
    ├── README.md, pyproject.toml, uv.lock, .venv/ (local)
    ├── src/pensionadas/   29 módulos (8,442 líneas) + productos.yaml, pendientes.yaml, flujo.yaml, reto_wealthtech.yaml
    ├── config/            29 archivos (ver abajo)
    ├── tests/             5 archivos, 101 pruebas
    ├── examples/          ejemplo_programatico.py
    ├── docs/              documentación + historico/ + manifiestos CSV
    └── reports/           2 corridas KHATAR + 8 reportes (no versionado)
```

`config/` mezcla cuatro clases de archivo **[C]**:

| Clase | Archivos |
|---|---|
| Configuraciones de corrida | `tavan*.yaml`, `khatar_historico*.yaml`, `*_ejemplo.yaml` |
| Configuración de producto | `khatar_producto.yaml` |
| Registros de datos y evidencia | `etf_elegibles.yaml`, `evidencia_etf.csv`, `eventos_etf_confirmados.csv`, `eventos_corporativos.csv`, `escisiones.csv`, `discrepancias_revisadas.csv`, `dividendos_oficiales_khatar.csv` |
| Derivados generados | `calendario_sesiones.csv`, `khatar_pesos_motor.csv`, `cartera_tavan*.csv`, `experimentos*.yaml` |

### 2.2 Importaciones entre módulos [C]

Importaciones de nivel de módulo, por grep de `from pensionadas`:

| Módulo | Depende de |
|---|---|
| `datos` | `calendario` |
| `motor` | `datos`, `indicadores` |
| `historico` | `analisis`, `benchmarks`, `experimentos`, `indicadores`, `kn_core`, `productos`, `regimenes`, `cartera`, `config`, `datos`, `motor`, `politicas` |
| `corrida` | `analisis`, `benchmarks`, `experimentos`, `indicadores`, `metricas`, `regimenes`, `cartera`, `config`, `datos`, `motor`, `politicas` |
| `contrato_producto` | `contratos`, `productos` |
| `presentacion` | `contrato_producto`, `contratos`, `flujo`, `metricas`, `regimenes`; utilidades privadas de `reporte` |
| `reporte` | `contratos`, `metricas`, `regimenes`, `config`, `corrida` |
| `cli` | `corrida`, `reporte`, `cumplimiento`, `cartera`, `config`, `datos`, `motor` |

**Importaciones diferidas (dentro de funciones) que evitan ciclos:**

| Desde | Hacia | Para qué |
|---|---|---|
| `corrida` | `historico` | — |
| `corrida` | `cumplimiento` | — |
| `cumplimiento` | `corrida` | `NOMBRE_KN` |
| `contrato_producto.producto_configurado` | `corrida`, `config`, `cartera` | — |
| `api` | `cli` | `resumen_corrida` |
| `api` | `reporte`, `presentacion` | — |
| `config` | `cartera` | `CONVENCIONES_PESOS` |
| `cartera` | `catalogo` | — |

---

## 3. Hallazgos

| Id | Hallazgo | Evidencia (archivo:línea o función) | Impacto |
|---|---|---|---|
| H1 | `operacion/` no está versionado | `git status`: `?? operacion/` [C] | Sin historial ni reversión fiable; todo refactor depende de copias locales |
| H2 | La identidad de producto está en tres lugares: `config.PRODUCTOS` y `PRODUCTOS_CON_GESTION_ACTIVA` (`config.py:20-24`), `productos.yaml` y una tupla fija en la CLI (`cli.py:126,154`); además `contrato_producto.py:476` usa «tavan» por defecto | [C] | Alta de producto propensa a olvidos; nombres pueden divergir |
| H3 | Los textos predeterminados describen TAVAN: evidencia en `contrato_producto.producto_desde_corrida` («16 candidatos», Sharadar, ANDV), filas R07, R08 y R11 en `cumplimiento.matriz`, y líneas de `cli.resumen_corrida`. Solo KHATAR tiene `config/<producto>_producto.yaml` | [C] | KIVUN heredaría textos de TAVAN al activarse (documentado en ALTA_PRODUCTO) |
| H4 | `reemplazos_texto` y `nombres_previos` parchean cadenas ya calculadas | `config/khatar_producto.yaml`; `contrato_producto._aplicar_configuracion_producto` [C] | Frágil: un cambio de redacción en el código rompe la sustitución en silencio |
| H5 | Rutas absolutas del equipo en las salidas | `resultados.json` y `configuracion_efectiva.json` de `reports/20261114-093709…` contienen `C:\Proyectos\…` [C]; `producto.json` v2 y el HTML no las tienen [C] | Corridas menos portables; no expone nombre de usuario |
| H6 | La API depende de la CLI (`api.correr` → `cli.resumen_corrida`) y la presentación importa utilidades privadas de `reporte.py` | `api.py:57`; `presentacion.py:24-35` [C] | Acoplamiento entre capas; el nombre `reporte.py` ya no describe su función |
| H7 | Ciclos entre módulos resueltos con importaciones diferidas | §2.2 [C] | Orden de importación frágil; dificulta pruebas aisladas |
| H8 | Módulos grandes con varias responsabilidades: `corrida` (867 líneas), `presentacion` (855), `contrato_producto` (773), `historico` (743) | `wc -l` [C] | Mantenimiento más lento; no es urgente |
| H9 | `productos.py` resuelve `configuracion_producto` como `RUTA_PRODUCTOS.parents[2] / "config/…"` | `productos.py` [C]; consecuencia [I] | Instalado fuera del repositorio no encontraría `config/`; hoy se usa como editable |
| H10 | Reportes intermedios y uno defectuoso conviven con el vigente; un homónimo en `../reports/` difiere del de `operacion/reports/` | `ls`; `diff -rq` [C] | Riesgo de usar un reporte equivocado; mitigado con la tabla de `ESTADO_ACTUAL` |
| H11 | El contrato v2 no incluye drawdown ni base 100: `presentacion` los calcula con `metricas.drawdown` | `presentacion.py:329`; `series` de `contrato_producto` [C] | Un frontend tendría que recalcularlos (riesgo bajo, pero es lógica financiera fuera del backend) |
| H12 | Pruebas de integración atadas a nombres de corrida concretos (`CORRIDA_REAL`, `CORRIDA_KHATAR`, `CORRIDA_DBC_OFICIAL`) | `tests/test_presentacion.py:15`, `tests/test_csv_etf.py:113,209` [C] | Se omiten sin esas carpetas; la prueba mínima no depende de ellas (§9) |
| H13 | `pyproject.toml` describe solo TAVAN y fija cotas mínimas; `uv.lock` fija las exactas | [C] | Instalación reproducible con `uv sync`; con pip las versiones pueden variar |
| H14 | `config/` mezcla configuraciones, registros de evidencia y derivados generados | §2.1 [C] | Cuesta saber qué se edita a mano y qué se genera |
| H15 | El reporte pesa unos 21.8 MB por la librería plotly incrustada y el detalle por instrumento | `ls -la` [C] | Abre localmente; pesado para compartir |
| H16 | La CLI escribe en la salida estándar (17 `print` en `cli.py`); no hay módulo de registro | grep [C] | Suficiente para el tamaño actual; los errores van a `BLOQUEADA.md` y `validaciones.csv`. No se registran secretos (no hay ninguno en el código) |

---

## 4. Ejecución autónoma y local

| Etapa | Requiere | Evidencia |
|---|---|---|
| **Instalación** | `uv`, Python ≥ 3.12 (entorno actual 3.14) y descarga desde PyPI de `numpy`, `polars` (+ `polars-runtime-32`), `plotly` (+ `narwhals`, `packaging`), `pyyaml` y `pytest` (+ `pluggy`, `iniconfig`, `colorama`, `pygments`) | `uv.lock`, `uv pip list` [C] |
| **Datos** | Locales en `../referencias/`: precios Parquet del Data Curator/Sharadar (licencia del usuario), CSV de los ETF (proveedor no declarado), KN US Equity Core (KaxaNuk), DFF (FRED, archivo local), catálogo TICKERS y pesos de los motores. Sin descarga automática | `config/*.yaml` (`datos.*`) [C] |
| **Ejecución** | Código y YAML locales. Subproceso `git` de solo lectura para la versión del código (`corrida._entorno`). Sin claves ni variables de entorno | Grep sin `urllib`, `requests`, `socket`, `os.environ`, `getenv` ni claves de IA [C, estático] |
| **HTML** | Ninguna red: plotly.js incrustado una vez (`include_plotlyjs`), sin `<script src>` ni hojas externas. Las URLs del archivo están dentro del bundle de plotly (mapas, licencias) o son enlaces de evidencia | `presentacion.py:63`; grep del HTML vigente [C]. Que plotly no carga esas URLs con los gráficos usados es [I] |

**Comprobación dinámica [C].** Se ejecutaron con `sys.addaudithook`, que bloquea `socket.connect`, `getaddrinfo`, `gethostbyname`, `sendto`, `urllib` y `http.client` y registra subprocesos:
- **Las 101 pruebas existentes desde una copia sin datos privados:** 80 pasan y 21 se omiten. Incluyen `api.correr` sintético de extremo a extremo, contratos y HTML. Eventos registrados: solo `git rev-parse` y `git status`.
- **`api.validar` sobre las tres configuraciones reales vigentes y la validación del diagrama:** sin intentos de red. Se registró un `socket.gethostname`: es local, sin tráfico, y lo emite `platform` desde una dependencia (dependencia indirecta).

**Límites de la evidencia.**
- No se ejecutó una corrida completa con datos reales, porque sería un backtest nuevo.
- La copia limpia reutiliza el mismo `.venv` y el paquete instalado en modo editable: no prueba una instalación desde cero.
- Funcionar sin red queda **comprobado para los recorridos ejecutados** y es **[I]** para `correr` con datos reales, cuyo código comparte con la corrida sintética la ruta `api.correr` → `corrida` → `motor` → `presentacion`.

---

## 5. Arquitectura de la información del HTML

**Orden comprobado [C].** Los tres productos siguen A → B → C → D (requisitos del reto, inversión, evidencia técnica, anexos), con ids `<pid>-a…d`. FLUJO va aparte y no es producto.

| Observación | Evidencia | Propuesta |
|---|---|---|
| La vista de inversión B de KHATAR incluye texto técnico | Supuestos y limitaciones, con `adjusted_close` y XLRE, en B1 [C] | Dejar en B un resumen de una línea por supuesto y llevar el detalle a C. Toca `presentacion` (propuesta P6) |
| Los textos de limitaciones y supuestos viven en tres sitios: `config/khatar_producto.yaml`, `METODOLOGIA §14` y `ESTADO_ACTUAL` | [C] | Fuente única: `khatar_producto.yaml` para el HTML y el contrato; `METODOLOGIA` para el razonamiento; `ESTADO_ACTUAL` solo enlaza |
| Los pendientes se ven en el HTML (D), en el contrato y en `ESTADO_ACTUAL` | [C] | Ya resuelto con `pendientes.yaml` como fuente; `ESTADO_ACTUAL` lo resume |
| Nombres consistentes entre pestañas: «TAVAN \| Quality Momentum», «KHATAR — reproducción de pesos históricos»; estados del contrato v2 iguales para los tres | [C] | Conservar |
| El reporte vigente no se puede identificar desde la carpeta | H10 | Propuesta P4 |

---

## 6. Transferencia a otro programador

| Tarea | ¿Posible sin esta conversación? | Dónde |
|---|---|---|
| Instalar | Sí | `operacion/README.md` |
| Ejecutar el ejemplo sintético | Sí, comprobado por las pruebas | README, `examples/` |
| Identificar los datos requeridos | Sí | `GUIA_INTEGRACION_FRONTEND.md` («Datos que debe aportar quien replique») |
| Validar una configuración | Sí | `GUIA_USO.md` |
| Ejecutar una corrida | Sí, con los datos | `GUIA_USO.md` |
| Regenerar un reporte desde resultados guardados | Sí | `GUIA_USO.md`, `ESTADO_ACTUAL.md` |
| Incorporar un producto | Parcial: hay que crear `config/<producto>_producto.yaml` y revisar los textos predeterminados de TAVAN (H3) | `ALTA_PRODUCTO.md` |
| Consumir JSON y CSV desde un frontend | Sí; ojo con `nombre_en_archivos` y con el drawdown no incluido (H11) | `CONTRATO_RESULTADOS.md`, `GUIA_INTEGRACION_FRONTEND.md` |
| Entender errores y limitaciones | Sí | `ARQUITECTURA_BACKEND.md` (códigos de salida), `GUIA_INTEGRACION_FRONTEND.md`, `ESTADO_ACTUAL.md` |

**Conocimiento que solo estaba en la conversación** y ahora está documentado:
- el bloqueo de los `.exe` por Windows Application Control (README);
- qué reporte es el vigente y cuáles son intermedios o defectuosos (ESTADO_ACTUAL);
- que KHATAR ya no está en preparación (README, instrucciones).

**Sigue sin documentar** (propuesta P1): cómo versionar `operacion/` sin incluir datos ni reportes. Hoy `.gitignore` ya excluye `reports/` y `referencias/`.

---

## 7. Buenas prácticas (evaluación proporcional al tamaño)

| Criterio | Estado | Observación |
|---|---|---|
| Responsabilidades y dependencias explícitas | Parcial | H6 y H7 |
| Cohesión | Parcial | H8; `reporte.py` mezcla exportación CSV con utilidades gráficas |
| Lógica financiera sin duplicar | Bien, salvo H11 | Métricas en `metricas.py`; `presentacion` reutiliza `metricas.drawdown` |
| Configuración separada del código | Parcial | H2, H3, H14 |
| Contratos versionados y documentados | Bien | v1 1.0.0 y v2 2.0.0; `motivos_nulos`; falta documentar los estados de `pendientes` |
| Validación y errores comprensibles | Bien | Códigos de salida 0, 1, 2 y 3; `BLOQUEADA.md`; mensajes con causa |
| Tipos, unidades y convenciones temporales | Bien | Type hints, USD explícito, señal al cierre y ejecución en apertura documentadas; DFF Act/360 |
| Pruebas de comportamiento y casos conocidos | Bien | 101 pruebas: motor con casos calculables, causalidad, contratos y HTML; mínima sin datos privados (80) |
| Dependencias fijadas y reproducibilidad | Bien | `uv.lock`; manifiesto SHA-256 por corrida |
| Registro sin secretos | Bien | No hay secretos; `print` en la CLI |
| Interfaces independientes del HTML y de la IA | Bien, salvo H6 | La API no usa HTML para calcular; ninguna IA |
| Comentarios con decisiones y supuestos | Bien | Docstrings explican convenciones; los comentarios de configuración citan decisiones |

No se recomiendan frameworks, servidor, base de datos ni capas nuevas: el tamaño (~8,400 líneas) no lo justifica.

---

## 8. Observaciones financieras fuera de alcance (no tratadas aquí)

- XLF/XLRE: distribución en especie simulada como efectivo equivalente (METODOLOGIA §14.3).
- Abonos acreditados en fecha ex, no de pago (§14.4).
- 1,758 abonos de KHATAR inferidos del `adjusted_close`.
- Supuestos de KHATAR sin confirmar: suma 0.99 escalada × 0.70 y significado de las fechas (P07).
- P13 sin decidir.
- Volumen sin verificar (P03); comisiones no confirmadas (P02); escisiones aproximadas en TAVAN (P01); SHPG (P04).

---

## 9. Verificación de esta auditoría

**Ejecutado (no altera datos ni resultados):**

| Comprobación | Resultado |
|---|---|
| Pruebas desde una copia de `src/`, `tests/`, `config/`, `docs/` y `examples/`, sin `../referencias` ni `../reports`, con la red bloqueada | **80 pasan, 21 se omiten**; solo subprocesos `git` |
| `api.validar` de `tavan_historico_2015_ema.yaml`, `khatar_historico.yaml` y `khatar_historico_dbc_oficial.yaml`, con la red bloqueada | Aprobadas, con 5 validaciones aprobadas y 4 advertencias cada una; sin red |
| `flujo.validar` | Diagrama consistente con el código |
| `python -m pensionadas --help` y la ayuda de los 7 subcomandos | Coinciden con los comandos documentados |
| `uv run python -m pytest -q` sobre `operacion/`, con datos | Ver §9.1 |
| Enlaces relativos de los Markdown editados | Ver §9.1 |
| Inventario SHA-256 inicial frente a final | Ver §9.1 |

**Revisado solo por inspección:**
- que una corrida completa con datos reales no use red;
- que plotly no cargue recursos remotos en el navegador;
- la instalación limpia desde PyPI.

### 9.1 Resultados finales

- **`uv run python -m pytest -q -p no:cacheprovider`** en `operacion/`, con datos: **101 aprobadas** [C].
- **Enlaces relativos:** 44 enlaces relativos de formato Markdown revisados en los Markdown vigentes y en `historico/README.md`; **ninguno roto** [C]. Los documentos archivados no se revisaron: se conservan sin editar.
- **Inventario SHA-256** de `operacion/` (sin `.venv`, cachés ni `__pycache__`) y de los archivos de la raíz, antes y después:
  - 209 archivos al inicio. Quedan sin cambios todos los que no son Markdown: código, configuración, pruebas, corridas, reportes, contratos y manifiestos.
  - Cambios, **todos en `.md`**:
    - 13 modificados;
    - 5 nuevos (este documento, `historico/README.md` y los 3 archivados);
    - 3 retirados de su ruta anterior por archivo. Los archivados conservan exactamente el mismo SHA-256.
  - **Ningún archivo que no sea Markdown cambió** [C].
- **`git status`:** sin commit. Solo aparecen como modificados `README.md` y `.gitignore` (este último ya lo estaba antes de la auditoría); el resto está sin versionar.

---

## 10. Propuestas (para aprobación; no implementadas)

Esfuerzo: S (< 2 h), M (medio día), L (1-2 días).

| Id | Prioridad | Problema | Cambio mínimo | Beneficio | Esfuerzo | Riesgo |
|---|---|---|---|---|---|---|
| **P1** | Imprescindible | H1 | Versionar `operacion/` (código, config, docs y pruebas; **sin** `reports/` ni datos) en la rama `operacion`, cuando lo autorice el usuario | Historial, revisión y reversión | S | Bajo; revisar antes que no entren rutas personales (el archivo `historico/RETO_WEALTHTECH_raiz_20261113.md` tiene rutas locales) |
| **P2** | Imprescindible | H2, H3 | Un solo registro de productos: derivar `config.PRODUCTOS`, la gestión activa y las opciones de la CLI de `productos.yaml`. Crear `config/tavan_producto.yaml` con los textos de TAVAN que hoy son predeterminados; un producto sin archivo recibe textos neutros («no documentado») | Altas sin editar código; KIVUN no hereda TAVAN | M | Bajo: el contrato de TAVAN debe salir idéntico (criterio §12) |
| **P3** | Imprescindible | H12 (y punto 5 del usuario) | Separar explícitamente la **prueba mínima reproducible** (fixture sintético, sin datos privados) de las de integración con datos: marcador `pytest -m integracion` o carpeta `tests/integracion/`, y documentar el comando de la mínima en el README. Opcional: verificación de red con `sys.addaudithook` como prueba | Comprobación básica explícita, independiente de corridas privadas | S | Bajo |
| **P4** | Conveniente | H6, H7 | Mover `NOMBRE_KN` a `benchmarks`; mover `resumen_corrida` de `cli` a `corrida` o `reporte`; mover las utilidades gráficas de `reporte.py` a `graficos.py` (o a `presentacion`). Sin cambiar firmas públicas de `api` | Rompe ciclos y la dependencia API→CLI | M | Bajo |
| **P5** | Conveniente | H5, H9 | En salidas **nuevas**, guardar las rutas relativas a `operacion/` en un campo adicional (sin quitar ni cambiar los campos v1); resolver `configuracion_producto` con una ruta de raíz configurable | Corridas portables y paquete usable fuera del repositorio | M | Bajo; no toca corridas guardadas |
| **P6** | Conveniente | H4, §5 | Sustituir `reemplazos_texto` por textos parametrizados por `tipo` de cartera en matriz y evidencia; en B, solo el resumen de supuestos y el detalle en C | Menos fragilidad; vista de inversión más legible | M | Medio: cambia textos del HTML (no cifras) |
| **P7** | Conveniente | H10 | `pensionadas reporte` escribe en cada carpeta un `LEEME.txt` con fuentes, `run_id` y fecha, y el estado vigente se declara en `ESTADO_ACTUAL` (o en un `reports/INDICE.yaml` mantenido a mano) | Identificar el vigente sin abrir documentos | S | Bajo |
| **P8** | Opcional | H11 | Añadir series derivadas (drawdown, base 100) al contrato v2 como campos **nuevos** (versión 2.1.0, compatible) | El frontend no recalcula | S | Bajo |
| **P9** | Opcional | H14 | Subcarpetas `config/corridas/`, `config/productos/`, `config/registros/` y `config/generados/` | Claridad | M | Medio: muchas referencias (§11) |
| **P10** | Opcional | H8 | Dividir `corrida.py` y `presentacion.py` por responsabilidad cuando haya que tocarlos | Mantenimiento | L | Medio |

---

## 11. Árbol objetivo mínimo y flujo de información

**Árbol objetivo.** Solo cambia lo marcado con ★. Todo lo demás se conserva.

```text
operacion/
├── README.md                    entrada principal (hecho)
├── src/pensionadas/
│   ├── graficos.py              ★ P4: utilidades gráficas hoy privadas en reporte.py
│   └── (resto sin mover)
├── config/
│   ├── tavan_producto.yaml      ★ P2 (junto a khatar_producto.yaml)
│   └── (P9, opcional: corridas/, productos/, registros/, generados/)
├── tests/                       ★ P3: marcador o subcarpeta de integración
├── docs/ + docs/historico/      (hecho)
└── reports/                     ★ P7: LEEME.txt por carpeta de reporte
```

**Referencias afectadas y compatibilidad:**
- **P4:** `presentacion.py` importa de `graficos` en lugar de `reporte`. `reporte.py` puede reexportar los nombres durante una versión. `api` no cambia de firma.
- **P9:** cambian rutas en los YAML (`cartera.archivo`, `datos.*`), en `productos.yaml` (`configuracion_producto`), en pruebas (`RAIZ / "config" / …`), en la documentación y en el CLI (`--destino config/calendario_sesiones.csv`). Las corridas guardadas conservan su `configuracion_original.yaml` y no se ven afectadas. Compatibilidad: el cargador puede aceptar la ruta antigua con aviso durante una versión.

**Flujo de información (vigente, sin cambios):**

```text
YAML + ../referencias ─► config.cargar ─► corrida.preparar (datos, cartera, validaciones)
   ─► motor.simular (diario: interés → eventos → ejecución en apertura → valuación)
   ─► corrida.completar (métricas, alpha/beta, concentración, matriz)
   ─► reporte._exportar (resultados.json v1 + CSV) ─► contrato_producto.producto_desde_corrida (producto.json v2)
   ─► presentacion.renderizar (HTML de 4 pestañas)        frontend ◄─ producto.json v2 + CSV
```

---

## 12. Plan de migración (tras aprobación), compatibilidad y reversión

| Paso | Contenido | Comprobación de salida |
|---|---|---|
| 0 | **P1**: commit inicial de `operacion/`, o copia fechada si el usuario no quiere commit | `git status` limpio, o copia con hashes |
| 1 | **P3**: separar la prueba mínima | La mínima pasa sin datos privados; las de integración, con datos |
| 2 | **P2**: registro único de productos + `tavan_producto.yaml` | Criterios §13 |
| 3 | **P4**: ciclos y API→CLI | Criterios §13 |
| 4 | **P7**: `LEEME.txt` en reportes nuevos | El reporte nuevo contiene su `LEEME.txt` |
| 5 | Convenientes u opcionales que se aprueben (P5, P6, P8, P9, P10) | Criterios §13 |

**Reversión.**
- Con P1, un `git revert` del paso.
- Sin P1, restaurar la copia fechada del paso 0.
- Cada paso va en un cambio separado.
- Ningún paso modifica `../referencias`, `../reports` ni las corridas de `operacion/reports`.

---

## 13. Criterios para comprobar que ningún resultado financiero cambia

1. `uv run python -m pytest -q` con y sin datos: los mismos aprobados y omitidos que antes del paso (hoy 101 y 80/21).
2. **Contratos de las corridas guardadas.**
   - Regenerar `producto.json` de TAVAN (193040) y de KHATAR (093709 y 212729) con `pensionadas reporte` en una carpeta nueva.
   - Compararlos con los del reporte vigente por igualdad JSON. Solo pueden variar los textos que el paso cambie a propósito, en una lista declarada antes del paso.
   - **Cero diferencias** en `carteras[].metricas`, `alpha_beta_kn`, `capital_final_usd`, `series` y `cumplimiento[].estado`.
3. **Corrida sintética:**
   - `resultados.json` del fixture antes y después: métricas, operaciones y eventos idénticos;
   - el `run_id` puede cambiar si cambia el hash de la configuración.
4. `api.validar` de las configuraciones vigentes: mismos estados y conteos.
5. `pensionadas flujo`: el diagrama sigue consistente.
6. Inventario SHA-256 de `../referencias`, `../reports` y `operacion/reports/<corridas>` sin cambios.
7. Si un paso exige una corrida real nueva, solo con autorización: comparar `metricas.csv`, `operaciones.csv` y `eventos.csv` celda a celda con la corrida guardada, con tolerancia 0.

---

## 14. Componentes que conviene conservar como están

- El **motor** (`motor.py`): orden diario documentado, ejecución en apertura, conciliación y bloqueo ante anomalías.
- **`metricas.py`**: Sharpe y Sortino sobre DFF y alpha/beta con Newey-West.
- **Adaptadores de datos** (`datos.py`, Parquet y CSV), con rechazo de fuentes mezcladas.
- **Contratos:** v1 y v2 con `motivos_nulos`; construcción del v2 desde archivos guardados, sin simular.
- **Manifiesto SHA-256** y re-hash de entradas al terminar la corrida.
- **CLI y API actuales** (firmas), con códigos de salida 0, 1, 2 y 3.
- **`flujo.yaml`** como fuente única del diagrama, con validación contra el código.
- **`pendientes.yaml`** como fuente única de pendientes.
- **Registros de evidencia** de KHATAR: `evidencia_etf.csv`, `eventos_etf_confirmados.csv` y `discrepancias_revisadas.csv`.
- **Fixture sintético** (`ejemplo_sintetico.py`) y pruebas de casos calculables a mano.
- **HTML autocontenido** de cuatro pestañas con plantilla común A/B/C/D.

---

## 15. Las cinco recomendaciones principales

1. **P1, versionar `operacion/`.** Sin historial, cualquier mejora es difícil de revisar y revertir.
2. **P3, separar y documentar la prueba mínima reproducible sin datos privados.** Hoy existe de hecho (80 pruebas), pero mezclada con las de integración.
3. **P2, un solo registro de productos y un archivo de producto para TAVAN.** Evita que KIVUN herede textos de TAVAN y elimina listas de productos en el código.
4. **P4, romper los ciclos y la dependencia API→CLI** y dar a las utilidades gráficas un módulo propio.
5. **P7 + P5, identificar el reporte vigente desde la carpeta y guardar rutas portables** en las salidas nuevas, sin tocar las existentes.

---

## 16. Implementación de P2, P3, P4 y P5 (2026-11-14, aprobada por el usuario)

P1 (versionar) **no** se implementó: no hay commit ni push.

**Respaldo persistente** previo: `C:\Proyectos\respaldos_pensionadas\20261114_102103_antes_p2_p5\`.
- Contiene `operacion/` sin `.venv`, cachés ni `reports/`, y los archivos de la raíz.
- Inventarios: `INVENTARIO_SHA256.txt` (101 archivos copiados) y `REFERENCIAS_NO_COPIADAS.txt` (reportes con SHA-256; datos con tamaño y fecha).
- Línea base de comparación: contratos regenerados de TAVAN 193040, KHATAR 093709 y 212729 y KIVUN, más una corrida sintética.
- `comparar_con_linea_base.py`: separa diferencias financieras de las de texto o metadatos.

| Propuesta | Estado | Cambio | Hallazgo |
|---|---|---|---|
| **P3** pruebas | Hecha | Marcador `integracion` (`pyproject.toml`) en las 21 pruebas que necesitan datos privados o corridas guardadas. `tests/test_estructura.py` impide un `skipif` sin el marcador | H12 resuelto |
| **P2** registro único | Hecha | `productos.yaml` declara `capacidades.gestion_activa` y `configuracion_producto` (obligatorio) para los tres productos. `config.PRODUCTOS` y `PRODUCTOS_CON_GESTION_ACTIVA` se derivan del registro; la CLI toma sus opciones de `productos.ids()`; `contrato_producto` ya no supone «tavan». Los textos de TAVAN pasaron sin cambios a `config/tavan_producto.yaml` (marcadores `{clave}` para lo calculado); KIVUN declara `config/kivun_producto.yaml` (vacío) y lo no declarado recibe textos neutros | H2 y H3 resueltos; H4 (`reemplazos_texto`) sigue, P6 no aprobada |
| **P4** dependencias | Hecha | `sesion.py` (19 definiciones movidas sin cambios desde `corrida.py`, que las reexporta) rompe corrida↔historico. `NOMBRE_KN` vive solo en `benchmarks` (antes repetido en `corrida` y `contrato_producto`), lo que rompe corrida↔cumplimiento. `graficos.py` (13 definiciones movidas desde `reporte.py`, que las reexporta) rompe presentacion↔reporte. `resumen_corrida` pasó a `corrida` (la CLI lo reexporta), lo que elimina API→CLI | H6 y H7 resueltos; prueba sin ciclos (AST, incluidas importaciones diferidas) |
| **P5** reportes y rutas | Hecha | `indice.py`: `metadatos_corrida.json` (rutas relativas) en corridas nuevas; `metadatos_reporte.json` y `LEEME.txt` (estado al generarse) en reportes nuevos; índice central `docs/indice_reportes.yaml` con un solo vigente (`pensionadas reporte --vigente`). Corridas y reportes anteriores sin tocar | H5 mitigado (los contratos v1 conservan rutas absolutas por compatibilidad); H10 resuelto |

**Pendientes del YAML:**
- P07 cita la corrida vigente 093709;
- P09 aclara que ningún reporte posterior se revisó manualmente;
- `parcial` (P12) queda documentado como ampliación compatible (`productos.ESTADOS_PENDIENTE`, validado al cargar).
- P13 no se tocó.

**Comparación antes y después** (comparador sobre la línea base) [C]:
- **Corrida sintética nueva frente a la base:**
  - `metricas.csv`, `operaciones.csv`, `posiciones.csv`, `pesos.csv`, `patrimonio.csv`, `rendimientos.csv`, `eventos.csv`, `sensibilidad.csv`, `concentracion.csv`, `cumplimiento.csv`, `alpha_beta.csv` y los demás CSV, **idénticos byte a byte**;
  - `resultados.json` idéntico, sin contar identificadores, fechas de generación y rutas;
  - archivo nuevo: `metadatos_corrida.json`.
- **Contratos v2 regenerados** (TAVAN 193040, KHATAR 093709 y 212729): **cero diferencias financieras** (métricas, alpha/beta, capital final, series, efectivo, concentración, contribuciones, eventos, operaciones y estados de cumplimiento). `detalle_instrumentos` idéntico.
- **Diferencias permitidas:**
  - textos de P07 y P09 en `pendientes[]`;
  - `anexos.configuracion_producto` en TAVAN (KHATAR ya lo tenía).
- **Reporte nuevo `reports/reporte_20261114_registro_unico/`**, vigente en el índice, frente al anterior vigente: mismas diferencias, nada más; `detalle_instrumentos.json` idéntico byte a byte.

**Pruebas:**
- mínima (`-m "not integracion"`): **86 aprobadas**, 0 omitidas; también sin `../referencias` ni `../reports`;
- integración (`-m integracion`): **21 aprobadas** con datos; sin datos, 21 omitidas con su motivo;
- total: **107**.
- Diagrama (`pensionadas flujo`, versión 4): consistente.

**Quedan pendientes (no aprobados):**
- P1 (versionar);
- P6 (sustituir `reemplazos_texto` y simplificar la vista B de KHATAR);
- P8 (drawdown en el contrato);
- P9 (subcarpetas de `config/`);
- P10 (dividir módulos grandes);
- las observaciones financieras del §8.

