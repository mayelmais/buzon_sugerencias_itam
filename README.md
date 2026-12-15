# Equipo PAID

- Pablo Ernesto Gómez Ignorosa
- Ana Sofía Ceballos Martínez
- Ismael Cabrera Arroyo
- Dulce Guadalupe Vázquez Tadeo

# 1. Casos de uso del proyecto

### Actores

| Actor | Descripción |
|---|---|
| **Estudiante** | Envía, consulta y apoya sugerencias, y sigue su folio. |
| **Administrador** | Atiende las sugerencias de su área: cambia estados, prioriza y modera. |
| **Administrador general** | Hace todo lo del Administrador y además da de alta a los administradores. |
| **Firebase Authentication** | Sistema externo que valida que la cuenta sea `@itam.mx` (Outlook institucional). |
| **Programador de tareas** | Sistema externo que recalcula las prioridades cada noche. |

Estudiante y Administrador son tipos de **Usuario ITAM** (generalización).

### Diagrama

<img width="2520" height="1905" alt="casos-de-uso" src="https://github.com/user-attachments/assets/ab7fefcb-832c-4cc5-994d-4e37a284411d" />


- **«include»:** el caso siempre usa al otro. Por ejemplo, enviar una sugerencia siempre genera un folio.
- **«extend»:** es opcional. Por ejemplo, adjuntar una foto al enviar.

### Lista de casos de uso

| ID | Caso de uso | Actor |
|---|---|---|
| CU-01 | Iniciar sesión (solo `@itam.mx`) | Usuario ITAM |
| CU-02 | Rechazar acceso no institucional («extend» de CU-01) | — |
| CU-03 | Enviar sugerencia | Estudiante |
| CU-04 | Generar folio («include» de CU-03) | — |
| CU-05 | Detectar sugerencias similares («include» de CU-03) | — |
| CU-06 | Adjuntar evidencia («extend» de CU-03) | — |
| CU-07 | Publicar de forma anónima («extend» de CU-03) | — |
| CU-08 | Consultar tablero de sugerencias | Estudiante |
| CU-09 | Apoyar sugerencia («extend» de CU-08) | — |
| CU-10 | Consultar seguimiento por folio | Estudiante |
| CU-11 | Ver historial de estados («include» de CU-10) | — |
| CU-12 | Revisar sugerencias en el panel | Administrador |
| CU-13 | Cambiar estado de sugerencia | Administrador |
| CU-14 | Registrar cambio en historial («include» de CU-13) | — |
| CU-15 | Notificar al estudiante («include» de CU-13) | Estudiante |
| CU-16 | Publicar respuesta oficial («extend» de CU-13) | — |
| CU-17 | Ajustar prioridad o categoría | Administrador |
| CU-18 | Moderar sugerencia (ocultar o fusionar duplicadas) | Administrador |
| CU-19 | Consultar dashboard y reportes | Administrador |
| CU-20 | Exportar reporte («extend» de CU-19) | — |
| CU-21 | Gestionar administradores | Administrador general |
| CU-22 | Recalcular prioridades | Programador de tareas |
| CU-23 | Archivar sugerencias solucionadas | Programador de tareas |

### Casos de uso principales

**CU-03 Enviar sugerencia** — *Estudiante*
1. Llena título, categoría, ubicación del problema y descripción.
2. El sistema le muestra sugerencias parecidas; si alguna es igual, puede apoyarla en lugar de crear otra.
3. Envía la sugerencia y recibe un folio (`BZ-2026-000123`).

*Alternativas:* adjuntar foto, publicar como anónimo. Límite: 3 sugerencias por día.

**CU-08 Consultar tablero** — *Estudiante*
1. Ve todas las sugerencias activas, ordenadas por prioridad.
2. Filtra por categoría, estado o prioridad.
3. Puede apoyar las que le interesen (una vez cada una, y no las suyas).

**CU-10 Consultar seguimiento por folio** — *Estudiante*
1. Escribe su folio.
2. Ve el estado actual, la respuesta del área y el historial de cambios.

**CU-12 Revisar sugerencias** — *Administrador*
1. Ve la bandeja de su área, ordenada por prioridad.
2. Abre una sugerencia y desde ahí la atiende (CU-13, CU-17 o CU-18).

