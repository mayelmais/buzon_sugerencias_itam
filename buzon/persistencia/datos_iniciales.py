# =============================================================
#  Datos de ejemplo para la demo.
#  Se crean la primera vez que se abre la aplicación.
#  Las fechas se calculan a partir de hoy para que las prioridades
#  (que dependen de los días abiertos) se vean variadas.
# =============================================================

from datetime import datetime, timedelta

FORMATO_FECHA = "%Y-%m-%d %H:%M"


def hace_dias(dias):
    """Fecha de hace N días, como texto."""
    fecha = datetime.now() - timedelta(days=dias)
    return fecha.strftime(FORMATO_FECHA)


def nueva_sugerencia(numero, titulo, descripcion, categoria, ubicacion, dias, anonima):
    """Arma el diccionario de una sugerencia con sus valores iniciales."""
    anio = datetime.now().year
    folio = "BZ-" + str(anio) + "-" + str(numero).zfill(6)
    autor_visible = "Estudiante ITAM"
    if anonima:
        autor_visible = "Anónimo"

    return {
        "folio": folio,
        "titulo": titulo,
        "descripcion": descripcion,
        "categoria": categoria,
        "ubicacion": ubicacion,
        "autor_visible": autor_visible,
        "anonima": anonima,
        "estado": "Recibida",
        "puntaje": 0,
        "prioridad": "Baja",
        "prioridad_manual": None,
        "respuesta": "",
        "evidencia": "",
        "oculta": False,
        "motivo_oculta": "",
        "archivada": False,
        "duplicada_de": "",
        "fecha_creacion": hace_dias(dias),
        "fecha_cierre": "",
        "historial": [
            {
                "fecha": hace_dias(dias),
                "de": "",
                "a": "Recibida",
                "area": "Sistema",
                "comentario": "Sugerencia registrada.",
            }
        ],
    }


def agregar_cambio(sugerencia, dias, estado_nuevo, area, comentario):
    """Agrega un cambio de estado al historial de una sugerencia de ejemplo."""
    sugerencia["historial"].append(
        {
            "fecha": hace_dias(dias),
            "de": sugerencia["estado"],
            "a": estado_nuevo,
            "area": area,
            "comentario": comentario,
        }
    )
    sugerencia["estado"] = estado_nuevo


