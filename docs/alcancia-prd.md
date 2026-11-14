# Alcancía — PRD, mapa del sitio y flujos de usuario

13 de noviembre de 2026 · Talavera Valley Hackathon 2026, track WealthTech

---

# Parte 1. Documento de requerimientos (PRD)

## 1. Resumen del producto

**Alcancía** es un fondo de inversión para el ahorro de largo plazo pensado para el retiro, accesible para cualquier persona: trabajadores formales, informales y migrantes. Se usa desde un sitio web y por WhatsApp, sin descargar ninguna app.

La persona aporta desde $50 pesos, como le acomode: con un ahorro programado que ella autoriza, en efectivo en OXXO, por transferencia o con tarjeta. WhatsApp sirve para pedir el código o los datos de pago, consultar y recibir avisos. El dinero se invierte **a su nombre**, en dólares, en la estrategia que corresponda a su perfil de riesgo: **KHATAR | Riesgo Alternativo** (riesgo bajo), **TAVAN | Quality Momentum** (riesgo moderado) o **KIVUN | Trend Factor** (riesgo alto). Un familiar, por ejemplo el hijo en EE.UU., también puede aportar a la cartera de otra persona como **aportante registrado**.

**Comisión:** 0.53 % anual sobre el saldo.

**Propuesta de valor:** ahorrar para el retiro sin trámites, con lo que puedas y cuando puedas, con todo a la vista.

## 2. Problema, objetivos y métricas de éxito

**Problema.** En México, el ahorro para el retiro está ligado al empleo formal. Quien trabaja por su cuenta o en el extranjero casi no ahorra: solo el 6.8 % de las cuentas del SAR registra ahorro voluntario (Azuara et al., BID, *Ahorro sin barreras*, 2021). Las barreras son el ingreso irregular, la necesidad de liquidez, la desconfianza, los trámites y que no existe un canal de ahorro dentro del flujo de dinero de la persona.

### 2.1 Que ahorrar sea automático

Un ahorro “prendido por omisión” es una opción que **ya viene propuesta y marcada**, y la persona solo la desmarca si no la quiere. En los pilotos revisados por el BID (Azuara et al., 2021), el ahorro automático ligado a un ingreso fue la intervención con mejores resultados, por encima de los recordatorios.

Como cada envío es **una sola operación con un solo destino**, el ahorro no se toma del envío. Funciona así: durante el registro, la persona ve un **ahorro programado ya propuesto** (por ejemplo, un monto fijo cada quincena). Para activarlo, autoriza de forma expresa el cargo recurrente a una tarjeta o cuenta suya (domiciliación). Nunca se cobra nada sin esa autorización. Se apaga o se cambia con un toque.

### 2.2 Que cualquiera pueda aportar, dentro de los límites legales

Los límites dependen de qué cuenta se use, y no son los mismos para el fondo que para las cuentas con las que se paga o se cobra:

| Tipo de cuenta | Límite | Quién lo fija |
| --- | --- | --- |
| Aportación mínima al fondo | $50 pesos | Regla de Alcancía; la ley no fija un mínimo para fondos de inversión |
| Cuenta de inversión en el fondo | No aplican los niveles de Banxico. La distribuidora integra el expediente del cliente, incluida la identificación remota, y fija límites según su riesgo | SHCP, Disposiciones de carácter general del artículo 91 de la Ley de Fondos de Inversión (prevención de lavado) |
| Referencia para registro 100 % digital | Para asesores en inversiones, la reforma de enero de 2023 permite contratar a distancia sin autorización previa de la CNBV si el contrato tiene un límite transaccional de 30,000 UDIS (unos $265,000 pesos) | DOF, 20 de enero de 2023, reformas a las disposiciones de prevención de lavado para asesores en inversiones |
| Cuentas de depósito con las que se paga o se cobra (por ejemplo, la tarjeta Spin de la receptora) | Nivel 1: 750 UDIS al mes (unos $6,600). Nivel 2: 3,000 UDIS (unos $26,000). Nivel 3: 10,000 UDIS (unos $88,000). Nivel 4: sin límite | Banxico, Circular 3/2012 |
| Nivel 2 Bis (nuevo) | 15,000 UDIS al mes (unos $132,000), con depósitos en efectivo limitados | Banxico, Circular 11/2026 (DOF, 17 de junio de 2026). Pendiente: verificar en el texto oficial cómo se relaciona con el nivel 3 |
| Del lado de EE.UU. | Envíos de USD 3,000 o más requieren registrar datos del cliente; efectivo de más de USD 10,000 se reporta | Reglas federales de EE.UU. (conocimiento general, por confirmar con el socio licenciado) |

Los montos en pesos son aproximados y cambian con el valor de la UDI. dos niveles de usuario en Alcancía: un nivel digital, con registro a distancia y aportaciones hasta 30,000 UDIS, y un nivel completo, sin ese tope, con expediente completo de la distribuidora. Alcancía muestra a cada usuario los límites que le apliquen y avisa antes de llegar al tope.

