# Guía de uso

> Ejecutar todos los comandos desde la carpeta `operacion/` del repositorio. Datos: `../referencias/`. Corridas nuevas: `reports/`; históricas: `../reports/`.

Requisitos: `uv` y los datos en `../referencias/`, que no se versionan.

```bash
uv sync                                                                   # crea .venv con polars, numpy, plotly, pyyaml y pytest
uv run python -m pensionadas validar --config config/tavan_historico_2015_ema.yaml  # valida configuración, cartera, elegibilidad y datos; no simula
uv run python -m pensionadas correr  --config config/tavan_historico_2015_ema.yaml  # control + EMA 50/200 vs KN → reports/<run_id>/ (~1.5 min)
uv run python -m pensionadas reporte --tavan reports/<run_id> --destino reports/reporte_<fecha> [--vigente --motivo "…"]   # HTML de 4 pestañas desde corridas guardadas (no simula); registra el reporte en docs/indice_reportes.yaml
uv run python -m pensionadas auditar --directorio ../referencias/Time_Series --destino reports/auditoria_<fecha>   # inventario de solo lectura
uv run python -m pensionadas calendario --destino config/calendario_sesiones.csv    # regenera el calendario NYSE si cambia el rango
uv run python -m pensionadas flujo                                                  # valida el diagrama FLUJO contra el código
uv run python -m pytest -q -m "not integracion" -rs                              # prueba MÍNIMA: sin datos privados; no debe omitir nada
uv run python -m pytest -q -m integracion -rs                                     # INTEGRACIÓN: necesita ../referencias, ../reports y reports/; -rs lista las omitidas y por qué
uv run python -m pytest -q                                                          # todas
```

## KIVUN y TAVAN v63 (historiales con eventos; 2026-11-14)

- **KIVUN** = «Máxima diversificación, stop 20 %», desde `../referencias/motor_kivun/`.
- **TAVAN v63** = «Volumen 63 días, stop 25 %», desde `../referencias/motor_quality_momentum/`.
- Es la versión vigente de TAVAN. Las corridas Experiment_1 + EMA 50/200 (p. ej. 193040) son históricas.

Ambos archivos de cada carpeta son copias idénticas. Cada producto lee solo su carpeta y su estrategia, por nombre exacto.

```powershell
# Importación (YA HECHA; no sobrescribe: si los archivos de destino existen, responde RECHAZADA con código 2)
uv run python -m pensionadas importar-eventos --origen ../referencias/motor_kivun/Estrategias_finales_tickers_y_pesos_historial.csv --estrategia "Máxima diversificación, stop 20 %" --reserva-motor 0.02 --prefijo config/kivun --nota-regla "<fuente de la regla de fechas>" --eventos-corporativos config/eventos_corporativos.csv --fotografia ../referencias/motor_kivun/Estrategias_finales_cartera_al_2026-08-14.csv --copia ../referencias/motor_quality_momentum/Estrategias_finales_tickers_y_pesos_historial.csv
uv run python -m pensionadas importar-eventos --origen ../referencias/motor_quality_momentum/Estrategias_finales_tickers_y_pesos_historial.csv --estrategia "Volumen 63 días, stop 25 %" --reserva-motor 0.02 --prefijo config/tavan_v63 --nota-regla "<fuente de la regla de fechas>" --eventos-corporativos config/eventos_corporativos.csv --fotografia ../referencias/motor_quality_momentum/Estrategias_finales_cartera_al_2026-08-14.csv --copia ../referencias/motor_kivun/Estrategias_finales_tickers_y_pesos_historial.csv

uv run python -m pensionadas validar --config config/kivun_historico.yaml
uv run python -m pensionadas validar --config config/tavan_v63_historico.yaml
uv run python -m pensionadas correr  --config config/kivun_historico.yaml       # ~2 min → reports/<run_id>/
uv run python -m pensionadas correr  --config config/tavan_v63_historico.yaml   # ~2 min
```

- **Entradas normalizadas** (`config/<prefijo>_*.csv`, con cabecera `#` de origen, SHA-256 y reglas):
  - `_rebalanceos.csv`: `peso_motor` original, `peso_bloque_invertido` = peso_motor ÷ 0.98, `fecha_senal` y `base_fecha` explícitas;
  - `_ventas.csv`: ventas por stop registradas;
  - `_pesos_realizados_motor.csv` y `_fotografia_final.csv`: solo verificación;
  - `_procedencia.csv`: sumas, efectivo y nota por evento.
- **Escalamiento:** el × 0.70 se aplica una sola vez al cargar (`convencion_origen: peso_bloque_invertido_suma_1`).
- **Fechas:** `convencion_fechas: fecha_senal_explicita` es obligatoria. Las configuraciones históricas declaran `sesion_anterior_historica`, y sin esa clave la configuración se rechaza.
- **Productos:** textos en `config/kivun_producto.yaml` y `config/tavan_v63_producto.yaml`. Las corridas TAVAN antiguas se muestran con `config/tavan_producto.yaml` (`productos.yaml`, `versiones_anteriores`).
- **Corridas vigentes:** las de `docs/indice_reportes.yaml` y `docs/ESTADO_ACTUAL.md`.

