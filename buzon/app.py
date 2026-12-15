# =============================================================
#  CAPA DE PRESENTACIÓN - Buzón de Sugerencias ITAM
#  Aquí están las páginas (rutas) de la aplicación web.
#  Cada ruta solo recibe datos del usuario, llama a la capa de
#  negocio (servicios.py) y muestra una plantilla HTML.
#
#  Para correrla:
#       pip install -r requirements.txt
#       python app.py
#  y abrir http://127.0.0.1:5000
# =============================================================

import os
import threading
import webbrowser
from datetime import datetime

from flask import Flask, Response, flash, redirect, render_template, request, session, url_for

from negocio import reglas, servicios

app = Flask(__name__)
app.secret_key = "cambia-esta-clave-en-produccion"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024   # fotos de máximo 5 MB (CU-06)

CARPETA_EVIDENCIAS = os.path.join(app.root_path, "static", "evidencias")
EXTENSIONES_PERMITIDAS = [".jpg", ".jpeg", ".png"]

# Cuentas de prueba que aparecen en la pantalla de inicio de sesión
CUENTAS_DEMO = [
    {"correo": "estudiante@itam.mx", "rol": "Estudiante"},
    {"correo": "admin.ti@itam.mx", "rol": "Administrador · TI"},
    {"correo": "admin.servicios@itam.mx", "rol": "Administrador · Servicios Generales"},
    {"correo": "admin.general@itam.mx", "rol": "Administrador general"},
]


# =============================================================
#  Funciones de apoyo para las rutas
# =============================================================
def usuario_actual():
    """Usuario que inició sesión, o None."""
    return servicios.obtener_usuario(session.get("correo"))


def es_admin(usuario):
    return usuario is not None and usuario["rol"] in ["admin", "admin_general"]


@app.context_processor
def datos_para_todas_las_plantillas():
    """Variables que todas las plantillas pueden usar (menú, avisos, etc.)."""
    usuario = usuario_actual()
    sin_leer = 0
    if usuario:
        sin_leer = servicios.avisos_sin_leer(usuario["correo"])
    return {
        "usuario": usuario,
        "avisos_sin_leer": sin_leer,
        "categorias": list(reglas.CATEGORIAS.keys()),
        "anio": datetime.now().year,
    }


