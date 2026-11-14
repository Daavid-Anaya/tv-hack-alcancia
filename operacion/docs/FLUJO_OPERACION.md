# Flujo de operación (pestaña FLUJO)

FLUJO es la explicación compartida de cómo funciona el módulo y cómo se integra con un frontend. No es un producto, una estrategia ni una cartera: no aparece en `productos.yaml`, en configuraciones ni en contratos de producto.

**Fuente única editable:** `src/pensionadas/flujo.yaml` (versión 4, 2026-11-14: metadatos portables e índice de reportes en los nodos de salida). De ella salen el diagrama y los detalles de la pestaña FLUJO y la tabla `docs/FLUJO_OPERACION_tabla.md`.

## Cómo actualizarlo cuando cambie el backend

1. Editar `flujo.yaml`. Cada nodo lleva:
   - `id`, `titulo`, `tipo` (externa, cálculo, rama, error, salida) y `estado` (`implementado` / `propuesto`);
   - `modulo`, `funciones`, `entrada`, `transformacion`, `salida`, `validaciones` (controles) y `errores`;
   - `alcance` (`compartido` o un `product_id`), `reto`, y `x`, `y` (posición).
   - Las aristas son `[origen, destino, etiqueta?, ruta?]`, con ruta `recta | codo | izquierda | bucle`.
2. `uv run python -m pensionadas flujo --markdown docs/FLUJO_OPERACION_tabla.md` valida por análisis estático (`ast`, sin importar módulos) y regenera la tabla. Comprueba:
   - que cada función de un nodo implementado exista en su módulo;
   - que los ids sean únicos y que no haya nodos aislados;
   - que las aristas y rutas sean válidas.
3. `uv run python -m pytest -q` incluye la misma comprobación. El diagrama **no** se actualiza solo.
4. Volver a generar el HTML con `pensionadas reporte` (no simula).

## 1. Recorrido general

Entradas → validaciones → pesos externos → control o capa táctica → ejecución simulada → contabilidad → métricas → entregables.

- **A. Preparación (una vez):** entradas con rol explícito (precios del Data Curator, catálogo, pesos externos, eventos y escisiones, DFF, KN, calendario NYSE) → identificación y versión (SHA-256) → validaciones → calendario y disponibilidad.
- **B. Bucle diario** (orden real de `motor.simular`):
  1. interés y eventos;
  2. ejecución en la apertura de t (ramas: orden diferida, orden parcial);
  3. valuación al cierre;
  4. rebalanceo externo → control o activa (EMA solo en la activa) → objetivos para t+1; un objetivo nuevo reemplaza la orden diferida del mismo activo.
- **C. Cierre:** conciliación → métricas y alpha/beta frente a KN → atribución → concentración y matriz → `resultados.json` / `producto.json` → HTML de 4 pestañas.

## 2. Detalle por etapa

Para cada nodo, la pestaña y `FLUJO_OPERACION_tabla.md` muestran entrada, transformación, módulo y función real, salida, controles, errores posibles y alcance.

- **Específico de TAVAN:** «Activa EXPERIMENTAL» y «EMA 50/200». Todo lo demás es compartido por los tres productos.
- **Pasos propuestos:** ninguno; todos los nodos están implementados.

## 3. Integración de un nuevo producto

Procedimiento completo en `docs/ALTA_PRODUCTO.md`:
1. Registrar el motor en `productos.yaml`.
2. Entregar los pesos externos en CSV.
3. Crear el YAML del producto.
4. `validar` → `correr` → `reporte`.

La presentación no se modifica.

## 4. Integración con un frontend

- **API:** `pensionadas.api.correr | simular | reporte | validar | auditar`; `contrato_producto.producto_desde_corrida | producto_sin_corrida | detalle_desde_corrida`.
- **CLI:** `pensionadas validar | correr | reporte | auditar | calendario | flujo`.
- **Contratos:** `producto.json` v2 (común), `resultados.json` v1 (por corrida), `detalle_instrumentos.json` y CSV. Ver `docs/CONTRATO_RESULTADOS.md` y `docs/GUIA_INTEGRACION_FRONTEND.md`.

## 5. Reproducibilidad

- **Entorno:** Python ≥ 3.12; `uv.lock`; `uv sync`.
- **Prueba sin datos:** `uv run python -m pytest -q` y `examples/ejemplo_programatico.py`.
- **Datos requeridos** (no versionados): precios Data Curator/Sharadar, catálogo, KN, DFF y pesos del motor.
- **Ejecución:** determinista, sin IA ni claves de modelos, con manifiesto SHA-256.

## KHATAR en el flujo (versión 3 del diagrama)

Dos nodos específicos de KHATAR en la banda A:
- **«Pesos KHATAR (formato ancho)»** (`cartera.importar_pesos_anchos`);
- **«Convención de pesos del motor (supuesto)»** (`cartera.cargar_pesos_historicos` con `fraccion_patrimonio_motor_sin_normalizar`).

Ambos alimentan las mismas validaciones compartidas. Todo lo demás es común: validación, motor de simulación, contabilidad, métricas frente a KN, contratos y presentación. Los nodos «Activa EXPERIMENTAL» y «EMA 50/200» son específicos de TAVAN y no se aplican a KHATAR.