### 2.3 Que la persona entienda y controle su dinero

Saldo en dólares con su equivalente en pesos, estrategia, comisión, costos de terceros y resultados siempre a la vista.

### 2.4 Que sea seguro frente al fraude

El miedo al fraude por WhatsApp es la principal objeción de los usuarios. La seguridad se construye en capas:

1. **Un solo canal oficial:** un dominio web y un número de WhatsApp Business verificado, siempre los mismos. Cualquier otro es falso.
2. **WhatsApp no mueve dinero hacia afuera:** sirve para avisar, consultar y pedir datos de pago. Por WhatsApp nunca se puede retirar ni transferir a otra persona.
3. **El dinero solo sale a nombre del titular:** los retiros van únicamente a una cuenta o tarjeta a su nombre, con verificación fuerte (código de un solo uso más selfie o NIP).
4. **Doble llave para cobrar:** en tienda se necesita la tarjeta y el NIP de la titular, o el código y su INE. Robar el código no basta.
5. **Código para cambios importantes, en cualquier canal:** cambiar la estrategia, el celular o la cuenta de retiro exige un código de un solo uso por SMS, tanto en la web como por WhatsApp.
6. **Aviso de cada movimiento:** cada cobro, aportación, cargo programado o cambio llega con fecha, hora y lugar, y la opción “¿No fuiste tú?” para bloquear al instante.
7. **Nunca pedimos el NIP:** todo mensaje lo recuerda. Si alguien lo pide, aunque diga ser el hijo, es fraude.
8. **Una persona al alcance:** la opción “hablar con una persona” está en cada menú.
9. **Alertas por montos raros:** movimientos fuera del patrón del usuario se detienen y se confirman antes de procesarse.

### 2.5 Métricas de éxito (piloto)

Las referencias vienen de otros pilotos; las metas son propias.

| Métrica | Definición | Referencia externa | Meta propia |
| --- | --- | --- | --- |
| Adopción | Usuarios que autorizan el ahorro programado en el registro | 18 % de inscripción en Cabify Perú (Azuara et al., 2021) | 20 % o más |
| Ahorro efectivo | Usuarios con al menos una aportación depositada | 4 % de los invitados en Cabify Perú | 8 % o más |
| Persistencia | Ahorradores que siguen aportando a 3 y 6 meses | Mbao (Kenia) perdió 34 % de activos en un año (Guven, 2019) | 70 % o más a 6 meses |
| Salida | Usuarios que cancelan el ahorro programado | 3.3 % en Cabify Perú | 10 % o menos a 6 meses |
| Monto | Aportación promedio y saldo acumulado por bolsa | — | Línea base en las primeras 4 semanas |
| Envíos | Usuarios que dejan de enviar por la plataforma | — | Caída de 5 % o menos frente al grupo control |

## 3. Usuarios y personas

| Persona | Quién es | Qué necesita | Cómo usa Alcancía |
| --- | --- | --- | --- |
| **Juan, el migrante** | 32 años, vive en EE.UU., envía dinero cada quincena, casi siempre de noche | Construir patrimonio sin trámites; enviar rápido | Sitio web: registro con INE o pasaporte mexicano, envíos, ahorro programado autorizado, cartera y estrategia |
| **Doña Mary, la receptora** | 60 años, vive en una localidad pequeña, sin cuenta de banco ni costumbre de usar apps; ahorra en tandas | Cobrar cerca y seguro; guardar una parte y ver su ahorro sin complicaciones | WhatsApp: aviso de cobro, cobro en tienda con tarjeta y NIP, apertura de su cartera con un link seguro, guardar y consultar su ahorro |
| **Rosa, la trabajadora por su cuenta** | Comerciante en México, ingreso irregular, cobra en efectivo | Aportar cuando le va bien, en efectivo y en montos chicos | Sitio web y WhatsApp: pide su código y aporta en efectivo en OXXO, desde $50 pesos |
| **Luis, el empleado formal** | Trabaja en una empresa | Complementar su retiro sin pensarlo | Sitio web: ahorro programado cada quincena y estrategia; su empresa puede ofrecerlo como prestación |

**Aprendizajes de la validación con usuarios:** la gente prefiere la tanda por la satisfacción inmediata y guarda en casa por miedo a comisiones ocultas, al SAT y al papeleo; WhatsApp es el canal más fácil, pero el miedo al fraude es alto (entrevista con una madre de familia en Puebla).

## 4. Alcance del MVP

**Dentro del MVP:**

