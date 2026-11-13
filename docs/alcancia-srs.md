# Alcancía — Especificación de Requisitos de Software (SRS)

Versión 0.4 (borrador) · 13 de noviembre de 2026 · Talavera Valley Hackathon 2026, track WealthTech

| Campo | Valor |
| --- | --- |
| Documento fuente | [`alcancia-prd.md`](./alcancia-prd.md) (PRD, mapa del sitio y flujos de usuario) |
| Estándar de referencia | ISO/IEC/IEEE 29148:2018, estructura de SRS |
| Estado | Borrador para revisión del equipo |

**En una línea:** este documento convierte el PRD de Alcancía en requisitos verificables. Conserva los identificadores del PRD (RF, RN, RNF y F), agrega criterios de aceptación y trazabilidad, y lista en la sección 10 las inconsistencias y los valores que el PRD todavía no define.

## Cómo leer este documento

| Si usted es… | Empiece por |
| --- | --- |
| Producto | 1. Introducción → 2. Descripción general → 10. Pendientes |
| Desarrollo | 3. Interfaces → 4. Requisitos funcionales → 7. Datos |
| QA | 4. Criterios de aceptación → 9. Matriz de trazabilidad |
| Legal y cumplimiento | 5. Reglas de negocio → 6. RNF-05 a RNF-07 → 10. Pendientes |

---

## 1. Introducción

### 1.1 Propósito

Especificar el comportamiento, las restricciones y las interfaces del MVP de **Alcancía**, un fondo de inversión para el ahorro de largo plazo pensado para el retiro, accesible desde un sitio web y por WhatsApp. Este documento sirve como base para el diseño, la construcción, las pruebas y la validación con los socios regulados.

### 1.2 Alcance del sistema

Alcancía es la **capa de experiencia y orquestación**. El dinero lo mueven y lo custodian entidades reguladas (sección 3.2).

| Dentro del MVP | Fuera del MVP (roadmap) |
| --- | --- |
| Sitio público (información, calculadoras y registro) y área de usuario web adaptada a celular | Microseguros, crédito para vivienda y tandas digitales |
| Canal de WhatsApp para avisos, consultas, solicitud de datos de pago y cambio de estrategia con código | Match de empresas o patrocinadores |
| Registro con verificación de identidad con documentos mexicanos | Licencias propias de transmisor de dinero y fondo o ETF propio |
| Apertura de cartera de la receptora desde WhatsApp con link seguro | App nativa para iOS y Android |
| Perfil de riesgo antes de invertir | |
| Envío EE.UU. → México: una operación, un destino | |
| Registro de aportantes | |
| Ahorro programado propuesto, activo solo con autorización expresa | |
| Aportaciones en OXXO, transferencia o tarjeta, en pesos, convertidas a dólares | |
| Cartera con dos bolsas (emergencias y largo plazo), en dólares | |
| Tres estrategias, una por nivel de perfil: KHATAR \| Riesgo Alternativo (bajo), TAVAN \| Quality Momentum (moderado) y KIVUN \| Trend Factor (alto); se puede elegir cualquiera de las otras por decisión expresa | |
| Proyección del ahorro en rango a los 65 años | |
| Retiros de la bolsa de emergencias y de la bolsa de largo plazo (esta con periodo de espera y confirmación adicional) | |

> **Restricción del hackathon:** no se opera con dinero real. La demo usa cifras de ejemplo y socios simulados hasta tener socios regulados (ver RS-01).

### 1.3 Definiciones, acrónimos y abreviaturas

| Término | Definición |
| --- | --- |
| Titular | Persona a cuyo nombre está la cartera. Es la única dueña del dinero y la única que puede retirarlo |
| Aportante registrado | Familiar que el titular aceptó, con identidad verificada y relación declarada. Solo puede depositar en la cartera del titular |
| Destinatario o receptora | Persona que recibe un envío de dinero y lo cobra en tienda, sucursal o cuenta |
| Cartera | Conjunto de las dos bolsas de un titular |
| Bolsa de emergencias | Saldo en dólares, no invertido en estrategias, disponible para retiro rápido |
| Bolsa de largo plazo | Ahorro para el retiro, invertido en la estrategia elegida |
| Estrategia | Portafolio de inversión ofrecido por Alcancía, uno por nivel de riesgo: KHATAR (bajo; antes SIKUN), TAVAN (moderado) y KIVUN (alto) |
| Perfil de riesgo | Resultado del cuestionario que define la estrategia asignada al usuario |
| Decisión expresa | Confirmación explícita y registrada del usuario de que elige, por decisión propia, una estrategia distinta a la que corresponde a su perfil |
| Ahorro programado | Cargo recurrente (domiciliación) a una tarjeta o cuenta del usuario, activo solo con su autorización expresa |
| OTP | Código de un solo uso enviado por SMS |
| Verificación fuerte | OTP más selfie o NIP (PRD, sección 2.4) |
| KYC | Verificación de identidad del cliente, realizada por un socio |
| CLABE | Clave bancaria estandarizada de 18 dígitos para transferencias SPEI |
| SPEI | Sistema de Pagos Electrónicos Interbancarios de Banxico |
| FIX | Tipo de cambio de referencia peso-dólar publicado por Banxico |
| UDI | Unidad de inversión; los límites regulatorios se expresan en UDIS |
| Riel de pago | Proveedor o vía por la que se mueve el dinero en un tramo de la operación |
| Orquestador | Componente de Alcancía que elige el riel de pago para cada operación |
| Distribuidora | Operadora o distribuidora de fondos autorizada por la CNBV que custodia, invierte y perfila |
| Backtest | Simulación del desempeño histórico de una estrategia |
| Brazo A/B | Grupo experimental del piloto al que se asigna cada usuario |
| PLD | Prevención de lavado de dinero |

### 1.4 Referencias

1. [`alcancia-prd.md`](./alcancia-prd.md), PRD, mapa del sitio y flujos de usuario, 13 de noviembre de 2026.
2. Azuara et al., BID, *Ahorro sin barreras*, 2021.
3. SHCP, Disposiciones de carácter general del artículo 91 de la Ley de Fondos de Inversión.
4. DOF, 20 de enero de 2023, reformas a las disposiciones de prevención de lavado para asesores en inversiones.
5. Banxico, Circular 3/2012, y Circular 11/2026 (DOF, 17 de junio de 2026).
6. CONSAR, *Aviso de comisiones máximas 2027*.
7. ISO/IEC/IEEE 29148:2018, *Systems and software engineering — Life cycle processes — Requirements engineering*.

### 1.5 Convenciones

- **"Debe"** indica un requisito obligatorio del MVP.
- Los identificadores **RF**, **RN**, **RNF** y **F** son los mismos del PRD, para conservar la trazabilidad.
- Los identificadores nuevos de este SRS son **RS** (restricciones), **IE** (interfaces externas), **ED** (entidades de datos), **CF** (parámetros configurables) y **P** (pendientes).
- **CA** significa criterio de aceptación.
- Todo valor que el PRD no define se marca como pendiente en la sección 10; este SRS no inventa cifras.

---