## KHATAR (motor trend-vol-guard)

```powershell
uv run python -m pensionadas importar-pesos --origen ../referencias/motor_khatar/motor_trend-vol-guard.csv --destino config/khatar_pesos_motor.csv   # ya hecho; no sobrescribe
uv run python -m pensionadas validar --config config/khatar_historico_dbc_oficial.yaml   # vigente: importes oficiales de DBC
uv run python -m pensionadas correr  --config config/khatar_historico_dbc_oficial.yaml   # → reports/<run_id>/ (vigente: 20261114-093709)
uv run python -m pensionadas reporte --tavan ../reports/20261113-193040_tavan_36223de542 --khatar reports/20261114-093709_khatar_1b334fdc0f --destino reports/reporte_<fecha>
```

- `config/khatar_historico.yaml` es la configuración de la primera corrida (`20261113-212729`, importes de DBC inferidos). Se conserva para comparar.
- `--khatar` también acepta un YAML en lugar de una corrida: muestra el producto «configurado», sin resultados.
- Los textos, el nombre de la cartera y los supuestos de KHATAR están en `config/khatar_producto.yaml`, enlazado desde `src/pensionadas/productos.yaml`.

**Aviso (datos 2026-11-13):** las configuraciones de ejemplo (`tavan_ejemplo`, `kivun_ejemplo`, `khatar_ejemplo`) usan `config/cartera_ejemplo.csv`, que tiene SPY como posición; la nueva versión de `Time_Series` no incluye SPY, así que se rechazan («No hay archivo de precios para SPY»). No se cambió la cartera de ejemplo sin su decisión. Para probar el software sin datos use `examples/ejemplo_programatico.py`.

Códigos de salida: 0 = correcto; 2 = configuración, cartera o datos rechazados antes de simular, incluido un instrumento sin cotización al inicio o con serie terminada antes del fin (posible deslistado); 3 = corrida detenida durante la simulación por integridad o causalidad (se escribe `reports/<run_id>/BLOQUEADA.md` y no se genera reporte).

## Productos

- `config/tavan_ejemplo.yaml`: TAVAN, con pasivos, benchmarks y la capa activa EXPERIMENTAL.
- `config/kivun_ejemplo.yaml` y `config/khatar_ejemplo.yaml`: cartera externa con pasivos y benchmarks. `gestion_activa.habilitada` debe ser `false`, o la configuración se rechaza.

Las tres exigen USD, 70% invertido / 30% efectivo e instrumentos elegibles.

## Su cartera TAVAN (sustituye a la de ejemplo)

Plantilla vacía: `config/cartera_plantilla.csv`. `config/cartera_tavan.csv` ya contiene la cartera final del motor externo convertida a 0.70 (procedencia en `config/cartera_tavan_procedencia.csv`).

1. Edite `config/cartera_tavan.csv` (dentro de `operacion/`). Debajo de la línea `ticker,peso` escriba una fila por instrumento. Los pesos son fracciones del patrimonio total y deben sumar 0.70; el sistema agrega 0.30 de efectivo USD.
2. Valide sin simular:

   ```powershell
   cd operacion
   uv run python -m pensionadas validar --config config/tavan.yaml
   ```

   Se comprueban: encabezado, pesos numéricos, finitos y positivos, duplicados, suma 0.70, tope por instrumento, elegibilidad (acción del universo KN o ETF declarado en USD), cotización desde `fechas.inicio` hasta `fechas.fin` y racha máxima sin cotización. Cualquier falla rechaza la cartera con el motivo; **no se elimina ningún instrumento ni se cambia ningún peso**.
3. Genere el reporte:

   ```powershell
   uv run python -m pensionadas correr --config config/tavan.yaml
   ```

   El reporte queda en `reports/<run_id>/reporte.html`; la ruta exacta se imprime al final.

Con la plantilla sin filas, `validar` responde "La suma de pesos es 0.0000000000; debe ser 0.7" (código 2): es el comportamiento esperado. Si un instrumento empezó a cotizar después de 2000-01-03, la validación lo rechaza: mueva `fechas.inicio` y la partición en `config/tavan.yaml` (decisión que conviene registrar) o retire el instrumento usted mismo. Para KIVUN o KHATAR, copie `config/kivun_ejemplo.yaml` o `config/khatar_ejemplo.yaml` y cambie `cartera.archivo` y `es_ejemplo: false`.

## Control histórico TAVAN (rebalanceos del motor externo)

```powershell
uv run python -m pensionadas validar --config config/tavan_historico.yaml        # 45 rebalanceos: hoy se bloquea y lista la evidencia faltante
uv run python -m pensionadas validar --config config/tavan_historico_2015.yaml   # control vigente: 22 de 45 (2015-12-01 a 2026-08-14)
uv run python -m pensionadas correr  --config config/tavan_historico_2015.yaml
# Tramos de verificación de eventos: config/tavan_verificacion_2005_2006.yaml y config/tavan_verificacion_2007_2013.yaml
```