- Sitio web público (información, calculadoras y registro) y área de usuario web, adaptada a celular.
- Canal de WhatsApp para avisos, consultas, solicitud de datos de pago y cambio de estrategia con código.
- Registro con verificación de identidad usando documentos mexicanos, según las reglas del socio.
- Apertura de cartera para la receptora desde WhatsApp, con un link seguro para identificarse.
- Perfil de riesgo de cada usuario antes de invertir.
- Envío de dinero EE.UU. → México: una operación, un destino (el familiar, la cartera propia o la cartera del familiar como aportante registrado).
- Registro de aportantes: el titular acepta a un familiar como aportante y este verifica su identidad.
- Ahorro programado propuesto en el registro, activo solo con autorización expresa de cargo.
- Aportaciones en efectivo en OXXO, transferencia o tarjeta, en pesos, convertidas a dólares al tipo de cambio del momento.
- Cartera con dos bolsas: emergencias y largo plazo (retiro), en dólares.
- Tres estrategias, una por nivel de perfil: KHATAR | Riesgo Alternativo (bajo), TAVAN | Quality Momentum (moderado) y KIVUN | Trend Factor (alto). A cada usuario se le asigna la de su perfil y puede elegir cualquiera de las otras, de mayor o menor riesgo, por decisión expresa.
- Proyección del ahorro en rango a los 65 años.
- Retiros de la bolsa de emergencias y de la bolsa de largo plazo (esta última con periodo de espera y confirmación adicional).

**Fuera del MVP (roadmap):**

- Microseguros, crédito para vivienda y tandas digitales.
- Match de empresas o patrocinadores.
- Licencias propias de transmisor de dinero y fondo o ETF propio.
- App nativa para iOS y Android.

**Fuera del alcance del hackathon:** dinero real. La demo usa cifras de ejemplo hasta tener socios regulados.

## 5. Requisitos funcionales

| ID | Módulo | El sistema debe… |
| --- | --- | --- |
| RF-01 | Registro | Permitir registrarse con número de celular y verificar la identidad con INE, pasaporte mexicano o matrícula consular más una selfie, sin pedir documentos de EE.UU. |
| RF-02 | Registro | Aplicar el nivel de verificación que exija el socio licenciado: si permite un registro simplificado para montos chicos, usarlo; si exige identificación completa desde el primer envío, pedirla desde el inicio |
| RF-03 | Registro | Dar de alta al destinatario con nombre, celular y forma de cobro |
| RF-04 | Perfil | Aplicar un cuestionario de perfil de riesgo antes de invertir y actualizarlo cada año o cuando cambie la edad de referencia |
| RF-05 | Envío | Permitir capturar el monto en dólares y mostrar, antes de confirmar, el tipo de cambio aplicado, el de referencia, la comisión y el monto que recibe el destinatario |
| RF-06 | Envío | Ofrecer tres formas de cobro: tarjeta Spin en OXXO, sucursal Finabien y depósito a cuenta bancaria |
| RF-07 | Envío | Enviar cada operación a un solo destino: el familiar, la cartera propia o la cartera del familiar si el usuario es aportante registrado de ella |
| RF-08 | Envío | Mostrar la proyección del ahorro a los 65 años como un rango, con sus supuestos visibles |
| RF-09 | Envío | Operar 24/7, incluidos noches y fines de semana |
| RF-10 | Ahorro programado | Proponer en el registro un ahorro programado ya marcado (monto y frecuencia) que solo se activa con la autorización expresa de cargo recurrente a una tarjeta o cuenta del usuario; avisar antes de cada cargo y permitir pausarlo o cancelarlo con un toque |
| RF-11 | Aportar | Permitir aportar desde $50 pesos en efectivo en OXXO (código), por transferencia (CLABE personal) o con tarjeta de débito |
| RF-12 | Aportar | Permitir pedir por WhatsApp el código de OXXO, la CLABE o el link de pago con tarjeta |
| RF-13 | Aportar | Permitir elegir la bolsa destino: emergencias o largo plazo |
| RF-14 | Cartera | Mostrar saldo total y por bolsa en dólares, con su equivalente en pesos al tipo de cambio del momento, quién custodia el dinero y la comisión anual en dinero |
| RF-15 | Cartera | Asignar la estrategia que corresponde al perfil de riesgo del usuario y permitirle cambiarla por cualquiera de las otras, de mayor o menor riesgo, mediante una decisión expresa dentro de la plataforma, que queda registrada (RN-11) |
| RF-16 | Cartera | Mostrar el desempeño de cada estrategia (ganancia anual y peor caída) marcado como hipotético, con el número de variantes probadas y el aviso de riesgo de sobreajuste |
| RF-17 | Retiro | Permitir sacar dinero de la bolsa de emergencias o de la bolsa de largo plazo a una cuenta o tarjeta a nombre del titular: la de emergencias sin castigo (RN-15) y la de largo plazo después del periodo de espera y de una confirmación adicional (RN-16) |
| RF-18 | WhatsApp | Enviar al destinatario el aviso del envío con instrucciones de cobro seguro |
| RF-19 | WhatsApp | Ofrecer un menú para guardar parte de lo recibido, consultar saldo, pedir datos de pago, cambiar estrategia con código y hablar con una persona |
| RF-20 | WhatsApp | Permitir a la receptora abrir su cartera desde WhatsApp mediante un link seguro donde verifica su identidad, acepta el contrato, responde su perfil de riesgo y autoriza guardar desde su tarjeta |
| RF-21 | WhatsApp | Confirmar cada cobro, aportación y cargo con fecha, hora y lugar, con la opción “¿No fuiste tú?” |
| RF-22 | Sitio | Tener sitio público con cómo funciona, para quién, formas de aportar, estrategias con calculadora, seguridad y preguntas frecuentes |
| RF-23 | Límites | Mostrar al usuario los límites que le apliquen y avisarle antes de llegar al tope |
| RF-24 | Aportantes | Permitir que el titular invite y acepte a un familiar como aportante; el aportante verifica su identidad, declara su relación y solo puede depositar, nunca retirar ni ver más que lo que el titular autorice |

