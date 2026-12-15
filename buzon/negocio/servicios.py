# =============================================================
#  CAPA DE NEGOCIO - Servicios
#  Cada función corresponde a uno o varios casos de uso (CU-xx).
#  Usa las reglas de reglas.py y guarda/lee datos SOLO a través
#  del repositorio (capa de persistencia).
# =============================================================

import csv
import io
from datetime import datetime

from negocio import reglas
from persistencia import repositorio

ORDEN_PRIORIDAD = {"Alta": 3, "Media": 2, "Baja": 1}


# =============================================================
#  CU-01 / CU-02  Iniciar sesión
#  (En producción esto lo hace Firebase Authentication con el proveedor
#   de Microsoft, porque el correo institucional del ITAM es de Outlook.)
# =============================================================
def iniciar_sesion(correo):
    """Regresa (usuario, mensaje_de_error)."""
    correo = correo.strip().lower()

    # CU-02: solo cuentas institucionales
    if not reglas.es_correo_itam(correo):
        return None, "Solo se permiten cuentas @itam.mx."

    usuario = repositorio.buscar_usuario(correo)

    # Primer ingreso: se crea como estudiante
    if usuario is None:
        nombre = correo.split("@")[0]
        usuario = {"correo": correo, "nombre": nombre, "rol": "estudiante",
                   "area": "", "categorias": []}
        repositorio.guardar_usuario(usuario)

    return usuario, None


# =============================================================
#  Prioridad (CU-09, CU-17, CU-22)
# =============================================================
def actualizar_prioridad(sugerencia):
    """Recalcula puntaje y prioridad de UNA sugerencia (no la guarda)."""
    apoyos = repositorio.contar_apoyos(sugerencia["folio"])

    # Solo cuentan los días mientras la sugerencia sigue activa
    dias = 0
    if sugerencia["estado"] in reglas.ESTADOS_ACTIVOS:
        dias = reglas.dias_desde(sugerencia["fecha_creacion"])

    sugerencia["puntaje"] = reglas.calcular_puntaje(apoyos, sugerencia["categoria"], dias)

    # Si un administrador fijó una prioridad manual, esa manda
    if sugerencia["prioridad_manual"]:
        sugerencia["prioridad"] = sugerencia["prioridad_manual"]
    else:
        sugerencia["prioridad"] = reglas.nivel_de_prioridad(sugerencia["puntaje"])
    return sugerencia


def preparar(sugerencia):
    """Agrega datos que solo sirven para mostrar en pantalla (no se guardan)."""
    sugerencia["apoyos"] = repositorio.contar_apoyos(sugerencia["folio"])
    sugerencia["dias"] = reglas.dias_desde(sugerencia["fecha_creacion"])
    return sugerencia


def clave_de_orden(sugerencia):
    """Primero por prioridad (Alta > Media > Baja) y luego por puntaje."""
    return (ORDEN_PRIORIDAD.get(sugerencia["prioridad"], 0), sugerencia["puntaje"])


def ordenar(lista):
    return sorted(lista, key=clave_de_orden, reverse=True)


# =============================================================
#  CU-08  Tablero de sugerencias
# =============================================================
def tablero(categoria, estado, prioridad, texto):
    """Sugerencias visibles para estudiantes, con filtros opcionales."""
    resultado = []
    texto = reglas.quitar_acentos(texto.strip().lower())

    for sugerencia in repositorio.listar_sugerencias():
        # Nunca se muestran ocultas, archivadas ni duplicadas
        if sugerencia["oculta"] or sugerencia["archivada"] or sugerencia["estado"] == "Duplicada":
            continue

        # Filtro de estado: por defecto solo las activas
        if estado == "activas" or estado == "":
            if sugerencia["estado"] not in reglas.ESTADOS_ACTIVOS:
                continue
        elif estado != "todas" and sugerencia["estado"] != estado:
            continue

        if categoria and sugerencia["categoria"] != categoria:
            continue
        if prioridad and sugerencia["prioridad"] != prioridad:
            continue
        if texto:
            contenido = reglas.quitar_acentos((sugerencia["titulo"] + " " + sugerencia["descripcion"]).lower())
            if texto not in contenido:
                continue

        resultado.append(preparar(sugerencia))

    return ordenar(resultado)