## 2. Descripción general

### 2.1 Perspectiva del producto

Alcancía se usa por tres puertas que comparten la misma cuenta: el sitio público para conocer y empezar, el área de usuario web para operar y WhatsApp para quien no quiere entrar a ninguna página. Detrás, un orquestador conecta con socios regulados por capa.

```mermaid
flowchart LR
  subgraph Usuarios
    J[Juan · migrante]
    M[Doña Mary · receptora]
    R[Rosa · por su cuenta]
    L[Luis · empleado formal]
  end
  subgraph Alcancia[Alcancía]
    SP[Sitio público]
    AU[Área de usuario web]
    WA[Canal WhatsApp]
    OR[Orquestador y núcleo]
  end
  subgraph Socios[Socios regulados]
    REM[Remesador licenciado]
    KYC[Verificación de identidad]
    EFE[Cobro en efectivo]
    PAG[Transferencias y tarjetas]
    DIS[Distribuidora de fondos]
    MSG[WhatsApp Business API y SMS]
  end
  J --> SP & AU
  R --> SP & AU & WA
  L --> SP & AU
  M --> WA
  SP & AU & WA --> OR
  OR --> REM & KYC & EFE & PAG & DIS & MSG
```

### 2.2 Funciones del producto

| Módulo | Qué hace | Requisitos |
| --- | --- | --- |
| Registro e identidad | Alta con celular y documentos mexicanos, nivel de verificación según el socio, alta de destinatarios | RF-01 a RF-03 |
| Perfil de riesgo | Cuestionario previo a invertir y su actualización | RF-04 |
| Envío | Envío EE.UU. → México con costos visibles, un solo destino, 24/7 | RF-05 a RF-09 |
| Ahorro programado | Propuesta marcada que se activa solo con autorización expresa | RF-10 |
| Aportaciones | Desde $50 pesos por OXXO, transferencia o tarjeta, con bolsa destino | RF-11 a RF-13 |
| Cartera y estrategia | Saldos en dólares y pesos, estrategia asignada por perfil o elegida por decisión expresa, desempeño hipotético | RF-14 a RF-16 |
| Retiros | Salida de cualquiera de las dos bolsas a una cuenta del titular | RF-17 |
| WhatsApp | Avisos, menú, apertura de cartera y confirmaciones | RF-18 a RF-21 |
| Sitio público | Información, calculadoras y entrada al registro | RF-22 |
| Límites | Límites visibles y aviso antes del tope | RF-23 |
| Aportantes | Familiares que depositan en la cartera del titular | RF-24 |

### 2.3 Clases de usuario

| Clase | Persona del PRD | Canal principal | Capacidades clave |
| --- | --- | --- | --- |
| Titular emisor | Juan, el migrante | Área de usuario web | Registro, envíos, ahorro programado, cartera, estrategia, retiros |
| Receptora | Doña Mary | WhatsApp y tienda | Cobro, apertura de cartera por link, guardar, consultar, invitar aportantes |
| Titular por cuenta propia | Rosa | Web y WhatsApp | Aportes en efectivo en OXXO desde $50 pesos |
| Titular empleado formal | Luis | Área de usuario web | Ahorro programado quincenal, estrategia |
| Aportante registrado | Juan respecto a la cartera de su mamá | Área de usuario web | Solo depositar en la cartera del titular |
| Agente de atención (derivado) | — | WhatsApp | Atiende la opción "hablar con una persona" (RF-19) |
| Operador de configuración (derivado) | — | Herramienta interna | Cambia parámetros sin tocar código (RNF-09) |

Las dos últimas clases no son personas del PRD, pero los requisitos RF-19 y RNF-09 las implican.

### 2.4 Entorno operativo

- Navegador de cualquier celular, sin descargar nada (RNF-01).
- WhatsApp a través de un número de WhatsApp Business verificado.
- SMS para códigos de un solo uso.
- Operación 24/7, incluidos noches y fines de semana (RF-09, RNF-04).

### 2.5 Restricciones de diseño e implementación

| ID | Restricción | Origen |
| --- | --- | --- |
| RS-01 | La demo del hackathon no mueve dinero real; los socios se simulan y las cifras son de ejemplo | PRD, sección 4 |
| RS-02 | Alcancía no custodia ni mueve dinero: lo hacen socios regulados por capa | PRD, sección 8 |
| RS-03 | Un solo dominio web oficial y un solo número de WhatsApp Business verificado | PRD 2.4, RNF-05 |
| RS-04 | Cada envío es una sola operación con un solo destino; el ahorro programado es una operación aparte | Decisión del equipo, RF-07 |
| RS-05 | El ahorro se denomina en dólares; las aportaciones en pesos se convierten al tipo de cambio en vivo | RN-06 |
| RS-06 | WhatsApp nunca mueve dinero hacia afuera del titular | RN-17 |
| RS-07 | Ninguna llave o secreto en el código | RNF-05 |
| RS-08 | Las cifras de desempeño solo provienen del motor de backtest | RN-13 |
| RS-09 | Cualquier comparación con las Afores en publicidad requiere revisión legal previa | RN-23 |
| RS-10 | Sin app nativa en el MVP | PRD, sección 4 |
| RS-11 | Español simple, sin términos financieros | RNF-02 |

### 2.6 Supuestos y dependencias

| Tipo | Enunciado | Estado |
| --- | --- | --- |
| Confirmado | Una distribuidora puede abrir cuenta a un mexicano que vive en EE.UU. | Decisión del equipo |
| Confirmado | La distribuidora acepta aportantes registrados en la cartera de otra persona | Decisión del equipo |
| Confirmado | La bolsa de emergencias se mantiene como saldo en dólares | Decisión del equipo |
| Supuesto | Las reglas de EE.UU. (registro de datos desde USD 3,000; reporte de efectivo mayor a USD 10,000) aplican tal como se describen | Por confirmar con el socio licenciado (P-06) |
| Supuesto | Los límites del contrato digital de la distribuidora siguen la referencia de 30,000 UDIS | Por confirmar con la distribuidora (P-04) |
| Dependencia | Las cifras de KIVUN y KHATAR dependen del motor de backtest | Aún no existen (P-07) |
| Dependencia | Para cobrar con tarjeta Spin, la receptora debe sacarla antes en OXXO con su INE | Requisito previo de F3 |

---

## 3. Requisitos de interfaces externas

### 3.1 Interfaces de usuario

Mapa del sitio vigente (PRD, sección 9):

```
Alcancía
├── Sitio público: Inicio + calculadora, Cómo funciona, Para quién, Formas de aportar,
│   Estrategias + proyección, Dos bolsas, Seguridad, Preguntas frecuentes, Empezar → registro
├── Área de usuario web: Registro e identidad, Perfil de riesgo, Inicio de mi cuenta,
│   Enviar dinero, Aportar y ahorro programado, Mi cartera y bolsas, Mi estrategia,
│   Retirar, Familia/destinatarios/aportantes, Perfil y seguridad
└── WhatsApp: Aviso de envío y cobro, Abrir mi cartera (link seguro), 1 · Guardar,
    2 · Ver mi ahorro, 3 · Cambiar estrategia, 4 · Hablar con una persona,
    5 · Pedir datos para aportar, Invitar a un aportante, Confirmaciones, Alertas de fraude
```

