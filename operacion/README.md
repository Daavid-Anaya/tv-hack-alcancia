# Módulo `operacion`: backtest de TAVAN, KIVUN y KHATAR

Backtest reproducible en USD de tres productos, comparados con **KN US Equity Core**, el benchmark del reto para la ruta con código:

| Producto | Estado | Qué simula |
|---|---|---|
| **TAVAN Quality Momentum** (v63) | Simulado, **exploratorio** | Reproduce «Volumen 63 días, stop 25 %» (rebalanceos y ventas por stop registrados por el motor) con 70% invertido y 30% de efectivo. Las corridas anteriores (Experiment_1 + EMA 50/200) son históricas |
| **KIVUN Trend Factor** | Simulado, **exploratorio** | Reproduce «Máxima diversificación, stop 20 %» con la misma política 70/30 |
| **KHATAR Riesgo Alternativo** | Simulado, **exploratorio** | Reproduce los pesos históricos del motor trend-vol-guard (19 ETF) con supuestos de convención y fechas sin confirmar |

El reporte HTML tiene cuatro pestañas: TAVAN, KIVUN, KHATAR y FLUJO (explicación compartida del módulo). Se abre sin servidor.

**Alcance:**
- Solo USD. Universo de acciones de EE. UU. y ETF que cotizan en EE. UU. (decisión interna).
- Investigación histórica: sin broker, órdenes reales ni paper trading.
- Datos, señales, operaciones, métricas y reportes se calculan con código y configuración locales, sin IA ni servicios de modelos (evidencia en [`docs/AUDITORIA_ARQUITECTURA.md`](docs/AUDITORIA_ARQUITECTURA.md) §4).

**Si recibe el proyecto sin contexto, lea primero [`LEER_PRIMERO.md`](LEER_PRIMERO.md).** Estado y pendientes: [`docs/ESTADO_ACTUAL.md`](docs/ESTADO_ACTUAL.md). **Reporte vigente:** [`docs/indice_reportes.yaml`](docs/indice_reportes.yaml).

## Instalación y prueba mínima (sin datos licenciados)

