# Diagnóstico Fase 0: TAVAN Quality Momentum

> **Nota (2026-11-13, traslado a `operacion/`):** documento histórico; sus rutas describen la estructura de su fecha. Hoy los datos están en `../referencias/` y las corridas históricas en `../reports/` (rutas relativas a `operacion/`); los comandos se ejecutan desde `operacion/` (`docs/ESTADO_ACTUAL.md`).

Fecha: 2026-11-13. Detalle de datos en `AUDITORIA_DATOS.md`; bibliografía en `REFERENCIAS_METODOLOGICAS.md`.

> **Actualización posterior a la Fase 0 (2026-11-13).** Las decisiones del usuario sustituyen las propuestas de este documento donde lo contradicen. Detalle en `REGISTRO_DECISIONES.md`:
> - D1: caso base 70% invertido / 30% efectivo. El archivo de cartera da pesos sobre el **patrimonio total que suman 0.70**, no pesos del bloque que suman 1, como decía §4.1 de las instrucciones.
> - D2: el componente de calidad **no se implementa**. La capa activa es un experimento táctico sobre los mismos instrumentos del archivo, no TAVAN Quality Momentum. La propuesta de momentum transversal de §3 queda en suspenso.
> - D3: comparación contra SPY con dividendos, SPY/efectivo 70/30 y KN Core como control.
> - D5: **no** se liquida un deslistado al último cierre (contra lo propuesto en §5): la corrida se bloquea hasta definir el tratamiento. Comisión por acción configurable, 0 por defecto, con la exclusión declarada.
> - D7: `referencias/` y `reports/` excluidos de Git.
> - Calidad: el motor externo entregará su cartera como CSV; no se integra su código. La fila 5 del plan (§6) queda descartada.

## 0. Estado del repositorio [C]

- Ubicación: `C:\Proyectos\Excess-Return-on-Pensionadas-`. Rama activa: `operacion`, que sigue a `origin/operacion` en el commit `53632ad`.
- Versionado: `README.md` (una línea) y `.gitignore` (`.env`). Sin rastrear: `INSTRUCCIONES_OPERACION.md`, `referencias/` y ahora `docs/`.
- No existen código de aplicación, `pyproject.toml`, dependencias, pruebas, `AGENTS.md` ni `CLAUDE.md`. Las únicas instrucciones locales son `INSTRUCCIONES_OPERACION.md`.
- Entorno: `uv` 0.11 y Python 3.14. El Control de Aplicaciones de Windows bloquea `pandas` y `pyarrow`; `polars`, `numpy`, `plotly`, `pyyaml` y `pytest` funcionan. Esto condiciona la selección de dependencias.

## 1. Componentes reutilizables y riesgos del código de referencia

No hay código reutilizable. El bot es intradía, de un solo símbolo cripto en MT5 y envía órdenes reales. Tiene errores de dimensionamiento y de estado (ver auditoría, §7). Se reutiliza solo como idea: registrar cada decisión con las condiciones que la produjeron. El riesgo principal es operativo: ejecutarlo opera la cuenta abierta en el terminal MT5. No contiene credenciales.

## 2. Datos: cobertura, calidad y disponibilidad histórica

| Tema | Hallazgo | Consecuencia |
|---|---|---|
| Precios | 2,203 tickers, 1998-01-02 a 2026-08-14, brutos + ajustados + apertura real + volumen; sin duplicados ni nulos [C] | Suficiente para el motor y el momentum |
| Universo | Membresía diaria KN Core con 622-916 miembros, que incluye deslistados [C]; regla de construcción no documentada [P] | Universo histórico utilizable; resultados exploratorios hasta verificarlo |
| Calidad (fundamentales) | **No existen** en ningún conjunto local [C] | La mitad "Quality" de TAVAN no es calculable hoy |
| Deslistamientos | Sin retorno de deslistamiento [C] | Requiere una política explícita y sensibilidad |
| Liquidez | DFF diaria 1998-2026-08-14 [C], fuente inferida | Remunerar el efectivo con una serie histórica, no con una tasa fija |
| Benchmarks | Índice KN Core de retorno total [I], no invertible; SPY con retorno total desde 1998 [C] | Ambos disponibles |
| Factores | Contribuciones, no exposiciones; modelo provisional y método no documentado [C/P] | Solo atribución ex post exploratoria |
| Fin de datos | Precios hasta 2026-08-14; universo y factores hasta 2026-11-06 | La evaluación termina el 2026-08-14 |
| Otros | `SIX` sin precios (1,008 días de membresía); 175 series con ≥ 5 cierres repetidos; 280 con días de volumen cero | Límite de antigüedad del precio y filtro de negociabilidad |

