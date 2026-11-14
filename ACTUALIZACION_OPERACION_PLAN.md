# Actualización vigente: datos, reto, HTML y backend reproducible

## Vigencia de este documento (revisado 2026-11-14)

Sigue vigente en lo que no se indica abajo. Puntos superados (el texto original se conserva para trazabilidad):
- **§6 «exactamente dos pestañas», KAVAN y el criterio 7:** el reporte tiene cuatro pestañas (TAVAN | Quality Momentum, KIVUN, KHATAR y FLUJO; D47-D48).
- **§5, estado «fuera de alcance»:** en el contrato v2 se llama «no aplica», con `responsabilidad_externa` (D49).
- **§1, ASN y EQR:** resueltos con la nueva versión de datos (R02). SHPG sigue como decisión de mandato (P04).
- **§8, rutas `docs/…`:** son relativas a `operacion/`. El índice está en `operacion/README.md`.
- **«Uso y precedencia» y §5, referencias a `RETO_WEALTHTECH.md`:** la versión vigente es `operacion/docs/RETO_WEALTHTECH.md`.
- **KIVUN y KHATAR:** KHATAR ya tiene motor integrado y resultado exploratorio (D52-D66).

## Uso y precedencia

Este documento complementa y actualiza `INSTRUCCIONES_OPERACION.md`. Para conflictos, estas decisiones recientes prevalecen sobre la versión inicial. Lee también `operacion/docs/RETO_WEALTHTECH.md`, extraído de la presentación entregada por el usuario, y las instrucciones reales del repositorio.

Destino: `C:\Proyectos\Excess-Return-on-Pensionadas-`, rama `operacion`. Este documento fue preparado fuera de ese repositorio; el estado del código debe verificarse allí.

**Primera sesión en Plan Mode:** inspección y plan solamente. No modificar aplicación, datos, dependencias ni lanzar backtests. El plan debe especificar documentos y cambios a implementar después de su aprobación, usando el mecanismo de planificación que permita Claude. Las decisiones de producto aquí expresadas ya están tomadas; no volver a pedir su aprobación una por una.

## 1. Datos nuevos: cambio intencional

El usuario confirma que reemplazó y amplió `referencias/Time_Series/`. No tratarlo como corrupción ni restaurar automáticamente la versión anterior. La imagen muestra además un archivo llamado `Copia de tickers_bulk`; la extensión y el esquema deben inspeccionarse, no inferirse por el icono. Contiene categorías de tickers según el usuario.

Planificar un inventario de la nueva versión y comparación con el manifiesto de la corrida 16:34: añadidos, modificados, ausentes, esquemas, fechas, moneda, ajustes, duplicados y calidad. Los conteos informados anteriormente son antecedentes, no resultados comprobados de este nuevo inventario.

Localizar de nuevo ASN, EQR y SHPG. Comprobar identidades, cobertura durante tenencia y eventos. Más archivos no equivale automáticamente a resolver bloqueos ni a aprobar elegibilidad.

Localizar DFF y KN US Equity Core en todas las fuentes autorizadas locales, incluidas carpetas distintas de Time_Series. No suponer que cada archivo de esa carpeta es una serie de precio. Distinguir catálogos, tasas, índices y OHLCV. Las cargas deben usar esquemas y roles de datos explícitos, no un glob indiscriminado.

SPY deja de ser dependencia obligatoria de la corrida principal. Su ausencia solo puede afectar una comparación opcional. Sustituir calendarios o dependencias ocultas de SPY por un calendario bursátil explícito y documentado; nunca deducir sesiones válidas a partir de un único activo con huecos.

DFF sigue siendo una entrada necesaria cuando se usa como tasa libre de riesgo o remuneración. Si falta, informar el bloqueo concreto y proponer una fuente verificable; no reemplazarla por cero silenciosamente ni inventar tasas. No se autoriza restaurar o descargar datos a escondidas.

Cada nueva corrida tendrá identificador, manifiesto con hashes SHA-256, datos/versiones, configuración efectiva, política de precios, fechas y versión del código. Detectar cambios de entrada durante la ejecución y detener o invalidar la corrida. Para evitar cambios concurrentes, proponer una instantánea inmutable o un directorio de versión separado, preservando originales y evitando copias masivas innecesarias.

No sobrescribir reportes previos ni decir que una corrida con datos nuevos reproduce exactamente una anterior. Un hash permite detectar cambios, no recuperar el archivo perdido. Sin copia de los datos antiguos no se promete regeneración exacta.

## 2. Catálogo de tickers y sectores

Inspeccionar formato, columnas y cobertura de `Copia de tickers_bulk`. Distinguir ticker, identificador permanente, bolsa, moneda, país, tipo de instrumento, sector, industria y estado activo/deslistado solo cuando existan.

