# Solicitud al autor del motor trend-vol-guard (KHATAR)

**Estado:** lista para enviar; no enviada. El usuario la envía por su cuenta. La respuesta se registra en el pendiente P07.

## Texto para enviar (copiar desde «Asunto»)

**Asunto:** Cinco preguntas sobre el archivo `motor_trend-vol-guard.csv`

Hola:

Estamos reproduciendo los pesos del archivo `motor_trend-vol-guard.csv`: 19 ETF y 38 columnas de fecha, del 2007-12-31 al 2026-06-30 (SHA-256 `27dea747f4909e732dffe8b33a975a7d4e2dd2c8cc19a6a3e032781386d62608`). Para no interpretarlo mal, ¿podrías confirmarnos lo siguiente?

1. **Suma de 0.99.** Cada columna suma entre 0.989983 y 0.989996. ¿El 1% que falta es una reserva de efectivo intencional, un redondeo u otra cosa (comisiones, colchón, otro activo)? ¿Los pesos son fracciones del patrimonio total del motor?

2. **Qué representa cada fecha.** Cada columna corresponde al último día hábil de junio o de diciembre. ¿Es la fecha en que se calcularon los pesos con el cierre de ese día, la fecha en que debían ejecutarse o la fecha en que entraron en vigor? ¿A qué precio suponías la ejecución: cierre, apertura siguiente, VWAP u otro?

3. **Cuándo estuvo disponible cada decisión.** ¿Las columnas se generaron en su momento o todas juntas después? ¿Cada una usa solo datos disponibles hasta su fecha? Esto incluye los precios ajustados por dividendos o splits posteriores.

4. **Periodo de diseño.** ¿Con qué periodo de datos se eligieron las reglas y los parámetros de tendencia y volatilidad? ¿Hubo un tramo que no se usó para diseñar?

5. **Dividendos y distribuciones.** ¿El motor usó precios ajustados (dividendos reinvertidos)? En particular, ¿cómo trató la distribución de acciones de XLRE que XLF hizo el 2016-09-19?

Si existen documentación, parámetros o código del motor, nos ayudaría recibirlos. Mientras no tengamos esta información, presentamos nuestros resultados como exploratorios.

Muchas gracias.

---

## Uso interno (no enviar)

- **Supuestos vigentes hasta recibir respuesta** (`config/khatar_producto.yaml`, `supuestos`):
  - pesos × 0.70 sin normalizar: 69.3% invertido y 30.7% de efectivo;
  - señal al cierre y ejecución en la apertura NYSE siguiente;
  - distribución de XLRE simulada como efectivo equivalente.
- **Efecto de la respuesta:** no cambia las corridas `20261113-212729` y `20261114-093709`, que se conservan. Si un supuesto cambia, se hace una corrida nueva y se explican las diferencias.
