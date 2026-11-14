# Estructura del HTML

Generador único: `pensionadas.presentacion.renderizar` (CLI `pensionadas reporte`, API `api.reporte`; `correr` lo usa para su propio `reporte.html`). El HTML se construye **solo** desde el contrato `producto.json` v2 y los archivos guardados de cada corrida: no simula, no recalcula reglas financieras y no depende del producto. Abre sin servidor ni conexión: plotly.js va incrustado una vez y los datos del detalle por instrumento van en bloques `application/json` del propio archivo.

## Navegación

| Orden | Pestaña | Tipo | Panel |
|---|---|---|---|
| 1 (inicial) | TAVAN \| Quality Momentum | producto (`tavan`) | `#panel-tavan` |
| 2 | KIVUN \| Trend Factor | producto (`kivun`) | `#panel-kivun` |
| 3 | KHATAR \| Riesgo Alternativo | producto (`khatar`) | `#panel-khatar` |
| 4 | FLUJO | explicación compartida (no es producto) | `#panel-flujo` |

- Las etiquetas salen de `src/pensionadas/productos.yaml`, el registro de productos. FLUJO no figura ahí ni en ninguna configuración, métrica o contrato.
- Teclado: `role=tablist/tab/tabpanel`; flechas izquierda y derecha, Home y End mueven entre pestañas. Los desplegables son `<details>` nativos y los selectores `<select>` nativos con `<label>`.
- Un enlace interno (`#tavan-matriz`, `#nodo-…`, `#panel-kivun`) activa la pestaña que contiene el destino.
- Cambiar de pestaña solo muestra u oculta paneles y redimensiona gráficas: no ejecuta simulaciones ni modifica datos.

## Plantilla de producto (idéntica para los tres)

Los ids llevan el prefijo del producto, así que los datos, gráficas y selectores de un producto nunca se mezclan con los de otro.

| Sección | id | Contenido | Sin motor o sin corrida |
|---|---|---|---|
| Encabezado | — | Etiqueta del producto | «Producto en preparación» |
| **A. Reto Talavera: requisitos y evidencia** | `<pid>-a` | Objetivo (solo si está documentado), estado, periodo, rebalanceos y cobertura, KN, USD, 20% por acción, costos, riesgo y concentración, sobreajuste, Investment Lab, 70/30 como decisión interna, y empresa/pitch/regulación como responsabilidad externa; enlace a la matriz | Estados «no verificado» (dependen de una corrida) y «no aplica» (responsabilidad externa) |
| **B. Vista de inversión** | `<pid>-b` | B1 contexto y aviso de simulación histórica · B2 resumen por cartera (control y activa por separado, más la referencia KN) · B3 KN, activa EXPERIMENTAL y control (gris, naranja y azul en todo el reporte; sin ganador) · B4 drawdown, efectivo, pesos y efectivo históricos, peso máximo por acción con la línea de 20%, régimen de cartera y costos acumulados · B5 selector de cartera y ticker con precio, triángulos de compra y venta, eventos, regímenes causales y retrospectivos, y tablas de operaciones, dividendos, costos y contribución | Tarjetas «No disponible» y, en lugar de cada gráfica, el aviso «Sin resultados: pendiente de integrar y ejecutar el motor» (sin curvas ni series en cero) |
| **C. Evidencia técnica para jueces** | `<pid>-c` (desplegable) | Hipótesis y fecha (previa o no), origen del motor y reglas, datos y sesgos, cobertura y rebalanceos excluidos, ejecución, costos, liquidez, efectivo y límites, particiones y periodos observados, experimentos (incluidos los negativos), sensibilidad, atribución, alpha/beta, eventos, conciliación, pruebas (software ≠ validación financiera), Lab, validaciones y matriz completa (`<pid>-matriz`) | «No verificado», los 7 pasos de activación y la matriz con estados «no verificado» o «no aplica» |
| **D. Anexos y trazabilidad** | `<pid>-d` (desplegable) | run_id; versiones de datos, código y esquema; configuración original; manifiesto SHA-256; descargas (solo archivos que existen, con enlaces relativos); ejemplo técnico identificado; glosario; decisiones y erratas; limitaciones y advertencias; datos ausentes con su motivo | Sin descargas de resultados; ejemplo técnico y referencias documentales |

Reglas comunes:
- Un dato ausente se muestra como «No disponible» con su motivo (`motivos_nulos`), nunca como cero.
- El estado de un producto no depende del signo del rendimiento.
- No hay botones de invertir, comprar ni vender, y nada se presenta como una cuenta real o una recomendación.
- No se muestran secretos, rutas personales ni archivos de referencia protegidos: solo nombres de archivo.

## Pestaña FLUJO

1. **Recorrido general:** diagrama desde `src/pensionadas/flujo.yaml`.
2. **Detalle por etapa:** entrada, transformación, módulo y función, salida, controles, errores posibles y alcance (compartido o específico de TAVAN).
3. **Integración de un nuevo producto:** resumen de `docs/ALTA_PRODUCTO.md`.
4. **Integración con un frontend:** API, CLI y contratos.
5. **Reproducibilidad.**

Los nodos propuestos se dibujan con contorno punteado; hoy todos están implementados.

## Archivos generados por `pensionadas reporte`

```
<destino>/index.html
<destino>/productos/<pid>/producto.json            # contrato v2 de cada producto (siempre, incluso sin motor)
<destino>/productos/<pid>/detalle_instrumentos.json # solo si el producto tiene corrida
```

Las descargas de la sección D apuntan con rutas relativas a la carpeta de la corrida (`reports/<run_id>/…`), que no se modifica.

## Estado «configurado» (motor integrado, sin corrida)

Encabezado «Motor integrado: corrida pendiente».
- **A:** estados por requisito según la evidencia disponible sin corrida.
- **B:**
  - B1: contexto con la regla, la conversión y el bloqueo.
  - B2: tarjetas «No disponible».
  - B3: aviso sin curvas.
  - B4: composición objetivo declarada por el motor y reparto riesgo/Tesoro, ambos rotulados «entrada, no resultado», más la exposición subyacente y la disponibilidad de datos por ETF.
  - B5: sin operaciones.
- **C:** pasos de integración (archivo recibido, motor interpretado, integración, corrida), interpretación de pesos, patrones del motor y validación.
- **D:** contrato v2, configuración y entradas normalizadas descargables.