# =============================================================
#  CU-01 / CU-02  Inicio de sesión
# =============================================================
@app.route("/")
def inicio():
    usuario = usuario_actual()
    if usuario is None:
        return redirect(url_for("login"))
    if es_admin(usuario):
        return redirect(url_for("panel_admin"))
    return redirect(url_for("tablero"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form.get("correo", "")
        usuario, error = servicios.iniciar_sesion(correo)
        if error:
            flash(error, "error")
            return redirect(url_for("login"))
        session["correo"] = usuario["correo"]
        flash("¡Hola, " + usuario["nombre"] + "!", "exito")
        return redirect(url_for("inicio"))

    return render_template("login.html", cuentas_demo=CUENTAS_DEMO)


@app.route("/salir")
def salir():
    session.clear()
    return redirect(url_for("login"))


# =============================================================
#  CU-08 / CU-09  Tablero y apoyos (estudiante)
# =============================================================
@app.route("/tablero")
def tablero():
    usuario = usuario_actual()
    if usuario is None:
        return redirect(url_for("login"))

    # Filtros que vienen en la URL (?categoria=...&estado=...)
    categoria = request.args.get("categoria", "")
    estado = request.args.get("estado", "activas")
    prioridad = request.args.get("prioridad", "")
    texto = request.args.get("q", "")

    sugerencias = servicios.tablero(categoria, estado, prioridad, texto)

    # Para cada tarjeta: ¿el usuario puede apoyarla?
    for sugerencia in sugerencias:
        sugerencia["puede_apoyar"] = servicios.puede_apoyar(sugerencia["folio"], usuario["correo"])
        sugerencia["ya_apoye"] = servicios.ya_apoyo(sugerencia["folio"], usuario["correo"])
        sugerencia["es_mia"] = servicios.es_autor(sugerencia["folio"], usuario["correo"])

    filtros = {"categoria": categoria, "estado": estado, "prioridad": prioridad, "q": texto}
    return render_template("tablero.html", sugerencias=sugerencias, filtros=filtros,
                           resumen=servicios.resumen_tablero(), estados=reglas.ESTADOS)


@app.route("/apoyar/<folio>", methods=["POST"])
def apoyar(folio):
    usuario = usuario_actual()
    if usuario is None:
        return redirect(url_for("login"))

    error = servicios.apoyar(folio, usuario["correo"])
    if error:
        flash(error, "error")
    else:
        flash("¡Gracias! Sumaste tu apoyo a " + folio + ".", "exito")

    # Regresamos a la página de donde vino el usuario
    return redirect(request.form.get("volver") or url_for("tablero"))


# =============================================================
#  CU-03  Nueva sugerencia (con CU-05, CU-06 y CU-07)
# =============================================================
def guardar_evidencia(archivo):
    """Guarda la foto (CU-06) y regresa su ruta, o '' si no hay foto."""
    if archivo is None or archivo.filename == "":
        return "", None

    extension = os.path.splitext(archivo.filename)[1].lower()
    if extension not in EXTENSIONES_PERMITIDAS:
        return "", "La evidencia debe ser una imagen JPG o PNG."

    os.makedirs(CARPETA_EVIDENCIAS, exist_ok=True)
    nombre = "evidencia_" + datetime.now().strftime("%Y%m%d%H%M%S%f") + extension
    archivo.save(os.path.join(CARPETA_EVIDENCIAS, nombre))
    return "evidencias/" + nombre, None


@app.route("/nueva", methods=["GET", "POST"])
def nueva_sugerencia():
    usuario = usuario_actual()
    if usuario is None:
        return redirect(url_for("login"))

    enviadas_hoy = servicios.sugerencias_enviadas_hoy(usuario["correo"])
    formulario = {"titulo": "", "descripcion": "", "categoria": "", "zona": "", "lugar_exacto": "", "anonima": False}
    similares = []

    if request.method == "POST":
        formulario["titulo"] = request.form.get("titulo", "")
        formulario["descripcion"] = request.form.get("descripcion", "")
        formulario["categoria"] = request.form.get("categoria", "")
        formulario["zona"] = request.form.get("zona", "")
        formulario["lugar_exacto"] = request.form.get("lugar_exacto", "")
        formulario["anonima"] = request.form.get("anonima") == "si"
        ya_revisadas = request.form.get("similares_revisadas") == "si"

        # Paso 1 (CU-05): antes de guardar, buscamos sugerencias parecidas
        if not ya_revisadas:
            similares = servicios.buscar_similares(formulario["titulo"], formulario["categoria"])

        if similares:
            for sugerencia in similares:
                sugerencia["puede_apoyar"] = servicios.puede_apoyar(sugerencia["folio"], usuario["correo"])
        else:
            # Paso 2: guardar
            evidencia, error = guardar_evidencia(request.files.get("evidencia"))
            if error:
                flash(error, "error")
            else:
                folio, errores = servicios.crear_sugerencia(
                    usuario, formulario["titulo"], formulario["descripcion"],
                    formulario["categoria"], formulario["zona"], formulario["lugar_exacto"],
                    formulario["anonima"], evidencia)
                if errores:
                    for texto in errores:
                        flash(texto, "error")
                else:
                    return redirect(url_for("enviada", folio=folio))

    return render_template("nueva.html", formulario=formulario, similares=similares, zonas=reglas.ZONAS,
                           enviadas_hoy=enviadas_hoy, limite=reglas.LIMITE_SUGERENCIAS_POR_DIA)


@app.route("/enviada/<folio>")
def enviada(folio):
    usuario = usuario_actual()
    if usuario is None:
        return redirect(url_for("login"))
    return render_template("enviada.html", folio=folio)


# =============================================================
#  CU-10 / CU-11  Seguimiento
# =============================================================
@app.route("/sugerencia/<folio>")
def detalle(folio):
    usuario = usuario_actual()
    if usuario is None:
        return redirect(url_for("login"))

    sugerencia = servicios.consultar_folio(folio, usuario["correo"])
    if sugerencia is None:
        flash("No encontramos el folio " + folio + ".", "error")
        return redirect(url_for("consulta_folio"))

    sugerencia["puede_apoyar"] = servicios.puede_apoyar(folio, usuario["correo"])
    sugerencia["ya_apoye"] = servicios.ya_apoyo(folio, usuario["correo"])
    sugerencia["es_mia"] = servicios.es_autor(folio, usuario["correo"])
    return render_template("detalle.html", s=sugerencia)


@app.route("/folio")
def consulta_folio():
    usuario = usuario_actual()
    if usuario is None:
        return redirect(url_for("login"))

    folio = request.args.get("folio", "").strip().upper()
    if folio:
        if servicios.consultar_folio(folio, usuario["correo"]):
            return redirect(url_for("detalle", folio=folio))
        flash("No encontramos ese folio. Revisa el formato BZ-AAAA-NNNNNN.", "error")
    return render_template("folio.html", folio=folio)


@app.route("/mis-sugerencias")
def mis_sugerencias():
    usuario = usuario_actual()
    if usuario is None:
        return redirect(url_for("login"))

    avisos = servicios.avisos_de(usuario["correo"])
    sugerencias = servicios.sugerencias_del_estudiante(usuario["correo"])
    pagina = render_template("mis_sugerencias.html", sugerencias=sugerencias, avisos=avisos)
    servicios.marcar_avisos_leidos(usuario["correo"])   # al verlos, quedan leídos
    return pagina


# =============================================================
#  CU-12  Panel administrativo
# =============================================================
@app.route("/admin")
def panel_admin():
    usuario = usuario_actual()
    if not es_admin(usuario):
        flash("Necesitas una cuenta de administrador.", "error")
        return redirect(url_for("inicio"))

    estado = request.args.get("estado", "activas")
    prioridad = request.args.get("prioridad", "")
    categoria = request.args.get("categoria", "")
    sugerencias = servicios.sugerencias_para_admin(usuario, estado, prioridad, categoria)

    filtros = {"estado": estado, "prioridad": prioridad, "categoria": categoria}
    return render_template("admin_panel.html", sugerencias=sugerencias, filtros=filtros,
                           estados=reglas.ESTADOS,
                           mis_categorias=servicios.categorias_del_admin(usuario))


# =============================================================
#  CU-13, CU-16, CU-17, CU-18  Atender una sugerencia
# =============================================================
@app.route("/admin/sugerencia/<folio>", methods=["GET", "POST"])
def atender(folio):
    usuario = usuario_actual()
    if not es_admin(usuario):
        return redirect(url_for("inicio"))

    if request.method == "POST":
        accion = request.form.get("accion")
        errores = []

        if accion == "estado":
            errores = servicios.cambiar_estado(usuario, folio, request.form.get("estado_nuevo", ""),
                                               request.form.get("comentario", ""),
                                               request.form.get("respuesta", ""))
            mensaje = "Estado actualizado y estudiante notificado."
        elif accion == "ajustar":
            errores = servicios.ajustar(usuario, folio, request.form.get("categoria", ""),
                                        request.form.get("prioridad_manual", ""),
                                        request.form.get("justificacion", ""))
            mensaje = "Cambios guardados en el historial."
        elif accion == "ocultar":
            errores = servicios.ocultar(usuario, folio, request.form.get("motivo", ""))
            mensaje = "La sugerencia ya no aparece en el tablero."
        elif accion == "fusionar":
            errores = servicios.fusionar(usuario, folio, request.form.get("folio_principal", ""))
            mensaje = "Sugerencias fusionadas."
        else:
            errores = ["Acción desconocida."]
            mensaje = ""

        if errores:
            for texto in errores:
                flash(texto, "error")
        else:
            flash(mensaje, "exito")
        return redirect(url_for("atender", folio=folio))

    sugerencia = servicios.obtener_sugerencia_admin(folio)
    if sugerencia is None or not reglas.puede_atender(usuario, sugerencia["categoria"]):
        flash("No puedes atender esa sugerencia.", "error")
        return redirect(url_for("panel_admin"))

    return render_template("admin_detalle.html", s=sugerencia,
                           siguientes=reglas.estados_siguientes(sugerencia["estado"]),
                           con_respuesta=reglas.ESTADOS_CON_RESPUESTA)


# =============================================================
#  CU-19 / CU-20  Dashboard y reporte
# =============================================================
@app.route("/admin/dashboard")
def dashboard():
    usuario = usuario_actual()
    if not es_admin(usuario):
        return redirect(url_for("inicio"))
    return render_template("dashboard.html", datos=servicios.estadisticas(usuario))


@app.route("/admin/reporte.csv")
def reporte():
    usuario = usuario_actual()
    if not es_admin(usuario):
        return redirect(url_for("inicio"))

    contenido = servicios.reporte_csv(usuario)
    nombre = "reporte_buzon_" + datetime.now().strftime("%Y-%m-%d") + ".csv"
    # "﻿" hace que Excel lea bien los acentos
    return Response("﻿" + contenido, mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=" + nombre})


# =============================================================
#  CU-21  Gestionar administradores  /  CU-22-23 tareas nocturnas
# =============================================================
@app.route("/admin/administradores", methods=["GET", "POST"])
def administradores():
    usuario = usuario_actual()
    if usuario is None or usuario["rol"] != "admin_general":
        flash("Solo el administrador general puede entrar aquí.", "error")
        return redirect(url_for("inicio"))

    if request.method == "POST":
        errores = servicios.guardar_administrador(
            usuario, request.form.get("correo", ""), request.form.get("rol", ""),
            request.form.get("area", ""), request.form.getlist("categorias"))
        if errores:
            for texto in errores:
                flash(texto, "error")
        else:
            flash("Usuario actualizado.", "exito")
        return redirect(url_for("administradores"))

    return render_template("administradores.html", admins=servicios.listar_administradores())


@app.route("/admin/tareas", methods=["POST"])
def tareas():
    """Simula lo que haría Cloud Scheduler cada noche."""
    usuario = usuario_actual()
    if usuario is None or usuario["rol"] != "admin_general":
        return redirect(url_for("inicio"))

    if request.form.get("reiniciar") == "si":
        servicios.reiniciar_demo()
        flash("Se restauraron los datos de ejemplo.", "info")
    else:
        recalculadas, archivadas = servicios.tareas_nocturnas()
        flash("Prioridades recalculadas: " + str(recalculadas) +
              ". Sugerencias archivadas: " + str(archivadas) + ".", "exito")
    return redirect(url_for("administradores"))


# =============================================================
#  Arranque
# =============================================================
# Al iniciar, ponemos las prioridades al día (como si hubiera corrido la tarea nocturna)
servicios.tareas_nocturnas()

def abrir_navegador():
    webbrowser.open("http://127.0.0.1:5000")


if __name__ == "__main__":
    print("Buzón de Sugerencias ITAM corriendo en http://127.0.0.1:5000")
    print("Para detenerlo, cierra esta ventana o presiona Ctrl + C.")
    # Abrimos el navegador 1.5 segundos después, cuando el servidor ya arrancó
    threading.Timer(1.5, abrir_navegador).start()
    app.run(debug=False)