def resumen_tablero():
    """Números para las tarjetas de arriba del tablero."""
    resumen = {"activas": 0, "alta": 0, "solucionadas": 0}
    for sugerencia in repositorio.listar_sugerencias():
        if sugerencia["oculta"]:
            continue
        if sugerencia["estado"] in reglas.ESTADOS_ACTIVOS:
            resumen["activas"] = resumen["activas"] + 1
            if sugerencia["prioridad"] == "Alta":
                resumen["alta"] = resumen["alta"] + 1
        if sugerencia["estado"] == "Solucionada":
            resumen["solucionadas"] = resumen["solucionadas"] + 1
    return resumen


# =============================================================
#  CU-05  Detectar sugerencias similares
# =============================================================
def buscar_similares(titulo, categoria):
    """Hasta 3 sugerencias activas de la misma categoría con título parecido."""
    parecidas = []
    for sugerencia in repositorio.listar_sugerencias():
        if sugerencia["categoria"] != categoria:
            continue
        if sugerencia["estado"] not in reglas.ESTADOS_ACTIVOS or sugerencia["oculta"]:
            continue
        valor = reglas.similitud(titulo, sugerencia["titulo"])
        if valor >= 0.5:
            sugerencia["similitud"] = int(valor * 100)
            parecidas.append(preparar(sugerencia))
    return parecidas[:3]


# =============================================================
#  CU-03  Enviar sugerencia (incluye CU-04 folio y CU-07 anónimo)
# =============================================================
def sugerencias_enviadas_hoy(correo):
    hoy = datetime.now().strftime("%Y-%m-%d")
    total = 0
    for folio in repositorio.folios_de_autor(correo):
        sugerencia = repositorio.buscar_sugerencia(folio)
        if sugerencia and sugerencia["fecha_creacion"].startswith(hoy):
            total = total + 1
    return total


def puede_enviar_hoy(correo):
    return sugerencias_enviadas_hoy(correo) < reglas.LIMITE_SUGERENCIAS_POR_DIA


def crear_sugerencia(usuario, titulo, descripcion, categoria, zona, lugar_exacto, anonima, evidencia):
    """Regresa (folio, errores)."""
    errores = reglas.validar_sugerencia(titulo, descripcion, categoria)
    errores = errores + reglas.validar_ubicacion(zona, lugar_exacto)
    if not puede_enviar_hoy(usuario["correo"]):
        errores.append("Ya enviaste 3 sugerencias hoy. Intenta mañana.")
    if errores:
        return None, errores

    # CU-04: generar folio
    anio = datetime.now().year
    folio = reglas.armar_folio(anio, repositorio.siguiente_numero_de_folio(anio))

    # CU-07: si es anónima, nadie ve el nombre
    autor_visible = usuario["nombre"]
    if anonima:
        autor_visible = "Anónimo"

    fecha = reglas.ahora_texto()
    sugerencia = {
        "folio": folio,
        "titulo": titulo.strip(),
        "descripcion": descripcion.strip(),
        "categoria": categoria,
        "ubicacion": reglas.armar_ubicacion(zona, lugar_exacto),
        "autor_visible": autor_visible,
        "anonima": anonima,
        "estado": "Recibida",
        "puntaje": 0,
        "prioridad": "Baja",
        "prioridad_manual": None,
        "respuesta": "",
        "evidencia": evidencia,
        "oculta": False,
        "motivo_oculta": "",
        "archivada": False,
        "duplicada_de": "",
        "fecha_creacion": fecha,
        "fecha_cierre": "",
        "historial": [{"fecha": fecha, "de": "", "a": "Recibida", "area": "Sistema",
                       "comentario": "Sugerencia registrada."}],
    }
    actualizar_prioridad(sugerencia)
    repositorio.guardar_sugerencia(sugerencia)

    # El autor real se guarda aparte (privado), aunque sea anónima
    repositorio.guardar_autor(folio, usuario["correo"])
    return folio, []