## 3. TAVAN: reglas existentes y decisiones pendientes

**Reglas existentes verificables: ninguna.** El nombre solo aparece en `INSTRUCCIONES_OPERACION.md`. Todo lo que sigue es una **propuesta de hipótesis** para aprobación, no una especificación encontrada.

### Momentum (calculable con datos locales)

- Señal: retorno total de 12 meses que excluye el último mes (t-252 a t-21 sesiones), con el precio ajustado `m_close_dividend_and_split_adjusted`. Es el estándar académico, con un solo parámetro principal.
- Elegibilidad en la fecha de señal: miembro KN Core ese día; 252 sesiones de historia; último precio con ≤ 5 sesiones de antigüedad; monto operado mediano de 63 días por encima de un umbral (p. ej., USD 5 M).
- Frecuencia: mensual. La señal se calcula al cierre del último día hábil y se ejecuta en la apertura del siguiente.

### Calidad: tres alternativas

| Opción | Qué exige | Ventaja | Debilidad |
|---|---|---|---|
| A. Fundamentales point-in-time (rentabilidad bruta / activos, ROE, apalancamiento, accruals) con fecha de publicación | Una fuente nueva con fecha de presentación (p. ej., KaxaNuk Data Curator) | Es "calidad" en sentido estricto | Datos que hoy no existen; riesgo de plazo |
| B. Proxy de estabilidad con precios: baja volatilidad residual o baja beta, calculada por nosotros con ventana pasada | Nada adicional | Implementable ya | **No es calidad**. Debe renombrarse (p. ej., "TAVAN-MV Momentum + Baja Volatilidad") |
| C. Momentum puro como primer experimento ("TAVAN-M") mientras se resuelve A | Nada adicional | Valida el motor y los controles sin inventar calidad | Producto incompleto respecto a su nombre |

**Recomendación:** C de inmediato y A en paralelo, si existe una fuente de fundamentales con fechas de publicación. B solo como experimento separado y con nombre propio. Combinación propuesta cuando haya calidad: promedio de rangos percentiles (z-score acotado) 50/50 entre calidad y momentum, desempate por ticker. Posiciones: 30, equiponderadas dentro del bloque invertido, con tope de 10% del bloque por emisor y de 30% por sector KN (sector inferido de los archivos de factores [I]). Salida: el activo se vende si cae fuera del top 45 (banda de retención para reducir rotación) o si deja de ser elegible.

## 4. Política de liquidez: discrepancia a resolver

- **Conflicto material:** su mensaje pide **10% de liquidez y 90% de inversión**. `INSTRUCCIONES_OPERACION.md` fija **70% invertido / 30% efectivo** en §1.1, §4, §4.1, §4.2, §6 y §14. No elijo uno por conformidad: el motor admitirá el porcentaje como parámetro, pero el caso base, el benchmark mixto y los controles dependen de esta cifra.
- Si el caso base es 90/10, el peso objetivo sobre patrimonio es `0.90 * peso_del_bloque`, y el benchmark mixto es 90% benchmark / 10% DFF.
- Políticas (válidas para cualquier porcentaje *x* de efectivo):
  1. **Objetivo de *x* en cada rebalanceo mensual**, con deriva entre fechas. **Recomendada**: es la única coherente con una cartera mensual sin rotación adicional.
  2. Piso de *x* verificado en cada cierre, con restauración en la siguiente apertura y costos. Añade operaciones pequeñas y frecuentes.
  3. *x* diario, con rebalanceo diario. Es costoso; sirve como límite teórico, no como producto.
- Efectivo remunerado con DFF en Act/360 [P], con sensibilidad a 0% y DFF − 50 pb. El efectivo residual por redondeo de acciones se concilia dentro del bloque de efectivo.

## 5. Comparación, ejecución, costos y validación