Reglas transversales de interfaz:

- Textos grandes, botones de al menos 44 px y modo claro y oscuro (RNF-01).
- Montos en pesos o dólares, no en porcentajes, cuando se habla del dinero del usuario (RNF-02).
- Todo costo se muestra en dinero antes de confirmar (RN-21).
- La opción "hablar con una persona" está en cada menú (PRD 2.4, punto 8).
- Todo mensaje de cobro recuerda que Alcancía nunca pide el NIP (RN-19).

### 3.2 Interfaces de software (socios)

En el hackathon todas estas interfaces se simulan (RS-01).

| ID | Capa | Socio propuesto | Plan B | Requisitos que la usan |
| --- | --- | --- | --- | --- |
| IE-01 | Licencia y riel de envío | Remesador licenciado (Félix Pago) sobre Bitso | Agregador de pagos (dLocal, Bridge) o push a tarjeta (Visa Direct) | RF-05, RF-06, RF-07, RF-09 |
| IE-02 | Verificación de identidad | Didit en el arranque; Incode al crecer | KYC del socio remesador | RF-01, RF-02, RF-20, RF-24 |
| IE-03 | Cobro y depósito en efectivo | Spin by OXXO en ciudades; Finabien en zonas rurales | Depósito a cuenta (SPEI) | RF-06, RF-11, RF-12 |
| IE-04 | Custodia, inversión y perfilamiento | Operadora o distribuidora de fondos autorizada por la CNBV | — | RF-04, RF-14, RF-15, RF-17 |
| IE-05 | Mensajería WhatsApp | Proveedor autorizado de la API de WhatsApp Business | — | RF-18 a RF-21 |
| IE-06 | Envío de OTP por SMS | No definido en el PRD (P-09) | — | RN-18, F1, F7, F10 |
| IE-07 | Pagos con tarjeta y domiciliación | No definido en el PRD (P-09) | — | RF-10, RF-11 |
| IE-08 | Tipo de cambio | FIX de Banxico como referencia; fuente del tipo en vivo no definida | — | RF-05, RF-14, RN-06, RN-08 |
| IE-09 | Motor de backtest | Interno | — | RF-16, RN-13 |

**IE-10 · Orquestador de rieles:** el sistema debe poder cambiar de riel cuando uno falla, con al menos dos rieles de pago por tramo (RNF-04).

### 3.3 Interfaces de comunicación

- Web: HTTPS, exclusivamente en el dominio oficial (RS-03).
- Links enviados por WhatsApp: siempre del dominio oficial (RF-20).
- Mensajería: WhatsApp Business verificado y SMS para OTP.

---

## 4. Requisitos funcionales

Cada requisito conserva el texto del PRD. Los criterios de aceptación se derivan de las reglas de negocio y los flujos del PRD.

### 4.1 Registro e identidad

#### RF-01 · Registro con documentos mexicanos

El sistema debe permitir registrarse con número de celular y verificar la identidad con INE, pasaporte mexicano o matrícula consular más una selfie, sin pedir documentos de EE.UU.

- **CA1.** El registro inicia con el número de celular y su validación con un código por SMS.
- **CA2.** Se ofrecen como documentos válidos INE, pasaporte mexicano y matrícula consular.
- **CA3.** Se captura la foto del documento y una selfie de 3 segundos, y se envían al socio de identidad (IE-02).
- **CA4.** En ningún paso se solicita un documento emitido en EE.UU.
- **CA5.** Si la verificación falla, el usuario puede reintentar o pedir ayuda a una persona.

Trazabilidad: F1, F4, F10.

#### RF-02 · Nivel de verificación según el socio

El sistema debe aplicar el nivel de verificación que exija el socio licenciado: si permite un registro simplificado para montos chicos, usarlo; si exige identificación completa desde el primer envío, pedirla desde el inicio.

- **CA1.** El nivel exigido es configurable por socio.
- **CA2.** Mientras no complete el nivel exigido, el usuario no puede enviar ni ahorrar.
- **CA3.** El sistema maneja dos niveles de usuario: **digital** (registro a distancia, aportaciones hasta 30,000 UDIS) y **completo** (sin ese tope, con expediente completo de la distribuidora) (PRD 2.2).

Trazabilidad: F1. Pendiente: P-04, P-05.

#### RF-03 · Alta de destinatario

El sistema debe dar de alta al destinatario con nombre, celular y forma de cobro.

- **CA1.** Los tres campos son obligatorios.
- **CA2.** La forma de cobro es una de las de RF-06.

Trazabilidad: F1.

### 4.2 Perfil de riesgo

#### RF-04 · Cuestionario de perfil de riesgo

El sistema debe aplicar un cuestionario de perfil de riesgo antes de invertir y actualizarlo cada año o cuando cambie la edad de referencia.

- **CA1.** Ningún saldo se invierte en una estrategia si el usuario no tiene perfil (RN-11).
- **CA2.** Al cumplirse un año del perfil, o al cambiar la edad de referencia, el sistema pide actualizarlo.
- **CA3.** En el canal de WhatsApp (F4), las preguntas son sencillas y en lenguaje simple (RNF-02).

Trazabilidad: F1, F4. Pendiente: P-12.

### 4.3 Envío

#### RF-05 · Captura de monto y costos antes de confirmar

El sistema debe permitir capturar el monto en dólares y mostrar, antes de confirmar, el tipo de cambio aplicado, el de referencia, la comisión y el monto que recibe el destinatario.

- **CA1.** El monto se captura en dólares.
- **CA2.** Antes de confirmar se muestran: tipo de cambio aplicado, FIX de Banxico, diferencia en pesos (margen cambiario), comisión y monto que recibe el destinatario (RN-08, RN-21).
- **CA3.** Todos los costos se expresan en dinero, no en porcentaje (RNF-02).

Trazabilidad: F2.

#### RF-06 · Formas de cobro

El sistema debe ofrecer tres formas de cobro: tarjeta Spin en OXXO, sucursal Finabien y depósito a cuenta bancaria.

- **CA1.** Las tres formas aparecen al elegir el familiar como destino.
- **CA2.** El cobro en tienda exige la tarjeta y el NIP de la titular, o código más INE (RN-20).

Trazabilidad: F2, F3.

#### RF-07 · Un solo destino por operación

El sistema debe enviar cada operación a un solo destino: el familiar, la cartera propia o la cartera del familiar si el usuario es aportante registrado de ella.

- **CA1.** Una operación no puede repartirse entre dos destinos.
- **CA2.** La cartera de un familiar solo aparece como destino si el usuario es aportante registrado activo de ella (RN-05).
- **CA3.** El ahorro programado no forma parte del envío ni agrega pasos (RNF-03).

Trazabilidad: F2, F10.

#### RF-08 · Proyección a los 65 años

El sistema debe mostrar la proyección del ahorro a los 65 años como un rango, con sus supuestos visibles.