**CU-13 Cambiar estado** — *Administrador*
1. Elige el nuevo estado.
2. Si es *Solucionada* o *Rechazada*, escribe una respuesta oficial.
3. El sistema guarda el cambio en el historial y avisa al estudiante.

**CU-22 Recalcular prioridades** — *Programador de tareas*
Cada noche se recalcula la prioridad de todas las sugerencias activas, para que ninguna se quede olvidada.

### Reglas principales

- **Prioridad:** `puntos = 3 × apoyos + peso de la categoría + días abierta (máx. 20)`. Alta ≥ 45 · Media 25–44 · Baja < 25. La categoría Seguridad pesa más (25) que, por ejemplo, Cafetería (8).
- **Estados:** Recibida → En revisión → En proceso → Solucionada. También puede pasar a Rechazada o Duplicada.
- **Anonimato:** en las sugerencias anónimas nadie ve al autor, ni los administradores, pero el estudiante sí recibe sus avisos.
- Cada administrador solo atiende las categorías de su área.
- Solo los estudiantes pueden apoyar sugerencias; los administradores no, para que no inflen la prioridad de lo que ellos mismos atienden.

# 2. Arquitectura

### Arquitectura seleccionada

Para el desarrollo del buzón de sugerencias del ITAM se seleccionó una arquitectura en capas.

![Diagrama de arquitectura en capas](images/arquitectura.png)

### Estructura de la arquitectura

El sistema se divide en las siguientes capas:

- **Capa de presentación:** encargada de la interacción con los usuarios. Incluye el formulario de sugerencias, la consulta de folios, el panel administrativo, la visualización de estadísticas y los controladores que reciben las solicitudes.

- **Capa de negocio:** contiene las reglas y la lógica del sistema, incluyendo la gestión de sugerencias, autenticación, control de permisos, clasificación, priorización, seguimiento y generación de estadísticas.

- **Capa de persistencia:** abstrae el acceso a la base de datos mediante repositorios. Se encarga de consultar, almacenar, actualizar y transformar la información, evitando que la lógica de negocio dependa directamente de los mecanismos de almacenamiento.

- **Capa de base de datos:** responsable del almacenamiento permanente de las sugerencias, usuarios administrativos, categorías e historiales de seguimiento. Se utiliza **Cloud Firestore** de Firebase.

### Tecnologías por capa

| Capa | Se implementa con | Casos de uso que la usan |
|---|---|---|
| Presentación | App web en **Flask** (páginas HTML) desplegada en **Cloud Run** | Formulario (CU-03), tablero (CU-08), consulta de folios (CU-10), panel (CU-12) |
| Negocio | Módulos de reglas y servicios de la app Flask en **Cloud Run** + **Firebase Authentication** (solo cuentas `@itam.mx`) | CU-01, CU-04, CU-13, CU-22 |
| Persistencia | Repositorios de la app Flask que leen y escriben en Firestore | Todos los que guardan o consultan datos |
| Base de datos | **Cloud Firestore** (sugerencias, usuarios, historial de estados) | — |

> **Implementación actual (demo):** la app está hecha en **Python con Flask** y respeta las mismas capas: `app.py` y `templates/` (presentación), `negocio/` (reglas y servicios) y `persistencia/` (repositorio). Para la demo los datos se guardan en un archivo JSON que imita a Firestore; en producción solo cambiaría la capa de persistencia.

![Diagrama de secuencia](images/diagrama_secuencia.png)


Además, **Cloud Scheduler** ejecuta cada noche el recálculo de prioridades (CU-22). Es una tarea programada, no un evento, por lo que no cambia la arquitectura en capas.

### Justificación de la arquitectura

- **Simplicidad:** el sistema realiza principalmente operaciones de registro, consulta, actualización y procesamiento de información, por lo que no requiere una arquitectura distribuida.

- **Bajo costo:** permite reducir los costos de infraestructura, desarrollo y operación al evitar la administración de múltiples servicios independientes.

- **Mantenibilidad:** la separación de responsabilidades facilita la localización de errores, la modificación de funcionalidades y la continuidad del proyecto por futuros desarrolladores.

- **Facilidad de pruebas:** permite evaluar de manera aislada las reglas de negocio, los mecanismos de persistencia y las interfaces de usuario.

- **Rendimiento suficiente:** el volumen esperado de solicitudes y la complejidad de las operaciones no justifican mecanismos avanzados de procesamiento distribuido.

