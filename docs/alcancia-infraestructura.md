# Alcancía — Estrategia de infraestructura en AWS

Versión 0.2 (borrador) · 14 de noviembre de 2026 · Talavera Valley Hackathon 2026, track WealthTech

| Campo | Valor |
| --- | --- |
| Documentos fuente | [`alcancia-srs.md`](./alcancia-srs.md) (RNF, interfaces y datos) y [`alcancia-prd.md`](./alcancia-prd.md) |
| Estado | Borrador para revisión del equipo |
| Alcance | Infraestructura del MVP y camino hacia una segunda región. No cubre el diseño interno del orquestador |

**En una línea:** Alcancía arranca en **una sola región de AWS con varias zonas de disponibilidad**, con toda la infraestructura definida como código y separada en una parte global y una parte regional, de modo que sumar una segunda región sea una decisión de negocio y no una reescritura.

## Cómo leer este documento

| Si usted es… | Empiece por |
| --- | --- |
| Producto o negocio | 1. Decisión → 7. Costos → 8. Cuándo sumar la segunda región |
| Desarrollo | 3. Arquitectura → 4. Reglas de diseño → 5. Infraestructura como código |
| Legal y cumplimiento | 2. Por qué → 6. Disponibilidad y recuperación → 10. Decisiones abiertas |

---

## 1. Decisión

| Tema | Decisión |
| --- | --- |
| Regiones | Una región en producción, desplegada en al menos dos zonas de disponibilidad |
| Segunda región | No se despliega en el MVP. Se deja preparada por diseño (sección 4) y se activa con los criterios de la sección 8 |
| Respaldo fuera de la región | Sí, desde el primer día: copias de la base de datos y de los registros de auditoría en una segunda región |
| Infraestructura como código | Todo recurso se crea desde el repositorio. Ningún cambio manual en la consola en producción |
| Entornos | Dos: `dev` (reducido) y `prod`, en cuentas de AWS separadas |

**Punto de partida real:** hoy el repositorio contiene un sitio en Next.js con adaptadores simulados y almacenamiento en el navegador, más el motor de estrategias en Python. El orquestador y la base de datos todavía no existen. Este documento describe la infraestructura objetivo para cuando se construyan.

## 2. Por qué una región y no dos

1. **El riesgo de disponibilidad del MVP está en los socios, no en AWS.** El RNF-04 pide operación 24/7 con al menos dos rieles de pago por tramo. Si un riel de envío o de cobro falla, una segunda región no ayuda; el cambio de riel (IE-10) sí.
2. **Varias zonas ya cubren las fallas más frecuentes.** La caída de un servidor, de un centro de datos o de una zona completa se absorbe sin intervención.
3. **Dos regiones activas complican los datos.** Los saldos (ED-05) y el registro de auditoría (ED-12) exigen consistencia. Escribir en dos regiones a la vez obliga a resolver conflictos que el MVP no necesita.
4. **El costo fijo se duplica antes de tener usuarios.** Con poco tráfico, la mayor parte de la factura son componentes que se pagan por existir (sección 7).
5. **La región todavía no está decidida.** La residencia de los datos depende de una respuesta legal pendiente (sección 10). Duplicar una decisión que puede cambiar es trabajo perdido.

**Lo que varias zonas no cubren:** la caída de la región completa, un despliegue defectuoso, el borrado o la corrupción de datos y la caída de un socio. Las secciones 4 y 6 atienden los tres primeros; el RNF-04 atiende el último.

## 3. Arquitectura objetivo

