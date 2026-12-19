import unittest

import comun  # noqa: F401  (añade src a la ruta)
from visormd.conversor import convertir, lineas_con_salto


class Conversor(unittest.TestCase):
    def test_tabla_en_su_caja(self):
        documento, _, _ = convertir("| a | b |\n| - | - |\n| 1 | 2 |\n")
        self.assertIn('<div class="tabla"><table>', documento)

    def test_bloques_de_codigo_para_copiar(self):
        _, _, bloques = convertir('```\necho "a < b && c"\n```\n\n    otro\n')
        self.assertEqual(bloques, ['echo "a < b && c"', "otro"])

    def test_indice(self):
        _, titulos, _ = convertir("# Uno\n\n## Dos\n")
        self.assertEqual(titulos[0]["children"][0]["name"], "Dos")

    def test_el_documento_no_puede_ejecutar_codigo(self):
        documento, _, _ = convertir("<script>alert(1)</script>")
        self.assertIn("default-src 'none'", documento)


class Saltos(unittest.TestCase):
    def test_solo_marca_los_dos_espacios_que_cortan_la_linea(self):
        texto = "uno  \ndos\ntres  \n\n```\nx  \ny\n```\n\n    codigo  \n    mas\n# T  \nfin  "
        self.assertEqual(lineas_con_salto(texto), {0})


if __name__ == "__main__":
    unittest.main()