### Alternativas consideradas

| Arquitectura | Motivo por el cual no se seleccionó |
|---|---|
| Microkernel | El sistema no requiere de plugins independientes. |
| Orientada a eventos | Las operaciones principales no están detonadas por un evento, todas se pueden resolver mediante un modelo convencional. |
| Microservicios | La escala del proyecto no justifica el costo ni la complejidad de gestionar múltiples servicios independientes. |
| Espacial | No se esperan cargas de procesamiento que requieran distribución y replicación de datos en memoria. |

### Modelo de almacenamiento

Debido al uso de Cloud Firestore, la información se organizará mediante colecciones y documentos, utilizando un modelo de base de datos NoSQL.

| Colección | Información almacenada |
|---|---|
| `usuarios` | Identificadores, roles y áreas de responsabilidad. |
| `sugerencias` | Folio, título, descripción, categoría, estado, prioridad y fecha de creación. |
| `categorias` | Nombre, peso de prioridad y área responsable. |
| `autoriaPrivada` | Relación restringida entre una sugerencia y su autor para gestionar límites y notificaciones. |
| `historialEstados` | Registro de los cambios de estado, fechas y respuestas oficiales de cada sugerencia. |
| `apoyos` | Registro de los apoyos realizados por los usuarios para evitar duplicados. |

El historial de estados y los apoyos podrán organizarse como subcolecciones de cada sugerencia.

La capa de persistencia será responsable de administrar el acceso a estas colecciones mediante repositorios. Las referencias entre documentos permitirán recuperar la información relacionada sin depender de una estructura relacional tradicional.

Para proteger el anonimato, la identidad del autor no estará disponible en los documentos consultables desde el tablero estudiantil ni desde el panel administrativo.


### Seguridad y privacidad

Para proteger la información de los usuarios, se contemplan las siguientes medidas:

- Autenticación mediante cuentas institucionales verificadas del dominio `@itam.mx`.
- Control de acceso basado en roles y áreas de responsabilidad.
- Reglas de seguridad de Firestore que impidan accesos directos no autorizados.

### Limitaciones arquitectónicas

La arquitectura en capas presenta ciertas limitaciones frente a las demás.

| Limitación | Medida de mitigación |
|---|---|
| Escalabilidad independiente limitada | Aprovechar la infraestructura administrada de Firebase y optimizar las consultas. |
| Menor extensibilidad | Mantener componentes modulares e interfaces bien definidas. |
| Dependencia de servicios centrales | Implementar monitoreo, respaldos y mecanismos de recuperación. |
| Cambios que afectan varias capas | Utilizar pruebas automatizadas y revisiones de código. |

Estas limitaciones se consideran aceptables para el alcance inicial del proyecto y el volumen estimado de usuarios.


# 3. Costos de la aplicación

La estimación económica se elaboró con la **Plantilla de costos.xlsx** proporcionada en clase y con el alcance funcional de los casos de uso CU-01 a CU-23 de este README. El desglose editable está en `costos/Costos_Buzon_Sugerencias_ITAM.xlsx`.

## 3.1 Costo estimado de desarrollo

La plantilla utiliza perfiles de costo (no nombres de integrantes) y los siguientes parámetros:

| Parámetro | Valor conservado de la plantilla |
|---|---:|
| Sueldo mensual PM | $75,000 MXN |
| Sueldo mensual Diseño | $60,000 MXN |
| Sueldo mensual Desarrollo | $100,000 MXN |
| Costo operativo mensual de referencia | $50,000 MXN |
| Días laborables por mes | 20 |
| Días productivos por mes | 15 (75 % de los días laborables) |
| Porcentaje de trabajo por perfil | PM 40 %, Diseño 20 %, Desarrollo 60 % |
| Ajuste de estimación | Estimado real = Estimado × 1.30 |
| Costo operativo asignado al proyecto | 10 % del costo operativo calculado |
| Impuestos estimados | 16 % |

Los porcentajes de participación se conservaron como están en la plantilla. El factor 1.30 se aplicó de manera uniforme porque es el factor que aparece en las demás fórmulas/filas de ejemplo; el 1.75 que aparece aislado en la primera fila de la plantilla no se generalizó al proyecto.

