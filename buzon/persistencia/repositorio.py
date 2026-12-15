# =============================================================
#  CAPA DE PERSISTENCIA - Repositorios
#  Es la única parte del programa que lee y escribe datos.
#
#  Para la demo guardamos todo en un archivo "datos.json" que imita
#  las colecciones de Cloud Firestore:
#     usuarios, sugerencias, apoyos, autores_privados,
#     notificaciones y contadores.
#
#  En producción solo se cambiaría este archivo para usar Firestore
#  (librería firebase-admin). La capa de negocio no se entera.
# =============================================================

import json
import os

from persistencia.datos_iniciales import crear_datos_iniciales

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_DATOS = os.path.join(CARPETA, "datos.json")


# ---------------- Funciones base ----------------
def cargar_datos():
    """Lee el archivo de datos. Si no existe, lo crea con datos de ejemplo."""
    if not os.path.exists(ARCHIVO_DATOS):
        guardar_datos(crear_datos_iniciales())

    archivo = open(ARCHIVO_DATOS, "r", encoding="utf-8")
    datos = json.load(archivo)
    archivo.close()
    return datos


def guardar_datos(datos):
    archivo = open(ARCHIVO_DATOS, "w", encoding="utf-8")
    json.dump(datos, archivo, ensure_ascii=False, indent=2)
    archivo.close()


def reiniciar_datos():
    """Borra todo y vuelve a cargar los datos de ejemplo."""
    guardar_datos(crear_datos_iniciales())


# =============================================================
#  Repositorio de usuario
# =============================================================
def buscar_usuario(correo):
    datos = cargar_datos()
    return datos["usuarios"].get(correo)


def guardar_usuario(usuario):
    datos = cargar_datos()
    datos["usuarios"][usuario["correo"]] = usuario
    guardar_datos(datos)


def listar_usuarios():
    datos = cargar_datos()
    lista = []
    for correo in datos["usuarios"]:
        lista.append(datos["usuarios"][correo])
    return lista


# =============================================================
#  Repositorio de sugerencias
# =============================================================
def listar_sugerencias():
    datos = cargar_datos()
    return datos["sugerencias"]


def buscar_sugerencia(folio):
    for sugerencia in listar_sugerencias():
        if sugerencia["folio"] == folio:
            return sugerencia
    return None


def guardar_sugerencia(sugerencia):
    """Si ya existe (mismo folio) la reemplaza; si no, la agrega."""
    datos = cargar_datos()
    encontrada = False
    for posicion in range(len(datos["sugerencias"])):
        if datos["sugerencias"][posicion]["folio"] == sugerencia["folio"]:
            datos["sugerencias"][posicion] = sugerencia
            encontrada = True
    if not encontrada:
        datos["sugerencias"].append(sugerencia)
    guardar_datos(datos)


def siguiente_numero_de_folio(anio):
    """Contador por año (en Firestore sería una transacción sobre 'contadores')."""
    datos = cargar_datos()
    clave = str(anio)
    numero = datos["contadores"].get(clave, 0) + 1
    datos["contadores"][clave] = numero
    guardar_datos(datos)
    return numero


# =============================================================
#  Autores privados (para el anonimato)
#  Solo la capa de negocio los usa: nunca se muestran en pantalla.
# =============================================================
def guardar_autor(folio, correo):
    datos = cargar_datos()
    datos["autores_privados"][folio] = correo
    guardar_datos(datos)


def obtener_autor(folio):
    datos = cargar_datos()
    return datos["autores_privados"].get(folio)


def folios_de_autor(correo):
    datos = cargar_datos()
    folios = []
    for folio in datos["autores_privados"]:
        if datos["autores_privados"][folio] == correo:
            folios.append(folio)
    return folios


# =============================================================
#  Apoyos (CU-09): una fila por estudiante y sugerencia
# =============================================================
def ya_apoyo(folio, correo):
    datos = cargar_datos()
    for apoyo in datos["apoyos"]:
        if apoyo["folio"] == folio and apoyo["correo"] == correo:
            return True
    return False


def agregar_apoyo(folio, correo):
    datos = cargar_datos()
    datos["apoyos"].append({"folio": folio, "correo": correo})
    guardar_datos(datos)


def correos_que_apoyan(folio):
    datos = cargar_datos()
    correos = []
    for apoyo in datos["apoyos"]:
        if apoyo["folio"] == folio:
            correos.append(apoyo["correo"])
    return correos


def contar_apoyos(folio):
    return len(correos_que_apoyan(folio))


# =============================================================
#  Notificaciones (CU-15)
# =============================================================
def agregar_notificacion(correo, mensaje, fecha):
    datos = cargar_datos()
    datos["notificaciones"].append(
        {"correo": correo, "mensaje": mensaje, "fecha": fecha, "leida": False}
    )
    guardar_datos(datos)


def notificaciones_de(correo):
    datos = cargar_datos()
    lista = []
    for aviso in datos["notificaciones"]:
        if aviso["correo"] == correo:
            lista.append(aviso)
    lista.reverse()  # las más nuevas primero
    return lista


def contar_no_leidas(correo):
    total = 0
    for aviso in notificaciones_de(correo):
        if not aviso["leida"]:
            total = total + 1
    return total


def marcar_leidas(correo):
    datos = cargar_datos()
    for aviso in datos["notificaciones"]:
        if aviso["correo"] == correo:
            aviso["leida"] = True
    guardar_datos(datos)