## 6. Reglas de negocio

**Ahorro y aportaciones**

| ID | Regla |
| --- | --- |
| RN-01 | El ahorro programado se propone ya marcado en el registro, pero no se cobra nada sin la autorización expresa de cargo recurrente del usuario. Se avisa antes de cada cargo y se puede pausar o cancelar en cualquier momento. El monto sugerido es un parámetro configurable para el piloto A/B |
| RN-02 | La aportación mínima es de $50 pesos. Los máximos dependen de la cuenta usada y de las reglas de la distribuidora (sección 2.2) |
| RN-03 | Cada aportación se reparte 30 % a emergencias y 70 % a largo plazo hasta que la bolsa de emergencias llega a su meta ($1,000 USD por omisión, configurable); después, 100 % va a largo plazo. Si el 30 % excede lo que falta para la meta, solo se completa la meta y el excedente se invierte en largo plazo. Si un retiro deja la bolsa de emergencias bajo su meta, se le recomienda al usuario reponerla y las aportaciones siguientes vuelven a repartirse 30/70 hasta recuperarla |
| RN-04 | Si el usuario elige una bolsa al aportar, la aportación va completa a esa bolsa |
| RN-05 | Cada cartera está a nombre de una sola persona. Recibe dinero de su titular o de aportantes registrados: familiares que el titular aceptó, con identidad verificada y relación declarada. Un aportante solo puede depositar; el dinero aportado es del titular |

**Moneda y costos de terceros**

| ID | Regla |
| --- | --- |
| RN-06 | El ahorro vive en dólares. Las aportaciones en pesos se convierten al tipo de cambio en vivo, mostrado antes de confirmar, como en GBM |
| RN-07 | El riesgo cambiario lo asume el usuario. Se le explica en el registro y su saldo se muestra en dólares y en pesos |
| RN-08 | En cada conversión se muestran el tipo de cambio aplicado, el de referencia (FIX de Banxico) y la diferencia en pesos, que es el margen cambiario |
| RN-09 | Las comisiones de terceros (por ejemplo, la de OXXO por depósito) se muestran en pesos antes de pagar. las paga el usuario |

**Inversión y perfil de riesgo**

| ID | Regla |
| --- | --- |
| RN-10 | Las estrategias, todas disponibles desde el MVP, son KHATAR \| Riesgo Alternativo (riesgo bajo; antes SIKUN), TAVAN \| Quality Momentum (riesgo moderado) y KIVUN \| Trend Factor (riesgo alto). La peor caída de TAVAN en el backtest fue de −64 %. Las cifras de KHATAR y KIVUN se calculan en el motor de backtest. La clasificación y las cifras son referenciales mientras el modelo sigue en desarrollo |
| RN-11 | Nadie invierte sin perfil de riesgo. A cada perfil se le asigna su estrategia: bajo → KHATAR, moderado → TAVAN, alto → KIVUN. El usuario puede cambiarla por cualquiera de las otras, de mayor o menor riesgo, mediante una decisión expresa dentro de la plataforma: ve la estrategia que le corresponde, confirma que elige otra por decisión propia y valida con código de un solo uso (RN-18). La decisión queda registrada |
| RN-12 | La bolsa de emergencias no se invierte en las estrategias: se mantiene como saldo en dólares (USD), disponible para sacarla rápido |
| RN-13 | Las cifras de desempeño vienen solo del motor de backtest. Siempre se presentan como resultados hipotéticos, con el número de variantes probadas (por confirmar con el motor) y el aviso de riesgo de sobreajuste. Nunca se promete ganarle al mercado |
| RN-14 | La proyección siempre es un rango con supuestos visibles y neta de la comisión del fondo, nunca una sola cifra |

**Retiros y seguridad**

| ID | Regla |
| --- | --- |
| RN-15 | La bolsa de emergencias se retira sin castigo |
| RN-16 | La bolsa de largo plazo es ahorro voluntario sin beneficio fiscal. se puede retirar antes de los 65 sin penalización, con un periodo de espera de 10 días y una confirmación adicional, para proteger el ahorro de decisiones impulsivas. Se comunica tal cual: no es un plan de pensiones con penalización |
| RN-17 | El dinero solo sale a una cuenta o tarjeta a nombre del titular, con verificación fuerte. Nunca se retira por WhatsApp |
| RN-18 | Cambiar la estrategia, el celular o la cuenta de retiro exige un código de un solo uso por SMS, en la web y por WhatsApp |
| RN-19 | Nunca se pide NIP, contraseña ni que el usuario deposite a un tercero. Todo mensaje de cobro lo recuerda |
| RN-20 | Para cobrar en tienda se requiere la tarjeta y el NIP de la titular, o código más INE |