Los días de la columna **Estimado** son una estimación de planeación por funcionalidad y perfil, hecha a partir del alcance de los CU, no un registro de horas efectivamente trabajadas por los integrantes. La columna **Estimado real** es el estimado ajustado con el factor 1.30, no una medición histórica.

### Desglose resultante
![Foto de Excel de Costos](images/costos_datos.png)


| Concepto | Importe |
|---|---:|
| Trabajo estimado de PM | $35,750.00 |
| Trabajo estimado de Diseño | $12,220.00 |
| Trabajo estimado de Desarrollo | $201,500.00 |
| **Subtotal de trabajo** | **$249,470.00** |
| Costo operativo de referencia calculado (83.525 días × $2,500/día) | $208,812.50 |
| Porción operativa asignada al proyecto (10 %) | $20,881.25 |
| **Total antes de impuestos** | **$270,351.25** |
| Impuestos estimados (16 %) | $43,256.20 |
| **Costo estimado de desarrollo con impuestos** | **$313,607.45 MXN** |

El costo operativo de referencia de $208,812.50 no se suma completo al proyecto: siguiendo la plantilla, solo se imputa el 10 %, es decir, $20,881.25. El costo total con impuestos es una valoración del esfuerzo para construir la solución, no dinero que el equipo estudiantil haya pagado ni una cotización de un proveedor.

### Correspondencia entre funcionalidades y responsables del equipo

La columna **Rol** de la plantilla mantiene PM, Diseño y Desarrollo, porque son los perfiles salariales incluidos en el modelo de clase. No reemplaza el reparto real del trabajo que ya está documentado en la sección 5:

| Integrante | Responsabilidad asignada en el proyecto | Funcionalidades consideradas |
|---|---|---|
| Pablo | Pantallas del estudiante: formulario, tablero y consulta de folio. | CU-03 a CU-11 |
| Ana Sofía | Pantallas del administrador: panel, cambio de estado y dashboard. | CU-12 a CU-20 |
| Ismael | Lógica y base de datos: repositorios, reglas y priorización. | Lógica compartida por los casos de uso; persistencia y reglas de negocio. |
| Dulce | DevOps, pruebas y documentación: pipeline, pruebas y documentación. | P01-P03, CI/CD, staging, despliegue y documentación. |

El Excel desglosa expresamente CU-01 a CU-23 en grupos funcionales, además de la adaptación que falta para pasar de la demostración a la arquitectura de producción: Firestore, Firebase Authentication con Microsoft, Cloud Functions, Hosting y Cloud Storage. Esto es importante porque la demostración actual usa Flask y JSON, mientras que la arquitectura propuesta en la sección 2 contempla Firebase.

## 3.2 Infraestructura mensual para el escenario base

La sección 6 estima **548 usuarios activos al mes**. Para dimensionar el consumo —sin confundir personas con operaciones— usamos estos supuestos de planeación:

- 5 sesiones por usuario al mes: 2,740 sesiones.
- 10 lecturas y 2 escrituras de Firestore por sesión: 27,400 lecturas y 5,480 escrituras al mes.
- 2 invocaciones de Cloud Functions por sesión: 5,480 invocaciones al mes.
- 2 MB de recursos web transferidos por sesión: aproximadamente 5.48 GB al mes.
- 50 evidencias nuevas al mes, con tamaño promedio de 2 MB: 100 MB de almacenamiento nuevo al mes.
- Una tarea de Cloud Scheduler para ejecutar el recálculo/archivado programado.

| Servicio de la arquitectura | Consumo supuesto | Cuota sin costo de referencia | Resultado estimado |
|---|---:|---:|---|
| Cloud Firestore | 27,400 lecturas/mes y 5,480 escrituras/mes | 50,000 lecturas/día, 20,000 escrituras/día, 1 GiB almacenado y 10 GiB de salida/mes | $0 dentro de cuota, suponiendo tráfico distribuido y consultas eficientes. |
| Cloud Functions | 5,480 invocaciones/mes | 2 millones de invocaciones/mes; también hay cuotas sin costo de cómputo y salida | $0 dentro de cuota, suponiendo funciones ligeras. |
| Firebase Hosting | 5.48 GB de transferencia/mes estimada | 10 GB de almacenamiento y hasta 10 GB/mes de transferencia sin costo, según la documentación de cuotas consultada | $0 dentro de cuota. |
| Cloud Storage | 100 MB nuevos al mes | 5 GB-mes de almacenamiento sin costo para el bucket estándar actual, además de cuotas de operaciones/descarga | $0 inicialmente; el almacenamiento acumulado debe vigilarse. |
| Cloud Scheduler | 1 tarea programada | 3 tareas gratuitas por cuenta de facturación al mes | $0 si la cuenta no utiliza ya esas tres tareas. |
| Firebase Authentication | 548 usuarios activos/mes | Depende del proveedor y del modo exacto de federación configurado | Se considera $0 en el escenario base con el proveedor OAuth de Microsoft descrito por Firebase; debe verificarse en la consola antes del despliegue. |

