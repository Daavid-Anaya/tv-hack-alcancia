# Exploración de mezclas de Quality y Momentum

Solicitud: «Inténtalo pero en una carpeta aparte». Esta carpeta pertenece a los pasos 3 a 5
(señal experimental, selección y backtest). No modifica la señal original ni los experimentos.

## Regla fijada antes de ejecutar

En cada fecha del panel original, estandarizar transversalmente los puntajes existentes de
Quality y Momentum sobre la misma población con ambos disponibles, con desviación muestral.
Combinar los dos z de bloque con pesos fijos Quality/Momentum de 70/30, 50/50 y 30/70.
Elegir las 20 mayores puntuaciones, sin buffer, y asignar peso igual. Desempatar por
main_identifier. Operar el siguiente día hábil, con el tratamiento de feriados del motor.

Control: repetir el libro original quality_momentum, leyendo su archivo de pesos sin modificarlo.
Las variantes cambian la escala de los bloques y sus pesos frente al HRP original: una diferencia
frente al control no se atribuye exclusivamente a uno de estos dos cambios. Entre las tres mezclas
solo cambia el peso de Quality. No se prueban pesos dinámicos en esta exploración.

Ventanas: completa (2004-06-01 a 2026-08-14), primera mitad (hasta 2015-06-01), segunda
mitad (desde 2015-06-01) y hasta 2025-12-31. Se conserva la convención del proyecto de incluir
la fecha de corte en la valuación de ambas mitades, pero no el rebalanceo de junio en la primera.
Costos: 0.005 USD por acción, 5 puntos base de deslizamiento, 2 % de reserva.
Benchmark del motor: el índice KN US Equity Core (`KN_CORE`), por regla del dueño del
2026-11-13, en lugar de MERCADO; motor 0.67.0. Ninguna cifra de IR o alpha del resumen se interpreta.

## Hipótesis exploratoria y límites

Controlar explícitamente la influencia de los bloques puede evitar que los extremos de Momentum
dominen la selección. No implica saber qué factor ganará ni asegura reducir drawdowns.
Se comparan las tres mezclas como curva, sin adoptar retrospectivamente el mayor Sharpe.
Conteo previsto: tres variantes nuevas y un control, en cuatro ventanas: 16 corridas.
La muestra ya se ha visto; estas pruebas no son confirmatorias ni fuera de muestra. No se crea
un blueprint retrospectivo. Cualquier adopción necesita una evaluación prospectiva.

Fuentes de contexto leídas: reporte Cuanto_influyo_Quality_y_Momentum.md, RESULTS.md y los
contratos de los módulos compartidos. Se autoriza y registra aquí la lectura del archivo de pesos
del Experimento 1, su comparación publicada y sus datos de entrada para mantener el control.
No se lee código de librerías licenciadas ni se expone una licencia. La carga de credenciales
solo la realiza el cargador local existente del motor; el agente no lee Config/.env.

## Verificación

Llaves únicas y presentes en el maestro; ausencia de nombres bloqueados; z de media cero y
desviación uno por fecha; selección sin datos futuros; precios disponibles, exclusiones por
nombre y huecos; relectura de pesos escritos, fechas y suma uno; cobertura de cada corrida
contra su ventana; control repetido comparado con los números publicados, sin corregirlos.
Las exclusiones por falta de precio siguen la reconciliación original y se registran: no son
una mejora de señal. El tratamiento del deslistado y los sectores actuales conserva las
limitaciones de la base original. Los precios de MU y WDC de 2026 siguen sin validar.

Todos los archivos nuevos quedan aquí. Los datos y notebooks originales se leen, no se editan.
No se hacen commits ni pushes. Ejecutar desde la raíz:

    .venv\Scripts\python.exe Experiments\Exploracion_mezcla_factores\explorar.py

Preparar y verificar sin motor: añadir --preparar. El script conserva las corridas válidas
para reanudar; no lanza procesos paralelos. Los logs y datos derivados están ignorados por git.
