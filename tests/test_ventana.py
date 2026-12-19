import os
import sys
import tempfile
import unittest
from pathlib import Path

# Sin pantalla y con las preferencias en una carpeta temporal, para no tocar las reales
CONFIG = tempfile.TemporaryDirectory()
os.environ["XDG_CONFIG_HOME"] = CONFIG.name
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--disable-gpu"

import comun  # noqa: E402,F401  (añade src a la ruta)
from visormd.qt import QApplication  # noqa: E402
from visormd.ventana import Ventana  # noqa: E402

app = QApplication.instance() or QApplication(sys.argv[:1])  # el motor web exige el nombre
TEXTO = "# Título\r\n\r\nTexto\r\n"


class Pruebas(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.doc = Path(self.carpeta.name, "doc.md")
        self.doc.write_bytes(TEXTO.encode())
        self.ventanas = []

    def tearDown(self):
        for v in self.ventanas:
            v.editor.document().setModified(False)  # evita el diálogo de cambios sin guardar
            v.close()
        self.carpeta.cleanup()

    def nueva(self):
        v = Ventana()
        v.show()
        v.abrir(self.doc)
        self.ventanas.append(v)
        return v

    def test_guardar_respeta_los_saltos_de_linea(self):
        v = self.nueva()
        v.editor.appendPlainText("fin")
        self.assertTrue(v.guardar())
        self.assertEqual(self.doc.read_bytes(), (TEXTO + "\r\nfin").encode())

    def test_copiar_y_pegar(self):
        v = self.nueva()
        v.copiar_todo()
        self.assertEqual(app.clipboard().text(), TEXTO.replace("\r\n", "\n"))
        app.clipboard().setText("PEGADO")
        v.pegar()
        self.assertTrue(v.modo.isChecked())
        self.assertTrue(v.editor.toPlainText().endswith("PEGADO"))

    def test_recuerda_arbol_y_modo(self):
        for oculto, codigo in ((True, True), (False, False)):
            v = self.nueva()
            v.indice.setVisible(not oculto)
            v.poner_modo(codigo)
            v.close()
            v = self.nueva()
            self.assertEqual((v.indice.isHidden(), v.modo.isChecked()), (oculto, codigo))
            v.close()

    def test_recuerda_el_ancho_del_arbol(self):
        v = self.nueva()
        self.assertEqual(v.division.sizes()[0], 220)
        v.division.setSizes([280, 800])
        v.division.splitterMoved.emit(280, 1)  # como al arrastrar
        v.indice.setVisible(False)  # oculto al cerrar: el ancho no se pierde
        v.close()
        v = self.nueva()
        v.indice.setVisible(True)
        app.processEvents()
        self.assertEqual(v.division.sizes()[0], 280)

    def test_alterna_y_recuerda_el_tema(self):
        v = self.nueva()
        sistema = v.tema_sistema()
        v.boton_tema.click()
        self.assertEqual(v.oscuro, not sistema)
        v.close()
        v = self.nueva()
        self.assertEqual(v.oscuro, not sistema)  # se recuerda
        v.boton_tema.click()  # de vuelta al del sistema: se deja de guardar
        self.assertEqual(v.oscuro, sistema)
        self.assertFalse(v.preferencias.contains("tema"))


if __name__ == "__main__":
    unittest.main()
