# Guía de integración con un frontend

> El módulo vive en `operacion/`: ejecute los comandos desde esa carpeta. Si la política del sistema bloquea los ejecutables del entorno, use `uv run python -m pensionadas …` y `uv run python -m pytest`.

## Instalación y comandos

Instalación, prueba mínima y comandos: [`../README.md`](../README.md) y [`GUIA_USO.md`](GUIA_USO.md). Esta guía solo cubre la integración.

Desde Python:

```python
from pensionadas import api
resultado = api.correr("config/tavan_historico_2015_ema.yaml")   # ResultadoCorrida
resultado.ruta_json, resultado.ruta_html, resultado.run_id
salida = api.simular("config/tavan_historico_2015_ema.yaml")    # en memoria, sin escribir archivos
api.reporte({"tavan": "reports/<run_id>"}, "reports/reporte_<fecha>")   # 4 pestañas desde corridas guardadas

from pensionadas import contrato_producto
paquete = contrato_producto.producto_desde_corrida("reports/<run_id>")   # contrato v2 (dict) sin simular
vacio = contrato_producto.producto_sin_corrida("kivun")                  # producto en preparación
```

## Esquema de integración

```
YAML + datos locales ──► api.correr / `pensionadas correr` ──► reports/<run_id>/  (resultados.json v1, producto.json v2,
                                                                  detalle_instrumentos.json, CSV, reporte.html)
reports/<run_id>/ (uno por producto) ──► api.reporte / `pensionadas reporte` ──► reports/reporte_<fecha>/index.html
                                                                                 + productos/<pid>/producto.json
                         frontend (lectura de producto.json + CSV, sin recalcular) ◄──┘
```

- **Contrato principal:** un `producto.json` v2 por producto (`schema_version` 2.0.0; comprobar la versión mayor). Es el mismo para TAVAN, KIVUN y KHATAR: un componente de producto, no tres. `resultados.json` v1 es el contrato interno por corrida y la fuente del v2; un frontend nuevo no debería leerlo directamente.
- Decidir la vista por `estado` y `visualizable`, nunca por el signo de los rendimientos. Con `visualizable: false`, mostrar «Producto en preparación», métricas «No disponible» y el aviso «Sin resultados: pendiente de integrar y ejecutar el motor»; no dibujar curvas.
- Cada `null` tiene su motivo en `motivos_nulos[ruta]`: mostrarlo, nunca sustituirlo por cero.
- Curvas: `series.fechas` + `series.patrimonio_usd[serie]`; base 100 = valor / capital inicial × 100. Colores fijos: KN gris, activa EXPERIMENTAL naranja, control o reproducción (`tipo` `control` o `reproduccion_historica`) azul.
- Operaciones, pesos y regímenes: CSV de `archivos` en la carpeta de la corrida, filtrando por `cartera`.
  - Si la cartera trae `nombre_en_archivos`, filtrar por ese valor: es el nombre con que la corrida la guardó, por ejemplo en la corrida 212729 de KHATAR.
  - Los CSV son grandes: paginar por cartera y año en el cliente o servirlos como archivos estáticos. No mezclar carteras ni productos.
- Supuestos y eventos (si el producto los declara): `supuestos`, `evidencia_tecnica.eventos_clasificacion` (confirmados frente a inferidos) y `evidencia_tecnica.fuentes_externas`.
- Detalle por instrumento: `detalle_instrumentos.json`.
- Reporte vigente: leer `docs/indice_reportes.yaml` (exactamente un `estado: vigente`). No deducirlo de la carpeta más reciente ni de un `LEEME.txt`.
- Rutas portables de una corrida nueva: `metadatos_corrida.json` (relativas a `operacion/`).
- Cumplimiento: `cumplimiento[]` por requisito, con estado, evidencia, limitación y `responsabilidad_externa`. Nunca un «cumple» global ni una certificación del reto.
- Sin botones de inversión ni lenguaje de cuenta real; mostrar la etiqueta EXPERIMENTAL y las limitaciones tal como vienen.
- Componentes recomendados, iguales a los del HTML (`docs/ESTRUCTURA_HTML.md`): A requisitos, B1-B5 vista de inversión, C evidencia, D anexos.

## Datos que debe aportar quien replique

| Dato | Fuente | Nota |
|---|---|---|
| Precios por instrumento | KaxaNuk Data Curator con proveedor Sharadar (licencia del usuario) | Esquema de `datos.COLUMNAS` |
| Catálogo de tickers | Tabla TICKERS de Sharadar | Foto actual, no point-in-time |
| KN US Equity Core | KaxaNuk (archivo de rendimientos diarios) | Benchmark del reto |
| DFF | FRED (serie pública DFF) | Parquet `m_date`, `rate` |
| Pesos del motor externo de TAVAN | Libro `Experiment_1/quality_momentum` | CSV de rebalanceos |
| Pesos del motor de KHATAR | `motor_trend-vol-guard.csv` (formato ancho; se importa con `importar-pesos`) | Supuestos sin confirmar (P07) |
| Precios de los 19 ETF de KHATAR | CSV `date,open,high,low,close,volume,adjusted_close` aportados por el usuario; proveedor no declarado | Esquema `datos.COLUMNAS_CSV`; dividendos y splits inferidos |

No se empaquetan datasets, libros ni claves.
- **Instalación (`uv sync`):** descarga paquetes de PyPI.
- **Corrida con datos locales:** en las comprobaciones de la auditoría no hubo conexiones de red; el único subproceso fue `git` de solo lectura. Alcance y límites de esa evidencia: `AUDITORIA_ARQUITECTURA.md` §4.

## Errores frecuentes

| Mensaje | Causa | Acción |
|---|---|---|
| `no tiene el esquema data_curator_sharadar; faltan columnas` | Parquet con otro esquema | Regenerar con el Data Curator o adaptar `datos.COLUMNAS` con revisión |
| `datos.archivo_benchmark: no existe` | Ruta relativa a la raíz incorrecta | Revisar la ruta respecto a la carpeta con `pyproject.toml` |
| `KN US Equity Core no tiene dato publicado para la sesión …` | Serie KN más corta que el periodo | Ajustar `fechas` o actualizar KN |
| `Discrepancias de precios dentro de tenencias …` | Escisión, error del ajustado del proveedor o distribución inferida > 5% sin tratamiento | Documentar con fuente en `config/escisiones.csv`, `config/discrepancias_revisadas.csv` o `config/eventos_etf_confirmados.csv`, o reportar al proveedor |
| `Entradas modificadas durante la corrida` | Archivos cambiados mientras corría | Repetir con datos estables |
| `fuera del registro de instrumentos elegibles (domicilio …)` | Instrumento fuera del mandato (p. ej. SHPG) | Decisión del usuario; no se amplía en silencio |