Cuando llegue la evidencia de `docs/EVIDENCIA_REQUERIDA_HISTORICO.md` y se apruebe su tratamiento, `config/tavan_historico.yaml` es la corrida completa.

## Cambiar tickers o pesos sin editar código

1. Copie `config/cartera_ejemplo.csv`, por ejemplo a `config/cartera_tavan.csv`:

   ```text
   ticker,peso
   SPY,0.30
   MSFT,0.20
   JNJ,0.20
   ```

   Los pesos son fracciones del patrimonio total y deben sumar 0.70; el 30% restante es efectivo. Puede usar `;`, tabulador o `|` como separador, y las líneas que empiezan con `#` se ignoran.
2. Copie `config/tavan_ejemplo.yaml` a `config/tavan.yaml`. Cambie `cartera.archivo: config/cartera_tavan.csv`, `es_ejemplo: false` y `nombre_corrida`.
3. `uv run python -m pensionadas validar --config config/tavan.yaml`, y después `correr`.

Cada cambio de configuración, cartera o experimentos produce un `run_id` nuevo (fecha-hora + hash) y no sobrescribe corridas anteriores.

Otros campos editables en el YAML: fechas, partición, capital, `spread_bps_por_lado`, `comision_por_accion_usd`, `remuneracion` (`dff` o `cero`), `retraso_sesiones`, `fracciones`, `tolerancia_peso`, `peso_maximo_activo`, `max_sesiones_sin_cotizacion` (racha máxima sin cotización; excederla detiene la corrida), `participacion_maxima` (`null` la desactiva), `ventana_volumen_sesiones` y los parámetros de régimen. Un ETF nuevo se añade a `config/etf_elegibles.yaml` con su bolsa, moneda USD y exposición subyacente. Los candidatos activos, el presupuesto y el criterio de selección están en `config/experimentos.yaml`; cambiarlos después de ver resultados debe registrarse en `docs/REGISTRO_DECISIONES.md` como experimento nuevo.

## Qué contiene `reports/<run_id>/`

Lista comprobada en la corrida `reports/20261114-093709_khatar_1b334fdc0f/`:
- **Contratos:** `resultados.json` (v1), `productos/<pid>/producto.json` (v2) y `detalle_instrumentos.json`.
- **Resultados:** `metricas.csv`, `rendimientos.csv`, `patrimonio.csv`, `posiciones.csv`, `pesos.csv`, `operaciones.csv`, `eventos.csv`, `alpha_beta.csv`, `concentracion.csv`, `cumplimiento.csv`, `atribucion_por_accion.csv`, `conciliacion_atribucion.csv`, `sensibilidad.csv`, `regimenes*.csv`, `resumen_estrategia.csv` y `casos_historicos.csv`.
- **Verificación de KN:** `kn_core_verificacion.json` y su CSV diario.
- **Trazabilidad:** `validaciones.csv`, `configuracion_original.yaml`, `configuracion_efectiva.json`, `cartera_usada.csv` y `manifiesto_corrida.json` (SHA-256 de los datos usados, commit, cambios sin commit y versiones de paquetes).
- **Reporte:** `reporte.html` (se abre con doble clic).
- **Metadatos portables** (corridas desde el 2026-11-14): `metadatos_corrida.json`, con rutas relativas a `operacion/`.

Las corridas con capa activa añaden los archivos del experimento (por ejemplo, `atribucion_por_accion_activa.csv` y `activa_sin_senal.csv`).

`configuracion_efectiva.json` y `resultados.json` guardan rutas absolutas del equipo donde se corrió (ver `AUDITORIA_ARQUITECTURA.md`, H5).

Si la cartera incluye un instrumento que no cotiza al inicio o cuya serie termina antes del fin (posible deslistado), la corrida se rechaza: ajuste las fechas o retire el instrumento. No existe un tratamiento aprobado de deslistados.

## Reportes: cuál es el vigente

- **Fuente única:** `docs/indice_reportes.yaml`, con exactamente un reporte `vigente`.
- `pensionadas reporte … --destino reports/<carpeta>` registra el reporte nuevo en el índice:
  - sin `--vigente`, queda como `generado`;
  - con `--vigente --motivo "…"`, pasa a vigente y el anterior queda `superado`.
- Cada reporte nuevo trae `metadatos_reporte.json` y `LEEME.txt`, con la fecha, las corridas de origen y el estado **al generarse**. Esos archivos nunca dicen cuál es el vigente.
- Los reportes generados fuera de `operacion/reports/` (pruebas, carpetas temporales) no se registran en el índice.
- Para reclasificar (`intermedio`, `defectuoso`, `historico`), editar el índice a mano. La prueba `test_indice_central_tiene_un_solo_vigente` lo valida.