# =============================================================
#  CU-09  Apoyar sugerencia
# =============================================================
def es_estudiante(correo):
    """Solo los estudiantes apoyan: así los administradores no inflan
    la prioridad de las sugerencias que ellos mismos atienden."""
    usuario = repositorio.buscar_usuario(correo)
    return usuario is not None and usuario["rol"] == "estudiante"


def puede_apoyar(folio, correo):
    if not es_estudiante(correo):
        return False
    if repositorio.obtener_autor(folio) == correo:
        return False
    if repositorio.ya_apoyo(folio, correo):
        return False
    return True


def apoyar(folio, correo):
    """Regresa un mensaje de error o None si todo salió bien."""
    sugerencia = repositorio.buscar_sugerencia(folio)
    if sugerencia is None:
        return "La sugerencia no existe."
    if not es_estudiante(correo):
        return "Solo los estudiantes pueden apoyar sugerencias."
    if sugerencia["estado"] not in reglas.ESTADOS_ACTIVOS:
        return "Solo se pueden apoyar sugerencias activas."
    if repositorio.obtener_autor(folio) == correo:
        return "No puedes apoyar tu propia sugerencia."
    if repositorio.ya_apoyo(folio, correo):
        return "Ya habías apoyado esta sugerencia."

    repositorio.agregar_apoyo(folio, correo)
    actualizar_prioridad(sugerencia)   # al subir los apoyos puede subir la prioridad
    repositorio.guardar_sugerencia(sugerencia)
    return None


# =============================================================
#  CU-10 / CU-11  Seguimiento por folio
# =============================================================
def consultar_folio(folio, correo):
    """Regresa la sugerencia si el usuario la puede ver, o None."""
    folio = folio.strip().upper()
    sugerencia = repositorio.buscar_sugerencia(folio)
    if sugerencia is None:
        return None
    # Una sugerencia oculta solo la ve su autor
    if sugerencia["oculta"] and repositorio.obtener_autor(folio) != correo:
        return None
    return preparar(sugerencia)


def sugerencias_del_estudiante(correo):
    lista = []
    for folio in repositorio.folios_de_autor(correo):
        sugerencia = repositorio.buscar_sugerencia(folio)
        if sugerencia:
            lista.append(preparar(sugerencia))
    lista.reverse()
    return lista


# =============================================================
#  CU-15  Notificar al estudiante
# =============================================================
def notificar_autor(folio, mensaje):
    correo = repositorio.obtener_autor(folio)
    if correo:
        repositorio.agregar_notificacion(correo, mensaje, reglas.ahora_texto())


# =============================================================
#  CU-12  Panel administrativo
# =============================================================
def sugerencias_para_admin(usuario, estado, prioridad, categoria):
    """Bandeja del administrador: solo las categorías de su área."""
    resultado = []
    for sugerencia in repositorio.listar_sugerencias():
        if not reglas.puede_atender(usuario, sugerencia["categoria"]):
            continue
        if sugerencia["archivada"]:
            continue
        if estado == "activas" or estado == "":
            if sugerencia["estado"] not in reglas.ESTADOS_ACTIVOS:
                continue
        elif estado != "todas" and sugerencia["estado"] != estado:
            continue
        if prioridad and sugerencia["prioridad"] != prioridad:
            continue
        if categoria and sugerencia["categoria"] != categoria:
            continue
        resultado.append(preparar(sugerencia))
    return ordenar(resultado)


def categorias_del_admin(usuario):
    if usuario["rol"] == "admin_general":
        return list(reglas.CATEGORIAS.keys())
    return usuario.get("categorias", [])


def nombre_area(usuario):
    if usuario.get("area"):
        return usuario["area"]
    return "Administración"


def registrar_cambio(sugerencia, estado_anterior, estado_nuevo, area, comentario):
    """CU-14: agrega una línea al historial (solo se agregan, nunca se borran)."""
    sugerencia["historial"].append({
        "fecha": reglas.ahora_texto(),
        "de": estado_anterior,
        "a": estado_nuevo,
        "area": area,
        "comentario": comentario,
    })


