# =============================================================
#  CAPA DE NEGOCIO - Reglas del buzón
#  Aquí viven las reglas que están en el README:
#  prioridad, estados, folios, correo @itam.mx y similitud.
#  Estas funciones NO tocan la base de datos, por eso se pueden
#  probar solas (ver tests/test_reglas.py).
# =============================================================

from datetime import datetime


# ---------- Categorías y su peso para la prioridad ----------
# Mientras más importante es la categoría, más puntos suma.
CATEGORIAS = {
    "Seguridad": 25,
    "Infraestructura": 15,
    "Tecnología": 12,
    "Servicios escolares": 12,
    "Académico": 10,
    "Cafetería": 8,
    "Vida estudiantil": 5,
    "Otro": 3,
}

# ---------- Zonas del campus para la ubicación del problema ----------
ZONAS = [
    "Biblioteca",
    "Salones",
    "Laboratorios y centro de cómputo",
    "Áreas de estudio",
    "Cafetería",
    "Baños",
    "Estacionamiento",
    "Gimnasio y áreas deportivas",
    "Áreas verdes y patios",
    "Oficinas y Servicios Escolares",
    "Entradas y accesos",
    "En línea (sistemas, Canvas, correo)",
    "Otro lugar",
]

# ---------- Estados de una sugerencia ----------
ESTADOS = ["Recibida", "En revisión", "En proceso", "Solucionada", "Rechazada", "Duplicada"]

# Estados en los que la sugerencia todavía se está atendiendo
ESTADOS_ACTIVOS = ["Recibida", "En revisión", "En proceso"]

# A qué estados se puede pasar desde cada estado.
# "Duplicada" no aparece aquí porque solo se llega fusionando (CU-18).
TRANSICIONES = {
    "Recibida": ["En revisión", "Rechazada"],
    "En revisión": ["En proceso", "Rechazada"],
    "En proceso": ["Solucionada", "Rechazada"],
    "Solucionada": [],
    "Rechazada": [],
    "Duplicada": [],
}

# Estados que exigen una respuesta oficial (CU-16)
ESTADOS_CON_RESPUESTA = ["Solucionada", "Rechazada"]

# ---------- Otros límites ----------
LIMITE_SUGERENCIAS_POR_DIA = 3     # anti-spam (CU-03)
DIAS_MAXIMOS_QUE_SUMAN = 20        # la antigüedad deja de sumar después de 20 días
DIAS_PARA_ARCHIVAR = 30            # CU-23
DOMINIO_ITAM = "@itam.mx"
FORMATO_FECHA = "%Y-%m-%d %H:%M"


# =============================================================
#  Prioridad (regla principal del README)
#  puntos = 3 x apoyos + peso de la categoría + días abierta (máx. 20)
# =============================================================
def calcular_puntaje(apoyos, categoria, dias_abierta):
    """Regresa los puntos de una sugerencia."""
    peso = CATEGORIAS.get(categoria, 0)

    # La antigüedad solo suma hasta 20 días
    dias_que_suman = dias_abierta
    if dias_que_suman > DIAS_MAXIMOS_QUE_SUMAN:
        dias_que_suman = DIAS_MAXIMOS_QUE_SUMAN
    if dias_que_suman < 0:
        dias_que_suman = 0

    return 3 * apoyos + peso + dias_que_suman


def nivel_de_prioridad(puntaje):
    """Convierte los puntos en Alta, Media o Baja."""
    if puntaje >= 45:
        return "Alta"
    if puntaje >= 25:
        return "Media"
    return "Baja"


# =============================================================
#  Fechas
# =============================================================
def ahora_texto():
    """Fecha y hora actual como texto, por ejemplo '2026-12-14 18:30'."""
    return datetime.now().strftime(FORMATO_FECHA)


def texto_a_fecha(texto):
    return datetime.strptime(texto, FORMATO_FECHA)


def dias_desde(fecha_texto):
    """Cuántos días completos han pasado desde una fecha guardada como texto."""
    diferencia = datetime.now() - texto_a_fecha(fecha_texto)
    return diferencia.days


# =============================================================
#  Correo institucional (CU-01 y CU-02)
# =============================================================
def es_correo_itam(correo):
    """True solo si el correo termina en @itam.mx."""
    correo = correo.strip().lower()
    if not correo.endswith(DOMINIO_ITAM):
        return False
    # Debe tener algo antes del @
    if len(correo) <= len(DOMINIO_ITAM):
        return False
    return True