**Transparencia y cobros**

| ID | Regla |
| --- | --- |
| RN-21 | Toda comisión y costo (envío, margen cambiario, comisiones de terceros y comisión del fondo) se muestra en dinero antes de confirmar |
| RN-22 | Alcancía no cobra por aportar; su ingreso viene de la comisión del fondo y de cuotas pagadas por socios (remesadores o empresas) |
| RN-23 | La comisión del fondo es de 0.53 % anual sobre el saldo, equivalente al máximo autorizado a las Afores para 2027 (CONSAR, *Aviso de comisiones máximas 2027*). Cualquier comparación con las Afores en publicidad requiere revisión legal previa |

## 7. Requisitos no funcionales

| ID | Tema | Requisito |
| --- | --- | --- |
| RNF-01 | Accesibilidad | Funcionar en cualquier navegador de celular, sin descargar nada; textos grandes, botones de al menos 44 px y modo claro y oscuro |
| RNF-02 | Lenguaje | Español simple, sin términos financieros; montos en pesos o dólares, no en porcentajes cuando se habla de dinero del usuario |
| RNF-03 | Rapidez | Un envío no puede tardar más ni pedir pasos extra por el ahorro; el registro cabe en muy pocas pantallas |
| RNF-04 | Disponibilidad | Operación 24/7, con al menos dos rieles de pago por tramo para no depender de uno solo |
| RNF-05 | Seguridad | Un solo dominio oficial y un solo WhatsApp verificado; códigos de un solo uso; datos cifrados; ninguna llave o secreto en el código |
| RNF-06 | Privacidad | Guardar solo los datos que el servicio y el piloto necesitan, conforme a la ley de protección de datos personales |
| RNF-07 | Cumplimiento | Prevención de lavado de dinero, verificación de identidad y perfilamiento a través de socios regulados; registro de todas las operaciones, de cada autorización de cargo y de cada decisión expresa de cambio de estrategia |
| RNF-08 | Medición | Registrar desde el primer día los eventos de las métricas del piloto y el brazo A/B de cada usuario |
| RNF-09 | Configuración | Monto sugerido del ahorro programado, meta de emergencias, periodo de espera y brazos del piloto se cambian sin tocar código |

## 8. Socios, decisiones, riesgos y preguntas abiertas

**Socios por capa** (Alcancía es la capa de experiencia y orquestación; el dinero lo mueven y custodian entidades reguladas):

| Capa | Socio propuesto | Plan B |
| --- | --- | --- |
| Licencia y riel de envío | Remesador licenciado (Félix Pago) sobre Bitso | Agregador de pagos (dLocal, Bridge) o push a tarjeta (Visa Direct) |
| Verificación de identidad | Didit en el arranque; Incode al crecer | KYC del socio remesador |
| Cobro en efectivo | Spin by OXXO en ciudades; Finabien en zonas rurales | Depósito a cuenta (SPEI) |
| Custodia, inversión y perfilamiento | Operadora o distribuidora de fondos autorizada por la CNBV | — |
| WhatsApp | Proveedor autorizado de la API de WhatsApp Business | — |

**Decisiones tomadas por el equipo:**

| Pregunta | Decisión |
| --- | --- |
| ¿Se puede dividir un envío en dos destinos? | No. Cada envío es una sola operación con un solo destino. El ahorro programado va como operación aparte |
| ¿Una distribuidora puede abrir cuenta a un mexicano que vive en EE.UU.? | Sí |
| ¿En qué moneda vive el ahorro? | En dólares, con tipo de cambio en vivo al aportar, como en GBM. El riesgo cambiario lo asume el usuario |
| ¿Qué estrategia corresponde a cada perfil? | Bajo: KHATAR (antes SIKUN); moderado: TAVAN; alto: KIVUN. Las tres entran al MVP (RN-10, RN-11) |
| ¿Se puede elegir una estrategia distinta a la del perfil? | Sí, cualquiera de las otras, de mayor o menor riesgo, por decisión expresa dentro de la plataforma, con código de un solo uso y registro (RN-11, RF-15, F7) |
| ¿Cifras de KIVUN y KHATAR? | Aún no hay; se calculan en el motor de backtest |
| ¿Comisión del fondo? | 0.53 % anual (se descartó el 3.22 % inicial) |
| ¿PPR? | Eliminado del producto |
| ¿La distribuidora acepta aportantes registrados en la cartera de otra persona? | Sí. Entra al MVP (RN-05, RF-24) |
| ¿Con qué se mantiene líquida la bolsa de emergencias? | Saldo en dólares (USD) |
| ¿Se puede retirar la bolsa de largo plazo en el MVP? | Sí. Sin penalización, con espera de 10 días y confirmación adicional (RN-16, RF-17) |
| ¿Qué pasa con el reparto 30/70 cerca de la meta de emergencias? | Si el 30 % excede lo que falta, el excedente se invierte en largo plazo. Si un retiro deja la bolsa bajo la meta, se recomienda reponerla y el reparto se reactiva (RN-03) |

