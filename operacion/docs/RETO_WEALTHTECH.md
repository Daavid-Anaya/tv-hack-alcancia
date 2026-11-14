# Reto WealthTech: referencia documental y alcance de operación

## Fuente y uso

Resumen estructurado de la presentación proporcionada por el usuario, no transcripción literal ni certificación de cumplimiento.

- Fuente principal: `Reto_WealthTech_6.pdf`, 14 páginas (copia local del usuario, fuera del repositorio).
- Complemento: `Reto_WealthTech.html`, diapositivas y notas del presentador (copia local del usuario, fuera del repositorio).
- Requisitos usados por la matriz automática: `src/pensionadas/reto_wealthtech.yaml`; resultado vigente en `docs/CUMPLIMIENTO_RETO.md`.
- Revisión: 13 de noviembre de 2026. Las reglas principales de ambos archivos coinciden.
- Las cifras de contexto y afirmaciones regulatorias se atribuyen a la presentación; no fueron verificadas externamente. No convertirlas en conclusiones legales o promesas de inversión.

## Contenido de la presentación

| Página | Tema | Contenido |
|---|---|---|
| 1 | Alfa a la vista | Construir una empresa de inversión que ayude a generar el rendimiento faltante para el retiro, mediante inversión activa y transparente. |
| 2 | Ana y Miguel | Contrasta a Ana, de 22 años y al inicio del empleo formal, con Miguel, de 60 años y próximo al retiro bajo Ley 73. Cita aportaciones de 15% hacia 2030. Es contexto del reto, no una regla del motor. |
| 3 | Brecha de rendimiento | Cita una proyección de 4% real durante 43 años, aproximadamente 22% de exposición accionaria en un ejemplo de Siefore frente a 60% permitido, 4.84% real anual de Afores desde 1997 y aproximadamente 2% real a cinco años de planes empresariales. Las notas del HTML advierten que los plazos son distintos. No comparar directamente con rendimientos nominales de nuestra cartera en USD. |
| 4 | Objetivo | Estrategias en dólares que superen su benchmark con riesgo controlado, como parte de una empresa de inversión. Es una aspiración a evaluar, no un resultado que se deba fabricar. |
| 5 | Reglas | Con código: KN US Equity Core. Sin código, en plataforma: SPY. Acciones y ETF de cualquier clase de activo. Máximo 20% por acción individual. Sin límites por clase de activo. Resultados en USD después de costos. |
| 6 | Método | Hipótesis económica antes del backtest; modelos que respondan al mercado; riesgo visible; evaluación en datos no utilizados para diseñar. |
| 7 | Alfa | Presenta el valor agregado frente al benchmark, neto de costos y considerando riesgo. En nuestro módulo diferenciar exceso de retorno de alpha estadístico de regresión. |
| 8 | Investment Lab | Data Curator, Data Refinery, Data Analyzer, Portfolio Construction, Backtest Engine y Attribution Analysis: datos, señales, análisis, pesos, simulación y atribución. |
| 9 | Empresa | Cliente, producto, adaptación a perfiles, quién paga, explicación de riesgos y encuadre regulatorio. La presentación menciona registro ante CNBV; el backtest no demuestra cumplimiento legal. |
| 10 | Entregables | Backtest contra benchmark; código e instrucciones de ejecución; pitch de cliente, estrategia, riesgo y modelo de ingresos; lámina de método contra sobreajuste. |
| 11 | Evaluación | Rúbrica común detallada abajo. |
| 12 | Datos | Serie KN US Equity Core para programación, SPY para plataforma; datos de mercado vía Data Curator; todo medido en USD. |
| 13 | Premios | Acercamiento a venture capital, networking, posible impulso de Rindani Capital y premios sorpresa. No afecta reglas de operación. |
| 14 | Cierre | Recuerda el objetivo y el cierre de entregas al día siguiente a las 12:00. |

### Calendario presentado

Según la página 10 y el contexto de noviembre de 2026: día 13 a las 09:00 inicio y 22:00 cierre del día; día 14 a las 12:00 cierre de entregas, 12:30 presentaciones y 17:00 premiación. El documento no precisa zona horaria. Confirmar cambios con la organización si se usa para coordinar la entrega; no programar acciones automáticamente.

### Rúbrica presentada

| Criterio | Peso |
|---|---:|
| Problema, usuario y evidencia | 20% |
| Calidad de solución e innovación | 20% |
| Uso significativo de tecnología | 20% |
| Prototipo y experimentación | 20% |
| Impacto, factibilidad y continuidad | 15% |
| Pitch y demo | 5% |