**Escenario alternativo de autenticación:** Firebase documenta el proveedor Microsoft con el identificador `microsoft.com`. La tarifa de Identity Platform diferencia proveedores estándar/sociales —con un nivel sin costo de hasta 50,000 usuarios activos mensuales— de proveedores OIDC/SAML personalizados, que tienen 50 usuarios activos mensuales sin costo y después cuestan USD $0.015 por usuario activo al mes. Si se implementara un proveedor OIDC personalizado en vez del proveedor Microsoft integrado, para 548 usuarios el costo ilustrativo sería `(548 − 50) × USD $0.015 = USD $7.47`, aproximadamente **$148.45 MXN al mes** usando el FIX de Banxico de $19.8735 MXN por dólar del 14/12/2026. Este importe es un escenario condicional, no el costo base asumido.

Cloud Functions requiere el plan Blaze y una cuenta de facturación vinculada, aunque conserva cuotas sin costo para invocaciones y cómputo. Por eso, una estimación de $0 dentro de cuotas no significa que el servicio pueda desplegarse sin configurar facturación ni que nunca pueda generar cargos. Se deben activar alertas de presupuesto, revisar las métricas mensuales y recalcular cuando existan datos reales.

## 3.3 Servicios no presupuestados

- **Inteligencia artificial:** $0. La detección de sugerencias similares se calcula con similitud de Jaccard en `buzon/negocio/reglas.py`; no se consume una API de IA ni un modelo externo.
- **Correo electrónico:** $0 en el alcance actual. Los avisos son internos a la aplicación; no se ha integrado un proveedor de correo.
- **Dominio propio:** no incluido. La estimación supone utilizar el subdominio que proporciona Firebase Hosting.
- **Mantenimiento mensual de personal:** no se agrega una cifra, porque el README no define horas mensuales de soporte ni un responsable/turno de mantenimiento posterior al lanzamiento. El 10 % operativo de la plantilla corresponde al costo operativo imputado al desarrollo inicial; no equivale a una mensualidad de soporte.

Los precios y cuotas de nube son referencias públicas sujetas a región, configuración y cambios del proveedor. Antes de publicar, deberán validarse en la consola y en la calculadora oficial de Firebase/Google Cloud.

**Fuentes consultadas:**

- Firebase Pricing: https://firebase.google.com/pricing/
- Firestore Pricing: https://firebase.google.com/docs/firestore/pricing
- Firebase Hosting, cuotas y precios: https://firebase.google.com/docs/hosting/usage-quotas-pricing
- Cloud Functions, facturación y cuota sin costo: https://firebase.google.com/docs/functions/faq-and-troubleshooting
- Cloud Storage en Firebase: https://firebase.google.com/pricing/
- Cloud Scheduler Pricing: https://cloud.google.com/scheduler/pricing
- Firebase Authentication con Microsoft: https://firebase.google.com/docs/auth/web/microsoft-oauth
- Identity Platform Pricing: https://cloud.google.com/identity-platform/pricing
- Banxico, tipo de cambio FIX: https://www.banxico.org.mx/apps/dao-web/4/52/Fix48.html


# 4. Definición de 3 pruebas

Las siguientes pruebas cubren tres riesgos del buzón: que entre alguien sin cuenta institucional, que se ordenen mal las sugerencias y que se pierda la confidencialidad o el seguimiento de un folio. La P02 está automatizada en `tests/test_reglas.py` y pasa completa. El flujo de la P01 y la P03 se recorrió de principio a fin en la app sin errores.

### P01. Inicio de sesión con cuenta institucional