**Decisiones pendientes (propuestas en este documento):**

| Tema | Propuesta | Dónde |
| --- | --- | --- |
| Quién paga la comisión de OXXO | El usuario, mostrada antes de pagar; alternativa: absorberla en el piloto | RN-09 |
| Metas del piloto | Las de la sección 2.5 | 2.5 |

**Aportar a la cartera de un familiar.** La distribuidora acepta aportantes registrados, así que entra al MVP. Funciona así: el titular (por ejemplo, la mamá) acepta al familiar como aportante; el aportante verifica su identidad y declara su relación; desde ese momento puede depositar en esa cartera, pero no retirar. El dinero aportado es del titular. La otra vía sigue disponible: que el titular guarde con su propio dinero desde su tarjeta.

**Límites regulatorios por tipo de cuenta (investigación).** Los niveles de cuenta de Banxico (1, 2, 2 Bis, 3 y 4) aplican a cuentas de depósito, como la tarjeta con la que se paga o se cobra, no al fondo. Para el fondo, la distribuidora integra el expediente del cliente según las disposiciones del artículo 91 de la Ley de Fondos de Inversión, que permiten la identificación remota. Como referencia, a los asesores en inversiones se les permite contratar a distancia sin autorización previa de la CNBV con un límite transaccional de 30,000 UDIS. Por eso se proponen dos niveles de usuario (sección 2.2). Pendiente: confirmar con la distribuidora qué límites aplica en su contrato digital.

**Punto de equilibrio con comisión de 0.53 % (análisis preliminar).** Supuestos ilustrativos, por validar:

- Costos fijos del equipo, cumplimiento, legal e infraestructura: USD 250,000 al año.
- Costo variable por usuario al año: alrededor de USD 1.50 (verificación de identidad amortizada, unos 48 mensajes de WhatsApp de utilidad a USD 0.0085 cada uno según la tarifa de Meta para México desde octubre de 2026, y soporte y servidores).
- Saldo promedio por usuario en sus primeros años: USD 1,300 (aportando unos USD 480 al año).
- Cuota de socios: USD 1 al mes por usuario que ahorra.

| Escenario | Ingreso por usuario al año | Usuarios para el punto de equilibrio | Dinero administrado necesario |
| --- | --- | --- | --- |
| Solo comisión, Alcancía se queda con la mitad del 0.53 % | USD 3.44 | ~130,000 | ~USD 169 millones |
| Solo comisión, Alcancía se queda con todo el 0.53 % | USD 6.89 | ~47,000 | ~USD 61 millones |
| Mitad de la comisión + cuota de socios | USD 15.45 | ~18,000 | ~USD 23 millones |
| Saldo maduro de USD 5,000, mitad de la comisión, sin cuota | USD 13.25 | ~21,000 | ~USD 107 millones |
| Saldo maduro de USD 5,000, mitad de la comisión + cuota | USD 25.25 | ~10,500 | ~USD 53 millones |

Lectura: con 0.53 %, la comisión sola solo es rentable con mucha escala. Las cuotas de socios (remesadores o empresas que pagan por la retención) bajan el punto de equilibrio a unos 18,000 usuarios. Las dos variables que más mueven el resultado son qué parte del 0.53 % se queda Alcancía frente a la operadora y si los socios aceptan pagar la cuota.

**Riesgos:**

- **Modelo de negocio con comisión de 0.53 %:** con saldos chicos, ese ingreso solo alcanza con escala; por eso se complementa con cuotas pagadas por socios (RN-22).
- **Desempeño y sobreajuste:** TAVAN tuvo caídas de hasta −64 % en un backtest con muchas variantes probadas, lo que eleva el riesgo de sobreajuste. Se mitiga con el perfilamiento (RN-11) y avisos de resultados hipotéticos (RN-13).- **Tipo de cambio:** un usuario que ahorra en dólares y gasta en pesos puede perder poder de compra si el peso se fortalece.
- **Competencia:** Félix Pago levantó capital para sumar ahorro y crédito. Diferenciación: especialidad en retiro, estrategias transparentes y aportación en efectivo desde montos mínimos.
- **Dependencia de socios:** si un riel falla, el orquestador cambia a otro.
- **Fraude:** mitigado con las capas de la sección 2.4 y las reglas RN-17 a RN-20.

---

# Mapa del sitio y flujos de usuario

## 9. Mapa del sitio

Alcancía se usa por tres puertas que comparten la misma cuenta: el sitio público para conocer y empezar, el área de usuario web para operar, y WhatsApp para quien no quiere entrar a ninguna página.