- **CA1.** La proyección se presenta como rango, nunca como una sola cifra (RN-14).
- **CA2.** Los supuestos son visibles junto al rango.
- **CA3.** La proyección es neta de la comisión del fondo (RN-14).
- **CA4.** Se muestra cuando el destino del envío es la cartera propia (F2, paso 4).

Trazabilidad: F2, RF-22.

#### RF-09 · Operación 24/7

El sistema debe operar 24/7, incluidos noches y fines de semana.

- **CA1.** Un envío puede iniciarse y confirmarse a cualquier hora y cualquier día.

Trazabilidad: F2, RNF-04.

### 4.4 Ahorro programado

#### RF-10 · Ahorro programado con autorización expresa

El sistema debe proponer en el registro un ahorro programado ya marcado (monto y frecuencia) que solo se activa con la autorización expresa de cargo recurrente a una tarjeta o cuenta del usuario; avisar antes de cada cargo y permitir pausarlo o cancelarlo con un toque.

- **CA1.** En el registro aparece una propuesta ya marcada con monto y frecuencia; el monto sugerido depende del brazo A/B del usuario (RN-01, CF-01).
- **CA2.** No se ejecuta ningún cargo sin la autorización expresa del usuario.
- **CA3.** La tarjeta o cuenta de cargo está a nombre del usuario.
- **CA4.** Antes de cada cargo, el usuario recibe un aviso con monto y fecha.
- **CA5.** El usuario puede pausar, cambiar o cancelar con un toque, en cualquier momento.
- **CA6.** Cada cargo se confirma y se reparte según RN-03.
- **CA7.** Cada autorización de cargo queda registrada (RNF-07).

Trazabilidad: F1, F9.

```mermaid
stateDiagram-v2
  [*] --> Propuesto
  Propuesto --> Descartado: el usuario desmarca
  Propuesto --> Activo: autorización expresa de cargo
  Activo --> Pausado: pausar
  Pausado --> Activo: reanudar
  Activo --> Cancelado: cancelar
  Pausado --> Cancelado: cancelar
  Descartado --> [*]
  Cancelado --> [*]
```

### 4.5 Aportaciones

#### RF-11 · Aportar desde $50 pesos

El sistema debe permitir aportar desde $50 pesos en efectivo en OXXO (código), por transferencia (CLABE personal) o con tarjeta de débito.

- **CA1.** Se rechaza cualquier aportación menor a $50 pesos (RN-02).
- **CA2.** Se ofrecen tres formas de pago: código de OXXO, CLABE personal y tarjeta de débito.
- **CA3.** Antes de confirmar se muestran el tipo de cambio aplicado y el de referencia, el margen y la comisión de terceros si aplica (RN-08, RN-09).
- **CA4.** El monto en pesos se convierte a dólares al tipo de cambio del momento (RN-06).
- **CA5.** Alcancía no cobra comisión por aportar (RN-22).
- **CA6.** Al recibirse el pago, el usuario recibe confirmación y su saldo se actualiza.

Trazabilidad: F5, F6.

#### RF-12 · Datos de pago por WhatsApp

El sistema debe permitir pedir por WhatsApp el código de OXXO, la CLABE o el link de pago con tarjeta.

- **CA1.** La opción "5 · Pedir datos para aportar" entrega el dato solicitado.
- **CA2.** Junto con el dato se informa el costo de terceros, si aplica (RN-09).
- **CA3.** Todo link de pago pertenece al dominio oficial (RS-03).

Trazabilidad: F6. Pendiente: P-15.

#### RF-13 · Bolsa destino

El sistema debe permitir elegir la bolsa destino: emergencias o largo plazo.

- **CA1.** Si el usuario elige una bolsa, la aportación va completa a esa bolsa (RN-04).
- **CA2.** Si no elige, se aplica el reparto de RN-03.
- **CA3.** Si el 30 % destinado a emergencias excede lo que falta para la meta, solo se completa la meta y el excedente se invierte en largo plazo (RN-03).

Trazabilidad: F5.

### 4.6 Cartera y estrategia

#### RF-14 · Saldo visible

El sistema debe mostrar saldo total y por bolsa en dólares, con su equivalente en pesos al tipo de cambio del momento, quién custodia el dinero y la comisión anual en dinero.

- **CA1.** Se muestran el saldo total, el de emergencias y el de largo plazo, en dólares y en pesos.
- **CA2.** Se identifica a la entidad que custodia el dinero.
- **CA3.** La comisión anual (0.53 % sobre el saldo, RN-23) se expresa en dinero.
- **CA4.** La vista incluye estrategia, perfil, desempeño hipotético e historial de movimientos (mapa del sitio, "Mi cartera").

Trazabilidad: mapa del sitio, "Mi cartera".

#### RF-15 · Asignación y cambio de estrategia

El sistema debe asignar la estrategia que corresponde al perfil de riesgo del usuario y permitirle cambiarla por cualquiera de las otras, de mayor o menor riesgo, mediante una decisión expresa dentro de la plataforma, que queda registrada.

- **CA1.** Por omisión se asigna la estrategia del perfil: bajo → KHATAR, moderado → TAVAN, alto → KIVUN (RN-10, RN-11).
- **CA2.** Se listan las tres estrategias, con la del perfil marcada como la que le corresponde (RN-11).
- **CA3.** Si el usuario elige una estrategia distinta a la de su perfil, el sistema le muestra cuál le corresponde y le pide una decisión expresa: casilla de confirmación en la web o respuesta de confirmación en WhatsApp. Sin esa confirmación, el cambio no avanza.
- **CA4.** Todo cambio exige un OTP por SMS, en la web y en WhatsApp (RN-18).
- **CA5.** La decisión expresa queda registrada con fecha, hora y canal (RNF-07, ED-12).
- **CA6.** El usuario puede volver a la estrategia de su perfil en cualquier momento, con OTP y sin decisión expresa.
- **CA7.** El usuario recibe la confirmación del cambio (RF-21).

Trazabilidad: F7.

#### RF-16 · Desempeño hipotético

El sistema debe mostrar el desempeño de cada estrategia (ganancia anual y peor caída) marcado como hipotético, con el número de variantes probadas y el aviso de riesgo de sobreajuste.

- **CA1.** Las cifras provienen solo del motor de backtest (RN-13).
- **CA2.** Toda cifra se etiqueta como resultado hipotético.
- **CA3.** Se muestran el número de variantes probadas y el aviso de sobreajuste.
- **CA4.** Ningún texto promete ganarle al mercado.

Trazabilidad: F7. Pendiente: P-07.

### 4.7 Retiros

#### RF-17 · Retiro de las dos bolsas

El sistema debe permitir sacar dinero de la bolsa de emergencias o de la bolsa de largo plazo a una cuenta o tarjeta a nombre del titular: la de emergencias sin castigo y la de largo plazo después del periodo de espera y de una confirmación adicional.