Documentar correspondencias, duplicados, símbolos reciclados, cambios de ticker y valores faltantes. No inferir domicilio estadounidense solo de cotizar en USD. No usar categoría o sector como peso ni señal sin metodología explícita.

Si el catálogo es actual y no histórico, usarlo para información descriptiva actual y control presente. No atribuir sus categorías retrospectivamente como si fueran point-in-time. Si se usa una aproximación histórica, etiquetarla y conservar la limitación.

Vincular el catálogo al control de elegibilidad y concentración, sin cambiar pesos externos silenciosamente. Para SHPG separar regla más amplia del reto y mandato más estrecho del usuario; mantener la decisión de ampliación pendiente.

## 3. Corrección de métricas y reporte anterior

Verificar el arreglo comunicado en `corrida.py`, `historico.py` y `reporte.py`. No asumir que 58 pruebas anteriores demuestran el estado actual.

Separar tres conceptos: rendimiento efectivo de caja, tasa libre de riesgo para medir exceso y objetivo mínimo aceptable de Sortino. Mantener DFF como referencia de Sharpe y alpha y, si es la convención escogida, de Sortino, independientemente de que la caja gane DFF o 0%. Documentar anualización y conversión de tasa a retornos por periodo, incluyendo fines de semana y desfase de disponibilidad.

El error se acredita por inconsistencia de fórmulas, no por afirmar que un Sharpe necesariamente debe moverse en cierta dirección. No usar monotonicidad del Sharpe como única prueba. Probar cálculos con referencia constante y denominadores correctos.

Auditar qué cifras afectó realmente el cambio. No asumir que solo una celda era incorrecta sin rastrear dependencias. Registrar un erratum del reporte 16:34 y conservarlo sin alterar sus resultados originales. Si los artefactos guardados bastan para recalcular el reporte, hacerlo luego sin cambiar operaciones y con nueva versión y trazabilidad; si no bastan, no simular que se regeneró.

## 4. Historial, control y capa activa

Mantener el objetivo de reproducir los 45 rebalanceos de `Experiment_1/quality_momentum`; nueva auditoría para determinar cobertura alcanzable. Datos desde 2000 sirven de preparación; no inventar pesos anteriores a junio de 2004.

Valuar cada posición durante tenencia y salida, tratar canjes y pagos documentados, distinguir eventos comprobados de aproximaciones y no liquidar ficticiamente al último cierre. No eliminar instrumentos para completar el periodo.

La capa EMA 50/200 está autorizada para simulación experimental, no como ganadora. Utilizar el candidato existente si coincide con las reglas: rápida mayor que lenta mantiene/recompra al objetivo externo; rápida menor o igual sale a caja; señal al cierre y ejecución posterior válida. Documentar calentamiento, inicialización de EMA, datos ajustados usados, prioridad de salida externa, órdenes pendientes, cancelaciones ante nuevas señales y rebalanceos.

No repetir la búsqueda de 16 candidatos ni condicionar dibujar la curva a superar calibración. No ocultar que ninguno superó el criterio anterior. No afirmar evaluación independiente en periodos ya observados. Las reglas deben ejecutarse de forma determinista sin consultar una IA.

USD en todas las carteras. Control: 70% invertido y 30% efectivo objetivo en rebalanceos externos con deriva entre fechas. Activa: salidas dejan más efectivo; recompras respetan objetivos, costos y efectivo disponible. No prometer piso continuo ni forzar inversión cuando la señal es negativa.

## 5. Reto y matriz de evidencia

Aplicar `operacion/docs/RETO_WEALTHTECH.md`. El benchmark de esta ruta con código es KN US Equity Core. SPY pertenece a la otra modalidad y no debe reaparecer como principal.

Auditar máximo 20% por acción sobre patrimonio total como interpretación operativa explícita: validar objetivos, órdenes y exposición realizada en cada sesión y tras eventos. Mostrar incumplimientos por deriva y definir corrección en próxima ventana ejecutable sin fingir venta instantánea. Distinguir límites de acciones de límites propios para ETF. Si la reproducción histórica incumple, reportarlo; una versión que corrige pesos es una variante separada, no reproducción exacta.

No añadir un límite sectorial oficial inexistente. Mostrar concentración y clasificaciones no verificadas. Diferenciar restricciones del reto de decisiones internas 70/30 y US Equity/ETF USD.

La hipótesis de EMA redactada después de observar datos no es hipótesis previa. La respuesta a señales no demuestra por sí sola cumplimiento del criterio de modelos dinámicos. Identificar la brecha sin inventar aprendizaje o iniciar optimización automática.

Comprobar uso real del Investment Lab. No asumir que usar sus datos o pesos significa integrar todas sus librerías. Proponer el mínimo camino verificable de integración o declarar la brecha para revisión; no reescribir todo el backend ni instalar bibliotecas durante planificación.

