# Interfaz web — Buzón de Sugerencias ITAM

Aplicación web en **Python (Flask)** que sigue la **arquitectura en capas** del README del proyecto.

## Cómo correrla en cualquier computadora

Python no se compila: la computadora solo necesita tener **Python 3.10 o más nuevo** instalado (<https://www.python.org/downloads/>). En Windows, al instalarlo, marca la casilla **"Add Python to PATH"**.

Después:

| Sistema | Qué hacer |
|---|---|
| **Windows** | Doble clic en `iniciar_windows.bat` |
| **Mac** | Doble clic en `iniciar_mac_linux.command`. La primera vez, si macOS lo bloquea: clic derecho → **Abrir** → **Abrir** |
| **Linux** | En una terminal, dentro de la carpeta: `./iniciar_mac_linux.command` |

La primera vez tarda un poco porque crea un entorno virtual (`.venv`) e instala Flask; necesita internet solo esa vez. Luego se abre el navegador solo. Para detener la app, cierra la ventana negra o presiona `Ctrl + C`.

**Manual (cualquier sistema):**

```bash
pip install -r requirements.txt
python app.py
```

Se abre <http://127.0.0.1:5000>. Entra con una de las cuentas de prueba:

| Cuenta | Rol |
|---|---|
| `estudiante@itam.mx` | Estudiante |
| `admin.ti@itam.mx` | Administrador de TI (categoría Tecnología) |
| `admin.servicios@itam.mx` | Administrador de Servicios Generales (Infraestructura, Seguridad, Cafetería) |
| `admin.general@itam.mx` | Administrador general |

Cualquier otro correo `@itam.mx` entra como estudiante nuevo. Los correos de otros dominios se rechazan.

**Logo:** el logo del ITAM está en `static/img/logo_itam.svg`.

## Pruebas

```bash
python -m unittest discover tests
```

Incluye la prueba **P02** del README con la misma tabla de valores.

## Estructura (capas)

```
app.py                      ← Presentación: rutas (páginas)
templates/                  ← Presentación: HTML de cada pantalla
static/css/estilos.css      ← Presentación: diseño (verde #006953)
negocio/reglas.py           ← Negocio: prioridad, estados, folios, @itam.mx, similitud
negocio/servicios.py        ← Negocio: un servicio por caso de uso (CU-01 … CU-23)
persistencia/repositorio.py ← Persistencia: lee y escribe datos
persistencia/datos_iniciales.py  ← Datos de ejemplo
tests/test_reglas.py        ← Pruebas unitarias
```

Para la demo, la persistencia guarda los datos en `persistencia/datos.json`, imitando las colecciones de Cloud Firestore. Para usar Firestore solo hay que cambiar `repositorio.py` (con la librería `firebase-admin`); las otras capas no cambian. De la misma forma, el inicio de sesión simula Firebase Authentication con el proveedor de Microsoft (la cuenta de Outlook institucional del ITAM).

## Casos de uso cubiertos

| Pantalla | Casos de uso |
|---|---|
| Inicio de sesión | CU-01, CU-02 |
| Tablero | CU-08, CU-09 |
| Nueva sugerencia | CU-03, CU-04, CU-05, CU-06, CU-07 |
| Detalle / Consultar folio | CU-10, CU-11 |
| Mis sugerencias (avisos) | CU-15 |
| Panel administrativo | CU-12 |
| Atender sugerencia | CU-13, CU-14, CU-16, CU-17, CU-18 |
| Dashboard | CU-19, CU-20 |
| Administradores | CU-21, CU-22, CU-23 |