Requisitos: [uv](https://docs.astral.sh/uv/) y Python ≥ 3.12. La instalación descarga paquetes de PyPI según `uv.lock`; las corridas posteriores no usan la red.

Desde esta carpeta (`operacion/`):

```powershell
uv sync                                          # crea .venv desde uv.lock
uv run python -m pytest -q -m "not integracion" -rs   # prueba MÍNIMA: no necesita datos privados; no omite ninguna prueba (incluye una corrida sintética de extremo a extremo)
uv run python examples/ejemplo_programatico.py   # fixture SINTÉTICO → resultados.json, producto.json y reporte.html en una carpeta temporal
```

Las pruebas de **integración** (`-m integracion`) necesitan `../referencias`, `../reports` y las corridas de `reports/`; sin esos datos se omiten y `-rs` muestra el motivo. **Una prueba omitida no cuenta como aprobada.**

Si la política de Windows bloquea los ejecutables de `.venv` (como en el equipo de desarrollo), use siempre `uv run python -m …`.

## Con los datos reales

Hacen falta los datos en `../referencias/`: precios, catálogo, KN US Equity Core, DFF y los pesos de los motores. No se versionan. Detalle en [`docs/GUIA_INTEGRACION_FRONTEND.md`](docs/GUIA_INTEGRACION_FRONTEND.md) («Datos que debe aportar quien replique»).

```powershell
uv run python -m pensionadas validar --config config/khatar_historico_dbc_oficial.yaml   # valida sin simular
uv run python -m pensionadas correr  --config config/khatar_historico_dbc_oficial.yaml   # → reports/<run_id>/
uv run python -m pensionadas reporte --tavan ../reports/20261113-193040_tavan_36223de542 --khatar reports/<run_id> --destino reports/reporte_<fecha>   # HTML sin simular
```

Todos los comandos, sus opciones y los códigos de salida: [`docs/GUIA_USO.md`](docs/GUIA_USO.md).

## Ubicación de los elementos

| Elemento | Ruta (relativa a esta carpeta) |
|---|---|
| Código del paquete `pensionadas` | `src/pensionadas/` (incluye los registros `productos.yaml`, `pendientes.yaml`, `flujo.yaml` y `reto_wealthtech.yaml`) |
| Pruebas y ejemplo | `tests/`, `examples/` |
| Configuración de corridas y registros de datos | `config/` |
| Documentación | `docs/` (superados en `docs/historico/`) |
| Dependencias fijadas | `pyproject.toml`, `uv.lock` (entorno en `.venv/`, no versionado) |
| Datos (no versionados) | `../referencias/` (rutas configurables en cada YAML: `datos.*`, `cartera.archivo`) |
| Corridas y reportes nuevos | `reports/` (no versionado); los históricos, en `../reports/` |
| Instrucciones del proyecto | `../INSTRUCCIONES_OPERACION.md`, `../ACTUALIZACION_OPERACION_PLAN.md` |

## Documentación: orden de lectura para el programador

1. [`docs/ESTADO_ACTUAL.md`](docs/ESTADO_ACTUAL.md): qué existe hoy, reporte vigente y pendientes.
2. [`docs/GUIA_USO.md`](docs/GUIA_USO.md): comandos, configuración editable, archivos de cada corrida y errores.
3. [`docs/ARQUITECTURA_BACKEND.md`](docs/ARQUITECTURA_BACKEND.md): módulos, dependencias y API.
4. [`docs/CONTRATO_RESULTADOS.md`](docs/CONTRATO_RESULTADOS.md): `producto.json` v2 y `resultados.json` v1.
5. [`docs/GUIA_INTEGRACION_FRONTEND.md`](docs/GUIA_INTEGRACION_FRONTEND.md): cómo consumir los resultados sin recalcular.
6. [`docs/ESTRUCTURA_HTML.md`](docs/ESTRUCTURA_HTML.md): secciones A/B/C/D del reporte.
7. [`docs/ALTA_PRODUCTO.md`](docs/ALTA_PRODUCTO.md): cómo incorporar un producto (KIVUN).
8. [`docs/FLUJO_OPERACION.md`](docs/FLUJO_OPERACION.md): flujo de datos y diagrama.
9. [`docs/METODOLOGIA.md`](docs/METODOLOGIA.md): reglas financieras y supuestos.

**Consulta y evidencia:**
- [`docs/REGISTRO_DECISIONES.md`](docs/REGISTRO_DECISIONES.md)
- [`docs/RESULTADOS_VERIFICACION.md`](docs/RESULTADOS_VERIFICACION.md)
- [`docs/AUDITORIA_DATOS.md`](docs/AUDITORIA_DATOS.md)
- [`docs/CUMPLIMIENTO_RETO.md`](docs/CUMPLIMIENTO_RETO.md)
- [`docs/RETO_WEALTHTECH.md`](docs/RETO_WEALTHTECH.md)
- [`docs/REFERENCIAS_METODOLOGICAS.md`](docs/REFERENCIAS_METODOLOGICAS.md)
- [`docs/EVIDENCIA_REQUERIDA_HISTORICO.md`](docs/EVIDENCIA_REQUERIDA_HISTORICO.md)
- [`docs/SOLICITUD_AUTOR_MOTOR_KHATAR.md`](docs/SOLICITUD_AUTOR_MOTOR_KHATAR.md)
- [`docs/AUDITORIA_ARQUITECTURA.md`](docs/AUDITORIA_ARQUITECTURA.md)

## Puntos de entrada

- **API (Python):** `pensionadas.api`, con `validar`, `simular`, `correr`, `reporte` y `auditar`.
- **CLI:** `python -m pensionadas`, con los subcomandos `validar`, `correr`, `reporte`, `auditar`, `importar-pesos`, `calendario` y `flujo`.
- **Contrato para un frontend:** un `producto.json` v2 por producto, más los CSV de la corrida.