```mermaid
flowchart TB
  U[Usuarios: web y WhatsApp] --> DNS[Route 53]
  DNS --> CDN[CloudFront + WAF]

  subgraph REG[Región principal]
    ALB[Balanceador de carga]
    subgraph AZ1[Zona A]
      W1[Sitio web]
      O1[Orquestador]
      DB1[(Base de datos: escritura)]
    end
    subgraph AZ2[Zona B]
      W2[Sitio web]
      O2[Orquestador]
      DB2[(Base de datos: réplica)]
    end
    Q[Colas y eventos]
    JOB[Motor de estrategias programado]
    S3[(Almacenamiento de objetos)]
  end

  CDN --> ALB
  ALB --> W1 & W2
  W1 & W2 --> O1 & O2
  O1 & O2 --> DB1
  DB1 -.-> DB2
  O1 & O2 --> Q
  Q --> SOC[Socios: remesador, KYC, efectivo, pagos, distribuidora, mensajería]
  JOB --> S3

  subgraph DR[Región de respaldo: solo datos]
    BK[(Copias de base de datos y auditoría)]
  end
  DB1 -.-> BK
  S3 -.-> BK
```

| Componente | Servicio propuesto | Para qué | Requisito |
| --- | --- | --- | --- |
| Dominio y entrada | Route 53, CloudFront, WAF, ACM | Un solo dominio oficial con HTTPS, caché y filtrado de tráfico | RNF-05, RS-03 |
| Sitio web | ECS Fargate (contenedor de Next.js) | Sitio público y área de usuario | RNF-01, RF-22 |
| Orquestador | ECS Fargate | Conecta con los socios y aplica las reglas de negocio | IE-01 a IE-10 |
| Base de datos | Aurora PostgreSQL con réplica en otra zona | Usuarios, carteras, bolsas, operaciones | ED-01 a ED-11 |
| Registro de auditoría | Tabla de solo inserción, más exportación a S3 con bloqueo de objetos | Toda operación, autorización y decisión expresa | RNF-07, ED-12 |
| Colas y eventos | SQS y EventBridge | Reintentos y cambio de riel sin perder operaciones | RNF-04, IE-10 |
| Motor de estrategias | Tarea programada en Fargate | Corre el backtest y publica los resultados | IE-09, RF-16 |
| Secretos y llaves | Secrets Manager y KMS | Credenciales de socios y cifrado de datos | RNF-05, RS-07 |
| Parámetros | AppConfig o Parameter Store | Cambiar parámetros sin desplegar código | RNF-09 |
| Eventos del piloto | Tabla de eventos, con exportación a S3 | Métricas y brazo A/B desde el primer día | RNF-08 |
| Observabilidad | CloudWatch y CloudTrail | Registros, métricas, alarmas y bitácora de cambios en la cuenta | RNF-04, RNF-07 |

**Alternativa considerada para el sitio web:** alojarlo en una plataforma administrada (Vercel o AWS Amplify) reduce operación, pero separa el sitio del resto de la red y agrega un proveedor más al inventario de cumplimiento. Se prefiere Fargate para mantener una sola red y un solo modelo de despliegue.

## 4. Reglas de diseño que dejan abierta la segunda región

Estas reglas son la parte central de la decisión. Cumplirlas cuesta poco hoy; ignorarlas convierte la segunda región en una reescritura.

| # | Regla | Cómo se verifica |
| --- | --- | --- |
| D-01 | **La región es un parámetro.** Ningún nombre de región, zona o identificador de recurso está escrito en el código de la aplicación ni de la infraestructura | Búsqueda de nombres de región en el repositorio: cero resultados fuera de los archivos de entorno |
| D-02 | **La infraestructura se divide en global y regional** (sección 5). Todo lo regional se puede crear una segunda vez con solo cambiar el parámetro | El entorno `dev` se puede levantar completo en otra región |
| D-03 | **El cómputo no guarda estado.** Sesiones, archivos y cachés viven en la base de datos o en almacenamiento compartido, nunca en el disco del contenedor | Reiniciar todos los contenedores no cierra sesiones ni pierde datos |
| D-04 | **Existe un inventario de estado.** Cada dato persistente tiene un dueño, un lugar y una estrategia de copia definidos (tabla siguiente) | El inventario se actualiza en la misma entrega que agrega un dato nuevo |
| D-05 | **Las operaciones de dinero son idempotentes.** Cada envío, aportación y retiro lleva una clave única, de modo que reintentar no duplica el movimiento | Prueba: enviar dos veces la misma operación produce un solo movimiento |
| D-06 | **Las llamadas a socios pasan por colas.** El orquestador registra la intención antes de llamar al socio y la confirma después | Prueba: detener el orquestador a mitad de una operación no la pierde ni la duplica |
| D-07 | **Los datos salen de la región desde el primer día.** Copias automáticas de la base de datos y de la auditoría hacia una segunda región | Restauración ensayada en la región de respaldo (sección 6) |
| D-08 | **Las imágenes y los secretos se pueden replicar.** El registro de contenedores y los secretos usan servicios que admiten réplica entre regiones | Activar la réplica es un cambio de configuración, no de diseño |
| D-09 | **Los socios no dependen de una dirección fija sin plan.** Si un socio exige direcciones IP autorizadas o un único destino para sus avisos, queda anotado | Lista de socios con sus restricciones de red |
| D-10 | **Los identificadores no dependen de una sola base de datos.** Se usan identificadores únicos universales, no contadores secuenciales | Revisión del esquema de datos |