def crear_datos_iniciales():
    # ---------------- Usuarios ----------------
    usuarios = {
        "estudiante@itam.mx": {
            "correo": "estudiante@itam.mx", "nombre": "Estudiante de prueba",
            "rol": "estudiante", "area": "", "categorias": [],
        },
        "estudiante2@itam.mx": {
            "correo": "estudiante2@itam.mx", "nombre": "Segundo estudiante",
            "rol": "estudiante", "area": "", "categorias": [],
        },
        "admin.ti@itam.mx": {
            "correo": "admin.ti@itam.mx", "nombre": "Admin de TI",
            "rol": "admin", "area": "Tecnologías de la Información",
            "categorias": ["Tecnología"],
        },
        "admin.servicios@itam.mx": {
            "correo": "admin.servicios@itam.mx", "nombre": "Admin de Servicios Generales",
            "rol": "admin", "area": "Servicios Generales",
            "categorias": ["Infraestructura", "Seguridad", "Cafetería"],
        },
        "admin.escolar@itam.mx": {
            "correo": "admin.escolar@itam.mx", "nombre": "Admin de Servicios Escolares",
            "rol": "admin", "area": "Servicios Escolares",
            "categorias": ["Servicios escolares", "Académico", "Vida estudiantil", "Otro"],
        },
        "admin.general@itam.mx": {
            "correo": "admin.general@itam.mx", "nombre": "Administrador general",
            "rol": "admin_general", "area": "Dirección de Servicios", "categorias": [],
        },
    }

    # ---------------- Sugerencias ----------------
    s1 = nueva_sugerencia(1, "WiFi inestable en la biblioteca",
        "La red se desconecta cada pocos minutos en el segundo piso de la biblioteca, sobre todo en horas pico.",
        "Tecnología", "Biblioteca, 2.º piso", 18, False)
    agregar_cambio(s1, 15, "En revisión", "Tecnologías de la Información", "Estamos midiendo la señal.")
    agregar_cambio(s1, 9, "En proceso", "Tecnologías de la Información", "Se compraron dos antenas nuevas.")

    s2 = nueva_sugerencia(2, "Más contactos eléctricos en salas de estudio",
        "En las salas de estudio casi no hay contactos y la gente se pelea por los pocos que funcionan.",
        "Infraestructura", "Salas de estudio", 10, False)
    agregar_cambio(s2, 6, "En revisión", "Servicios Generales", "")

    s3 = nueva_sugerencia(3, "Mejor iluminación en el estacionamiento de noche",
        "Al salir de clases nocturnas el estacionamiento está muy oscuro y da inseguridad caminar al coche.",
        "Seguridad", "Estacionamiento", 5, False)

    s4 = nueva_sugerencia(4, "Más opciones vegetarianas en la cafetería",
        "Solo hay una opción vegetariana al día y muchas veces se acaba antes de la una de la tarde.",
        "Cafetería", "Cafetería principal", 25, False)
    agregar_cambio(s4, 20, "En revisión", "Servicios Generales", "")
    agregar_cambio(s4, 12, "En proceso", "Servicios Generales", "Platicando con el proveedor.")

    s5 = nueva_sugerencia(5, "Ampliar horario de Servicios Escolares en inscripciones",
        "Durante inscripciones las filas son enormes y la ventanilla cierra temprano para quienes salen tarde de clase.",
        "Servicios escolares", "Servicios Escolares", 3, True)

    s6 = nueva_sugerencia(6, "Dispensadores de agua en el edificio principal",
        "No hay dónde rellenar botellas en el edificio principal; sería bueno instalar bebederos.",
        "Infraestructura", "Edificio principal", 50, False)
    agregar_cambio(s6, 45, "En revisión", "Servicios Generales", "")
    agregar_cambio(s6, 40, "En proceso", "Servicios Generales", "")
    agregar_cambio(s6, 35, "Solucionada", "Servicios Generales", "Instalados.")
    s6["respuesta"] = "Se instalaron dos bebederos en la planta baja y uno en el segundo piso. ¡Gracias por la sugerencia!"
    s6["fecha_cierre"] = hace_dias(35)

    s7 = nueva_sugerencia(7, "Asesorías de Cálculo antes de exámenes",
        "Sería útil tener asesorías extra de Cálculo la semana previa a parciales, porque se saturan las regulares.",
        "Académico", "Salones de asesoría", 7, False)
    agregar_cambio(s7, 4, "En revisión", "Servicios Escolares", "Lo estamos viendo con el departamento.")

    s8 = nueva_sugerencia(8, "Señalización de rutas de evacuación",
        "En algunos pasillos nuevos no hay señalización de rutas de evacuación ni puntos de reunión.",
        "Seguridad", "Pasillos del edificio nuevo", 12, False)

    s9 = nueva_sugerencia(9, "Abrir el gimnasio más temprano",
        "Abrir el gimnasio a las 6:00 para poder entrenar antes de las clases de las 7:00.",
        "Vida estudiantil", "Gimnasio", 15, False)
    agregar_cambio(s9, 8, "Rechazada", "Servicios Escolares", "")
    s9["respuesta"] = "Por ahora no es posible: el personal de supervisión entra a las 7:00. Lo revisaremos el próximo semestre."
    s9["fecha_cierre"] = hace_dias(8)

    s10 = nueva_sugerencia(10, "Impresoras sin papel en el centro de cómputo",
        "Las impresoras del centro de cómputo se quedan sin papel desde temprano y nadie las rellena.",
        "Tecnología", "Centro de cómputo", 1, False)

    sugerencias = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]

    # ---------------- Autores (privado) ----------------
    autores_privados = {
        s1["folio"]: "estudiante2@itam.mx",
        s2["folio"]: "estudiante2@itam.mx",
        s3["folio"]: "estudiante@itam.mx",
        s4["folio"]: "alumno4@itam.mx",
        s5["folio"]: "estudiante@itam.mx",
        s6["folio"]: "alumno6@itam.mx",
        s7["folio"]: "alumno7@itam.mx",
        s8["folio"]: "alumno8@itam.mx",
        s9["folio"]: "estudiante2@itam.mx",
        s10["folio"]: "estudiante@itam.mx",
    }

    # ---------------- Apoyos ----------------
    # Cuántos apoyos tiene cada sugerencia de ejemplo
    cuantos = {s1["folio"]: 9, s2["folio"]: 6, s3["folio"]: 4, s4["folio"]: 7,
               s5["folio"]: 2, s6["folio"]: 11, s7["folio"]: 5, s8["folio"]: 1,
               s9["folio"]: 3, s10["folio"]: 0}
    apoyos = []
    for folio in cuantos:
        for numero in range(cuantos[folio]):
            apoyos.append({"folio": folio, "correo": "alumno" + str(100 + numero) + "@itam.mx"})

    return {
        "usuarios": usuarios,
        "sugerencias": sugerencias,
        "autores_privados": autores_privados,
        "apoyos": apoyos,
        "notificaciones": [],
        "contadores": {str(datetime.now().year): 10},
    }
