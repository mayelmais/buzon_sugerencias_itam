# Equipo PAID

- Pablo Ernesto Gómez Ignorosa
- Ana Sofía Ceballos Martínez
- Ismael Cabrera Arroyo
- Dulce Guadalupe Vázquez Tadeo

# 1. Casos de uso del proyecto

# 2. Arquitectura

### Arquitectura seleccionada

Para el desarrollo del buzón de sugerencias del ITAM se seleccionó una **arquitectura en capas**.

![Diagrama de arquitectura en capas](images/arquitectura.png)

### Estructura de la arquitectura

El sistema se divide en las siguientes capas:

- **Capa de presentación:** encargada de la interacción con los usuarios. Incluye el formulario de sugerencias, la consulta de folios, el panel administrativo, la visualización de estadísticas y los controladores que reciben las solicitudes.

- **Capa de negocio:** contiene las reglas y la lógica del sistema, incluyendo la gestión de sugerencias, autenticación, control de permisos, clasificación, priorización, seguimiento y generación de estadísticas.

- **Capa de persistencia:** abstrae el acceso a la base de datos mediante repositorios. Se encarga de consultar, almacenar, actualizar y transformar la información, evitando que la lógica de negocio dependa directamente de los mecanismos de almacenamiento.

- **Capa de base de datos:** responsable del almacenamiento permanente de las sugerencias, usuarios administrativos, categorías e historiales de seguimiento. Para esta capa se utilizarán los servicios de base de datos de Firebase.

### Justificación de la arquitectura

- **Simplicidad:** el sistema realiza principalmente operaciones de registro, consulta, actualización y procesamiento de información, por lo que no requiere una arquitectura distribuida.

- **Bajo costo:** permite reducir los costos de infraestructura, desarrollo y operación al evitar la administración de múltiples servicios independientes.

- **Mantenibilidad:** la separación de responsabilidades facilita la localización de errores, la modificación de funcionalidades y la continuidad del proyecto por futuros desarrolladores.

- **Facilidad de pruebas:** permite evaluar de manera aislada las reglas de negocio, los mecanismos de persistencia y las interfaces de usuario.

- **Seguridad:** facilita la centralización de las validaciones, la autenticación y el control de permisos, protegiendo la información administrativa y las sugerencias de los usuarios.

- **Rendimiento suficiente:** el volumen esperado de solicitudes y la complejidad de las operaciones no justifican mecanismos avanzados de procesamiento distribuido.

### Alternativas consideradas

| Arquitectura | Motivo por el cual no se seleccionó |
|---|---|
| Microkernel | El sistema no requiere un núcleo extensible mediante plugins independientes. |
| Orientada a eventos | Las operaciones principales pueden resolverse mediante un modelo convencional de solicitud y respuesta, sin introducir canales de eventos. |
| Microservicios | La escala del proyecto no justifica el costo ni la complejidad de gestionar múltiples servicios independientes. |
| Espacial | No se esperan cargas de procesamiento que requieran distribución y replicación de datos en memoria. |

# 3. Costos de la aplicación

# 4. Definición de 3 pruebas

# 5. Definición de las prácticas de DevOps

# 6. Cálculo de estimado de personas usándola por mes