### Inventario de estado

| Dato | Dónde vive | Copia fuera de la región | Al sumar la segunda región |
| --- | --- | --- | --- |
| Usuarios, carteras, bolsas, operaciones | Aurora PostgreSQL | Copia automática de respaldos | Réplica continua con Aurora Global Database |
| Registro de auditoría | Aurora y S3 con bloqueo de objetos | Réplica de S3 entre regiones | Sin cambios |
| Eventos del piloto | Aurora y S3 | Réplica de S3 entre regiones | Sin cambios |
| Resultados de estrategias | S3 | Réplica de S3 entre regiones | Sin cambios |
| Secretos de socios | Secrets Manager | Réplica del secreto | Sin cambios |
| Operaciones en curso | Colas SQS | No aplica: se reconstruyen desde la base de datos (D-06) | Colas propias por región |
| Parámetros configurables | AppConfig o Parameter Store | Definidos en código | Se despliegan en ambas regiones |

## 5. Infraestructura como código

La estructura importa más que la herramienta. Se separa lo que existe una sola vez de lo que existe una vez por región:

```text
infra/
├── modules/            piezas reutilizables
│   ├── network/        red, subredes, salida a internet
│   ├── data/           base de datos, almacenamiento, colas
│   ├── compute/        sitio web, orquestador, motor de estrategias
│   ├── edge/           dominio, CloudFront, WAF, certificados
│   └── observability/  registros, alarmas, presupuestos
├── stacks/
│   ├── global/         una vez por entorno: DNS, CloudFront, WAF, permisos, registro de imágenes
│   └── regional/       una vez por región: red, datos, cómputo, observabilidad
└── envs/
    ├── dev/            región, tamaños y cuenta del entorno de desarrollo
    └── prod/           región, tamaños y cuenta de producción
```

**Sumar una región consiste en crear una segunda instancia de `stacks/regional` con otro parámetro de región**, y conectar la base de datos y el DNS. Si ese paso exige tocar los módulos, la regla D-02 no se cumplió.

| Práctica | Detalle |
| --- | --- |
| Herramienta | Terraform (decisión A-03, resuelta). Cada región se declara como un proveedor con alias y el stack regional se instancia una vez por región |
| Cambios | Todo cambio entra por una solicitud de cambios, con el plan de ejecución visible antes de aplicar |
| Estado de la herramienta | Guardado en almacenamiento remoto, cifrado y con bloqueo, nunca en una computadora personal |
| Secretos | Ningún secreto en el repositorio ni en el estado en claro (RNF-05, RS-07) |
| Cuentas | `dev` y `prod` en cuentas separadas, para que un error en desarrollo no alcance datos reales |
| Despliegue de la aplicación | Automatizado desde el repositorio, con vuelta atrás a la versión anterior |
| Etiquetas | Todo recurso lleva entorno, componente y responsable, para poder leer la factura por componente |

## 6. Disponibilidad y recuperación

El SRS pide operación 24/7 (RNF-04) pero no fija metas numéricas. Las siguientes son **propuestas por validar** con el equipo y con los socios regulados:

| Escenario | Qué responde | Datos perdidos (propuesta) | Tiempo de recuperación (propuesta) |
| --- | --- | --- | --- |
| Falla un contenedor o un servidor | Reemplazo automático | Ninguno | Segundos |
| Cae una zona de disponibilidad | La otra zona atiende; la réplica de la base toma la escritura | Ninguno | Minutos |
| Despliegue defectuoso | Vuelta atrás a la versión anterior | Ninguno | Minutos |
| Borrado o corrupción de datos | Restauración a un punto en el tiempo | Minutos | Una a dos horas |
| Cae la región completa | Restauración en la región de respaldo desde las copias, usando el mismo código | Hasta el intervalo entre copias | Varias horas |
| Cae un socio | Cambio de riel (IE-10) | Ninguno | Según el riel alterno |

Tres prácticas hacen que estos números sean reales y no un supuesto:

1. **Ensayar la restauración.** Al menos una vez antes del piloto y luego cada trimestre: levantar el entorno en la región de respaldo desde las copias y medir cuánto tarda.
2. **Probar la caída de una zona.** Apagar una zona en `dev` y confirmar que el servicio sigue.
3. **Alarmas con responsable.** Cada alarma indica a quién avisa y qué hacer.

## 7. Costos

> Las cifras son **estimaciones de orden de magnitud** con precios bajo demanda aproximados de una región de Estados Unidos. No son una cotización. Deben validarse en la calculadora de precios de AWS con la región final; otras regiones pueden tener precios distintos.

### Estimación mensual del entorno de producción

| Componente | Supuesto | USD al mes (aprox.) |
| --- | --- | --- |
| Sitio web y orquestador | Cuatro contenedores pequeños, dos por servicio | 60–90 |
| Base de datos | Escritura y réplica en tamaño mínimo, más almacenamiento | 90–130 |
| Salida a internet de la red privada | Una puerta de enlace por zona | 65–80 |
| Balanceador de carga | Uno | 20–25 |
| CloudFront y WAF | Tráfico bajo y reglas básicas | 10–30 |
| DNS, llaves, secretos, registros y alarmas | Uso bajo | 20–40 |
| Copias fuera de la región | Respaldos y réplica de objetos | 5–15 |
| **Total de producción** | | **270–410** |
| Entorno `dev` reducido | Una zona, tamaños mínimos, apagado fuera de horario | 80–150 |

### Variables que el equipo debe estimar

| Variable | Qué afecta |
| --- | --- |
| Usuarios activos al mes y operaciones por usuario | Cómputo, base de datos, colas |
| Mensajes de WhatsApp y SMS por usuario | Costo de mensajería, que no es de AWS |
| Verificaciones de identidad al mes | Costo de KYC, que no es de AWS |
| Volumen de tráfico y de datos transferidos | CloudFront y transferencia de datos |
| Tiempo de retención de registros y respaldos | Almacenamiento y CloudWatch |
| Número de entornos | Multiplica casi todo el costo fijo |

**Advertencia:** es probable que la mensajería (IE-05, IE-06) y la verificación de identidad (IE-02) cuesten más que AWS, porque se cobran por uso y crecen con cada usuario. Conviene cotizarlas primero.

### Controles de costo desde el primer día

- Presupuesto con alarma en cada cuenta.
- Retención de registros definida; por omisión, los registros no caducan y el costo crece sin límite.
- Entorno `dev` con una sola zona y apagado programado.
- Revisión mensual de la factura por etiqueta de componente.
- Compromisos de uso (Savings Plans) solo después de tres meses de consumo estable.

## 8. Cuándo sumar la segunda región

La segunda región se evalúa cuando se cumple **al menos uno** de estos criterios:

| # | Criterio |
| --- | --- |
| C-01 | Un socio regulado o un contrato exige continuidad en otra región |
| C-02 | El tiempo de recuperación ensayado (sección 6) ya no es aceptable para el negocio |
| C-03 | El costo estimado de una hora sin servicio supera el costo mensual de la segunda región |
| C-04 | Hay usuarios en una geografía donde la latencia desde la región principal afecta la experiencia |