Generar matriz por corrida con estados cumple verificado / parcial / no cumple / no verificado / fuera de alcance. Cada estado lleva página fuente, evidencia enlazada, limitación y siguiente acción. Pruebas unitarias aprobadas no equivalen a rentabilidad, falta de sobreajuste o cumplimiento regulatorio. No autoasignar puntuación oficial del jurado.

## 6. HTML: exactamente dos pestañas superiores

> **Superado (2026-11-14):** el reporte tiene cuatro pestañas (D48); ver `operacion/docs/ESTRUCTURA_HTML.md`.

Conservar estilo, componentes y gráficas actuales. No crear otra aplicación ni depender de servidor para consultar el reporte.

### KAVAN

> **Nota posterior (2026-11-13):** la etiqueta visual se corrigió a «TAVAN | Quality Momentum» y el reporte pasó a cuatro pestañas (TAVAN, KIVUN, KHATAR, FLUJO). Ver `INSTRUCCIONES_OPERACION.md` y `docs/ESTRUCTURA_HTML.md`; lo que sigue se conserva como registro.

Usar literalmente `KAVAN` como etiqueta visual solicitada. Mantener `tavan` como identificador interno y `TAVAN Quality Momentum` como nombre canónico de estrategia; esta petición visual no autoriza migrar IDs, archivos o resultados. Documentar el alias para evitar confusión.

Dentro: resumen superior, alpha y beta, tres curvas, drawdown, efectivo, regímenes, detalle por acción, operaciones, atribución y un resumen de cumplimiento operativo del reto.

Las tres curvas principales serán exclusivamente:
1. KN US Equity Core, serie publicada verificada.
2. Gestión activa experimental EMA 50/200.
3. Control sin gestión táctica con pesos históricos externos.

Fechas y capital comparables, mismo modelo de costos para carteras y diferencias de exposición visibles. KN es una referencia teórica; documentar tratamiento de dividendos y costos. No exigir igualdad por correlación alta entre serie publicada y reconstruida: explicar sus diferencias y fijar fuente.

Alpha y beta de ambas carteras frente a KN, recalculados con rendimientos en exceso de DFF y errores robustos documentados. Mostrar intervalo de alpha, R² y observaciones en detalle. No reutilizar cifras contra SPY. Si datos faltan, indicar no disponible y bloqueo real.

Selector de cartera y ticker para ver operaciones verdaderas: triángulos verdes de compra, rojos de venta, forma que distingue entrada/aumento/reducción/salida, eventos corporativos con marcador diferente. Hover con fechas, cantidad, precio real, costos y motivo. Regímenes causales separados de retrospectivos. No mezclar registros de ambas carteras.

En cumplimiento: mostrar requisitos operativos resumidos, evidencias y pendientes; enlazar al detalle en FLUJO. No hacer parecer que el módulo cubre pitch, modelo comercial, idoneidad o regulación.

### FLUJO

Reemplaza la idea de una ventana modal como acceso principal por esta segunda pestaña. Contiene un diagrama legible de extremo a extremo y detalles desplegables para el programador:

Entradas de precios, catálogo, pesos, eventos, tasa y benchmark → identificación/versionado → validaciones → calendario y disponibilidad → eventos y valuación → rebalanceos externos → bifurcación control/activa → EMA solo activa → objetivos → controles de efectivo, concentración, liquidez y elegibilidad → propuestas → ejecución posterior → posiciones/caja → conciliación → métricas/atribución → JSON/CSV/HTML.

Representar el bucle diario y la separación de señal al cierre y ejecución en apertura; reflejar el orden real del código. Incluir ramas de faltantes, orden parcial/diferida, cancelación, evento corporativo y error fatal. Diferenciar fuente externa, cálculo interno y salida.

Cada nodo mostrará entrada, función/módulo real, transformación, salida y validaciones. No inventar funciones ya implementadas. Añadir estado implementado/propuesto y evidencias del reto. Evitar exponer rutas personales o secretos en artefactos compartibles.

Mantener fuente editable única del diagrama, versión y vínculo con documentación. Regenerarlo al cambiar el ciclo; validar nodos/enlaces y navegación. No afirmar que se actualiza automáticamente si no hay un mecanismo real. Renderizado local sin CDN, fuentes remotas ni IA.

## 7. Entrega como módulo de backend

Preparar código legible, modular y reutilizable para que un programador construya un frontend. No crear un servicio web nuevo sin necesidad. Mantener una CLI y funciones públicas estables que consuman contratos versionados, independientes del HTML.

Separar adaptadores de datos, validación, señales, construcción de objetivos, ejecución, contabilidad, riesgo, métricas, atribución y renderizado. El frontend no debe recalcular retornos o reglas financieras distintas del backend.

