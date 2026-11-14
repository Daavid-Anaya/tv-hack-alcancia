# Arquitectura del backend

Paquete `pensionadas` (src/pensionadas). Python ≥ 3.12, numpy, polars, plotly (solo para el HTML) y pyyaml; lockfile `uv.lock`. Ninguna parte de la ejecución usa IA, agentes, prompts ni claves de modelos: las corridas son deterministas con la misma configuración y los mismos datos.

## Capas y módulos

| Capa | Módulo | Responsabilidad | Funciones públicas |
|---|---|---|---|
| Configuración | `config.py` | Lee y valida el YAML (USD, 70/30, rutas con rol explícito, benchmark KN, tasas) | `cargar_configuracion` |
| Adaptadores de datos | `datos.py` | Esquema Data Curator/Sharadar (Parquet) o `csv_ohlcv_ajustado` (CSV) → campos contables; DFF; KN; SHA-256 | `leer_instrumento`, `leer_instrumento_csv`, `leer_serie`, `ruta_serie`, `cargar_mercado`, `cargar_benchmark`, `cargar_escisiones`, `sha256_archivo` |
| Calendario | `calendario.py` | Sesiones NYSE por reglas documentadas | `sesiones_nyse`, `escribir_calendario`, `cargar_calendario` |
| Catálogo y elegibilidad | `catalogo.py`, `cartera.py` | Fichas actuales de tickers; regla del mandato; pesos históricos | `cargar_catalogo`, `elegibilidad_mandato`, `cargar_registro_instrumentos`, `cargar_pesos_historicos` |
| Validación histórica | `historico.py` | Casos por posición, cobertura por tenencia, eventos, tramo | `preparar`, `tabla_casos`, `diagnosticar`, `ejecutar` |
| Señales | `indicadores.py`, `experimentos.py` | EMA, SMA, MACD, momentum; prueba de no anticipación | `senal`, `comprobar_causalidad` |
| Objetivos | `politicas.py` | Control (`PesosHistoricos`), activa (`GestionActivaHistorica`), pasivos | métodos `objetivos` |
| Ejecución y contabilidad | `motor.py` | Bucle diario: interés, eventos, ejecución en apertura, valuación, conciliación | `simular` |
| Benchmarks | `benchmarks.py` | KN 100%, KN/efectivo 70/30, SPY opcional, tasa diaria | `control_kn`, `mezcla_serie`, `tasa_diaria` |
| Métricas | `metricas.py` | Rendimiento, riesgo, Sharpe/Sortino sobre DFF, TE/IR, alpha/beta HAC | `calcular`, `regresion_alpha_beta` |
| Atribución | `analisis.py` | Resultado por acción conciliado; datos del detalle por acción | `atribucion`, `datos_detalle` |
| Riesgo y reto | `cumplimiento.py` | Concentración (20%, top 5, HHI); matriz R01-R13 | `auditar_concentracion`, `matriz` |
| Orquestación | `corrida.py` | Prepara, ejecuta y completa (alpha/beta, concentración, matriz, re-hash de entradas); resumen de la corrida para el encabezado | `preparar`, `ejecutar`, `completar`, `resumen_corrida` |
| Infraestructura de corrida | `sesion.py` | Sesión preparada, validaciones, mercado configurado, métricas por tramo y sensibilidad, compartidas por `corrida` e `historico` (movidas sin cambios desde `corrida.py`; `corrida` las reexporta) | `SesionCorrida`, `cargar_mercado_configurado`, `validar_benchmark_y_calidad`, `referencias_benchmark`, `agregar_opcional` |
| Registro de productos | `productos.py`, `productos.yaml`, `config/<producto>_producto.yaml` | **Fuente única** de identificadores, nombres, capacidades (`gestion_activa`) y archivo de configuración de cada producto; `config.PRODUCTOS` y la CLI se derivan de él. Cada producto declara sus textos (evidencia, limitaciones, matriz, resumen) con marcadores `{clave}` | `ids`, `nombres`, `con_gestion_activa`, `ficha`, `configuracion_producto`, `formatear`, `pendientes` |
| Contratos | `contratos.py`, `contrato_producto.py` | `resultados.json` v1 por corrida; `producto.json` v2 común a los tres productos, construido desde archivos guardados con los textos del producto | `exportar`, `a_json`; `producto_desde_corrida`, `producto_sin_corrida`, `producto_configurado`, `detalle_desde_corrida`, `renombrar_detalle` |
| Exportación y presentación | `reporte.py`, `presentacion.py`, `graficos.py`, `flujo.py`, `flujo.yaml` | `reporte.py`: CSV de la corrida y delega el HTML. `presentacion.py`: HTML de 4 pestañas desde el contrato v2. `graficos.py`: estilo, tablas y figuras plotly compartidas (movidas sin cambios desde `reporte.py`). `flujo`: diagrama | `reporte.escribir`; `presentacion.renderizar`; `flujo.cargar/validar/svg` |
| Metadatos e índice de reportes | `indice.py`, `docs/indice_reportes.yaml` | `metadatos_corrida.json` (rutas relativas) en corridas nuevas; `metadatos_reporte.json` y `LEEME.txt` (estado al generarse) en reportes nuevos; índice central con un único vigente | `escribir_metadatos_corrida`, `registrar_reporte`, `vigente`, `validar_indice` |
| Interfaces | `api.py`, `cli.py` | API estable y línea de comandos; la API no depende de la CLI | `api.validar/simular/correr/reporte/auditar`; `pensionadas validar/correr/reporte/auditar/importar-pesos/calendario/flujo` |
| Auditoría de datos | `auditoria.py` | Inventario de solo lectura con roles y comparación de manifiestos | `auditar` |
| Fixture | `ejemplo_sintetico.py` | Datos SINTÉTICOS para pruebas e integradores | `crear` |