# =============================================================
#  Folio (CU-04)  ->  BZ-2026-000123
# =============================================================
def armar_folio(anio, numero):
    numero_con_ceros = str(numero).zfill(6)
    return "BZ-" + str(anio) + "-" + numero_con_ceros


# =============================================================
#  Estados (CU-13)
# =============================================================
def estados_siguientes(estado_actual):
    """Lista de estados a los que se puede pasar desde el estado actual."""
    return TRANSICIONES.get(estado_actual, [])


def cambio_valido(estado_actual, estado_nuevo):
    return estado_nuevo in estados_siguientes(estado_actual)


def necesita_respuesta(estado_nuevo):
    return estado_nuevo in ESTADOS_CON_RESPUESTA


# =============================================================
#  Validación del formulario (CU-03)
# =============================================================
def validar_sugerencia(titulo, descripcion, categoria):
    """Regresa una lista de errores. Si la lista está vacía, todo está bien."""
    errores = []
    titulo = titulo.strip()
    descripcion = descripcion.strip()

    if len(titulo) < 10 or len(titulo) > 100:
        errores.append("El título debe tener entre 10 y 100 caracteres.")
    if len(descripcion) < 20 or len(descripcion) > 1000:
        errores.append("La descripción debe tener entre 20 y 1000 caracteres.")
    if categoria not in CATEGORIAS:
        errores.append("Elige una categoría válida.")
    return errores


def validar_ubicacion(zona, lugar_exacto):
    """La zona es obligatoria; el lugar exacto es opcional (máx. 100 caracteres)."""
    errores = []
    if zona not in ZONAS:
        errores.append("Indica dónde está el problema.")
    if len(lugar_exacto.strip()) > 100:
        errores.append("El lugar exacto debe tener máximo 100 caracteres.")
    return errores


def armar_ubicacion(zona, lugar_exacto):
    """Junta la zona y el lugar exacto: 'Biblioteca · 2.º piso'."""
    lugar_exacto = lugar_exacto.strip()
    if lugar_exacto:
        return zona + " · " + lugar_exacto
    return zona


# =============================================================
#  Sugerencias similares (CU-05)
#  Comparamos las palabras importantes de los títulos.
# =============================================================
PALABRAS_VACIAS = [
    "el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del", "al",
    "en", "y", "o", "que", "para", "por", "con", "sin", "a", "se", "su", "sus",
    "es", "mas", "muy", "no", "hay", "ya", "lo", "le", "les", "me", "mi",
]

ACENTOS = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u", "ñ": "n"}


def quitar_acentos(texto):
    resultado = ""
    for letra in texto:
        if letra in ACENTOS:
            resultado = resultado + ACENTOS[letra]
        else:
            resultado = resultado + letra
    return resultado


def palabras_clave(texto):
    """Minúsculas, sin acentos, sin signos y sin palabras vacías."""
    texto = quitar_acentos(texto.lower())

    # Cambiamos cualquier signo por un espacio
    limpio = ""
    for letra in texto:
        if letra.isalnum():
            limpio = limpio + letra
        else:
            limpio = limpio + " "

    palabras = []
    for palabra in limpio.split():
        if palabra not in PALABRAS_VACIAS and len(palabra) > 2:
            if palabra not in palabras:
                palabras.append(palabra)
    return palabras


def similitud(titulo_a, titulo_b):
    """Similitud de Jaccard: palabras en común / palabras totales (de 0 a 1)."""
    palabras_a = palabras_clave(titulo_a)
    palabras_b = palabras_clave(titulo_b)

    en_comun = 0
    for palabra in palabras_a:
        if palabra in palabras_b:
            en_comun = en_comun + 1

    total = len(palabras_a) + len(palabras_b) - en_comun
    if total == 0:
        return 0
    return en_comun / total


# =============================================================
#  Permisos de administradores
# =============================================================
def puede_atender(usuario, categoria):
    """Un administrador solo atiende las categorías de su área."""
    if usuario is None:
        return False
    if usuario["rol"] == "admin_general":
        return True
    if usuario["rol"] == "admin":
        return categoria in usuario.get("categorias", [])
    return False