# =============================================================
#  CU-13  Cambiar estado (incluye CU-14, CU-15 y CU-16)
# =============================================================
def cambiar_estado(usuario, folio, estado_nuevo, comentario, respuesta):
    """Regresa una lista de errores (vacía si salió bien)."""
    sugerencia = repositorio.buscar_sugerencia(folio)
    if sugerencia is None:
        return ["La sugerencia no existe."]
    if not reglas.puede_atender(usuario, sugerencia["categoria"]):
        return ["Esta sugerencia no pertenece a tu área."]

    estado_anterior = sugerencia["estado"]
    if not reglas.cambio_valido(estado_anterior, estado_nuevo):
        return ["No se puede pasar de " + estado_anterior + " a " + estado_nuevo + "."]

    # CU-16: Solucionada y Rechazada exigen respuesta oficial
    respuesta = respuesta.strip()
    if reglas.necesita_respuesta(estado_nuevo) and len(respuesta) < 20:
        return ["Para marcarla como " + estado_nuevo + " escribe una respuesta oficial (mínimo 20 caracteres)."]

    sugerencia["estado"] = estado_nuevo
    if respuesta:
        sugerencia["respuesta"] = respuesta
    if reglas.necesita_respuesta(estado_nuevo):
        sugerencia["fecha_cierre"] = reglas.ahora_texto()

    registrar_cambio(sugerencia, estado_anterior, estado_nuevo, nombre_area(usuario), comentario.strip())
    actualizar_prioridad(sugerencia)
    repositorio.guardar_sugerencia(sugerencia)

    notificar_autor(folio, "Tu sugerencia " + folio + " pasó a «" + estado_nuevo + "».")
    return []


# =============================================================
#  CU-17  Ajustar prioridad o categoría
# =============================================================
def ajustar(usuario, folio, categoria, prioridad_manual, justificacion):
    sugerencia = repositorio.buscar_sugerencia(folio)
    if sugerencia is None or not reglas.puede_atender(usuario, sugerencia["categoria"]):
        return ["No puedes modificar esta sugerencia."]
    if len(justificacion.strip()) < 10:
        return ["Escribe una justificación de al menos 10 caracteres."]
    if categoria not in reglas.CATEGORIAS:
        return ["Categoría no válida."]

    cambios = []
    if categoria != sugerencia["categoria"]:
        cambios.append("categoría: " + sugerencia["categoria"] + " → " + categoria)
        sugerencia["categoria"] = categoria

    # "" significa "automática" (calculada por reglas)
    nueva_manual = None
    if prioridad_manual in ["Alta", "Media", "Baja"]:
        nueva_manual = prioridad_manual
    if nueva_manual != sugerencia["prioridad_manual"]:
        texto = "automática"
        if nueva_manual:
            texto = nueva_manual
        cambios.append("prioridad: " + texto)
        sugerencia["prioridad_manual"] = nueva_manual

    if not cambios:
        return ["No hubo cambios."]

    comentario = "Ajuste de " + ", ".join(cambios) + ". Motivo: " + justificacion.strip()
    registrar_cambio(sugerencia, sugerencia["estado"], sugerencia["estado"], nombre_area(usuario), comentario)
    actualizar_prioridad(sugerencia)
    repositorio.guardar_sugerencia(sugerencia)
    return []


# =============================================================
#  CU-18  Moderar: ocultar o fusionar duplicadas
# =============================================================
def ocultar(usuario, folio, motivo):
    sugerencia = repositorio.buscar_sugerencia(folio)
    if sugerencia is None or not reglas.puede_atender(usuario, sugerencia["categoria"]):
        return ["No puedes moderar esta sugerencia."]
    if not motivo.strip():
        return ["Elige un motivo."]

    sugerencia["oculta"] = True
    sugerencia["motivo_oculta"] = motivo.strip()
    registrar_cambio(sugerencia, sugerencia["estado"], sugerencia["estado"], nombre_area(usuario),
                     "Ocultada del tablero. Motivo: " + motivo.strip())
    repositorio.guardar_sugerencia(sugerencia)
    notificar_autor(folio, "Tu sugerencia " + folio + " fue ocultada del tablero. Motivo: " + motivo.strip())
    return []


