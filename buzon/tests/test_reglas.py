# =============================================================
#  Pruebas unitarias de las reglas de negocio.
#  La prueba P02 del README está aquí tal cual (misma tabla).
#  Para correrlas:   python -m unittest discover tests
# =============================================================

import unittest

from negocio import reglas


class PruebaP02Prioridad(unittest.TestCase):
    """P02. Cálculo y clasificación de prioridad (README, sección 4)."""

    def revisar(self, categoria, apoyos, dias, puntos_esperados, nivel_esperado):
        puntos = reglas.calcular_puntaje(apoyos, categoria, dias)
        self.assertEqual(puntos, puntos_esperados)
        self.assertEqual(reglas.nivel_de_prioridad(puntos), nivel_esperado)

    def test_limite_baja_media(self):
        self.revisar("Cafetería", 4, 4, 24, "Baja")
        self.revisar("Cafetería", 4, 5, 25, "Media")

    def test_limite_media_alta(self):
        self.revisar("Seguridad", 3, 10, 44, "Media")
        self.revisar("Seguridad", 3, 11, 45, "Alta")

    def test_tope_de_20_dias(self):
        self.revisar("Cafetería", 4, 20, 40, "Media")
        self.revisar("Cafetería", 4, 21, 40, "Media")


class PruebaCorreoInstitucional(unittest.TestCase):
    """Parte unitaria de P01: solo cuentas @itam.mx."""

    def test_correos(self):
        self.assertTrue(reglas.es_correo_itam("ana.ceballos@itam.mx"))
        self.assertTrue(reglas.es_correo_itam("  Pablo@ITAM.MX "))
        self.assertFalse(reglas.es_correo_itam("alguien@gmail.com"))
        self.assertFalse(reglas.es_correo_itam("@itam.mx"))
        self.assertFalse(reglas.es_correo_itam("truco@itam.mx.com"))


class PruebaEstados(unittest.TestCase):
    """Reglas de cambio de estado usadas en P03."""

    def test_cambios_validos(self):
        self.assertTrue(reglas.cambio_valido("Recibida", "En revisión"))
        self.assertTrue(reglas.cambio_valido("En proceso", "Solucionada"))

    def test_cambios_invalidos(self):
        self.assertFalse(reglas.cambio_valido("Recibida", "Solucionada"))
        self.assertFalse(reglas.cambio_valido("Solucionada", "Recibida"))

    def test_respuesta_obligatoria(self):
        self.assertTrue(reglas.necesita_respuesta("Solucionada"))
        self.assertTrue(reglas.necesita_respuesta("Rechazada"))
        self.assertFalse(reglas.necesita_respuesta("En proceso"))


class PruebaFolioYSimilitud(unittest.TestCase):

    def test_formato_folio(self):
        self.assertEqual(reglas.armar_folio(2026, 123), "BZ-2026-000123")

    def test_similitud(self):
        alta = reglas.similitud("WiFi inestable en la biblioteca", "El wifi de la biblioteca es inestable")
        baja = reglas.similitud("WiFi inestable en la biblioteca", "Opciones vegetarianas en la cafetería")
        self.assertGreaterEqual(alta, 0.5)
        self.assertLess(baja, 0.5)


if __name__ == "__main__":
    unittest.main()
