"""Compara la conversión de unos documentos de muestra con la salida aprobada.

Tras un cambio buscado, la salida se regenera con VISORMD_ACTUALIZAR=1 y se revisa su diferencia.
"""

import os
import re
import unittest
from pathlib import Path

import comun  # noqa: F401  (añade src a la ruta)
from visormd.conversor import convertir, lineas_titulos

CARPETA = Path(__file__).parent / "referencia"


def salida(texto):
    """El cuerpo del documento, sin los iconos, y la línea de cada título."""
    cuerpo = convertir(texto)[0].split("<body>", 1)[1].split("</body>", 1)[0]
    cuerpo = re.sub(r"<svg.*?</svg>", "", cuerpo, flags=re.S)
    return f"{cuerpo}\n<!-- títulos en las líneas {[n + 1 for n in lineas_titulos(texto)]} -->\n"


class Referencia(unittest.TestCase):
    def test_los_documentos_de_muestra_se_convierten_como_antes(self):
        for documento in sorted(CARPETA.glob("*.md")):
            with self.subTest(documento.name):
                obtenido = salida(documento.read_text(encoding="utf-8"))
                aprobado = documento.with_suffix(".html")
                if os.environ.get("VISORMD_ACTUALIZAR"):
                    aprobado.write_text(obtenido, encoding="utf-8")
                self.assertEqual(obtenido, aprobado.read_text(encoding="utf-8"))