```
Alcancía
├── Sitio público (información y calculadoras)
│   ├── Inicio + calculadora
│   ├── Cómo funciona
│   ├── Para quién
│   ├── Formas de aportar
│   ├── Estrategias + proyección
│   ├── Dos bolsas
│   ├── Seguridad
│   ├── Preguntas frecuentes
│   └── Empezar → registro
├── Área de usuario web (Juan, Rosa y Luis)
│   ├── Registro e identidad
│   ├── Perfil de riesgo
│   ├── Inicio de mi cuenta
│   ├── Enviar dinero
│   ├── Aportar y ahorro programado
│   ├── Mi cartera y bolsas
│   ├── Mi estrategia
│   ├── Retirar
│   ├── Familia, destinatarios y aportantes
│   └── Perfil y seguridad
└── WhatsApp (doña Mary y todos)
    ├── Aviso de envío y cobro
    ├── Abrir mi cartera (link seguro)
    ├── 1 · Guardar lo recibido
    ├── 2 · Ver mi ahorro
    ├── 3 · Cambiar estrategia (con código)
    ├── 4 · Hablar con una persona
    ├── 5 · Pedir datos para aportar
    ├── Invitar a un aportante
    ├── Confirmaciones
    └── Alertas de fraude
```

El área de usuario es la única que mueve dinero hacia afuera (retiros), siempre con verificación fuerte. WhatsApp avisa, consulta y entrega datos de pago, pero nunca saca dinero (RN-17).

**Detalle de las pantallas con varios pasos:**

- **Enviar dinero:** monto → destino (el familiar o la cartera propia) → forma de cobro → tipo de cambio, margen y comisión → confirmación → envío listo.
- **Aportar:** monto en pesos → forma de pago (efectivo en OXXO, transferencia o tarjeta) → bolsa destino → tipo de cambio y costos → código, CLABE o pago con tarjeta → confirmación.
- **Ahorro programado:** propuesta marcada → monto y frecuencia → tarjeta o cuenta de cargo → autorización expresa → aviso antes de cada cargo → pausar o cancelar.
- **Mi cartera:** saldo en dólares y pesos → bolsas (emergencias y largo plazo) → estrategia, perfil y desempeño hipotético → historial de movimientos.

## 10. Flujos de usuario

Cada flujo indica quién lo hace, dónde y qué reglas aplican.

### F1. Registro del migrante (Juan, sitio web)

1. Entra al sitio desde un link o QR y toca “Empezar a ahorrar”.
2. Escribe su celular y recibe un código por SMS.
3. Elige su documento: INE, pasaporte mexicano o matrícula consular, y toma foto del documento y una selfie de 3 segundos; el socio de identidad la valida (RF-01, RF-02).
4. Responde su perfil de riesgo; el sistema le asigna la estrategia de su perfil (RF-04, RN-11).
5. Ve el ahorro programado ya propuesto; si lo quiere, elige monto, frecuencia y tarjeta, y autoriza el cargo de forma expresa (RF-10, RN-01).
6. Da de alta a su mamá: nombre, celular y forma de cobro (RF-03).
7. Llega al inicio de su cuenta.

**Si falla la verificación:** puede reintentar o pedir ayuda a una persona. No puede enviar ni ahorrar hasta completar el nivel que exija el socio (RF-02).

### F2. Enviar dinero (Juan, sitio web)

1. Toca “Enviar” y escribe el monto en dólares.
2. Elige el destino, uno solo por operación: su familiar, su propia cartera o la cartera de su familiar si es aportante registrado (RF-07, RN-05).
3. Si es a su familiar: elige dónde cobra (Spin en OXXO, Finabien o cuenta) y ve tipo de cambio aplicado y de referencia, margen, comisión y cuánto recibe (RF-05, RF-06, RN-08, RN-21).
4. Si es a su cartera: ve la proyección en rango a los 65 (RF-08, RN-14).
5. Confirma; el orquestador elige el riel de pago.
6. Ve la pantalla “Listo” con el resumen.
7. Si el destino fue su familiar, a ella le llega el aviso por WhatsApp (F3).

El ahorro programado no forma parte del envío: se cobra en su propia fecha, con aviso previo (F9).

### F3. Cobro de la receptora (doña Mary, WhatsApp + tienda)

1. Recibe el WhatsApp: “Juan te mandó $X”, con instrucciones de cobro seguro (RF-18).
2. Va a un OXXO con su tarjeta Spin, o a una sucursal Finabien.
3. Dice cuánto quiere sacar y escribe su NIP en la terminal (RN-20).
4. Recibe la confirmación con fecha, hora y lugar, con la opción “¿No fuiste tú?” (RF-21).
5. Opcional: responde “1” para guardar una parte. Si todavía no tiene cartera, pasa a F4.

**Requisito previo (una sola vez):** sacar su tarjeta Spin en OXXO con su INE y completar el nivel que permite recibir envíos.

### F4. Apertura de cartera de la receptora (doña Mary, WhatsApp)

