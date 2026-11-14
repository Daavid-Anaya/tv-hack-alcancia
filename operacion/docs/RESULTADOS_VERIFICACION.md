# Resultados y verificación

## Implementación de P2-P5 (registro único, pruebas separadas, dependencias y metadatos), 2026-11-14

Sin backtests reales. Se usaron la corrida sintética y los resultados guardados. Detalle completo en `AUDITORIA_ARQUITECTURA.md` §16.
- **Respaldo y línea base:** `C:\Proyectos\respaldos_pensionadas\20261114_102103_antes_p2_p5\`.
- **Comparación:**
  - corrida sintética: CSV idénticos byte a byte; `resultados.json` idéntico sin contar identificadores y rutas;
  - contratos de TAVAN 193040 y KHATAR 093709 y 212729: **cero diferencias financieras**;
  - diferencias permitidas: textos de P07 y P09 y `anexos.configuracion_producto` de TAVAN.
- **Pruebas:**
  - mínima: 86 aprobadas, 0 omitidas, también sin datos privados;
  - integración: 21 aprobadas con datos (sin datos: 21 omitidas, con su motivo);
  - total: 107.
- **Reporte vigente:** `reports/reporte_20261114_registro_unico/` (`docs/indice_reportes.yaml`).


## Hallazgos financieros, corrida con importes oficiales de DBC y reclasificación de fuentes, 2026-11-14 (tarde)

**Hallazgos financieros.** Su efecto estimado es pequeño, pero no son cambios de texto:

| Hallazgo | ¿En la simulación? | Efecto estimado |
|---|---|---|
| DBC: importes oficiales 1.11582 y 0.74424 USD frente a los inferidos 1.110336 y 0.74 | **Sí**, en la corrida nueva `20261114-093709_khatar_1b334fdc0f` (la `20261113-212729` se conserva) | +36.62 USD de patrimonio final; métricas iguales a 4-5 decimales; mismas 661 operaciones y costos (METODOLOGIA §14.5) |
| XLF 2016-09-19: distribución en especie de XLRE simulada como efectivo equivalente | **No**: faltan la razón oficial y la serie de XLRE | +4,837 a +4,959 USD si se hubiera reinvertido en XLF (≈ +1.2 pb de CAGR); conservar XLRE no es valorable sin datos (METODOLOGIA §14.3) |
| Abonos acreditados en fecha ex, antes de las órdenes de esa sesión, y no en la fecha de pago | **No**: no hay fechas de pago | No habilitó compras (efectivo mínimo 262,059 USD, sin órdenes parciales); interés adelantado ≈ 100-300 USD (METODOLOGIA §14.4) |
| 1,758 abonos inferidos del adjusted_close, no verificados uno por uno | No aplicable sin una fuente de dividendos | Desconocido; la diferencia de CAGR frente al adjusted_close es ≤ 0.063 pp por año (AUDITORIA §11.2) |

- **Fuentes reclasificadas:** `documento_primario_leido` (13 comprobaciones), `fuente_secundaria_leida` (aviso OCC) y `referencia_no_consultada` (3: StreetInsider, Business Wire, CME). Los 6 splits pasan a «inferidos sin documento consultado». Confirmados con documento primario: solo XLF 2016 (existencia y naturaleza en especie) y DBC 2024 y 2025.
- **Conciliación:** comprueba la contabilidad, no la exactitud económica de los insumos.
- **P13** sigue como decisión pendiente. La solicitud al autor del motor está lista para enviar (`docs/SOLICITUD_AUTOR_MOTOR_KHATAR.md`); no se envió.
- **Reporte:** `reports/reporte_20261114_khatar_dbc_oficial_corregido/`, con KHATAR desde la corrida 093709. El primer intento, `reporte_20261114_khatar_dbc_oficial/`, salió defectuoso y se conserva: mostraba la nota de alias del nombre anterior y la regla «Cartera pasiva», porque la corrida nueva ya guarda el nombre nuevo. Lo cubre una prueba de regresión. Los demás reportes anteriores, incluidos los intermedios, también se conservan.
- **Pruebas:** `uv run python -m pytest -q` → **101 aprobadas**. Nuevas:
  - la corrida con importes oficiales de DBC solo cambia esos dos abonos y ninguna cantidad operada;
  - una corrida con el nombre nuevo no declara alias y usa las reglas del producto;
  - las fuentes se clasifican en tres categorías;
  - «confirmado» exige un documento primario leído.


## Correcciones de presentación, trazabilidad y configuración de KHATAR, 2026-11-14

Sin re-simular: la corrida `20261113-212729_khatar_ac5cbc42fb` y el reporte `reports/reporte_20261113_tavan_khatar_corrida/` se conservan. *Corrección del 2026-11-14 (tarde):* las cifras no cambiaron porque no se re-simuló, no porque todo fueran cambios de texto. Hubo hallazgos financieros sin incorporar a la simulación (importes oficiales de DBC, distribución en especie de XLRE, abonos en fecha ex); ver la entrada siguiente.
- **Nombre:** «KHATAR — reproducción de pesos históricos» (D57). Métricas y capital final idénticos a la versión anterior; solo cambia la etiqueta.
- **Eventos (D58):** 9 confirmados con documento y 1,758 abonos inferidos (366,603 USD). XLF/XLRE se trata como efectivo equivalente, con impacto acotado en METODOLOGIA §14.3 (+1.2 pb de CAGR si se reinvirtiera en XLF).
- **Trazabilidad (D59):** `config/evidencia_etf.csv`, separado de la procedencia de los CSV.
- **GLD (D60):** descripción de la convención y de la discrepancia, sin «imposible».
- **Solicitud al autor del motor:** `docs/SOLICITUD_AUTOR_MOTOR_KHATAR.md` (no enviada).
- **Configuración por producto (D61):** `config/khatar_producto.yaml`.
- **Bloqueo nuevo:** distribución inferida > 5% sin tratamiento declarado. La validación de KHATAR pasa porque XLF 2016 y DBC 2024 están declarados.
- **Reporte de entrega:** `reports/reporte_20261114_khatar_entrega/`. Se conservan dos reportes intermedios del mismo día, generados antes de completar las sustituciones de texto de la matriz:
  - `reporte_20261114_tavan_khatar_trazable/`;
  - `reporte_20261114_tavan_khatar_trazable_final/`. El contrato de TAVAN es idéntico al del reporte del 2026-11-13.
- **Pruebas:** `uv run python -m pytest -q` → **99 aprobadas**. Nuevas o ampliadas:
  - nombre, tipo y alias de la cartera de KHATAR;
  - clasificación de eventos;
  - KIVUN no hereda la configuración de KHATAR, y no quedan comparaciones con «tavan» en el código;
  - bloqueo de distribuciones grandes no declaradas;
  - trazabilidad de la evidencia (cada fila leída tiene enlace, documento y fecha; «confirmado_primario» exige una lectura).


## Precios CSV de los 19 ETF y primera corrida de KHATAR, 2026-11-13, noche

- **Datos:** 19 CSV en `../referencias/Time_Series` (formato, cobertura, hashes y eventos en AUDITORIA_DATOS §11). Lectura añadida sin cambiar el Parquet (D54). Tres discrepancias del ajustado de GLD en 2008 revisadas y aceptadas con motivo (D55).
- **Supuestos corregidos (D53):** la suma 0.99 ya no se describe como reserva del motor; las fechas (señal al cierre, ejecución en la apertura siguiente) son supuesto.
- **Corrida:** `uv run python -m pensionadas correr --config config/khatar_historico.yaml` → `reports/20261113-212729_khatar_ac5cbc42fb` (estado `completada_con_advertencias`, resultado **exploratorio**). Periodo 2008-01-02 a 2026-08-14, 38 de 38 rebalanceos.

  | Serie | CAGR | Vol. | Sharpe (DFF) | Sortino | DD máx. | TE vs KN | IR | Costos USD |
  |---|---|---|---|---|---|---|---|---|
  | KHATAR (pesos del motor) | 4.62% | 8.53% | 0.40 | 0.55 | −22.74% | 13.09% | −0.60 | 9,154 |
  | KN US Equity Core (teórico) | 11.39% | 19.78% | 0.57 | 0.80 | −51.51% | — | — | — |
  | KN/efectivo 70/30 (teórico) | 8.61% | 13.66% | 0.57 | 0.79 | −38.80% | 6.14% | −0.58 | — |

  Alpha anual frente a KN (excesos diarios sobre DFF, Newey-West, 9 rezagos, n = 4,684): **−0.80%**, IC 95% [−2.76%, +1.15%], t = −0.81. Beta **0.374** [0.338, 0.409], R² 0.75. R12: no cumple.
- **Controles de la corrida:**
  - conciliación del efectivo (mínimo 262,059 USD);
  - atribución por instrumento: Σ resultados + intereses = variación patrimonial (1,319,076.40 USD; diferencia 0.000000);
  - 661 operaciones, todas en la apertura bruta del CSV de la sesión de ejecución, siempre posterior a la señal;
  - 1,761 abonos de distribuciones (385,366 USD; ninguno en GLD) y 6 splits sin efecto patrimonial. *Corrección del 2026-11-14:* 1,758 de esos abonos son inferidos del adjusted_close, no dividendos oficiales verificados; la distribución de XLF del 2016-09-19 fue en acciones de XLRE (ver la entrada siguiente);
  - fidelidad de rebalanceos: desviación máxima 0.27 pp;
  - 34 salidas ejecutadas;
  - peso máximo de un ETF 11.71% (no aplica el 20% por acción);
  - KN reconstruido: correlación 0.99984.
- **Aislamiento:** el contrato v2 de TAVAN en el nuevo reporte es idéntico al del reporte anterior salvo el texto del pendiente compartido P03. KIVUN, idéntico.
- **Reporte:** `uv run python -m pensionadas reporte --tavan ../reports/20261113-193040_tavan_36223de542 --khatar reports/20261113-212729_khatar_ac5cbc42fb --destino reports/reporte_20261113_tavan_khatar_corrida`.
- **Pruebas:** `uv run python -m pytest -q` → **96 aprobadas**. Nuevas en `tests/test_csv_etf.py`:
  - inferencia de split y dividendo sin duplicar;
  - rechazo de esquema distinto y de dos fuentes;
  - discrepancias revisadas con motivo y fuente;
  - concentración solo de ETF;
  - contrato de KHATAR sin textos de TAVAN.


## Integración de KHATAR (motor trend-vol-guard), 2026-11-13, noche

- **Archivo:** `../referencias/motor_khatar/motor_trend-vol-guard.csv`, intacto, SHA-256 `27dea747…62608`. Contiene 19 ETF × 38 fechas de señal semestrales con pesos que suman 0.99 por fecha. Interpretación en `docs/METODOLOGIA.md` §14 y decisión D52.
- **Integración:**
  - `config/khatar_pesos_motor.csv`, generado con `importar-pesos`, con valores originales y procedencia;
  - `config/khatar_historico.yaml`, convención `fraccion_patrimonio_motor_con_reserva` (renombrada después a `fraccion_patrimonio_motor_sin_normalizar`, D53);
  - los 19 ETF declarados en `config/etf_elegibles.yaml`.
- **Validación (sin simular):** configuración, convención y elegibilidad aceptadas. **Bloqueo:** 688 posiciones sin serie de precios, porque ninguno de los 19 ETF está en Time_Series (P12). No hay corrida, curvas ni métricas de KHATAR.
- **Reporte:** `reports/reporte_20261113_tavan_khatar/index.html`, generado sin simular. KHATAR aparece en estado «configurado», TAVAN desde la corrida 193040 y KIVUN en preparación. El contrato v2 de TAVAN es idéntico al del reporte anterior (carteras, series, corrida, matriz, referencias y configuración).
- **Pruebas:** `uv run python -m pytest -q` da **90 aprobadas**. Las nuevas cubren:
  - el importador de formato ancho: señal → ejecución en la sesión siguiente, ceros omitidos, valores sin transformar;
  - la convención con reserva: escala 0.70, rechazo de una suma mayor que 1 y de la convención equivocada;
  - KHATAR configurado: estado `motor_no_ejecutado`, sin carteras ni series, efectivo objetivo 30.7%, sin control fabricado ni capa táctica, descargas existentes;
  - TAVAN, cuyo contrato no cambia al añadir KHATAR.
- **Diagrama:** `pensionadas flujo` consistente; versión 3 con dos nodos específicos de KHATAR.
- **Revisión visual:** Edge headless de la pestaña KHATAR.

## Traslado del módulo a `operacion/` y consolidación de pendientes (2026-11-13, noche)

Reorganización de archivos y presentación: **no se re-simuló** ni se cambió ninguna regla financiera.

- **Traslado:** `src/`, `tests/`, `examples/`, `config/`, `docs/`, `pyproject.toml` y `uv.lock` → `operacion/`. Datos en `../referencias/` (sin duplicar); corridas históricas intactas en `../reports/` (la corrida 193040 conserva sus 29 archivos, último cambio 19:31). El entorno nuevo `operacion/.venv` se creó con `uv sync --offline` desde `uv.lock`; el `.venv` de la raíz no se movió.
- **Pruebas** (`uv run python -m pytest -q` desde `operacion/`): **88 aprobadas**. Dos nuevas:
  - pendientes consolidados: cada id de `pendientes.yaml` está en `ESTADO_ACTUAL.md`, en el contrato v2 y en la sección D de cada producto; los resueltos tienen evidencia y corrida;
  - costos coherentes entre `operaciones.csv`, `metricas.csv`, el contrato v2 y el HTML (19,304 y 20,024 USD).
- **Regeneración desde la corrida histórica:** `reports/reporte_20261113_productos/index.html` (en `operacion/`). Carteras, referencias, series, corrida y matriz son idénticas al contrato generado antes del traslado (`../reports/reporte_20261113_productos/`, que se conserva y queda sustituido); el único agregado son los pendientes. Las 29 descargas resuelven a archivos existentes. Sin rutas absolutas ni scripts externos.
- **CLI y ejemplo:** `uv run python -m pensionadas flujo`, `validar` y `reporte` funcionan desde `operacion/`; `examples/ejemplo_programatico.py` corre de extremo a extremo con el fixture sintético. El ejecutable `pensionadas.exe` y `pytest.exe` del entorno nuevo están bloqueados por la política de control de aplicaciones de Windows: se usa `python -m` (entrada `pensionadas/__main__.py`).
- **Nombre:** la etiqueta vigente es TAVAN. La denominación anterior solo aparece en registros históricos inmutables (configuraciones guardadas de corridas, decisiones D45/D47), con una nota explicativa en el anexo del HTML.

## Reorganización del HTML: cuatro pestañas y contrato común v2 (2026-11-13, noche)

Cambio solo de presentación: **no se re-simuló**. `reports/reporte_20261113_productos/index.html` se generó con `pensionadas reporte` desde la corrida guardada `20261113-193040_tavan_36223de542`, que no se modificó.

- **TAVAN conserva sus cifras y operaciones** (prueba `test_tavan_conserva_cifras_y_operaciones_de_la_corrida`):
  - CAGR, Sharpe, drawdown y volatilidad de cada cartera iguales a `metricas.csv`;
  - operaciones por cartera iguales a `operaciones.csv` (720 en el control, 815 en la activa);
  - costos acumulados del gráfico iguales a `costos_usd` (19,304 y 20,024 USD).
- **KIVUN y KHATAR:** estado `sin_motor`, sin carteras, series, curvas ni descargas; la matriz solo tiene «no verificado» y «no aplica».
- **Pruebas:** `uv run python -m pytest -q`, **86 aprobadas**. Las 13 nuevas de `tests/test_presentacion.py` cubren:
  - pestañas en orden con TAVAN inicial y FLUJO fuera del registro de productos;
  - el mismo orden A/B1-B5/C/D en los tres productos;
  - productos sin motor sin resultados;
  - datos sin mezclarse entre productos;
  - HTML sin red, sin servidor y sin rutas absolutas;
  - descargas solo de archivos existentes;
  - JSON v2 estricto con un motivo para cada null;
  - estado independiente del signo del rendimiento;
  - corrida bloqueada;
  - cambio de pestaña sin simular;
  - conservación de las cifras de 193040.
- **Revisión visual** (Edge headless con perfil aislado):
  - TAVAN: A, tarjetas B2, curvas B3, B4 con régimen y costos, B5 con selector, triángulos y tabla;
  - KIVUN: estados vacíos;
  - FLUJO: diagrama de 29 nodos y detalle por etapa.
  - Las capturas que saltan con #ancla hasta el fondo de una página larga salen en blanco en modo headless: es una limitación de la captura, no del HTML (la captura completa desde arriba muestra el contenido).
- **Corregido durante la revisión:** el gráfico de costos leía una columna inexistente y mostraba cero. Ahora lee `costo_usd`, tiene una prueba de consistencia y, si faltara la columna, muestra «No disponible» en lugar de cero.

## Corrida de referencia vigente: `20261113-193040_tavan_36223de542` (datos nuevos, KN, EMA 50/200)

Configuración `config/tavan_historico_2015_ema.yaml`; datos versión `dcde3a80…` (ver AUDITORIA_DATOS §10). Repetida dos veces (`192126` y `193040`): métricas, patrimonio, operaciones, alpha/beta, concentración y matriz idénticos. Tiempo: ~1.5 min. **No reproduce la corrida 16:34**: los datos cambiaron.

| Serie (2015-12-01 a 2026-08-14) | CAGR | Volatilidad | Sharpe (DFF) | Drawdown máx. | Exposición media | Costos USD |
|---|---|---|---|---|---|---|
| Control sin gestión táctica (22 rebalanceos × 0.70) | 13.04% | 16.09% | 0.70 | −25.78% | 69.8% | 19,304 |
| Gestión activa EXPERIMENTAL EMA 50/200 | 11.58% | 14.68% | 0.67 | −24.20% | 64.4% | 20,024 |
| KN US Equity Core (serie publicada, teórico) | 14.82% | 18.01% | 0.73 | −33.91% | 100% | 0 (teórico) |
| KN/efectivo 70/30 (teórico) | 11.20% | 12.47% | 0.73 | −24.47% | ≈70% | 0 (teórico) |

Frente a KN (excesos diarios sobre DFF, HAC; n = 2,691):
- **Control:** alpha 1.83% anual [IC 95% −3.39%, 7.04%], beta 0.72, R² 0.65; TE 10.85%, IR −0.18; exceso de CAGR −1.78%.
- **Activa:** alpha 1.74% [−3.53%, 7.01%], beta 0.61; TE 12.02%, IR −0.28; exceso de CAGR −3.24%.

Ningún alpha se distingue de cero. La activa EXPERIMENTAL rinde menos que el control en el periodo completo.

Validaciones:
- conciliación exacta en ambas carteras (diferencia < 1e-6 USD);
- fidelidad de rebalanceos: desviación máxima 0.29 pp;
- 297 salidas ejecutadas;
- señales sin anticipación (0 celdas en 3 cortes);
- KN cubre las 2,692 sesiones;
- ninguna discrepancia de precios dentro de tenencias;
- límite de 20%: máximo realizado 9.85% (MU, 2026-05-29), 0 sesiones por encima en ambas carteras;
- 0 posiciones de la activa sin señal válida;
- entradas re-hasheadas al final sin cambios.

Cambios frente a `163451` que explican diferencias (no es una reproducción):
- precios de la nueva versión (redondeo y convención distintos);
- escisión VAR 2017-01-30 acreditada (antes no existía la serie corregida);
- benchmark KN publicado en lugar de SPY.

### Pruebas de software (2026-11-13, 19:35)
`uv run python -m pytest -q`: **73 aprobadas**. Las nuevas (`tests/test_backend.py`) cubren:
- calendario: feriados, cierres extraordinarios, Año Nuevo en sábado y 252 sesiones en 2024;
- adaptador del Data Curator: split 4:1, dividendo en acciones de hoy, escisión, discrepancia y esquema rechazado;
- Sharpe y Sortino con tasa constante calculados a mano, TE/IR con rendimientos activos e IR nulo con TE 0;
- regresión que recupera alpha y beta exactos, y mezcla KN/efectivo contra un bucle independiente;
- regla de elegibilidad del catálogo;
- señal NaN en efectivo solo en la activa;
- deriva por encima de 20% registrada sin ventas;
- diagrama consistente con el código, y detección de una función inexistente;
- corrida de extremo a extremo sobre el fixture SINTÉTICO, con JSON estricto, pestañas, HTML sin recursos externos y conciliación.

Las pruebas de software no son validación financiera.

### Revisión visual
Edge headless, 2026-11-13:
- **Pestaña de producto (entonces etiquetada KAVAN, hoy TAVAN):** títulos, tres grupos de indicadores, tablas de alpha/beta frente a KN y curvas de KN, activa y control.
- **FLUJO:** diagrama de 29 nodos y 31 aristas; navegación por enlace interno (#matriz-reto) que cambia de pestaña.

Pendiente: navegación manual con teclado (las flechas y Home/End están implementadas, pero no se probaron con lector de pantalla).

## Erratum del reporte `20261113-163451_tavan_8637b1bf73`

- **Error:** en `sensibilidad.csv` y en la sección 8 del HTML, la fila «Control sin gestión táctica / efectivo / cero» muestra Sharpe 0.800. Ese valor midió el exceso contra 0 en lugar de DFF, lo que contradice la definición del propio reporte («rendimiento diario en exceso de DFF»).
- **Alcance, rastreado en el código:** la configuración de esa corrida remuneraba el efectivo con DFF. Por eso la serie usada como tasa de referencia en las demás cifras (métricas por bloque, alpha/beta, selección de candidatos, Sortino) era DFF y no cambia. La única cifra afectada es esa celda de Sharpe; CAGR, drawdown, rotación y costos de la misma fila son correctos.
- **Corrección:** `corrida.py`, `historico.py` y `reporte.py` separan `libre_riesgo` (DFF siempre) de `efectivo_diario`; hay una prueba de regresión.
- **Recalculo:** no es posible. La curva del escenario «efectivo cero» no se guardó y los datos de entrada cambiaron. El reporte original se conserva sin alterar.

## Control TAVAN previo: 22 de 45 rebalanceos (2015-12-01 a 2026-08-14, 10.7 años; datos anteriores)

Corrida `20261113-160838_tavan_e1c3430eeb` (`config/tavan_historico_2015.yaml`; mismas cifras que `160447` y `160658`). Es una reproducción **parcial**: los rebalanceos anteriores no pueden reproducirse completos por ASN, EQR y SHPG (`EVIDENCIA_REQUERIDA_HISTORICO.md`). Las cifras se recalcularon para este periodo; no provienen del tramo 2019-2026.

| Serie | Rend. acumulado | CAGR | Volatilidad | Sharpe | Drawdown máx. | Alpha anual (IC 95%) | Beta |
|---|---|---|---|---|---|---|---|
| Control sin gestión táctica (70/30, con costos) | 269.99% | 13.00% | 16.10% | 0.70 | -25.80% | 1.72% [-3.59%, 7.03%] | 0.721 [0.676, 0.766] |
| Benchmark: SPY con dividendos (100%, teórico) | 342.65% | 14.91% | 17.79% | 0.74 | -33.70% | referencia | 1 |

- Regresión: n = 2,691, Newey-West con 8 rezagos, R² = 0.635, t del alpha = 0.63. El alpha no se distingue de cero. La beta depende de la exposición, de los activos y de sus pesos, no solo del efectivo.
- Costos: 19,249 USD; efectivo entre 20.8% y 39.0%; 720 operaciones.
- 297 salidas verificadas; 4 eventos corporativos aplicados (SIRO, LLTC, ANDV, ESRX); fidelidad máxima de 0.28 pp.
- La atribución concilia (diferencia 0.000000 USD) y los 720 triángulos coinciden con el libro, 0 fuera del rango diario.
- Gestión activa: pendiente de definición o aprobación.
- Sin validación prospectiva.

**Capa activa EXPERIMENTAL sobre el mismo tramo** (corrida `20261113-163451_tavan_8637b1bf73`, idéntica a `162834`):
- 16 candidatos; partición: calibración 2015-12 a 2020-11, validación 2020-12 a 2023-11, prueba 2023-12 a 2026-08.
- Ningún candidato pasó la calibración: control 0.768, mejor candidato MACD 0.690. No hay curva activa.
- En validación, el control tuvo Sharpe 0.06 y algunos candidatos más (MACD 0.35); no se eligen porque no cumplen el protocolo.
- Efecto de sincronización frente a exposición equivalente: negativo en los 16 candidatos en calibración.
- Cobertura idéntica (0% de días con posición sin señal).

**KN Core verificado** en el mismo tramo: correlación 0.999999, TE 0.12%, CAGR 14.90% reconstruido vs 14.82% publicado.

Tramos de verificación de eventos (no son el control): `20261113-160534` (2005-06 a 2006-11: UCL1, VPI, WGR) y `20261113-160540` (2007-06 a 2013-11: GLDN1, DNA1, ROH, MVL, MIL1, CHSI). Ambos conciliados, con salidas completas y marcadores coincidentes.

Pruebas en Edge con Playwright, reporte `160838`, 16 de 16 aprobadas:
- 13 secciones que se abren y cierran.
- Las curvas y el drawdown principales tienen solo SPY y el control.
- El selector funciona (NVDA, AAPL, MU).
- El cursor muestra la información completa de una compra y del rombo de evento de SIRO (canje por XRAY, con su fuente).
- Los triángulos de SIRO equivalen a sus operaciones; el evento no genera triángulos.
- Los 21 enlaces a CSV existen; la descarga es idéntica al original.
- Sin errores de JavaScript y sin solicitudes a internet.

## Tramo previo 2019-2026 (sustituido)

## Control TAVAN: reproducción de rebalanceos del motor externo (70/30)

Corrida vigente `20261113-153511_tavan_a720b0f159` (`config/tavan_historico_2019.yaml`; mismas cifras que `20261113-151100` y `20261113-153250`): 15 rebalanceos semestrales del libro `quality_momentum`, de 2019-06-03 a 2026-06-01, evaluados hasta 2026-08-14 (7.2 años); 151 instrumentos.

**Es un tramo, no la historia completa.** Los 45 rebalanceos están bloqueados por 21 posiciones sin evidencia (`EVIDENCIA_REQUERIDA_HISTORICO.md`). El tramo se eligió por ser el periodo continuo sin casos pendientes, no por su desempeño. Puede tener sesgo de supervivencia y no prueba la estrategia en otros periodos.

| Serie (2019-06-03 a 2026-08-14) | CAGR | Volatilidad | Sharpe | Drawdown máx. | Beta vs SPY |
|---|---|---|---|---|---|
| Control TAVAN (reproducción 70/30, con costos) | 14.13% | 18.20% | 0.66 | -25.75% | 0.73 |
| Réplica SPY/efectivo 70/30 con costos | 13.05% | 13.60% | 0.77 | -24.25% | 0.69 |
| SPY 100% con dividendos (teórico) | 17.22% | 19.66% | 0.77 | -33.70% | 1.00 |
| SPY/efectivo 70/30 (teórico) | 13.05% | 13.61% | 0.76 | -24.30% | 0.69 |
| KN US Equity Core (teórico) | 16.98% | 19.96% | 0.75 | -33.91% | 1.01 |

Observaciones verificadas:
- El control superó en CAGR a la mezcla SPY/efectivo 70/30 (+1.1 pp), pero con más volatilidad y menor Sharpe (0.66 frente a 0.77).
- Rotación anual de 102%; costos de 10,597 USD.
- Efectivo entre 20.9% y 39.1% del patrimonio por la deriva entre rebalanceos semestrales.
- Fidelidad: las 15 fechas de ejecución coinciden con las del motor y la desviación máxima del peso realizado es de 0.33 pp. No hubo órdenes diferidas ni límites de volumen activados.
- Sensibilidad: CAGR 14.24% con 0 pb, 13.68% con 25 pb, 13.21% con efectivo al 0% y 13.76% con retraso de 2 sesiones.

Alpha y beta frente a SPY (excesos diarios sobre DFF, n = 1,811, Newey-West con 7 rezagos): alpha anual **1.10%**, IC 95% [−6.25%, +8.45%], t = 0.29; beta **0.730**, IC 95% [0.677, 0.783]; R² = 0.62. El intervalo del alpha incluye 0, así que no se distingue de cero. La reserva de efectivo reduce la exposición, pero la beta de 0.730 también depende de qué acciones se tuvieron, de sus pesos y de su evolución entre rebalanceos; no se atribuye solo al efectivo.

Atribución: Σ resultado neto de 151 acciones (1,497,137.70 USD) + intereses del efectivo (92,492.61 USD) = variación patrimonial (1,589,630.32 USD); diferencia 1.4e-9 USD. Mayores contribuciones: MU (+20.1% del capital), WDC (+13.9%), NVDA (+12.3%). Menores: TPL (−5.4%), ON (−2.8%), IDXX (−2.0%).

Sin validación prospectiva: todos los resultados son históricos; no hay paper trading ni datos posteriores a las decisiones.

No es evidencia de habilidad: no hay ajuste por factores en el tramo, el periodo es corto y el sector usado por el motor es el actual (mirada al futuro declarada en su README).

## Corrida de verificación con la cartera de ejemplo

Corridas vigentes (locales, en `reports/`, no versionadas): TAVAN `20261113-141512_tavan_ddc571bef0` (`config/tavan_ejemplo.yaml`), KIVUN `20261113-141939_kivun_28eb40a167` (`config/kivun_ejemplo.yaml`) y KHATAR `20261113-142025_khatar_3d8edacd3a` (`config/khatar_ejemplo.yaml`). Las tres usan la misma cartera de ejemplo, así que sus pasivos y benchmarks coinciden. Las corridas anteriores se conservan sin sobrescribir; las de KIVUN y KHATAR anteriores a `141939` tienen el aviso de ejemplo con el nombre equivocado (TAVAN). Cartera: SPY 20%, PG 10%, AAPL, MSFT, JNJ, JPM y XOM 8% cada una, y 30% de efectivo.

**Esta cartera se eligió hoy solo para probar el software.** Contiene ganadores conocidos ex post (AAPL, MSFT), así que sus cifras tienen sesgo de selección y de supervivencia y **no son resultados de TAVAN** ni de ningún producto.

## Cifras (netas de costos modelados; benchmarks teóricos sin costos)

Periodo 2000-01-03 a 2026-08-14 (26.6 años).

| Serie | CAGR | Volatilidad | Sharpe | Drawdown máx. | Exposición media |
|---|---|---|---|---|---|
| Pasivo buy-and-hold | 13.89% | 18.47% | 0.69 | -35.29% | 76% (deriva hasta 91% en 2020-2026) |
| Pasivo rebalanceado mensual | 9.49% | 12.85% | 0.61 | -34.94% | 70% |
| Réplica SPY/efectivo 70/30 con costos | 6.68% | 13.32% | 0.40 | -41.83% | 70% |
| SPY 100% con dividendos | 8.31% | 19.28% | 0.40 | -55.20% | 100% |
| SPY/efectivo 70/30 teórico | 6.67% | 13.33% | 0.40 | -41.91% | 70% |
| KN US Equity Core | 8.39% | 19.24% | 0.41 | -53.98% | 100% |

## Experimento de gestión activa (solo TAVAN, EXPERIMENTAL)

La selección se simula con datos truncados al 2019-12-31. Sus métricas son idénticas a las de las corridas anteriores con simulación continua.


- 16 candidatos (8 reglas, cada una con y sin filtro de régimen). **Ninguno pasó la calibración**: el mejor Sharpe fue 0.334 (`ema_50_200`), contra 0.333 + 0.10 exigido. Se conserva el control pasivo y no se evaluó ningún candidato en la prueba final. Los resultados negativos se conservan.
- En calibración y validación, todos los candidatos tienen **efecto de sincronización negativo**, de -0.4 a -3.4 pp de CAGR, además del efecto por menor exposición (exposición media 24%-58% contra 70%).
- El **filtro de régimen** redujo el Sharpe en 13 de 16 comparaciones. Mejoró en `sma_100` (calibración), `macd_12_26_9` (validación) y `mom_126` (validación). No es una mejora estable.
- Los regímenes causales cambian de 7 a 9 veces por año por activo (13 en el agregado de cartera). Detectan las fases bajistas retrospectivas con un retraso mediano de 16 a 47 sesiones; entre 0 y 15 episodios por activo no se detectan.
- Sensibilidad del pasivo rebalanceado: CAGR 9.51% (0 pb), 9.49% (5 pb), 9.48% (10 pb), 9.42% (25 pb); con efectivo al 0%, 8.82%; con retraso de 2 sesiones, 9.59%.

## Pruebas de software (no son validación financiera)

`uv run python -m pytest -q`: 52 pruebas, todas aprobadas el 2026-11-13. Cubren:
- Contabilidad: patrimonio constante con activos planos, retorno y deriva conocidos, costos sin creación de capital, comisión mínima, acciones enteras con residual conciliado, split y dividendo sin doble conteo, interés Act/360.
- Ejecución: en t+1, invariancia ante cambios futuros, orden diferida sin cotización, nunca a precio arrastrado, racha sin cotización que detiene la corrida, límite de participación con volumen previo (el volumen del día de ejecución se ignora), truncado del mercado.
- Bloqueos: deslistado y falta de listado.
- Referencias y políticas: 70/30 verificado de forma independiente, no redistribución del efectivo, determinismo.
- Configuración: rechazos de cartera y configuración (moneda, 70/30, producto desconocido, gestión activa en KIVUN/KHATAR, claves retiradas, participación fuera de rango) y aceptación de KIVUN y KHATAR con cartera externa.
- Indicadores y regímenes: causalidad de indicadores, confirmación de régimen, retraso de detección, voto de cartera normalizado por el bloque invertido, transiciones.
- Métricas contra un cálculo independiente.

En cada corrida se validan además el rendimiento total por activo, las rachas sin cotización, la conciliación del efectivo, la causalidad de cada candidato y la separación de la prueba final (ver `validaciones.csv`).

## Revisión visual (Edge headless, capturas de página completa)

Revisados en TAVAN y KIVUN: encabezado con producto y aviso de ejemplo, resumen, curvas base 100 con marcas de inicio de validación y prueba, patrimonio en USD, drawdown, pesos con línea objetivo 70/30, activos individuales con cobertura en la leyenda, costos, operaciones mensuales, candidatos hasta 2019-12-31 (TAVAN), regímenes con bandas, franja y leyenda, tablas, transiciones, validaciones, hashes y configuración.

Defectos encontrados y corregidos:
- Las bandas de fondo de régimen no se dibujaban.
- Las etiquetas del eje logarítmico eran confusas.
- Las barras diarias de operaciones eran invisibles.
- Había títulos cortados.
- Faltaban acentos.
- SPY no aparecía como benchmark.
- El texto de las tablas estaba alineado a la derecha.
- El aviso de ejemplo nombraba a TAVAN en KIVUN y KHATAR.

## Qué no está verificado

- La elegibilidad US Equity se infiere del universo KN; la ficha de SPY no se contrastó con el prospecto.
- Control sectorial no verificado (sin clasificación).
- No hay tratamiento de deslistados (se bloquea la corrida).
- La calidad la decide el motor externo, que entregará su cartera como CSV (`ticker,peso`); su código no se integra en este módulo.
- El límite de participación nunca se activó con esta cartera y 1 M USD (0 eventos): está probado con datos sintéticos, no con un caso real.
- En KIVUN y KHATAR no hay tabla de sensibilidad (hoy solo se calcula con el archivo de experimentos de TAVAN).