- **Tipo:** integración. **Casos de uso:** CU-01 y CU-02.
- **Qué se comprueba:** que Firebase Authentication y la capa de negocio solo permitan acceder con una cuenta válida `@itam.mx`.
- **Pasos:** iniciar sesión con una cuenta de estudiante válida `@itam.mx` y abrir el tablero. Cerrar sesión y repetir con una cuenta válida de otro dominio. En el segundo caso, intentar también abrir directamente el tablero.
- **Resultado esperado:** la cuenta institucional entra al tablero; la externa recibe un aviso de acceso restringido y no puede consultar datos del buzón, incluso si abre el enlace directamente.
- **Por qué importa:** ocultar el tablero en la interfaz no basta; el acceso a los datos también debe quedar restringido.

### P02. Cálculo y clasificación de prioridad

- **Tipo:** unitaria. **Caso de uso:** CU-22.
- **Qué se comprueba:** que la regla `3 × apoyos + peso de la categoría + min(días abierta, 20)` calcule bien el puntaje y aplique los límites de cada nivel.

| Categoría (peso) | Apoyos | Días abierta | Resultado esperado |
|---|---:|---:|---|
| Cafetería (8) | 4 | 4 | 24 puntos · Baja |
| Cafetería (8) | 4 | 5 | 25 puntos · Media |
| Seguridad (25) | 3 | 10 | 44 puntos · Media |
| Seguridad (25) | 3 | 11 | 45 puntos · Alta |
| Cafetería (8) | 4 | 20 | 40 puntos · Media |
| Cafetería (8) | 4 | 21 | 40 puntos · Media |

- **Criterio de aprobación:** todos los puntajes y niveles coinciden con la tabla al evaluar la función de prioridad sin depender de Firestore ni de Cloud Scheduler.
- **Por qué importa:** los casos 24/25 y 44/45 detectan errores justo donde cambia el nivel; 20/21 demuestra que la antigüedad deja de sumar después del tope.

### P03. Sugerencia anónima de principio a fin

- **Tipo:** extremo a extremo. **Casos de uso:** CU-03 a CU-05, CU-07 y CU-10 a CU-16.
- **Preparación:** usar una cuenta de estudiante, una de administrador del área correspondiente y otra de administrador de un área distinta. Cargar una sugerencia parecida como dato de prueba.
- **Pasos y resultados esperados:**
  1. El estudiante llena el formulario y activa el anonimato. El sistema muestra la sugerencia parecida antes del envío. Si decide continuar porque su propuesta es distinta, recibe un folio único y la sugerencia queda en **Recibida**.
  2. El administrador del área ve la sugerencia sin poder identificar al autor. El administrador de otra área no puede atenderla.
  3. El administrador autorizado pasa la sugerencia a **En revisión** y luego a **En proceso**. Intenta marcarla como **Solucionada** sin respuesta oficial: el sistema impide el cambio. Al agregar la respuesta, permite cerrarla.
  4. El estudiante consulta el folio y ve el estado final, la respuesta y el historial de cambios. Recibe avisos de los cambios válidos sin que se revele su identidad en el tablero ni en el panel.
- **Por qué importa:** la prueba conecta formulario, reglas de negocio, permisos, persistencia y avisos en el mismo flujo. Así se comprueba que el anonimato no impide darle seguimiento a la sugerencia.

Las pruebas automáticas formarían parte de **Build** en GitHub Actions. La prueba de principio a fin también se verificaría en **staging** antes de promover una versión a producción.

# 5. Definición de las prácticas de DevOps