1. Responde “1 · Guardar” o “Abrir mi cartera” en el WhatsApp verificado.
2. Recibe un link seguro del dominio oficial de Alcancía (RF-20).
3. En el link toma foto de su INE y una selfie de 3 segundos; el socio de identidad la valida.
4. Lee en lenguaje simple qué es el fondo, la comisión y los riesgos, y acepta el contrato.
5. Responde su perfil de riesgo con preguntas sencillas (RF-04, RN-11).
6. Autoriza que Alcancía tome de su tarjeta Spin solo los montos que ella pida guardar (RN-01).
7. De vuelta en WhatsApp, recibe la confirmación: su cartera está abierta. Desde ahí, cada “1 · Guardar” mueve dinero de su tarjeta a su cartera, siempre de su propia cuenta (RN-05).

Si en algún paso se atora, la opción “4 · Hablar con una persona” la acompaña.

### F5. Aportar desde México (Rosa, sitio web)

1. Toca “Ahorrar para mí”.
2. Escribe el monto, desde $50 pesos, o elige uno rápido (RN-02).
3. Elige cómo paga: efectivo en OXXO, transferencia o tarjeta (RF-11).
4. Elige la bolsa: emergencias o largo plazo (RF-13, RN-04).
5. Ve el tipo de cambio aplicado y de referencia, el margen y la comisión de OXXO si aplica, antes de confirmar (RN-08, RN-09).
6. Recibe su código de OXXO o su CLABE personal, o paga con tarjeta.
7. Al recibirse el pago, le llega la confirmación y su saldo se actualiza.

### F6. Aportar pidiendo los datos por WhatsApp (cualquier usuario)

1. Escribe al WhatsApp verificado de Alcancía y elige “5 · Pedir datos para aportar” (RF-12).
2. Elige pagar en efectivo en OXXO o por transferencia.
3. Recibe su código o su CLABE, con el costo de terceros si aplica (RN-09).
4. Paga en tienda o desde su banco y recibe la confirmación con su nuevo saldo (RF-21).

### F7. Cambiar la estrategia (sitio web o WhatsApp)

1. En “Mi estrategia” o con la opción “3” de WhatsApp, ve su estrategia actual y su perfil de riesgo (RN-10).
2. Compara las tres estrategias, con la de su perfil marcada, y sus ganancias y peores caídas hipotéticas (RF-15, RF-16, RN-13).
3. Elige la nueva estrategia.
4. Si elige una distinta a la de su perfil, ve cuál le corresponde y confirma de forma expresa que elige otra por decisión propia: marca la casilla en la web o responde la confirmación en WhatsApp (RN-11).
5. Confirma con el código de un solo uso que le llega por SMS, en la web o en WhatsApp (RN-18).
6. Recibe la confirmación del cambio; la decisión expresa queda registrada con fecha, hora y canal (RNF-07).

### F8. Retiros (sitio web)

1. En “Mi cartera”, toca “Sacar dinero” y elige la bolsa.
2. Escribe el monto.
3. Elige la cuenta o tarjeta destino, que debe estar a su nombre (RN-17).
4. Confirma con verificación fuerte.
5. Bolsa de emergencias: el dinero sale sin castigo (RN-15). Si la bolsa queda bajo su meta, se le recomienda reponerla y sus siguientes aportaciones vuelven a repartirse 30/70 (RN-03).
6. Bolsa de largo plazo: se le explica que es su ahorro para el retiro y, si confirma, el retiro se procesa después del periodo de espera (RN-16).
7. Recibe la confirmación; el dinero llega en pesos al tipo de cambio del momento (RN-06).

### F9. Ahorro programado (cualquier usuario)

1. En el registro o en “Aportar y ahorro programado”, ve una propuesta marcada de monto y frecuencia.
2. Elige o confirma la tarjeta o cuenta de cargo, a su nombre.
3. Autoriza de forma expresa el cargo recurrente (RF-10, RN-01).
4. Antes de cada cargo recibe un aviso con monto y fecha, y puede pausarlo.
5. Cada cargo llega con su confirmación y se reparte según RN-03.
6. Puede pausar, cambiar o cancelar en cualquier momento con un toque.

### F10. Registrar a un aportante (doña Mary y Juan)

1. Doña Mary, desde WhatsApp o la web, invita a Juan como aportante de su cartera (RF-24).
2. Juan recibe la invitación, verifica su identidad (si no lo había hecho) y declara su relación con ella.
3. Doña Mary confirma con un código de un solo uso (RN-18).
4. Desde ese momento, Juan puede elegir la cartera de su mamá como destino de un envío o de su ahorro programado. Solo puede depositar, nunca retirar (RN-05).
5. Cada depósito de Juan le llega a doña Mary como aviso por WhatsApp.

### F11. Intento de fraude (doña Mary, WhatsApp)

1. Alguien le escribe haciéndose pasar por su hijo y le pide su NIP o dinero.
2. Recuerda el aviso de cada mensaje: Alcancía nunca pide el NIP (RN-19).
3. Responde “4” en el WhatsApp verificado y la atiende una persona.
4. Aunque el estafador tuviera su código, no puede cobrar sin su tarjeta y su NIP, ni sacar dinero por WhatsApp (RN-17, RN-20).