- **CA1.** La cuenta o tarjeta destino debe estar a nombre del titular (RN-17).
- **CA2.** El retiro exige verificación fuerte: OTP más selfie o NIP.
- **CA3.** El retiro de emergencias no tiene castigo (RN-15).
- **CA4.** Si el retiro deja la bolsa de emergencias bajo su meta, el sistema le recomienda reponerla y las aportaciones siguientes vuelven a repartirse según RN-03.
- **CA5.** Antes de confirmar un retiro de largo plazo, se le explica que es su ahorro para el retiro y que no tiene penalización (RN-16).
- **CA6.** El retiro de largo plazo exige una confirmación adicional y se procesa al terminar el periodo de espera (30 días, CF-03).
- **CA7.** El dinero llega en pesos al tipo de cambio del momento (F8, paso 7).
- **CA8.** No existe ninguna vía para retirar por WhatsApp (RN-17).

Trazabilidad: F8. Pendiente: P-18.

Ciclo del retiro de largo plazo según RN-16 y F8:

```mermaid
stateDiagram-v2
  [*] --> Solicitado
  Solicitado --> Confirmado: confirmación adicional y verificación fuerte
  Confirmado --> EnEspera: inicia el periodo de espera (30 días, CF-03)
  EnEspera --> Procesado: termina el periodo
  Procesado --> [*]
```

### 4.8 WhatsApp

#### RF-18 · Aviso de envío al destinatario

El sistema debe enviar al destinatario el aviso del envío con instrucciones de cobro seguro.

- **CA1.** El aviso indica quién envió y cuánto ("Juan te mandó $X").
- **CA2.** El aviso incluye instrucciones de cobro seguro y recuerda que nunca se pide el NIP (RN-19).

Trazabilidad: F2, F3.

#### RF-19 · Menú de WhatsApp

El sistema debe ofrecer un menú para guardar parte de lo recibido, consultar saldo, pedir datos de pago, cambiar estrategia con código y hablar con una persona.

- **CA1.** El menú contiene: 1 · Guardar, 2 · Ver mi ahorro, 3 · Cambiar estrategia (con código), 4 · Hablar con una persona, 5 · Pedir datos para aportar.
- **CA2.** El menú no ofrece retiros ni transferencias a terceros (RN-17).
- **CA3.** Si la receptora elige "1 · Guardar" y no tiene cartera, se inicia la apertura (F4).

Trazabilidad: F3, F4, F6, F7, F11.

#### RF-20 · Apertura de cartera por link seguro

El sistema debe permitir a la receptora abrir su cartera desde WhatsApp mediante un link seguro donde verifica su identidad, acepta el contrato, responde su perfil de riesgo y autoriza guardar desde su tarjeta.

- **CA1.** El link pertenece al dominio oficial.
- **CA2.** La verificación usa foto de INE y selfie de 3 segundos, validadas por el socio (IE-02).
- **CA3.** Antes de aceptar el contrato se explica en lenguaje simple qué es el fondo, la comisión y los riesgos.
- **CA4.** Se aplica el perfil de riesgo con preguntas sencillas (RF-04).
- **CA5.** La autorización permite tomar de su tarjeta Spin solo los montos que ella pida guardar.
- **CA6.** Al terminar, recibe en WhatsApp la confirmación de que su cartera está abierta.

Trazabilidad: F4. Pendiente: P-16.

#### RF-21 · Confirmación de movimientos

El sistema debe confirmar cada cobro, aportación y cargo con fecha, hora y lugar, con la opción "¿No fuiste tú?".

- **CA1.** Cada cobro, aportación, cargo programado o cambio genera una confirmación con fecha, hora y lugar (PRD 2.4, punto 6).
- **CA2.** La confirmación incluye "¿No fuiste tú?", que bloquea al instante.

Trazabilidad: F3, F6, F9. Pendiente: P-10.

### 4.9 Sitio público

#### RF-22 · Sitio público

El sistema debe tener un sitio público con cómo funciona, para quién, formas de aportar, estrategias con calculadora, seguridad y preguntas frecuentes.

- **CA1.** El sitio contiene las secciones del mapa del sitio (3.1).
- **CA2.** La calculadora muestra la proyección como rango con supuestos visibles (RN-14).
- **CA3.** El desempeño de las estrategias se marca como hipotético (RN-13).
- **CA4.** Toda comparación con las Afores pasa revisión legal antes de publicarse (RS-09).

### 4.10 Límites

#### RF-23 · Límites visibles

El sistema debe mostrar al usuario los límites que le apliquen y avisarle antes de llegar al tope.

- **CA1.** El usuario ve los límites de su nivel (digital o completo) y de las cuentas que usa.
- **CA2.** El usuario recibe un aviso antes de alcanzar el tope.

Pendiente: P-04, P-11.

### 4.11 Aportantes

#### RF-24 · Registro de aportantes

El sistema debe permitir que el titular invite y acepte a un familiar como aportante; el aportante verifica su identidad, declara su relación y solo puede depositar, nunca retirar ni ver más que lo que el titular autorice.

- **CA1.** El titular invita desde WhatsApp o desde la web.
- **CA2.** El aportante verifica su identidad, si no lo había hecho, y declara su relación.
- **CA3.** El titular confirma con un OTP (RN-18).
- **CA4.** Una vez activo, el aportante puede elegir la cartera del titular como destino de un envío o de su ahorro programado.
- **CA5.** El aportante no puede retirar ni ver información que el titular no autorizó.
- **CA6.** Cada depósito del aportante genera un aviso por WhatsApp al titular.
- **CA7.** El dinero aportado es del titular (RN-05).

Trazabilidad: F10. Pendiente: P-13.

```mermaid
stateDiagram-v2
  [*] --> Invitado: el titular invita
  Invitado --> Verificado: identidad verificada y relación declarada
  Verificado --> Activo: el titular confirma con OTP
  Activo --> [*]
```

---

## 5. Reglas de negocio

Las reglas se transcriben del PRD. La columna "Se aplica en" indica los requisitos que deben implementarlas.

### 5.1 Ahorro y aportaciones

| ID | Regla | Se aplica en |
| --- | --- | --- |
| RN-01 | El ahorro programado se propone ya marcado, pero no se cobra nada sin autorización expresa de cargo recurrente. Se avisa antes de cada cargo y se puede pausar o cancelar en cualquier momento. El monto sugerido es configurable para el piloto A/B | RF-10, RF-20 |
| RN-02 | La aportación mínima es de $50 pesos. Los máximos dependen de la cuenta usada y de las reglas de la distribuidora | RF-11, RF-23 |
| RN-03 | Cada aportación se reparte 30 % a emergencias y 70 % a largo plazo hasta que la bolsa de emergencias llega a su meta ($1,000 USD por omisión, configurable); después, 100 % va a largo plazo. Si el 30 % excede lo que falta para la meta, solo se completa la meta y el excedente se invierte en largo plazo. Si un retiro deja la bolsa de emergencias bajo su meta, se recomienda reponerla y las aportaciones siguientes vuelven a repartirse 30/70 hasta recuperarla | RF-10, RF-13, RF-17 |
| RN-04 | Si el usuario elige una bolsa al aportar, la aportación va completa a esa bolsa | RF-13 |
| RN-05 | Cada cartera está a nombre de una sola persona. Recibe dinero de su titular o de aportantes registrados. Un aportante solo puede depositar; el dinero aportado es del titular | RF-07, RF-24 |

