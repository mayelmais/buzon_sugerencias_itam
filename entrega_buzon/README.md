=============================================================
  BUZÓN DE SUGERENCIAS ITAM — CÓMO ABRIRLO
  Equipo PAID · Ingeniería de Software
=============================================================

La aplicación está hecha en Python. No se compila: solo se
necesita tener Python instalado y dar doble clic a un archivo.


-------------------------------------------------------------
PASO 1. Instalar Python (solo la primera vez)
-------------------------------------------------------------

1. Entra a https://www.python.org/downloads/
2. Descarga e instala Python (versión 3.10 o más nueva).
3. EN WINDOWS: en la primera pantalla del instalador marca la
   casilla "Add Python to PATH" antes de dar clic en Install.
   ¡Si no la marcas, la app no va a abrir!


-------------------------------------------------------------
PASO 2. Descomprimir el zip
-------------------------------------------------------------

No lo abras desde dentro del zip: primero extráelo.

- Windows: clic derecho al zip -> "Extraer todo" -> "Extraer".
- Mac:     doble clic al zip.

Te queda una carpeta llamada "buzon".


-------------------------------------------------------------
PASO 3. Abrir la aplicación
-------------------------------------------------------------

Entra a la carpeta "buzon" y:

- WINDOWS: doble clic en  iniciar_windows.bat
- MAC:     doble clic en  iniciar_mac_linux.command
- LINUX:   en una terminal dentro de la carpeta escribe
           ./iniciar_mac_linux.command

Se abre una ventana negra. La primera vez tarda 1 o 2 minutos
porque instala lo necesario (necesitas internet solo esa vez).
Después se abre el navegador solo con la página del buzón.

Si el navegador no se abre solo, entra a:
    http://127.0.0.1:5000

IMPORTANTE: no cierres la ventana negra mientras uses la
página. Cuando termines, ciérrala para apagar la aplicación.


-------------------------------------------------------------
PASO 4. Entrar con una cuenta de prueba
-------------------------------------------------------------

En la pantalla de inicio da clic en cualquiera de estas cuentas:

  estudiante@itam.mx        -> Estudiante
  admin.ti@itam.mx          -> Administrador de TI
  admin.servicios@itam.mx   -> Administrador de Servicios Generales
  admin.general@itam.mx     -> Administrador general

También puedes escribir cualquier correo que termine en
@itam.mx y entrarás como estudiante nuevo.


-------------------------------------------------------------
SI NO ABRE
-------------------------------------------------------------

* Windows dice "Windows protegió su PC":
  da clic en "Más información" -> "Ejecutar de todas formas".

* La ventana negra dice "No se encontró Python":
  instala Python (Paso 1). Si ya lo tenías, abre otra vez el
  instalador, elige "Modify" y activa "Add Python to PATH".

* Mac dice "no se puede abrir porque es de un desarrollador
  no identificado":
  clic derecho al archivo -> "Abrir" -> "Abrir".

* Mac dice que no tienes permiso para abrirlo:
  abre la app Terminal, escribe  cd  y un espacio, arrastra la
  carpeta "buzon" a la ventana y presiona Enter. Luego escribe:
      chmod +x iniciar_mac_linux.command
      ./iniciar_mac_linux.command

* La ventana negra se abre y se cierra muy rápido:
  revisa que descomprimiste el zip (Paso 2) y que Python
  está instalado (Paso 1).

* Dice que el puerto 5000 está ocupado:
  ya tienes la app abierta en otra ventana negra. Ciérrala y
  vuelve a intentar.

* Quiero borrar todo lo que probé y empezar de cero:
  entra como admin.general@itam.mx -> "Administradores" ->
  "Restaurar datos de ejemplo".


-------------------------------------------------------------
Para detalles técnicos (estructura en capas, pruebas, etc.)
consulta el archivo LEEME.md.
-------------------------------------------------------------