> Basado en *What is DevOps?* — Andrea Crawford, IBM Technology (https://www.youtube.com/watch?v=UbtB4sMaaNM).

### ¿Por qué DevOps?

Desarrollo quiere sacar cambios rápido; Operaciones quiere que el sistema no se caiga. DevOps junta a los dos. En nuestro equipo no hay esa división: los 4 integrantes programan, despliegan y cuidan que el buzón funcione.

Buscamos dos beneficios, en equilibrio:
- **Velocidad:** que una mejora llegue rápido a los estudiantes.
- **Calidad:** que lo que llega funcione y no rompa nada.

### Nuestro pipeline

```mermaid
flowchart LR
    I[Ideación] --> C[Código] --> B[Build] --> D[Deploy] --> M[Manage] --> L[Learn]
    L -.mejora continua.-> I
```

| Etapa | Qué hacemos | Herramienta |
|---|---|---|
| **1. Ideación** | Cada caso de uso es un issue en un tablero Kanban (Por hacer → En progreso → Hecho). | GitHub Projects |
| **2. Código** | Una rama por issue y un Pull Request para integrar los cambios a `main`. | GitHub |
| **3. Build** | En cada PR se corren automáticamente las pruebas de la app. Si algo falla, se corrige antes de fusionar. | GitHub Actions |
| **4. Deploy** | Al fusionar a `main` se despliega a **pruebas** (staging). Para pasar a **producción** se crea una versión (`v1.0.0`). | GitHub Actions + Cloud Run |
| **5. Manage** | Revisamos errores y tiempos de carga, y tenemos una alerta si el gasto se acerca al presupuesto. Si algo falla, regresamos a la versión anterior en 1 minuto. La base de datos se respalda diario. | Firebase Console, Cloud Monitoring |
| **6. Learn** | Cada semana, una retro de 15 minutos: qué salió mal y qué mejorar. Las sugerencias de los estudiantes sobre el propio buzón entran como issues nuevos. | GitHub Issues |

### ¿Cómo sabemos que funciona?

| Beneficio | Métrica | Meta |
|---|---|---|
| Velocidad | Despliegues a producción | Al menos 1 por semana |
| Velocidad | Tiempo de un cambio, desde el commit hasta producción | Menos de 2 días |
| Calidad | Despliegues que hubo que revertir | Menos del 15 % |
| Calidad | Tiempo para recuperarse de una falla | Menos de 1 hora |

### Caso de uso de DevOps que nos aplica

De los 3 que menciona el video, el nuestro es **"liberar lo digital"**: una app nativa de la nube (Firebase) con entrega continua, desde la idea hasta la mejora continua.

### Personas, procesos y herramientas

- **Personas:** 4 integrantes; cada quien es responsable de sus cambios de principio a fin.
- **Procesos:** rama → PR → pruebas automáticas → staging → producción.
- **Herramientas:** GitHub, GitHub Actions, Python (Flask) y Firebase.

### Reparto del equipo (mínimo 3 PRs por integrante)

| Integrante | Se encarga de | Sus PRs |
|---|---|---|
| Pablo | Pantallas del estudiante | formulario · tablero · consulta de folio |
| Ana Sofía | Pantallas del administrador | panel · cambio de estado · dashboard |
| Ismael | Lógica y base de datos | repositorios · priorización · reglas |
| Dulce | DevOps, pruebas y documentación | pipeline · pruebas · docs |


# 6. Cálculo de estimado de personas usándola por mes

### ¿A quién contamos?

Un usuario activo mensual es una persona que hace al menos una acción del buzón durante el mes: consultar el tablero o un folio, enviar o apoyar una sugerencia, o atenderla desde el panel. Cada cuenta institucional se cuenta una sola vez, aunque haga varias acciones o use más de un dispositivo. Firebase Authentication y Cloud Scheduler no se cuentan como personas; las tareas automáticas sí pueden generar operaciones para el cálculo de costos.

### ¿Cómo lo estimamos?

La [Bolsa de Trabajo del ITAM](https://bolsadetrabajo.itam.mx/es/instituciones) reporta más de 4,500 estudiantes activos. Usamos **4,500** como base redondeada de planeación, no como matrícula exacta del semestre. Separamos dos supuestos: qué proporción de estudiantes se entera del buzón en el mes y qué proporción de quienes se enteran lo usa al menos una vez. Sumamos aparte a los administradores activos estimados, sin duplicar cuentas.

**Usuarios activos al mes = (4,500 × alcance × uso entre quienes se enteraron) + administradores activos.**

| Escenario | Alcance | Uso entre quienes se enteraron | Estudiantes activos | Administradores activos | Total mensual |
|---|---:|---:|---:|---:|---:|
| Piloto: difusión en algunos grupos | 25 % | 20 % | 225 | 5 | 230 |
| Base: difusión por canales institucionales | 40 % | 30 % | 540 | 8 | **548** |
| Alto: mayor difusión y adopción | 50 % | 40 % | 900 | 12 | 912 |

En el **escenario base**, de 4,500 estudiantes estimamos que 1,800 se enteran del buzón (`4,500 × 0.40`). Si 3 de cada 10 de ellos lo usan, son 540 estudiantes (`1,800 × 0.30`). Con 8 administradores, el total es de **548 personas activas al mes**.

### ¿Por qué usamos ese escenario y cómo lo validamos?

El escenario base supone que el buzón se difunde más allá de un piloto, pero no que todo el alumnado necesita usarlo cada mes. Los porcentajes y las cantidades de administradores son supuestos de planeación, no datos observados. Después del primer mes, los sustituiríamos por el conteo de cuentas únicas con al menos una acción válida y ajustaríamos la proyección.

Para el apartado de costos, usaríamos 548 personas como referencia inicial. Los usuarios mensuales no son usuarios simultáneos ni equivalen a operaciones: para estimar el consumo de Firebase también hay que calcular cuántas lecturas y escrituras genera cada acción y sumar las tareas programadas.

### Criterio de evaluación del piloto

Al cierre del primer mes, compararemos el número de cuentas activas únicas con las **548** del escenario base. Si observamos menos de **230**, estaremos por debajo del escenario piloto. Para entender por qué, haremos una encuesta breve: preguntaremos a los estudiantes si conocían el buzón y si lo usaron. A quienes lo conocían pero no lo usaron, les preguntaremos qué se los impidió. Si pocos lo conocían, reforzaremos la difusión. Si reportan dificultades para usarlo, revisaremos el acceso y el formulario antes de ampliar el piloto.

# 7. Demo
Aplicación web para que los estudiantes del ITAM propongan mejoras para la escuela, apoyen las ideas de sus compañeros y sigan cómo las atiende cada área. Los administradores de cada área revisan las sugerencias, las priorizan y actualizan su estado hasta resolverlas.

## Demo de la aplicación

La aplicación está hecha en **Python con Flask** y se encuentra en la carpeta [`buzon/`](buzon/).

### Cómo correrla

1. Instala [Python 3.10 o más nuevo](https://www.python.org/downloads/). En Windows, marca **"Add Python to PATH"**.
2. Descarga el repositorio (**Code → Download ZIP**) y descomprímelo.
3. Dentro de la carpeta `buzon`, da doble clic en `iniciar_windows.bat` (Windows) o `iniciar_mac_linux.command` (Mac).

El navegador se abre solo en `http://127.0.0.1:5000`. Las instrucciones detalladas y la solución de problemas comunes están en [`entrega_buzon/README.md`](entrega_buzon/README.md).

### Cuentas de prueba

| Cuenta | Rol |
|---|---|
| `estudiante@itam.mx` | Estudiante |
| `admin.ti@itam.mx` | Administrador de TI |
| `admin.servicios@itam.mx` | Administrador de Servicios Generales |
| `admin.general@itam.mx` | Administrador general |

### Capturas

**Inicio de sesión con el correo Outlook institucional**

![Inicio de sesión](images/demo-login.png)

**Tablero de sugerencias (estudiante):** ordenadas por prioridad, con filtros y apoyos.

![Tablero de sugerencias](images/demo-tablero.png)

**Nueva sugerencia:** si la idea ya existe, el sistema la muestra para apoyarla en lugar de repetirla. La ubicación del problema es obligatoria.

![Nueva sugerencia](images/demo-nueva-sugerencia.png)

**Atender una sugerencia (administrador):** cambio de estado con respuesta oficial, ajuste de prioridad, moderación e historial.

![Atender sugerencia](images/demo-atender-admin.png)

**Dashboard (administrador):** indicadores por categoría y estado, las más apoyadas y exportación a CSV.

![Dashboard](images/demo-dashboard.png)

### ¿Qué lo hace diferente?

- **Evita sugerencias repetidas:** antes de guardar, detecta ideas parecidas y propone apoyarlas para concentrar los votos.
- **Anonimato real:** en las sugerencias anónimas nadie ve al autor, ni los administradores, pero el estudiante sí recibe los avisos de su folio.
- **Prioridad anti-olvido:** la prioridad sube con los apoyos, la importancia de la categoría y los días abierta, así que ninguna sugerencia se queda olvidada.
- **Ubicación del problema:** cada sugerencia indica dónde está el problema, para que el área sepa a dónde ir.
- **Seguimiento por folio:** cada sugerencia tiene un folio (`BZ-2026-000123`) con su historial de estados y la respuesta oficial del área.
- **Solo los estudiantes votan:** los administradores no pueden apoyar, para no inflar la prioridad de lo que ellos mismos atienden.