La presentación indica escala de 1 a 5, ponderación y total de 100 puntos. Desempate: prototipo y experimentación, luego problema, usuario y evidencia. No calcular una calificación oficial propia ni presentar una autoevaluación como dictamen del jurado.

## Reglas del reto frente a decisiones del proyecto

| Asunto | Presentación | Decisión del proyecto / tratamiento |
|---|---|---|
| Benchmark | KN US Equity Core para código | Usar su serie verificada; KNN es la referencia informal usada por el usuario, no otro índice. |
| Moneda | USD | USD para precios, patrimonio, costos, efectivo y resultados. |
| Universo | Acciones y ETF de cualquier clase de activo | El usuario previamente restringió a US Equity y ETF de EE. UU. en USD. Mantener esa restricción hasta una decisión explícita de ampliación. El reto no resuelve por sí solo SHPG. |
| Concentración | Máximo 20% en una acción | Interpretación propuesta: porcentaje del patrimonio total; validar objetivos y exposición realizada, incluir deriva y acciones recibidas por canje. La diapositiva no precisa frecuencia ni tratamiento de excesos; registrar esta interpretación y proponer controles. No atribuir automáticamente ese límite a ETF. |
| Clases de activo | Sin límites de clase | No inventar límites oficiales sectoriales o por clase. Los límites internos adicionales deben identificarse como decisiones propias. |
| Efectivo | No fija una reserva de 30% | 70% invertido y 30% efectivo objetivo es una decisión del usuario. La deriva y las salidas tácticas deben ser visibles. |
| Gestión activa | Dinámica, lógica económica y pruebas fuera de diseño | EMA 50/200 fija es un experimento ilustrativo autorizado, no prueba de innovación ni cumplimiento pleno del criterio dinámico. No llamarla IA o aprendizaje adaptativo. |
| Lab | Se presenta como herramienta del reto y aparece en evaluación | Verificar qué bibliotecas se usan realmente. Consumir CSV de un motor externo no demuestra que todo el backend utilice el Lab. Documentar integración, equivalencia o brecha. |
| Resultados | Superar referencia después de costos y con riesgo controlado | Informar resultados negativos y alpha no significativo. Una ejecución correcta no prueba desempeño superior. |

## Matriz que debe generar el módulo

Cada corrida debe mostrar requisito, página fuente, ámbito, estado, evidencia concreta, limitación y siguiente acción. Estados: cumple verificado, parcial, no cumple, no verificado y fuera del alcance del módulo.

| ID | Requisito | Evidencia requerida para operación |
|---|---|---|
| R01 | Benchmark correcto, p. 5 y 12 | Serie KN usada, fuente, moneda, fechas y convención de retornos. |
| R02 | Resultados USD, p. 5 | Validaciones y unidades de entradas/salidas. |
| R03 | Instrumentos elegibles, p. 5 | Catálogo auditado, identificadores y casos pendientes; distinguir regla del reto y regla interna. |
| R04 | Máximo 20% por acción, p. 5 | Validación de pesos y registro de excesos realizados por fecha, incluidos eventos y deriva. |
| R05 | Costos, p. 5 y 7 | Supuestos, operaciones, fricciones, conciliación y sensibilidad. |
| R06 | Riesgo visible, p. 6 | Volatilidad, drawdown, concentración, efectivo y límites verificados. |
| R07 | Hipótesis previa y modelo dinámico, p. 6 | Documentos fechados y mecanismo real; no reconstruir una hipótesis como si fuera previa. |
| R08 | Fuera de muestra / sobreajuste, p. 6 | Ventanas, experimentos observados y datos no usados; declarar sesgos conocidos. |
| R09 | Código y ejecución, p. 10 | Instalación reproducible, comandos, versiones, pruebas y funcionamiento sin IA. |
| R10 | Lab y atribución, p. 8 y 11 | Componentes realmente integrados, fuente del motor externo y contribuciones conciliadas. |
| R11 | Backtest y método, p. 10 | HTML, configuración, manifiesto de datos, cobertura y explicación contra sobreajuste. |
| R12 | Objetivo económico, p. 4 y 7 | Exceso neto frente a KN y alpha con incertidumbre; no sustituir resultado por existencia de una gráfica. |
| R13 | Cliente, negocio, pitch y regulación, p. 9 y 10 | Fuera del módulo operativo, salvo evidencia que este exporta. No declarar cumplimiento por tener backtest. |

El HTML mostrará cumplimiento del módulo operativo, nunca certificación del reto completo. La matriz se llenará con evidencia del código y corrida actuales, no con los avances descritos en conversaciones previas.