- **Benchmark principal (propuesta, a fijar antes de ver resultados):** SPY con retorno total. Es invertible, identificable, en USD, con historia desde 1998, y su gasto (0.0945% anual [I]) ya está incluido en el precio. Control de universo: el índice KN Core, que es teórico y sin costos. Correlación diaria entre ambos: 0.985 [C].
- **Series:** benchmark 100%; benchmark mixto (*x* en DFF) con el mismo calendario mensual simulado con deriva; pasivo buy-and-hold y pasivo rebalanceado (mismos activos y pesos iniciales que TAVAN en la primera fecha); **control equiponderado sobre el mismo universo elegible** (30 acciones al azar con semilla fija, o el universo completo equiponderado); TAVAN activo.
- **Ejecución:** señal al cierre de t; ejecución en `c_open` de t+1 con precios brutos y cantidades ajustadas por split; acciones enteras por defecto; ventas antes que compras. No se opera un precio con más de 5 sesiones de antigüedad; esa posición se mantiene valuada y marcada.
- **Costos base:** comisión 0 + USD 0.005 por acción, con mínimo de USD 1; spread/slippage de 5 pb por lado. Sensibilidad: 0, 10 y 25 pb. Participación máxima del 5% del volumen diario.
- **Deslistamientos:** se liquida al último cierre disponible. Sensibilidad: −30% para tickers con sufijo `Q` (quiebra) [I]. La posición no desaparece: pasa a efectivo con su registro.
- **Validación:** partición fija de calibración 2000-2012, validación 2013-2019 y prueba final 2020-2026-08-14 [P]. Sin optimizar parámetros en la prueba final. Registro de todos los experimentos. Bootstrap por bloques para la incertidumbre del IR. Alpha solo con regresión sobre factores declarados; si se usan los factores KN, se etiqueta como exploratorio.

## 6. Plan priorizado

| # | Fase | Entregable | Depende de |
|---|---|---|---|
| 1 | Datos y contrato | `pyproject.toml` (polars, numpy, plotly, pyyaml, pytest), `config/tavan.yaml` con validación, cargador de precios, membresía y DFF con rutas configurables, comando `validar-config` | Decisión D1 (efectivo) |
| 2 | Motor y pasivos | Contabilidad por sesión, órdenes en t+1, splits, dividendos, deslistamientos; benchmark 100%, mixto, buy-and-hold y rebalanceado; las pruebas de §10.1 | 1 |
| 3 | Reporte | HTML local con plotly embebido (sin red): base 100, patrimonio en USD, drawdown, pesos y efectivo, retornos mensuales, operaciones, métricas, y los CSV en `reports/<run_id>/` | 2 |
| 4 | TAVAN-M | Señal de momentum, cartera, controles sobre el mismo universo, sensibilidad a costos y retrasos | 2, D2 |
| 5 | Calidad | Integrar fundamentales PIT si existe la fuente (opción A) | D2, fuente |
| 6 | Validación y entrega | Fuera de muestra, guía de uso, evidencia de pruebas | 4 |

KIVUN y KHATAR: solo un identificador reservado en la configuración que el validador rechaza como "metodología pendiente". Sin cálculos.

## Decisiones materiales pendientes

| ID | Decisión | Recomendación |
|---|---|---|
| D1 | Caso base de efectivo: 90/10 (su mensaje) o 70/30 (instrucciones) | Que usted la confirme; el motor queda parametrizado |
| D2 | Calidad: A, B o C | C ahora, A en paralelo si hay fuente PIT |
| D3 | Benchmark principal | SPY retorno total; KN Core como control |
| D4 | Periodo y partición | 2000-01-03 a 2026-08-14; 2000-12 / 2013-19 / 2020-26 |
| D5 | Costos base y deslistamiento | Los de §5, con sensibilidad |
| D6 | Política de efectivo | Opción 1 (objetivo en rebalanceo mensual) |
| D7 | `.gitignore` para `referencias/` y `reports/` | Añadirlo antes de cualquier commit |
| D8 | ¿Existe una fuente de fundamentales con fecha de publicación a la que el equipo tenga acceso? | Información que solo usted puede dar |

No asumo que TAVAN supere a las alternativas pasivas: el plan está diseñado para medirlo, incluido el caso de que no lo haga.