El camino es gradual; cada paso reutiliza el anterior:

| Paso | Qué se agrega | Recuperación ante caída regional | Costo adicional (aprox.) |
| --- | --- | --- | --- |
| 0. Respaldo y restauración (MVP) | Solo copias de datos en la segunda región | Horas | Incluido en la sección 7 |
| 1. Luz piloto | Réplica continua de la base de datos; red creada, cómputo apagado | Decenas de minutos | +100 a 200 USD al mes |
| 2. Espera activa | Cómputo mínimo encendido y conmutación de DNS automática | Minutos | +250 a 450 USD al mes |
| 3. Activo-activo | Ambas regiones atienden tráfico | Casi inmediata | Aproximadamente el doble del total, más rediseño de escrituras |

**Recomendación:** si se cumple un criterio, avanzar al paso 1 o 2. El paso 3 solo se justifica con una exigencia explícita, porque obliga a rediseñar cómo se escriben los saldos.

## 9. Fases

| Fase | Resultado | Condición de salida |
| --- | --- | --- |
| 0. Cimientos | Cuentas, estructura de `infra/`, despliegue automatizado, presupuestos | `dev` se crea y se destruye completo desde el repositorio |
| 1. Sitio en la nube | Sitio web actual publicado con dominio, HTTPS y WAF | El sitio responde desde dos zonas |
| 2. Datos y orquestador | Base de datos, colas, secretos y primer socio real | Reglas D-03 a D-06 verificadas |
| 3. Preparación del piloto | Respaldos fuera de la región, alarmas y ensayos | Restauración ensayada y medida |
| 4. Segunda región | Solo si se cumple un criterio de la sección 8 | Conmutación ensayada |

## 10. Decisiones abiertas

| # | Tema | Pregunta | Quién decide |
| --- | --- | --- | --- |
| A-01 | Residencia de datos | ¿Los datos personales y financieros de usuarios mexicanos pueden alojarse en Estados Unidos? Depende de la ley de protección de datos personales (RNF-06) y de lo que exijan los socios regulados por la CNBV (IE-04) | Legal y socios |
| A-02 | Región principal y de respaldo | Estados Unidos o México (`mx-central-1`). Depende de A-01, de la latencia y de que la región elegida ofrezca todos los servicios de la sección 3, lo cual debe verificarse antes de decidir | Equipo técnico |
| A-04 | Metas de disponibilidad | Fijar los valores numéricos de la sección 6. El RNF-04 no los define | Producto y socios |
| A-05 | Proveedores de SMS y de pagos con tarjeta | Siguen sin definir en el SRS (P-09) y condicionan la regla D-09 | Producto |
| A-06 | Retención | Cuánto tiempo se conservan auditoría, respaldos y registros (SRS 7.2) | Legal |

### Decisiones resueltas

| # | Decisión | Versión | Motivo |
| --- | --- | --- | --- |
| A-03 | La infraestructura como código se escribe en Terraform | 0.2 | Estándar amplio y manejo directo de varias regiones. Se descartó AWS CDK en TypeScript: comparte lenguaje con el sitio, pero ata la definición a AWS |

## Lista de verificación

- [ ] La región principal está decidida y A-01 tiene respuesta por escrito.
- [ ] `dev` se crea completo desde el repositorio, sin pasos manuales.
- [ ] No hay nombres de región ni secretos en el código (D-01, RNF-05).
- [ ] El inventario de estado está completo y al día (D-04).
- [ ] Las operaciones de dinero son idempotentes y pasan por colas (D-05, D-06).
- [ ] Las copias llegan a la región de respaldo y la restauración fue ensayada (D-07).
- [ ] Cada cuenta tiene presupuesto con alarma.

## Historial de versiones

| Versión | Fecha | Cambio |
| --- | --- | --- |
| 0.1 | 14 de noviembre de 2026 | Primera versión: decisión de una región con varias zonas, reglas de diseño y camino hacia la segunda región |
| 0.2 | 14 de noviembre de 2026 | Se resuelve A-03: la herramienta de infraestructura como código es Terraform |