def fusionar(usuario, folio, folio_principal):
    folio_principal = folio_principal.strip().upper()
    secundaria = repositorio.buscar_sugerencia(folio)
    principal = repositorio.buscar_sugerencia(folio_principal)

    if secundaria is None or principal is None:
        return ["Revisa el folio principal: no existe."]
    if folio == folio_principal:
        return ["No puedes fusionar una sugerencia consigo misma."]
    if not reglas.puede_atender(usuario, secundaria["categoria"]):
        return ["No puedes moderar esta sugerencia."]
    if secundaria["estado"] not in ["Recibida", "En revisión"]:
        return ["Solo se fusionan sugerencias en Recibida o En revisión."]
    if principal["estado"] not in reglas.ESTADOS_ACTIVOS:
        return ["La sugerencia principal debe estar activa."]

    # Pasamos los apoyos a la principal sin repetir estudiantes
    autor_principal = repositorio.obtener_autor(folio_principal)
    for correo in repositorio.correos_que_apoyan(folio):
        if correo != autor_principal and not repositorio.ya_apoyo(folio_principal, correo):
            repositorio.agregar_apoyo(folio_principal, correo)

    estado_anterior = secundaria["estado"]
    secundaria["estado"] = "Duplicada"
    secundaria["duplicada_de"] = folio_principal
    registrar_cambio(secundaria, estado_anterior, "Duplicada", nombre_area(usuario),
                     "Fusionada con " + folio_principal + ".")
    repositorio.guardar_sugerencia(secundaria)

    actualizar_prioridad(principal)
    repositorio.guardar_sugerencia(principal)

    notificar_autor(folio, "Tu sugerencia " + folio + " se unió a " + folio_principal +
                    ", que trata lo mismo. Tus apoyos se sumaron ahí.")
    return []


# =============================================================
#  CU-22 / CU-23  Tareas nocturnas (Cloud Scheduler)
# =============================================================
def tareas_nocturnas():
    """Recalcula todas las prioridades y archiva lo solucionado hace +30 días."""
    recalculadas = 0
    archivadas = 0
    for sugerencia in repositorio.listar_sugerencias():
        actualizar_prioridad(sugerencia)
        recalculadas = recalculadas + 1

        if sugerencia["estado"] == "Solucionada" and not sugerencia["archivada"] and sugerencia["fecha_cierre"]:
            if reglas.dias_desde(sugerencia["fecha_cierre"]) > reglas.DIAS_PARA_ARCHIVAR:
                sugerencia["archivada"] = True
                archivadas = archivadas + 1

        repositorio.guardar_sugerencia(sugerencia)
    return recalculadas, archivadas


# =============================================================
#  CU-19 / CU-20  Dashboard y reportes
# =============================================================
def estadisticas(usuario):
    categorias = categorias_del_admin(usuario)
    datos = {
        "total": 0,
        "por_estado": {},
        "por_categoria": {},
        "solucionadas": 0,
        "porcentaje_solucionadas": 0,
        "dias_promedio": 0,
        "top": [],
    }
    for estado in reglas.ESTADOS:
        datos["por_estado"][estado] = 0
    for categoria in categorias:
        datos["por_categoria"][categoria] = 0

    suma_dias = 0
    lista = []
    for sugerencia in repositorio.listar_sugerencias():
        if sugerencia["categoria"] not in categorias:
            continue
        datos["total"] = datos["total"] + 1
        datos["por_estado"][sugerencia["estado"]] = datos["por_estado"][sugerencia["estado"]] + 1
        datos["por_categoria"][sugerencia["categoria"]] = datos["por_categoria"][sugerencia["categoria"]] + 1

        # Tiempo de atención: de que se creó a que se solucionó
        if sugerencia["estado"] == "Solucionada" and sugerencia["fecha_cierre"]:
            datos["solucionadas"] = datos["solucionadas"] + 1
            inicio = reglas.texto_a_fecha(sugerencia["fecha_creacion"])
            fin = reglas.texto_a_fecha(sugerencia["fecha_cierre"])
            suma_dias = suma_dias + (fin - inicio).days

        lista.append(preparar(sugerencia))

    if datos["total"] > 0:
        datos["porcentaje_solucionadas"] = round(100 * datos["solucionadas"] / datos["total"])
    if datos["solucionadas"] > 0:
        datos["dias_promedio"] = round(suma_dias / datos["solucionadas"], 1)

    # Top 5 por apoyos
    datos["top"] = sorted(lista, key=contar_para_top, reverse=True)[:5]

    # Valor máximo para dibujar las barras proporcionales
    datos["max_categoria"] = 1
    for categoria in datos["por_categoria"]:
        if datos["por_categoria"][categoria] > datos["max_categoria"]:
            datos["max_categoria"] = datos["por_categoria"][categoria]
    return datos