**Ejemplo de RN-03:** con la bolsa de emergencias en $0 USD y una aportación equivalente a $100 USD, $30 USD van a emergencias y $70 USD a largo plazo. Con la bolsa de emergencias ya en $1,000 USD, los $100 USD van a largo plazo.

- **Excedente:** con la bolsa de emergencias en $980 USD, el 30 % serían $30 USD, pero solo faltan $20 USD. Van $20 USD a emergencias y $80 USD a largo plazo.
- **Reposición:** si después el usuario retira $300 USD de emergencias y la bolsa queda en $700 USD, el sistema le recomienda reponerla, y la siguiente aportación de $100 USD vuelve a repartirse $30 / $70.

### 5.2 Moneda y costos de terceros

| ID | Regla | Se aplica en |
| --- | --- | --- |
| RN-06 | El ahorro vive en dólares. Las aportaciones en pesos se convierten al tipo de cambio en vivo, mostrado antes de confirmar | RF-11, RF-14, RF-17 |
| RN-07 | El riesgo cambiario lo asume el usuario. Se le explica en el registro y su saldo se muestra en dólares y en pesos | RF-01, RF-14 |
| RN-08 | En cada conversión se muestran el tipo de cambio aplicado, el de referencia (FIX de Banxico) y la diferencia en pesos (margen cambiario) | RF-05, RF-11 |
| RN-09 | Las comisiones de terceros (por ejemplo, la de OXXO) se muestran en pesos antes de pagar y las paga el usuario | RF-11, RF-12 |

### 5.3 Inversión y perfil de riesgo

| ID | Regla | Se aplica en |
| --- | --- | --- |
| RN-10 | Estrategias, todas disponibles desde el MVP: KHATAR \| Riesgo Alternativo (riesgo bajo; antes SIKUN), TAVAN \| Quality Momentum (riesgo moderado) y KIVUN \| Trend Factor (riesgo alto). La peor caída de TAVAN en el backtest fue de −64 %. Las cifras de KHATAR y KIVUN se calculan en el motor de backtest. La clasificación y las cifras son referenciales mientras el modelo sigue en desarrollo | RF-15, RF-16 |
| RN-11 | Nadie invierte sin perfil de riesgo. A cada perfil se le asigna su estrategia: bajo → KHATAR, moderado → TAVAN, alto → KIVUN. El usuario puede cambiarla por cualquiera de las otras, de mayor o menor riesgo, mediante una decisión expresa dentro de la plataforma, validada con OTP (RN-18) y registrada | RF-04, RF-15 |
| RN-12 | La bolsa de emergencias no se invierte en las estrategias: se mantiene como saldo en dólares | RF-14, RF-17 |
| RN-13 | Las cifras de desempeño vienen solo del motor de backtest, siempre como resultados hipotéticos, con el número de variantes probadas y el aviso de sobreajuste. Nunca se promete ganarle al mercado | RF-16, RF-22 |
| RN-14 | La proyección siempre es un rango con supuestos visibles y neta de la comisión del fondo | RF-08, RF-22 |

### 5.4 Retiros y seguridad

| ID | Regla | Se aplica en |
| --- | --- | --- |
| RN-15 | La bolsa de emergencias se retira sin castigo | RF-17 |
| RN-16 | La bolsa de largo plazo se puede retirar antes de los 65 sin penalización, con un periodo de espera de 30 días y una confirmación adicional. Se comunica tal cual: no es un plan de pensiones con penalización | RF-17 |
| RN-17 | El dinero solo sale a una cuenta o tarjeta a nombre del titular, con verificación fuerte. Nunca se retira por WhatsApp | RF-17, RF-19 |
| RN-18 | Cambiar la estrategia, el celular o la cuenta de retiro exige un OTP por SMS, en la web y por WhatsApp | RF-15, RF-24 |
| RN-19 | Nunca se pide NIP, contraseña ni que el usuario deposite a un tercero. Todo mensaje de cobro lo recuerda | RF-18 |
| RN-20 | Para cobrar en tienda se requiere la tarjeta y el NIP de la titular, o código más INE | RF-06 |

### 5.5 Transparencia y cobros

| ID | Regla | Se aplica en |
| --- | --- | --- |
| RN-21 | Toda comisión y costo (envío, margen cambiario, terceros y comisión del fondo) se muestra en dinero antes de confirmar | RF-05, RF-11, RF-14 |
| RN-22 | Alcancía no cobra por aportar; su ingreso viene de la comisión del fondo y de cuotas pagadas por socios | RF-11 |
| RN-23 | La comisión del fondo es de 0.53 % anual sobre el saldo. Cualquier comparación con las Afores en publicidad requiere revisión legal previa | RF-14, RF-22 |

---

## 6. Requisitos no funcionales

| ID | Atributo | Requisito | Criterio de verificación |
| --- | --- | --- | --- |
| RNF-01 | Accesibilidad | Funcionar en cualquier navegador de celular, sin descargar nada; textos grandes, botones de al menos 44 px y modo claro y oscuro | Prueba en navegadores móviles; todo control interactivo mide 44 px o más; ambos modos de color funcionan |
| RNF-02 | Lenguaje | Español simple, sin términos financieros; montos en pesos o dólares, no en porcentajes cuando se habla del dinero del usuario | Revisión de textos: ningún monto del usuario expresado solo en porcentaje |
| RNF-03 | Rapidez | Un envío no tarda más ni pide pasos extra por el ahorro; el registro cabe en muy pocas pantallas | El flujo de envío no incluye pasos de ahorro; número máximo de pantallas de registro pendiente (P-14) |
| RNF-04 | Disponibilidad | Operación 24/7, con al menos dos rieles de pago por tramo | Cada tramo tiene dos rieles configurados; prueba de conmutación cuando un riel falla |
| RNF-05 | Seguridad | Un solo dominio oficial y un solo WhatsApp verificado; códigos de un solo uso; datos cifrados; ninguna llave o secreto en el código | Escaneo de secretos en el repositorio; cifrado de datos verificado; links siempre del dominio oficial |
| RNF-06 | Privacidad | Guardar solo los datos que el servicio y el piloto necesitan, conforme a la ley de protección de datos personales | Inventario de datos (sección 7) revisado contra su necesidad |
| RNF-07 | Cumplimiento | PLD, verificación de identidad y perfilamiento a través de socios regulados; registro de todas las operaciones, de cada autorización de cargo y de cada decisión expresa de cambio de estrategia | Toda operación, autorización de cargo y decisión expresa tiene registro (ED-12) |
| RNF-08 | Medición | Registrar desde el primer día los eventos de las métricas del piloto y el brazo A/B de cada usuario | Cada métrica de 7.3 se puede calcular con los eventos registrados |
| RNF-09 | Configuración | Monto sugerido del ahorro programado, meta de emergencias, periodo de espera y brazos del piloto se cambian sin tocar código | Cambiar cada parámetro de 7.4 sin desplegar código |

---

## 7. Requisitos de datos

### 7.1 Entidades principales