**Dependencias (2026-11-14, tras P4):** sin ciclos de importación, contando también las importaciones dentro de funciones. Lo comprueba `tests/test_estructura.py::test_sin_ciclos_de_importacion_ni_api_dependiente_de_cli`.
- `productos` no depende de otros módulos del paquete; `config`, `contrato_producto`, `cumplimiento`, `historico` y `cli` lo leen.
- `datos` → `calendario`; `motor` → `datos`, `indicadores`; `benchmarks` → `datos` (define `NOMBRE_KN`, antes repetido en `corrida` y `contrato_producto`).
- `sesion` → `benchmarks`, `metricas`, `cartera`, `config`, `datos`, `motor`; `historico` → `sesion` y módulos de cálculo; `corrida` → `sesion`, `historico`, `cumplimiento`.
- `presentacion` → `contrato_producto`, `contratos`, `graficos`, `flujo`, `metricas`, `regimenes`; `reporte` → `contratos`, `indice`, `presentacion`, `graficos`.
- `api` → `config`, `corrida`, `reporte`, `presentacion`, `indice`, `auditoria` (no `cli`); `cli` → `corrida`, `reporte`, `indice`, `productos`.
- Las importaciones diferidas que quedan (por ejemplo en `api` o `contrato_producto.producto_configurado`) solo evitan cargar módulos pesados; no ocultan ciclos.

El HTML depende del backend; el backend no depende del HTML. `presentacion.py` lee solo contratos y archivos guardados: no simula ni calcula reglas financieras, y no compara identificadores de producto. Las diferencias entre productos vienen del contrato y de `config/<producto>_producto.yaml`.

## Separación del frontend

Un frontend consume `producto.json` v2 (uno por producto) y los CSV de `reports/<run_id>/` (ver `CONTRATO_RESULTADOS.md` y `GUIA_INTEGRACION_FRONTEND.md`). `resultados.json` v1 es el contrato interno de la corrida. No debe recalcular rendimientos, métricas, señales ni límites. Para nuevas corridas invoca `pensionadas.api.correr(ruta_yaml)` o la CLI; no hay servidor web y no se propone uno.

## Rutas y entorno

Todas las rutas de la configuración son relativas a la raíz del proyecto (carpeta con `pyproject.toml`). Las funciones públicas reciben rutas explícitas. Excepciones conocidas:
- `resultados.json` y `configuracion_efectiva.json` guardan rutas absolutas del equipo donde se corrió;
- `productos.py` resuelve `config/…` relativo a la carpeta del repositorio, de modo que el paquete instalado fuera de `operacion/` no las encontraría **[I]**.

Ver `AUDITORIA_ARQUITECTURA.md`. Los datos licenciados (Sharadar vía Data Curator, KN US Equity Core de KaxaNuk) no se empaquetan: quien replique debe aportarlos con los mismos roles y esquemas (ver `GUIA_INTEGRACION_FRONTEND.md`).

## Errores y códigos de salida de la CLI

| Código | Significado | Excepciones |
|---|---|---|
| 0 | Éxito | — |
| 1 | `pensionadas flujo`: diagrama inconsistente con el código | — |
| 2 | Configuración, cartera o datos rechazados (no se simula) | `ErrorConfiguracion`, `ErrorCartera`, `ErrorDatos`, `CorridaBloqueada` en preparación |
| 3 | Corrida detenida: bloqueo o error de integridad (se escribe `BLOQUEADA.md`, nunca un reporte) | `CorridaBloqueada`, `ErrorIntegridad` |
