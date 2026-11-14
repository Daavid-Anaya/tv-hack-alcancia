# Alta de un producto (KIVUN, KHATAR u otro)

Objetivo: cuando llegue el motor de un producto, llenar su pestaña con la misma plantilla y el mismo contrato que TAVAN, **sin cambiar el HTML ni el código de presentación**. Hasta entonces el producto aparece «en preparación» y no se inventan reglas, posiciones ni resultados.

## Insumos necesarios

| # | Insumo | Formato | Dónde |
|---|---|---|---|
| 1 | Pesos externos y fechas de rebalanceo | CSV `ticker, fecha_rebalanceo, peso_objetivo`; suma 1 por fecha, sin efectivo | Ruta en `cartera.archivo` |
| 2 | Identidad y versión del motor | id, versión, procedencia, hipótesis con fecha de formulación (o `null` + motivo) | `src/pensionadas/productos.yaml` → `motor` |
| 3 | Convención de pesos y efectivo | `cartera.convencion_origen: suma_1_sin_efectivo`; `suma_objetivo: 0.70` (decisión interna) | YAML del producto |
| 4 | Universo y restricciones | Tickers US Equity/ETF en USD con serie en `Time_Series`; eventos corporativos con fuente | Registro (`catalogo`, `etf_elegibles.yaml`) y `config/eventos_corporativos.csv` |
| 5 | Reglas tácticas (si las hay) | `config/experimentos_<producto>.yaml` en `modo: fijo`, fijado y fechado antes de correr | `gestion_activa` del YAML; habilitar el producto en `PRODUCTOS_CON_GESTION_ACTIVA` solo con reglas aprobadas |
| 6 | Datos y fechas de señal y ejecución | Calendario NYSE, DFF, KN publicado; señal al cierre previo al rebalanceo, ejecución con retraso ≥ 1 | `datos` del YAML (roles explícitos) |
| 7 | Validación y primera corrida | `pensionadas validar` sin rechazos; `pensionadas correr` | `reports/<run_id>/` |

## Procedimiento

1. Completar la ficha en `productos.yaml`: `motor` deja de ser `null`; se agrega la hipótesis con su fecha. El objetivo solo si está documentado.
2. Copiar `config/tavan_historico_2015_ema.yaml` a `config/<producto>_historico.yaml` y ajustar `producto`, `nombre_corrida`, `cartera.archivo`, fechas y particiones. Sin capa táctica: `gestion_activa.habilitada: false`.
3. Validar: `uv run python -m pensionadas validar --config config/<producto>_historico.yaml`. Cada caso pendiente se resuelve con evidencia o se decide; nunca se rellena un precio ni se elimina un instrumento.
4. Correr: `uv run python -m pensionadas correr --config config/<producto>_historico.yaml`. La carpeta de la corrida trae `resultados.json`, `producto.json` v2, `detalle_instrumentos.json`, los CSV y su `reporte.html`.
5. Reporte conjunto, sin volver a simular:
   ```
   uv run python -m pensionadas reporte --tavan reports/<run_tavan> --kivun reports/<run_kivun> --destino reports/reporte_<fecha>
   ```
6. Actualizar `docs/ESTADO_ACTUAL.md` y `docs/CUMPLIMIENTO_RETO.md` con la corrida nueva.

## Qué cambia en la pestaña

- **Estado:** de «sin motor» a «simulado» o «simulado con limitaciones», según las advertencias de la corrida. Nunca depende del signo del rendimiento.
- **B:** muestra carteras, curvas frente a KN, riesgo y composición, y el detalle por instrumento.
- **C y D:** se llenan con la evidencia y las descargas de esa corrida.
- **Corrida bloqueada:** `BLOQUEADA.md` en la carpeta; la pestaña muestra «corrida bloqueada» con el motivo.

## Qué no se hace

- No se trasladan parámetros, pesos ni resultados de TAVAN a otro producto.
- Las corridas de ejemplo (`config/kivun_ejemplo.yaml`, `config/khatar_ejemplo.yaml`) no se convierten en resultados oficiales: solo se citan como ejemplo técnico en el anexo.
- No se modifica `presentacion.py` para un producto concreto: toda diferencia entre productos debe venir de la configuración y del contrato.

## Caso KHATAR (2026-11-13): motor en formato ancho con pesos que suman 0.99 (supuesto, D53)

1. Convertir el archivo con `uv run python -m pensionadas importar-pesos --origen ../referencias/motor_khatar/motor_trend-vol-guard.csv --destino config/khatar_pesos_motor.csv --descripcion "…"`. Toma cada columna como fecha de señal y ejecuta en la sesión siguiente, sin transformar valores.
2. Declarar la convención (`fraccion_patrimonio_motor_sin_normalizar`) en `config/khatar_historico.yaml`. Declarar los ETF en `config/etf_elegibles.yaml` con su exposición subyacente.
3. Aportar precios: Parquet del Data Curator o CSV `date,open,high,low,close,volume,adjusted_close` en `directorio_series` (nunca ambos para un ticker). Las discrepancias del ajustado dentro de una tenencia bloquean, salvo las listadas con motivo y fuente en `config/discrepancias_revisadas.csv`.
4. `uv run python -m pensionadas validar --config config/khatar_historico.yaml`, luego `correr` y `reporte --khatar reports/<run_id>`. Sin corrida, el reporte acepta la configuración y muestra el estado «configurado».
5. Declarar el producto en `src/pensionadas/productos.yaml`, **fuente única**: `id`, `nombre`, `etiqueta`, `capacidades.gestion_activa` (true o false) y `configuracion_producto` (obligatorio). `config.PRODUCTOS`, la gestión activa permitida y las opciones `--<producto>` de la CLI se derivan de ahí. El archivo de configuración del producto (TAVAN: `config/tavan_producto.yaml`; KHATAR: `config/khatar_producto.yaml`; KIVUN: `config/kivun_producto.yaml`, vacío hasta tener motor) contiene:
   - el nombre y tipo de su cartera (`cartera`, con `nombres_previos` si una corrida guardada usó otro nombre);
   - los supuestos, las restricciones y la evidencia (datos, ejecución, periodos, experimentos, eventos, Lab);
   - la hipótesis de la capa activa (`evidencia.hipotesis_capa_activa`) y experimentos con `requiere_experimento: true` si solo aplican con capa activa;
   - las limitaciones y los `anexos` (por ejemplo, `erratas`);
   - las filas de la matriz del reto: `matriz` (solo al correr) y `cumplimiento` (al correr y al regenerar el contrato desde una corrida guardada);
   - las líneas del resumen de corrida (`resumen_corrida`) y los `reemplazos_texto`;
   - marcadores `{clave}` para valores calculados: `{resultado_anterior}`, `{posiciones_sin_senal}`, `{rebalanceos_usados}`, `{rebalanceos_archivo}` y `{pendientes_o_sin}` en el contrato; `{pendientes}` en la matriz;
   - los registros `archivo_eventos_confirmados` y `archivo_evidencia`.

   Lo que un producto no declara recibe textos **neutros** («No declarado en la configuración del producto»), nunca los de otro producto. Ningún módulo del paquete contiene identificadores de producto literales (lo comprueba `tests/test_estructura.py`).