Modelo lógico derivado del PRD; no prescribe el diseño físico.

| ID | Entidad | Datos clave | Reglas |
| --- | --- | --- | --- |
| ED-01 | Usuario | Celular, nivel (digital o completo), estado de verificación, brazo A/B | RF-01, RF-02, RNF-08 |
| ED-02 | Verificación de identidad | Tipo de documento, resultado del socio, fecha | RF-01, RF-02 |
| ED-03 | Perfil de riesgo | Respuestas, resultado, fecha, edad de referencia | RF-04, RN-11 |
| ED-04 | Cartera | Titular (uno solo), estrategia asignada por perfil, estrategia elegida, custodio | RN-05, RN-11 |
| ED-05 | Bolsa | Tipo (emergencias o largo plazo), saldo en USD | RN-03, RN-12 |
| ED-06 | Destinatario | Nombre, celular, forma de cobro | RF-03 |
| ED-07 | Aportante | Titular, aportante, relación declarada, estado, permisos de visibilidad | RF-24, RN-05 |
| ED-08 | Envío | Monto USD, destino único, tipos de cambio, margen, comisión, monto recibido, riel | RF-05, RF-07 |
| ED-09 | Aportación | Monto MXN, monto USD, forma de pago, bolsa destino, costo de terceros, origen (titular o aportante) | RF-11, RF-13 |
| ED-10 | Ahorro programado | Monto, frecuencia, cuenta de cargo, estado, autorización expresa | RF-10, RN-01 |
| ED-11 | Retiro | Bolsa, monto, cuenta destino a nombre del titular, estado, fecha de liberación (largo plazo) | RF-17, RN-16, RN-17 |
| ED-12 | Registro de auditoría | Operación, autorización de cargo o decisión expresa; actor, canal, fecha, hora y lugar | RNF-07, RF-15, RF-21 |

### 7.2 Privacidad y retención

- Solo se guardan los datos necesarios para el servicio y el piloto (RNF-06).
- Los documentos e imágenes de identidad los procesa el socio de KYC (IE-02). El periodo de retención no está definido (P-09).

### 7.3 Eventos de medición del piloto

| Métrica (PRD 2.5) | Eventos necesarios | Meta |
| --- | --- | --- |
| Adopción | Ahorro programado autorizado en el registro | 20 % o más |
| Ahorro efectivo | Primera aportación depositada | 8 % o más |
| Persistencia | Aportaciones a 3 y 6 meses | 70 % o más a 6 meses |
| Salida | Ahorro programado cancelado | 10 % o menos a 6 meses |
| Monto | Monto de cada aportación y saldo por bolsa | Línea base en las primeras 4 semanas |
| Envíos | Envíos por usuario, comparados contra el grupo control | Caída de 5 % o menos |

Cada evento registra el brazo A/B del usuario (RNF-08).

### 7.4 Parámetros configurables

| ID | Parámetro | Valor por omisión | Origen |
| --- | --- | --- | --- |
| CF-01 | Monto sugerido del ahorro programado, por brazo | No definido en el PRD | RN-01, RNF-09 |
| CF-02 | Meta de la bolsa de emergencias | $1,000 USD | RN-03, RNF-09 |
| CF-03 | Periodo de espera del retiro de largo plazo | 30 días | RN-16, RNF-09 |
| CF-04 | Brazos del piloto | No definido en el PRD | RNF-09 |
| CF-05 | Nivel de verificación exigido por socio | Según el socio | RF-02 |

---

## 8. Casos de uso

Los pasos detallados están en el PRD, sección 10.

| Flujo | Actor | Canal | Resultado | Requisitos | Reglas |
| --- | --- | --- | --- | --- | --- |
| F1. Registro del migrante | Juan | Web | Cuenta verificada, perfil, ahorro programado opcional y destinatario | RF-01 a RF-04, RF-10 | RN-01, RN-11 |
| F2. Enviar dinero | Juan | Web | Envío a un solo destino con costos visibles | RF-05 a RF-09, RF-18 | RN-05, RN-08, RN-14, RN-21 |
| F3. Cobro de la receptora | Doña Mary | WhatsApp y tienda | Cobro con tarjeta y NIP, confirmado | RF-06, RF-18, RF-19, RF-21 | RN-19, RN-20 |
| F4. Apertura de cartera de la receptora | Doña Mary | WhatsApp y link | Cartera abierta y autorización para guardar | RF-04, RF-19, RF-20 | RN-01, RN-05, RN-11 |
| F5. Aportar desde México | Rosa | Web | Aportación pagada y saldo actualizado | RF-11, RF-13 | RN-02, RN-04, RN-08, RN-09 |
| F6. Aportar pidiendo datos por WhatsApp | Cualquiera | WhatsApp | Código o CLABE entregados y pago confirmado | RF-12, RF-21 | RN-09 |
| F7. Cambiar la estrategia | Cualquiera | Web o WhatsApp | Estrategia cambiada con OTP; con decisión expresa registrada si no es la del perfil | RF-15, RF-16, RF-19 | RN-10, RN-11, RN-13, RN-18 |
| F8. Retiros | Titular | Web | Dinero en una cuenta del titular | RF-17 | RN-03, RN-06, RN-15, RN-16, RN-17 |
| F9. Ahorro programado | Cualquiera | Web | Cargos recurrentes autorizados y repartidos | RF-10, RF-21 | RN-01, RN-03 |
| F10. Registrar a un aportante | Doña Mary y Juan | WhatsApp o web | Aportante activo que solo deposita | RF-24 | RN-05, RN-18 |
| F11. Intento de fraude | Doña Mary | WhatsApp | Atención humana; el estafador no puede cobrar ni retirar | RF-19 | RN-17, RN-19, RN-20 |

**Flujo alterno de F1:** si falla la verificación, el usuario puede reintentar o pedir ayuda a una persona, y no puede enviar ni ahorrar hasta completar el nivel que exija el socio.

---

## 9. Matriz de trazabilidad

| Requisito | Flujos | Reglas de negocio | No funcionales |
| --- | --- | --- | --- |
| RF-01 | F1, F4, F10 | RN-07 | RNF-05, RNF-07 |
| RF-02 | F1 | RN-02 | RNF-07 |
| RF-03 | F1 | — | RNF-06 |
| RF-04 | F1, F4 | RN-11 | RNF-07 |
| RF-05 | F2 | RN-08, RN-21 | RNF-02 |
| RF-06 | F2, F3 | RN-20 | RNF-04 |
| RF-07 | F2, F10 | RN-05 | RNF-03 |
| RF-08 | F2 | RN-14 | RNF-02 |
| RF-09 | F2 | — | RNF-04 |
| RF-10 | F1, F9 | RN-01, RN-03 | RNF-07, RNF-08, RNF-09 |
| RF-11 | F5, F6 | RN-02, RN-06, RN-08, RN-09, RN-22 | RNF-02 |
| RF-12 | F6 | RN-09 | RNF-05 |
| RF-13 | F5 | RN-03, RN-04 | — |
| RF-14 | Mi cartera | RN-06, RN-07, RN-12, RN-21, RN-23 | RNF-02 |
| RF-15 | F7 | RN-10, RN-11, RN-18 | RNF-05, RNF-07 |
| RF-16 | F7 | RN-10, RN-13 | — |
| RF-17 | F8 | RN-03, RN-12, RN-15, RN-16, RN-17 | RNF-05, RNF-07 |
| RF-18 | F2, F3 | RN-19 | — |
| RF-19 | F3, F4, F6, F7, F11 | RN-17, RN-18 | RNF-02 |
| RF-20 | F4 | RN-01, RN-05, RN-11 | RNF-05 |
| RF-21 | F3, F6, F9 | — | RNF-07 |
| RF-22 | — | RN-13, RN-14, RN-23 | RNF-01, RNF-02 |
| RF-23 | — | RN-02 | — |
| RF-24 | F10 | RN-05, RN-18 | RNF-07 |