def contar_para_top(sugerencia):
    return sugerencia["apoyos"]


def reporte_csv(usuario):
    """CU-20: texto CSV. No incluye quién escribió cada sugerencia."""
    categorias = categorias_del_admin(usuario)
    salida = io.StringIO()
    escritor = csv.writer(salida)
    escritor.writerow(["Folio", "Título", "Categoría", "Estado", "Prioridad", "Puntaje",
                       "Apoyos", "Fecha de creación", "Fecha de cierre"])
    for sugerencia in repositorio.listar_sugerencias():
        if sugerencia["categoria"] in categorias:
            escritor.writerow([
                sugerencia["folio"], sugerencia["titulo"], sugerencia["categoria"],
                sugerencia["estado"], sugerencia["prioridad"], sugerencia["puntaje"],
                repositorio.contar_apoyos(sugerencia["folio"]),
                sugerencia["fecha_creacion"], sugerencia["fecha_cierre"],
            ])
    return salida.getvalue()


# =============================================================
#  CU-21  Gestionar administradores
# =============================================================
def contar_admins_generales():
    total = 0
    for usuario in repositorio.listar_usuarios():
        if usuario["rol"] == "admin_general":
            total = total + 1
    return total


def guardar_administrador(quien, correo, rol, area, categorias):
    if quien["rol"] != "admin_general":
        return ["Solo el administrador general puede hacer esto."]

    correo = correo.strip().lower()
    if not reglas.es_correo_itam(correo):
        return ["El correo debe ser @itam.mx."]
    if rol not in ["estudiante", "admin", "admin_general"]:
        return ["Rol no válido."]
    if rol == "admin" and not categorias:
        return ["Elige al menos una categoría para el administrador."]

    usuario = repositorio.buscar_usuario(correo)
    if usuario is None:
        usuario = {"correo": correo, "nombre": correo.split("@")[0], "rol": "estudiante",
                   "area": "", "categorias": []}

    # No se puede quitar el rol al único administrador general
    if usuario["rol"] == "admin_general" and rol != "admin_general" and contar_admins_generales() == 1:
        return ["Debe quedar al menos un administrador general."]

    usuario["rol"] = rol
    usuario["area"] = area.strip()
    usuario["categorias"] = categorias
    if rol == "estudiante":
        usuario["area"] = ""
        usuario["categorias"] = []
    repositorio.guardar_usuario(usuario)
    return []


def listar_administradores():
    lista = []
    for usuario in repositorio.listar_usuarios():
        if usuario["rol"] != "estudiante":
            lista.append(usuario)
    return lista


# =============================================================
#  Funciones pequeñas que usa la capa de presentación
#  (así la presentación nunca habla directo con el repositorio)
# =============================================================
def obtener_usuario(correo):
    if not correo:
        return None
    return repositorio.buscar_usuario(correo)


def avisos_de(correo):
    return repositorio.notificaciones_de(correo)


def avisos_sin_leer(correo):
    return repositorio.contar_no_leidas(correo)


def marcar_avisos_leidos(correo):
    repositorio.marcar_leidas(correo)


def es_autor(folio, correo):
    return repositorio.obtener_autor(folio) == correo


def ya_apoyo(folio, correo):
    return repositorio.ya_apoyo(folio, correo)


def reiniciar_demo():
    repositorio.reiniciar_datos()
    tareas_nocturnas()


def obtener_sugerencia_admin(folio):
    """El administrador sí puede ver sugerencias ocultas (para moderarlas)."""
    sugerencia = repositorio.buscar_sugerencia(folio)
    if sugerencia is None:
        return None
    return preparar(sugerencia)