Documentar firmas y contratos reales, unidades, fechas/husos horarios, moneda, convención de pesos, entradas requeridas, valores ausentes, errores y códigos de salida. Si se propone una interfaz nueva, marcarla propuesta hasta implementarla.

Entregar JSON/CSV estructurados además del HTML: resumen, curvas, posiciones, operaciones, eventos, indicadores/regímenes, contribuciones, cumplimiento y manifiesto. Cada resultado debe identificar run_id, schema_version, versión de código/datos, parámetros y advertencias. JSON válido sin NaN ni Infinity: usar null y motivo. Documentar paginación o partición para operaciones grandes sin imponer un servidor.

Separar funciones públicas de rutas absolutas del equipo. Rutas configurables relativas al proyecto, lockfile, versiones y comandos de instalación/validación/ejecución/exportación. Reutilizar polars/numpy y herramientas comprobadas; no introducir Dash o pandas por defecto.

Proporcionar ejemplos mínimos de llamada desde Python y CLI, fixture sintético pequeño y esperado, y esquema de integración de un frontend que consume resultados. No empaquetar datasets completos ni libros. Documentar qué datos licenciados debe aportar quien replique.

Docstrings y comentarios explican supuestos, fórmulas, causalidad, casos especiales y unidades; no comentar trivialidades ni copiar el código como documentación. README de transferencia con instalación limpia, prueba rápida, errores frecuentes y limitaciones.

**No se requiere IA en tiempo de ejecución:** carga, backtest, señales, órdenes simuladas, métricas, exportación y reporte corren con código/configuración. Sin claves de LLM, prompts, agentes ni llamadas a modelos. IA puede ayudar al desarrollo, no decidir las operaciones de cada corrida. Paper trading y broker real siguen fuera de alcance; no declarar funciones futuras como existentes.

## 8. Documentos que deben mantenerse en el repositorio

Adaptar a documentación existente evitando duplicados:
- `INSTRUCCIONES_OPERACION.md`: decisiones vigentes y referencias a especificaciones.
- `docs/RETO_WEALTHTECH.md`: fuente y reglas verificadas de la presentación.
- `docs/CUMPLIMIENTO_RETO.md`: matriz con evidencia, alcance y pendientes.
- `docs/AUDITORIA_DATOS.md`: nueva versión, catálogo, clasificación temporal y faltantes.
- `docs/METODOLOGIA.md`: tasas, métricas, ejecución, benchmark, control y activa.
- `docs/ARQUITECTURA_BACKEND.md`: módulos, dependencias, contratos y separación del HTML.
- `docs/CONTRATO_RESULTADOS.md`: esquemas de entradas/salidas y ejemplos.
- `docs/FLUJO_OPERACION.md` o fuente equivalente: flujo único versionado.
- `docs/GUIA_INTEGRACION_FRONTEND.md`: uso sin IA, funciones/CLI y exportaciones.
- `docs/RESULTADOS_VERIFICACION.md`, `docs/REGISTRO_DECISIONES.md`, `docs/ESTADO_ACTUAL.md` y README: pruebas reales, erratum, decisiones, comandos y pendientes.

## 9. Plan y criterios de aceptación

En Plan Mode entregar plan ejecutable por fases: auditoría nueva → contratos/tasas → historial/control → activa fija → reglas del reto → exportaciones/backend → pestañas/flujo → verificación y documentación. Para cada fase: archivos, cambio, dependencias, prueba y criterio de salida. Separar bloqueos reales de tareas que pueden continuar sin los datos faltantes.

Después de aprobar el plan, implementar sin reconfirmar decisiones ya autorizadas. Verificar:
1. Nueva versión de datos identificada sin sobrescribir fuentes ni reportes antiguos.
2. Catálogo leído por su esquema y ausencia de dependencia obligatoria de SPY.
3. DFF, efectivo y objetivo de Sortino separados y cálculo independiente comprobado.
4. Señales sin futuro, cobertura común, eventos, órdenes pendientes y conciliación.
5. Límite de acción y exposición realizada con pruebas de deriva/canje y excesos visibles.
6. Tres curvas y alpha/beta frente a KN, sin confundir experimento con ganador.
7. Dos pestañas superiores KAVAN y FLUJO, navegables por teclado y sin red. (**Superado (2026-11-14):** cuatro pestañas, TAVAN, KIVUN, KHATAR y FLUJO; D48.)
8. Diagrama consistente con funciones reales y exportaciones consumibles por un frontend.
9. Ejecución reproducible desde CLI y ejemplo programático sin IA; pruebas en entorno limpio con fixture antes de datos completos.
10. Matriz de reto sustentada, no aprobación global automática.

No hacer commit, push, despliegue, operaciones reales ni paper trading. No borrar archivos, descargar sustitutos o restaurar datos originales sin una necesidad y autorización explícitas.