---

## 10. Inconsistencias, pendientes y preguntas abiertas

Hallazgos de la revisión del PRD. Cada uno bloquea o afecta los requisitos indicados hasta que el equipo lo resuelva.

### 10.1 Inconsistencias entre secciones del PRD

| ID | Tema | Observación | Afecta | Acción sugerida |
| --- | --- | --- | --- | --- |
| P-15 | Pago con tarjeta por WhatsApp | RF-12 incluye el link de pago con tarjeta, pero F6 solo ofrece OXXO o transferencia | RF-12, F6 | Alinear el flujo con el requisito |
| P-16 | Autorización de la receptora | F4 cita RN-01 (cargo recurrente), pero describe una autorización para cargos a demanda ("solo los montos que ella pida") | RF-20 | Definir la autorización a demanda como regla propia |
| P-17 | Destinos del envío | El detalle de "Enviar dinero" en el mapa del sitio omite la cartera del familiar como destino, que sí aparece en RF-07 y F2 | RF-07 | Agregar el tercer destino al mapa del sitio |

### 10.2 Valores y reglas sin definir

| ID | Tema | Qué falta | Afecta |
| --- | --- | --- | --- |
| P-04 | Nivel digital | Si el tope de 30,000 UDIS es por transacción, mensual o acumulado; qué límites aplica la distribuidora en su contrato digital | RF-02, RF-23 |
| P-05 | Nivel 2 Bis de Banxico | Cómo se relaciona con el nivel 3 (pendiente de verificar en el texto oficial) | RF-02 |
| P-06 | Reglas de EE.UU. | Confirmar con el socio licenciado los umbrales de USD 3,000 y USD 10,000 | IE-01 |
| P-07 | Cifras del backtest | Número de variantes probadas por estrategia, y cifras de KHATAR y KIVUN, que ahora entran al MVP | RF-16 |
| P-08 | Comisión de OXXO | RN-09 dice que la paga el usuario, pero el PRD la lista como decisión pendiente (alternativa: absorberla en el piloto) | RN-09, RF-11 |
| P-09 | Parámetros de seguridad y proveedores | Vigencia e intentos del OTP; proveedor de SMS (IE-06) y de pagos con tarjeta y domiciliación (IE-07); fuente del tipo de cambio en vivo (IE-08); retención de datos de identidad | RN-18, RNF-05, RNF-06 |
| P-10 | "¿No fuiste tú?" | Qué se bloquea (la cuenta, la tarjeta o la operación) y cómo se desbloquea | RF-21 |
| P-11 | Aviso de límite | Con cuánta anticipación (monto o porcentaje del tope) se avisa | RF-23 |
| P-12 | Edad de referencia | Qué es la "edad de referencia" que obliga a actualizar el perfil | RF-04 |
| P-13 | Aportantes | Cómo se revoca a un aportante y qué información puede autorizar el titular que vea | RF-24 |
| P-14 | Registro | Número máximo de pantallas del registro ("muy pocas") | RNF-03 |
| P-18 | Cancelación durante la espera | Si el titular puede cancelar un retiro de largo plazo durante el periodo de espera | RN-16 |
| P-19 | Atención humana | Horario y tiempo de respuesta de "hablar con una persona" | RF-19 |

### 10.3 Funciones del PRD sin requisito funcional

| ID | Función | Dónde aparece | Acción sugerida |
| --- | --- | --- | --- |
| P-22 | Explicación del riesgo cambiario en el registro | RN-07 | Agregar un criterio de aceptación a RF-01 o un paso a F1 |

### 10.4 Revisión posterior al MVP

Decisión del equipo (v0.2): estos puntos no se atienden en el MVP. Solo se adelantan si se vuelven un bloqueo técnico.

| ID | Función | Dónde aparece |
| --- | --- | --- |
| P-20 | Alertas por montos raros: detener y confirmar movimientos fuera del patrón del usuario | PRD 2.4, punto 9; "Alertas de fraude" en el mapa del sitio |
| P-21 | Cambio de celular y de cuenta de retiro con OTP | RN-18; "Perfil y seguridad" en el mapa del sitio |

### 10.5 Decisiones resueltas

| ID | Decisión | Versión | Cambios aplicados |
| --- | --- | --- | --- |
| P-01 | El retiro de la bolsa de largo plazo entra al MVP, sin penalización, con espera de 30 días y confirmación adicional | 0.2 | Alcance del MVP, RF-17, RN-16, F8 |
| P-02 | Las tres estrategias entran al MVP, una por nivel de perfil: bajo → KHATAR (antes SIKUN), moderado → TAVAN, alto → KIVUN | 0.2 | Alcance del MVP, RN-10, RN-11, RF-15 |
| P-24 | El usuario puede cambiar a cualquiera de las otras estrategias, de mayor o menor riesgo que la de su perfil, mediante decisión expresa dentro de la plataforma (casilla o confirmación, OTP y registro) | 0.3–0.4 | RN-11, RF-15, RNF-07, F7, ED-04, ED-12 |
| P-03 | Si el 30 % excede lo que falta para la meta, el excedente se invierte en largo plazo. Si un retiro deja la bolsa de emergencias bajo la meta, se recomienda reponerla y el reparto 30/70 se reactiva | 0.2 | RN-03, RF-13, RF-17, F8 |

---

## Historial de versiones

| Versión | Fecha | Cambios |
| --- | --- | --- |
| 0.1 | 13 de noviembre de 2026 | Primera versión, derivada de `alcancia-prd.md` |
| 0.2 | 13 de noviembre de 2026 | Se resuelven P-01 (retiro de largo plazo en el MVP), P-02 (tres estrategias por nivel de riesgo; SIKUN pasa a llamarse KHATAR) y P-03 (reparto 30/70 en el límite de la meta); P-20 y P-21 pasan a revisión posterior al MVP; se agregan P-23 y P-24 |
| 0.3 | 13 de noviembre de 2026 | Se retira P-23: la clasificación y las cifras del backtest son referenciales mientras el modelo sigue en desarrollo. Se resuelve P-24 con el proceso de decisión expresa para cambiar de estrategia, dentro del MVP |
| 0.4 | 13 de noviembre de 2026 | La decisión expresa permite elegir también estrategias de mayor riesgo que la del perfil |
