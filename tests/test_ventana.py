import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

# Sin pantalla y con las preferencias en una carpeta temporal, para no tocar las reales
CONFIG = tempfile.TemporaryDirectory()
os.environ["XDG_CONFIG_HOME"] = CONFIG.name
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--disable-gpu"

import comun  # noqa: E402,F401  (añade src a la ruta)
from visormd import __version__  # noqa: E402
from visormd.revision import revision  # noqa: E402
from visormd.qt import QApplication, QEvent, QKeyEvent, QLabel, QMessageBox, Qt, QTextCharFormat, QTextCursor, QUrl, QWebEnginePage  # noqa: E402
from visormd.indice import ROL_AVISO, ROL_SALTO  # noqa: E402
from visormd.tema import colores  # noqa: E402
from visormd.ventana import Ventana  # noqa: E402
from visormd.documentos import AYUDA  # noqa: E402

app = QApplication.instance() or QApplication(sys.argv[:1])  # el motor web exige el nombre
TEXTO = "# Título\r\n\r\nTexto\r\n"


def esperar(segundos):
    fin = time.monotonic() + segundos
    while time.monotonic() < fin:
        app.processEvents()
        time.sleep(0.01)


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
            v.preferencias.remove("geometria")  # cada prueba empieza con el tamaño de serie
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
        v.poner_modo(True)
        botones = [v.botones[n] for n in ("pegar", "seleccionar")]
        self.assertTrue(all(b.isVisible() for b in botones))
        v.botones["seleccionar"].click()
        v.botones["pegar"].click()
        self.assertEqual(v.editor.toPlainText(), "PEGADO")
        v.poner_modo(False)
        app.processEvents()
        self.assertFalse(any(b.isVisible() for b in botones))  # en la vista solo se copia
        self.assertTrue(v.boton_copiar.isVisible())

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
        v.accion_tema.trigger()
        self.assertEqual(v.oscuro, not sistema)
        v.close()
        v = self.nueva()
        self.assertEqual(v.oscuro, not sistema)  # se recuerda
        v.accion_tema.trigger()  # de vuelta al del sistema: se deja de guardar
        self.assertEqual(v.oscuro, sistema)
        self.assertFalse(v.preferencias.contains("tema"))

    def test_el_documento_no_puede_salir_a_otra_pagina(self):
        v = self.nueva()
        pagina, tipos = v.vista.page(), type(v.vista.page()).NavigationType
        permite = lambda url, tipo: pagina.acceptNavigationRequest(QUrl(url), tipo, True)
        self.assertTrue(permite("data:text/html,x", tipos.NavigationTypeTyped))  # el documento
        for tipo in (tipos.NavigationTypeRedirect, tipos.NavigationTypeFormSubmitted,
                     tipos.NavigationTypeOther, tipos.NavigationTypeTyped):
            self.assertFalse(permite("file:///tmp/otra.html", tipo))

    def test_carga_las_imagenes_del_disco(self):
        Path(self.carpeta.name, "punto.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="7" height="7"/>')
        self.doc.write_text("![punto](punto.svg)\n", encoding="utf-8")
        v = self.nueva()
        anchos, limite = [], time.monotonic() + 8
        while anchos[-1:] != [7] and time.monotonic() < limite:
            v.vista.page().runJavaScript("document.images[0]?.naturalWidth ?? 0", 0, anchos.append)
            app.processEvents()
            time.sleep(0.05)
        self.assertEqual(anchos[-1:], [7])


    def test_el_indice_en_codigo_mueve_el_cursor_sin_salir_del_editor(self):
        texto = "# Uno\n\n```\n# no es título\n```\n\nDos\n---\n\ntexto\n\n## Tres\n"
        self.doc.write_text(texto, encoding="utf-8")
        v = self.nueva()
        v.poner_modo(True)
        for ancla, linea in (("dos", 6), ("tres", 11), ("uno", 0)):
            v.ir_a(ancla)
            self.assertEqual(v.editor.textCursor().blockNumber(), linea, ancla)
            self.assertTrue(v.modo.isChecked())
            self.assertIs(v.paginas.currentWidget(), v.editor)

    def test_el_menu_de_la_vista_ofrece_la_direccion_solo_sobre_un_enlace(self):
        v = self.nueva()
        textos = lambda url: [a.text() for a in v.menu_vista(url).actions()]
        base = ["Copiar", "Seleccionar todo"]
        self.assertEqual(textos(QUrl()), base)
        self.assertEqual(textos(QUrl("copiar:0")), base)
        menu = v.menu_vista(QUrl("https://example.com/a"))
        menu.actions()[2].trigger()
        self.assertEqual(app.clipboard().text(), "https://example.com/a")

    def test_el_boton_de_guardar_avisa_de_los_cambios_pendientes(self):
        v = self.nueva()
        boton = v.botones["guardar"]
        self.assertNotIn("sin guardar", boton.toolTip())
        v.editor.insertPlainText("más ")
        self.assertIn("sin guardar", boton.toolTip())
        v.guardar()
        self.assertNotIn("sin guardar", boton.toolTip())

    def test_sin_documento_o_vacio_abre_en_codigo_sin_cambiar_lo_recordado(self):
        v = Ventana()
        self.ventanas.append(v)
        self.assertIs(v.paginas.currentWidget(), v.editor)
        v.abrir(self.doc)
        self.assertIs(v.paginas.currentWidget(), v.vista)
        vacio = Path(self.carpeta.name, "vacio.md")
        vacio.write_bytes(b"")
        v.abrir(vacio)
        self.assertIs(v.paginas.currentWidget(), v.editor)
        v.abrir(self.doc)
        self.assertIs(v.paginas.currentWidget(), v.vista)

    def test_un_documento_vacio_se_abre_sin_indice_y_lo_recupera_el_siguiente(self):
        v = self.nueva()
        v.indice.setVisible(True)
        vacio = Path(self.carpeta.name, "vacio.md")
        vacio.write_bytes(b"")
        v.abrir(vacio)
        self.assertTrue(v.indice.isHidden())
        v.abrir(self.doc)
        self.assertFalse(v.indice.isHidden())
        v.abrir(vacio)
        v.close()  # cerrado con un documento vacío: el índice sigue siendo lo recordado
        v.preferencias.remove("geometria")  # la pantalla de pruebas es menor que la ventana
        v = Ventana()  # sin documento, como al iniciar sin archivo
        v.show()
        self.assertTrue(v.indice.isHidden())
        v.abrir(self.doc)
        app.processEvents()
        self.assertFalse(v.indice.isHidden())
        self.assertGreater(v.division.sizes()[0], 100)
        v.close()
        v = self.nueva()
        v.abrir(vacio)
        v.botones["indice"].trigger()  # lo muestra el usuario, aun en un documento vacío
        self.assertFalse(v.indice.isHidden())
        v.botones["indice"].trigger()
        v.abrir(self.doc)  # oculto por el usuario: sigue oculto
        self.assertTrue(v.indice.isHidden())

    def seguir_enlace(self, v, destino):
        """Como un clic en un enlace de la vista."""
        v.vista.page().acceptNavigationRequest(
            QUrl.fromLocalFile(str(destino)), QWebEnginePage.NavigationType.NavigationTypeLinkClicked, True)
        esperar(1.0)

    def test_atras_y_adelante_entre_documentos_enlazados(self):
        origen, destino = Path(self.carpeta.name, "origen.md"), Path(self.carpeta.name, "destino.md")
        origen.write_text("# Origen\n\n" + "párrafo\n\n" * 200, encoding="utf-8")
        destino.write_text("# Destino\n", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(False)
        v.abrir(origen)
        esperar(1.0)
        atras, adelante = v.botones["atras"], v.botones["adelante"]
        grupo = v.acciones_recorrido[1]
        self.assertFalse(grupo.isVisible())  # sin recorrido no hay botones
        v.vista.page().runJavaScript("window.scrollTo(0, 600)")
        esperar(0.5)
        altura = v.altura_lectura()
        self.assertGreater(altura, 0)
        self.seguir_enlace(v, destino)
        self.assertEqual(v.ruta, destino.resolve())
        self.assertEqual((grupo.isVisible(), atras.isEnabled(), adelante.isEnabled()), (True, True, False))
        v.poner_modo(True)  # en código no hay navegación
        self.assertEqual((grupo.isVisible(), atras.isEnabled()), (False, False))
        v.poner_modo(False)
        atras.trigger()
        esperar(1.0)
        self.assertEqual(v.ruta, origen.resolve())
        self.assertAlmostEqual(v.altura_lectura(), altura, delta=2)  # donde se había dejado
        self.assertEqual((atras.isEnabled(), adelante.isEnabled()), (False, True))
        adelante.trigger()
        self.assertEqual(v.ruta, destino.resolve())
        v.abrir(self.doc)  # abrir otro archivo empieza de nuevo
        self.assertFalse(grupo.isVisible())
        self.assertEqual((v.anteriores, v.siguientes), ([], []))

    def test_un_enlace_a_un_documento_visitado_recupera_su_posicion(self):
        uno, dos = Path(self.carpeta.name, "uno.md"), Path(self.carpeta.name, "dos.md")
        uno.write_text("# Uno\n\n" + "párrafo\n\n" * 200 + "[a dos](dos.md)\n", encoding="utf-8")
        dos.write_text("# Dos\n\n[a uno](uno.md)\n", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(False)
        v.abrir(uno)
        esperar(1.0)
        v.vista.page().runJavaScript("window.scrollTo(0, 600)")
        esperar(0.5)
        altura = v.altura_lectura()
        self.assertGreater(altura, 0)
        for _ in range(2):  # con un clic de verdad, y de vuelta por un enlace, no con «Atrás»
            v.vista.page().runJavaScript("document.links[document.links.length - 1].click()")
            esperar(1.5)
        self.assertAlmostEqual(v.altura_lectura(), altura, delta=2)
        v.abrir(self.doc)  # recorrido nuevo: se empieza por el principio
        self.seguir_enlace(v, uno)
        self.assertEqual(v.altura_lectura(), 0)

    def test_los_enlaces_pulsados_cambian_de_color_y_muestran_su_destino(self):
        Path(self.carpeta.name, "otro.md").write_text("# Otro\n", encoding="utf-8")
        self.doc.write_text("# Uno\n\n[bien](otro.md) [falta](no.md) [apartado](#nada) [título](#uno) "
                            "[web](https://example.org/a) [sin pulsar](mas.md)\n", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(False)
        esperar(1.0)

        def clases():
            resultado = []
            v.vista.page().runJavaScript("JSON.stringify(Array.from(document.links, a => a.className))",
                                         0, resultado.append)
            esperar(0.5)
            return json.loads(resultado[0])

        def pulsar(n):
            v.vista.page().runJavaScript(f"document.links[{n}].click()")
            esperar(1.0)

        with mock.patch("visormd.navegacion.QDesktopServices.openUrl") as abrir:
            for n in (1, 2, 3, 4):
                pulsar(n)
        abrir.assert_called_once()
        self.assertEqual(clases(), ["", "roto", "roto", "usado", "usado", ""])
        pulsar(0)
        v.botones["atras"].trigger()
        esperar(1.0)
        self.assertEqual(clases(), ["usado", "roto", "roto", "usado", "usado", ""])  # al volver se conservan
        Path(self.carpeta.name, "no.md").write_text("# Ya está\n", encoding="utf-8")
        pulsar(1)  # el roto que ya existe se abre y deja de estar roto
        v.botones["atras"].trigger()
        esperar(1.0)
        self.assertEqual(clases()[1], "usado")
        v.vista.page().linkHovered.emit(QUrl.fromLocalFile(str(Path.home() / "a" / "<b>.md")).toString())
        self.assertTrue(v.enlaces.destino.isVisible())
        self.assertEqual(v.enlaces.destino.text(), "~/a/<b>.md")
        v.vista.page().linkHovered.emit("")
        self.assertFalse(v.enlaces.destino.isVisible())

    def test_los_ficheros_de_texto_sin_extension_se_abren(self):
        carpeta = Path(self.carpeta.name)
        (carpeta / "LICENSE").write_text("MIT License\n", encoding="utf-8")
        (carpeta / "binario").write_bytes(b"\x7fELF\0\1")
        (carpeta / "foto.png").write_text("texto", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(False)
        for nombre in ("binario", "foto.png"):
            with mock.patch("visormd.navegacion.abrir_fuera", return_value=True):
                self.seguir_enlace(v, carpeta / nombre)
            self.assertEqual(v.ruta, self.doc.resolve(), nombre)
        self.seguir_enlace(v, carpeta / "LICENSE")
        self.assertEqual(v.ruta, (carpeta / "LICENSE").resolve())

    def test_los_demas_ficheros_se_abren_en_su_aplicacion_salvo_los_ejecutables(self):
        carpeta = Path(self.carpeta.name)
        for nombre in ("nota.txt", "guion.sh", "lanzador.desktop", "programa.dat", "foto.png",
                       "informe.pdf", "macro.xlsm", "desconocido.xyz"):
            (carpeta / nombre).write_text("texto\n", encoding="utf-8")
        (carpeta / "programa.dat").write_bytes(b"\x00\x01\x02\x03")  # ni documento ni texto
        for nombre in ("programa.dat", "nota.txt", "foto.png", "informe.pdf", "guion.sh"):
            (carpeta / nombre).chmod(0o755)
        (carpeta / "disfrazado.txt").symlink_to(carpeta / "guion.sh")
        v = self.nueva()
        v.poner_modo(False)
        with mock.patch("visormd.navegacion.abrir_fuera", return_value=True) as abrir:
            for nombre in ("nota.txt", "foto.png", "informe.pdf"):  # documentos, aun ejecutables
                self.seguir_enlace(v, carpeta / nombre)
                abrir.assert_called_once_with(carpeta / nombre)
                abrir.reset_mock()
            for nombre in ("guion.sh", "lanzador.desktop", "programa.dat", "disfrazado.txt", "falta.txt",
                           "macro.xlsm", "desconocido.xyz"):  # lo que no está en la lista no se abre
                self.seguir_enlace(v, carpeta / nombre)
                self.assertEqual(v.enlaces.estado[v.enlaces.clave(QUrl.fromLocalFile(str(carpeta / nombre)))],
                                 "roto", nombre)
            abrir.assert_not_called()
        self.assertEqual(v.ruta, self.doc.resolve())
        self.assertFalse(v.acciones_recorrido[1].isVisible())  # no forma parte del recorrido

    def test_un_enlace_no_abre_ficheros_ocultos_sin_extension(self):
        carpeta = Path(self.carpeta.name)
        (carpeta / ".ssh").mkdir()
        for nombre in (".bashrc", ".ssh/clave"):
            (carpeta / nombre).write_text("texto\n", encoding="utf-8")
        (carpeta / "NOTAS").symlink_to(carpeta / ".bashrc")
        v = self.nueva()
        v.poner_modo(False)
        with mock.patch("visormd.navegacion.abrir_fuera") as abrir:
            for nombre in (".bashrc", ".ssh/clave", "NOTAS"):
                self.seguir_enlace(v, carpeta / nombre)
                self.assertEqual(v.ruta, self.doc.resolve(), nombre)
        abrir.assert_not_called()

    def test_el_menu_reune_las_opciones_y_oculta_las_de_codigo_en_la_vista(self):
        v = self.nueva()
        entradas = lambda: [a.text() for a in v.menu.actions() if a.isVisible() and not a.isSeparator()]
        v.poner_modo(False)
        self.assertEqual(entradas(), ["Aumentar letra", "Reducir letra", "Letra al 100 %", v.accion_tema.text(),
                                      "Ayuda", "Sintaxis Markdown", "Novedades", "Acerca de VisorMD"])
        v.poner_modo(True)
        for opcion in ("Números de línea", "Ajuste de línea", "Caracteres no imprimibles", "Errores de estructura"):
            self.assertIn(opcion, entradas())

    def test_buscar_en_el_editor_y_en_la_vista(self):
        self.doc.write_text("# Programa\n\nUn programa 🙂 y otro PROGRAMA.\n", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(True)
        v.botones["buscar"].trigger()
        b = v.busqueda
        self.assertTrue(b.isVisible())
        b.campo.setText("programa")
        self.assertEqual(b.cuenta.text(), "1 de 3")  # sin distinguir mayúsculas
        self.assertEqual(len(v.editor.extraSelections()), 3)
        b.avanzar(-1)
        self.assertEqual(b.cuenta.text(), "3 de 3")
        cursor = v.editor.textCursor()
        cursor.setPosition(cursor.position() + len("PROGRAMA"), cursor.MoveMode.KeepAnchor)
        self.assertEqual(cursor.selectedText(), "PROGRAMA")  # el emoji no desplaza la marca
        self.assertFalse(v.editor.document().isModified())
        v.poner_modo(False)
        esperar(1.0)
        self.assertEqual(b.cuenta.text(), "1 de 3")

        def marcadas():
            r = []
            v.vista.page().runJavaScript("JSON.stringify(['actual','otras'].map(n => Array.from(CSS.highlights.get(n) || [], "
                                         "x => x.toString())))", 0, r.append)
            esperar(0.3)
            return json.loads(r[0])

        self.assertEqual(marcadas(), [["Programa"], ["programa", "PROGRAMA"]])
        b.avanzar(1)
        esperar(0.5)
        self.assertEqual(b.cuenta.text(), "2 de 3")
        lupa = v.botones["buscar"]
        self.assertTrue(lupa.isChecked())
        b.escape.trigger()
        self.assertFalse(lupa.isChecked())
        self.assertEqual(marcadas(), [[], []])
        self.assertFalse(b.isVisible())
        self.assertFalse(b.escape.isEnabled())
        self.assertEqual(v.editor.extraSelections(), [])
        lupa.trigger()
        self.assertTrue(b.isVisible() and lupa.isChecked())
        lupa.trigger()  # la lupa también la cierra
        self.assertFalse(b.isVisible() or lupa.isChecked())
        lupa.trigger()
        v.abrir(self.doc)  # otro documento: la búsqueda se cierra
        self.assertFalse(b.isVisible() or lupa.isChecked())

    def test_la_franja_de_busqueda_no_tapa_la_coincidencia(self):
        self.doc.write_text("# Uno\n\n" + "párrafo\n\n" * 100 + "el final\n", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(True)
        v.botones["buscar"].trigger()
        b = v.busqueda
        b.campo.setText("final")
        esperar(0.3)
        pie = v.editor.viewport().mapTo(v, v.editor.cursorRect().bottomLeft()).y()
        self.assertLess(pie, b.mapTo(v, b.rect().topLeft()).y())
        v.poner_modo(False)
        esperar(1.5)
        r = []
        v.vista.page().runJavaScript("JSON.stringify([hallados[0].getBoundingClientRect().bottom, innerHeight])", 0, r.append)
        esperar(0.3)
        abajo, alto = json.loads(r[0])
        self.assertLess(abajo, alto - b.height())
        b.cerrar()
        self.assertEqual(v.editor.aire_abajo, 0)

    def test_la_ayuda_se_lee_en_la_aplicacion_y_atras_devuelve_al_documento(self):
        self.doc.write_text("# Uno\n\n" + "párrafo\n\n" * 100, encoding="utf-8")
        v = self.nueva()
        v.poner_modo(True)
        cursor = v.editor.textCursor()
        cursor.setPosition(200)
        v.editor.setTextCursor(cursor)
        v.abrir_ayuda()
        esperar(1.0)
        self.assertEqual(v.ruta.name, "AYUDA.md")
        self.assertFalse(v.modo.isChecked())
        self.assertFalse(v.modo.isEnabled() or v.botones["codigo"].isEnabled())
        v.modo.trigger()  # Ctrl+E no hace nada en la ayuda
        self.assertFalse(v.modo.isChecked())
        self.assertTrue(v.editor.isReadOnly())
        v.botones["atras"].trigger()
        esperar(1.0)
        self.assertEqual(v.ruta, self.doc.resolve())
        self.assertTrue(v.modo.isEnabled())
        self.assertFalse(v.editor.isReadOnly())
        v.poner_modo(True)
        self.assertEqual(v.editor.textCursor().position(), 200)

    def test_pedir_la_ayuda_estando_en_ella_vuelve(self):
        v = self.nueva()
        v.poner_modo(False)
        v.abrir_ayuda()
        esperar(1.0)
        v.abrir_ayuda()
        esperar(1.0)
        self.assertEqual(v.ruta, self.doc.resolve())

    def test_f1_sale_de_la_ayuda_aunque_se_haya_saltado_dentro(self):
        v = self.nueva()
        v.poner_modo(False)
        v.abrir_ayuda()
        v.anteriores.append((AYUDA, 0))  # como tras pulsar un enlace interno
        v.abrir_ayuda()
        self.assertEqual(v.ruta, self.doc.resolve())

    def test_las_novedades_se_leen_como_la_ayuda_y_esc_sale(self):
        v = self.nueva()
        v.poner_modo(False)
        for nombre, fichero in (("novedades", "CHANGELOG.md"), ("ayuda", "AYUDA.md")):
            v.botones[nombre].trigger()
            self.assertEqual(v.ruta.name, fichero)
            self.assertTrue(v.editor.isReadOnly() and v.busqueda.escape.isEnabled())
            v.busqueda.abrir()
            v.busqueda.escape.trigger()  # primero, la búsqueda
            self.assertEqual(v.ruta.name, fichero)
            v.busqueda.escape.trigger()
            self.assertEqual(v.ruta, self.doc.resolve())
            self.assertFalse(v.busqueda.escape.isEnabled())

    def test_f1_sale_de_la_ayuda_abierta_sin_documento(self):
        v = Ventana()
        v.show()
        self.ventanas.append(v)
        v.abrir_ayuda()
        v.abrir_ayuda()
        self.assertIsNone(v.ruta)
        self.assertTrue(v.modo.isChecked() and not v.editor.isReadOnly())
        self.assertEqual(v.editor.toPlainText(), "")

    def test_pedir_la_ayuda_abierta_como_fichero_la_muestra_en_modo_vista(self):
        v = self.nueva()
        v.abrir(AYUDA)
        v.poner_modo(True)
        v.abrir_ayuda()
        self.assertFalse(v.modo.isChecked())
        self.assertTrue(v.modo.isEnabled())  # sigue siendo un fichero que se puede editar
        self.assertTrue(v.codigo_preferido)

    def test_la_sintaxis_se_lee_como_la_ayuda(self):
        v = self.nueva()
        v.botones["sintaxis"].trigger()
        esperar(1.0)
        self.assertEqual(v.ruta.name, "sintaxis.md")
        r = []
        v.vista.page().runJavaScript("document.querySelector('img[alt=\"Modo oscuro\"]').naturalWidth", 0, r.append)
        esperar(0.3)
        self.assertEqual(r[0], 1210)  # la imagen de la carpeta vecina se ve
        self.assertFalse(v.modo.isEnabled())
        self.assertTrue(v.editor.isReadOnly())
        v.botones["ayuda"].trigger()
        v.botones["atras"].trigger()
        self.assertEqual(v.ruta.name, "sintaxis.md")
        self.assertTrue(v.editor.isReadOnly())
        v.botones["atras"].trigger()
        self.assertEqual(v.ruta, self.doc.resolve())
        self.assertTrue(v.modo.isEnabled())

    def saltos(self):
        relleno = "relleno\n\n" * 60
        self.doc.write_text("# Uno\n\n[a](#dos-á) [b](otro.md#destino) [c](otro.md#falta) [d](" + self.doc.name + "#dos-á) [e](#x)\n\n"
                            + relleno + "## Dos á\n\n" + relleno + '<a name="x"></a>\n\n' + relleno, encoding="utf-8")
        (self.doc.parent / "otro.md").write_text("# Otro\n\n" + relleno + "## Destino\n\n" + relleno, encoding="utf-8")
        v = self.nueva()
        v.poner_modo(False)
        esperar(1.0)

        def js(codigo):
            r = []
            v.vista.page().runJavaScript(codigo, 0, r.append)
            esperar(0.3)
            return r[0]

        def pulsar(texto):
            js(f"Array.from(document.links).find(a => a.textContent === '{texto}').click()")
            esperar(1.0)

        def arriba(selector):  # distancia del destino al borde superior de la vista
            return abs(js(f"document.querySelector('{selector}').getBoundingClientRect().top"))

        return v, js, pulsar, arriba

    def test_atras_devuelve_al_punto_desde_el_que_se_salto(self):
        v, js, pulsar, arriba = self.saltos()
        pulsar("a")
        self.assertLess(arriba("h2"), 40)
        v.botones["atras"].trigger()
        esperar(0.5)
        self.assertEqual(js("scrollY"), 0)
        v.botones["adelante"].trigger()
        esperar(0.5)
        self.assertLess(arriba("h2"), 40)
        v.botones["atras"].trigger()
        esperar(0.5)
        pulsar("e")  # ancla escrita con «name»
        self.assertLess(arriba("a[name=x]"), 40)

    def test_enlace_a_un_apartado_de_otro_documento(self):
        v, js, pulsar, arriba = self.saltos()
        pulsar("b")
        self.assertEqual(v.ruta.name, "otro.md")
        self.assertLess(arriba("h2"), 40)
        v.botones["atras"].trigger()
        esperar(1.0)
        pulsar("c")  # el apartado no está: se abre el documento y el enlace queda roto
        v.botones["atras"].trigger()
        esperar(1.0)
        self.assertEqual(js("Array.from(document.links).find(a => a.textContent === 'c').className"), "roto")
        pulsar("d")  # el documento se nombra a sí mismo
        self.assertEqual(v.ruta, self.doc.resolve())
        self.assertLess(arriba("h2"), 40)

    def test_un_documento_grande_se_ve(self):
        self.doc.write_text("# Grande\n\n[a](#fin)\n\n" + ("palabra " * 40 + "\n\n") * 7000 + "## Fin\n", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(False)
        esperar(3.0)
        r = []
        v.vista.page().runJavaScript("JSON.stringify([(document.querySelector('h1')||{}).textContent, "
                                     "document.links[0] && document.links[0].href])", 0, r.append)
        esperar(0.5)
        titulo, enlace = json.loads(r[0])
        self.assertEqual(titulo, "Grande")
        self.assertIn(self.doc.parent.name, enlace)  # las rutas relativas parten de la carpeta del documento

    def test_atras_y_adelante_muestran_su_destino(self):
        otro = Path(self.carpeta.name, "otro.md")
        otro.write_text("# Otro\n", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(False)
        self.seguir_enlace(v, otro)
        atras, adelante = v.botones_recorrido
        etiqueta = v.enlaces.destino
        app.sendEvent(atras, QEvent(QEvent.Type.Enter))
        self.assertTrue(etiqueta.isVisible())
        self.assertTrue(etiqueta.text().endswith("doc.md"), etiqueta.text())
        atras.click()  # sin destino en ese sentido: desaparece
        esperar(1.0)
        self.assertFalse(etiqueta.isVisible())
        app.sendEvent(atras, QEvent(QEvent.Type.Leave))
        app.sendEvent(adelante, QEvent(QEvent.Type.Enter))
        self.assertTrue(etiqueta.text().endswith("otro.md"), etiqueta.text())
        app.sendEvent(adelante, QEvent(QEvent.Type.Leave))
        self.assertFalse(etiqueta.isVisible())

    def test_atras_descarta_un_documento_que_ya_no_existe(self):
        destino = Path(self.carpeta.name, "destino.md")
        destino.write_text("# Destino\n", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(False)
        self.seguir_enlace(v, destino)
        self.doc.unlink()
        with mock.patch.object(QMessageBox, "warning") as aviso:
            v.botones["atras"].trigger()
        aviso.assert_called_once()
        self.assertEqual(v.ruta, destino.resolve())
        self.assertFalse(v.acciones_recorrido[1].isVisible())

    def test_un_documento_sin_titulos_se_muestra_sin_indice(self):
        sin = Path(self.carpeta.name, "LICENSE")
        sin.write_text("MIT License\n", encoding="utf-8")
        v = self.nueva()
        v.indice.setVisible(True)
        v.poner_modo(False)
        v.abrir(sin)
        self.assertTrue(v.indice.isHidden())
        self.assertFalse(v.modo.isChecked())  # sigue en la vista: no está vacío
        v.abrir(self.doc)
        self.assertFalse(v.indice.isHidden())
        v.abrir(sin)
        v.poner_modo(True)
        v.editor.appendPlainText("\n# Primer título")
        esperar(1.0)
        self.assertFalse(v.indice.isHidden())

    def test_las_marcas_solo_estan_en_codigo_y_no_modifican_el_documento(self):
        v = self.nueva()
        v.poner_modo(False)
        self.assertFalse(v.marcas.isVisible())
        selector = v.botones["ver"].parentWidget()
        antes = selector.x()
        v.poner_modo(True)
        app.processEvents()
        self.assertEqual(selector.x(), antes)  # el botón nuevo no lo desplaza
        self.assertTrue(v.marcas.isVisible())
        v.marcas.trigger()
        self.assertTrue(v.editor.document().defaultTextOption().flags())
        esperar(0.3)  # el coloreado de los espacios llega después
        self.assertFalse(v.editor.document().isModified())
        self.assertFalse(v.editor.document().isUndoAvailable())
        self.assertIs(v.editor.resaltado.document(), v.editor.document())
        v.aplicar_tema(not v.oscuro)
        v.aplicar_tema(not v.oscuro)
        esperar(0.2)
        self.assertEqual(v.editor.toPlainText(), "# Título\n\nTexto\n")
        v.marcas.trigger()

    def test_el_editor_resalta_el_markdown(self):
        v = self.nueva()
        v.poner_modo(True)
        v.editor.setPlainText("# T\n**n** `**c**` 😀 [e](u_r_l)\n```\n**x**\n```\n```\n**y**")
        v.editor.document().setModified(False)
        esperar(0.3)
        tono = colores(v.oscuro)

        def formato(linea, texto, desde=0):
            bloque = v.editor.document().findBlockByNumber(linea)
            sitio = len(bloque.text()[:bloque.text().index(texto, desde)].encode("utf-16-le")) // 2
            for r in bloque.layout().formats():
                if r.start <= sitio < r.start + r.length:
                    return QTextCharFormat(r.format)  # copia: la original desaparece con la lista

        self.assertEqual(formato(0, "T").foreground().color().name(), tono["item_texto"])
        self.assertEqual(formato(1, "n").fontWeight(), 700)
        self.assertEqual(formato(1, "c").background().color().name(), tono["codigo"])
        self.assertLess(formato(1, "c").fontWeight(), 700)  # dentro del código no hay negrita
        self.assertEqual(formato(1, "e").foreground().color().name(), tono["enlace"])
        self.assertEqual(formato(3, "x").background().color().name(), tono["caja"])
        self.assertEqual(formato(6, "y").fontWeight(), 700)  # un bloque sin cierre no lo es
        v.editor.appendPlainText("```")  # al cerrarlo, lo anterior pasa a ser código
        esperar(0.3)
        self.assertEqual(formato(6, "y").background().color().name(), tono["caja"])
        v.editor.document().setModified(False)
        v.aplicar_tema(not v.oscuro)
        self.assertFalse(v.editor.document().isModified())

    def test_las_tablas_se_alinean_sin_cambiar_el_texto(self):
        v = self.nueva()
        v.resize(1000, 600)
        v.poner_modo(True)
        texto = "| a | b |\n| --- | --- |\n| más largo \\| `x|y` | 😀 |\n\n```\n| a |\n| - |\n```"
        v.editor.setPlainText(texto)
        v.editor.document().setModified(False)
        esperar(0.3)

        def barra(linea, orden):
            bloque = v.editor.document().findBlockByNumber(linea)
            posiciones = v.editor.resaltado.filas[linea][1]
            sitio = len(bloque.text()[:posiciones[orden]].encode("utf-16-le")) // 2
            v.editor.blockBoundingRect(bloque)  # lo maqueta, si aún no lo está
            self.assertTrue(bloque.layout().lineCount())
            return bloque.layout().lineAt(0).cursorToX(sitio)[0]

        for orden in (1, 2):
            self.assertAlmostEqual(barra(0, orden), barra(2, orden), delta=1)
            self.assertAlmostEqual(barra(1, orden), barra(2, orden), delta=1)
        self.assertEqual(set(v.editor.resaltado.filas), {0, 1, 2})  # lo que va en un bloque de código no
        self.assertEqual(v.editor.toPlainText(), texto)
        self.assertFalse(v.editor.document().isModified())
        v.tablas.trigger()  # sin alinear
        self.assertNotAlmostEqual(barra(0, 1), barra(2, 1), delta=5)
        v.tablas.trigger()
        v.resize(330, 600)
        v.indice.hide()
        v.editor.appendPlainText("\n| a | b |\n| - | - |\n| " + "largo " * 30 + "| c |")
        esperar(0.3)
        self.assertEqual(v.editor.resaltado.filas[max(v.editor.resaltado.filas)][2], ())  # no cabe
        v.ajuste.trigger()  # sin ajuste de línea, siempre cabe
        self.assertNotEqual(v.editor.resaltado.filas[max(v.editor.resaltado.filas) - 1][2], ())
        v.ajuste.trigger()
        v.editor.document().setModified(False)

    def test_el_indice_se_aparta_en_una_ventana_estrecha_sin_desactivarse(self):
        v = self.nueva()
        v.ver_indice(True)

        def ancho(px):
            v.resize(px, 600)
            esperar(0.3)
            return v.indice.isHidden()

        self.assertFalse(ancho(1000))
        self.assertTrue(ancho(600))
        v.botones["indice"].trigger()  # se puede pedir
        self.assertFalse(v.indice.isHidden())
        v.botones["indice"].trigger()
        self.assertFalse(ancho(1000))  # ocultarlo estando estrecha no lo desactiva
        v.botones["indice"].trigger()  # desactivado a propósito
        ancho(600)
        self.assertTrue(ancho(1000))
        v.botones["indice"].trigger()
        v.division.setSizes([0, 1000])  # arrastrando no se puede plegar
        esperar(0.2)
        self.assertGreater(v.division.sizes()[0], 0)
        ancho(600)
        v.close()  # se cierra estrecha: se abre igual, con el índice activado
        otra = self.nueva()
        esperar(0.3)
        self.assertEqual((otra.width(), otra.indice.isHidden()), (600, True))
        otra.resize(1000, 600)
        esperar(0.3)
        self.assertFalse(otra.indice.isHidden())

    def test_al_cambiar_de_modo_se_mantiene_el_sitio(self):
        secciones = "".join(f"## Parte {i}\n\n" + "texto\n\n" * 20 for i in range(6))
        self.doc.write_text(secciones, encoding="utf-8")
        v = self.nueva()
        v.resize(900, 500)
        v.poner_modo(False)
        esperar(0.8)

        def vista():
            r = []
            v.vista.page().runJavaScript("scrollY", 0, r.append)
            esperar(0.3)
            return r[-1]

        v.poner_modo(True)
        esperar(0.4)
        self.assertEqual(v.editor.textCursor().blockNumber(), 0)  # nada se ha movido
        v.ir_a("parte-4")
        linea = v.editor.textCursor().blockNumber()
        v.poner_modo(False)
        esperar(0.8)
        y = vista()
        self.assertGreater(y, 1000)
        v.poner_modo(True)  # sin desplazarse, el cursor no se mueve
        esperar(0.4)
        self.assertEqual(v.editor.textCursor().blockNumber(), linea)
        v.poner_modo(False)
        esperar(0.4)
        self.assertAlmostEqual(vista(), y, delta=2)
        v.vista.page().runJavaScript("document.getElementById('parte-2').scrollIntoView()")
        esperar(0.4)
        v.poner_modo(True)
        esperar(0.4)
        self.assertAlmostEqual(v.editor.textCursor().blockNumber(), 2 * 42, delta=2)
        v.poner_modo(False)  # no dejar recordado el modo código a las demás pruebas

    def test_los_numeros_de_linea_empiezan_ocultos_y_se_recuerdan(self):
        v = self.nueva()
        v.poner_modo(True)
        self.assertFalse(v.numeros.isChecked())
        margen = v.editor.viewportMargins().left()
        v.numeros.trigger()
        self.assertGreater(v.editor.viewportMargins().left(), margen)
        v.close()
        otra = self.nueva()
        self.assertTrue(otra.numeros.isChecked())
        otra.numeros.trigger()
        otra.poner_modo(False)
        otra.close()

    def test_guardado_automatico_desactivado_por_defecto_y_sin_pisar_cambios_ajenos(self):
        v = self.nueva()
        self.assertFalse(v.automatico.isChecked())
        v.editor.insertPlainText("A")
        v.guardar_solo()
        self.assertTrue(v.editor.document().isModified())
        v.automatico.click()
        self.assertTrue(v.automatico.isChecked())
        esperar(2.5)
        self.assertFalse(v.editor.document().isModified())
        self.assertTrue(self.doc.read_text(encoding="utf-8").startswith("A"))
        self.doc.write_text("ajeno", encoding="utf-8")
        os.utime(self.doc, ns=(1, 1))
        v.editor.insertPlainText("B")
        v.guardar_solo()
        self.assertEqual(self.doc.read_text(encoding="utf-8"), "ajeno")
        v.automatico.click()

    def test_cambios_en_el_disco_recargan_o_avisan(self):
        v = self.nueva()

        def otro_programa(texto, marca):
            self.doc.write_text(texto, encoding="utf-8")
            os.utime(self.doc, ns=(marca, marca))

        otro_programa("# Nuevo\n", 1)
        esperar(2)  # sin cambios propios: se recarga solo
        self.assertEqual(v.editor.toPlainText(), "# Nuevo\n")
        self.assertFalse(v.aviso.isVisible())
        v.editor.insertPlainText("mío ")
        otro_programa("ajeno\n", 2)
        v.revisar_disco()
        self.assertTrue(v.aviso.isVisible())
        self.assertIn("mío", v.editor.toPlainText())
        v.aviso.mantener.click()
        self.assertFalse(v.aviso.isVisible())
        self.assertTrue(v.guardar())  # ya no pregunta
        self.assertIn("mío", self.doc.read_text(encoding="utf-8"))
        v.editor.insertPlainText("x")
        otro_programa("ajeno otra vez\n", 3)
        v.revisar_disco()
        v.aviso.recargar.click()
        self.assertEqual(v.editor.toPlainText(), "ajeno otra vez\n")
        self.assertFalse(v.editor.document().isModified())

    def test_la_barra_no_ofrece_menu_para_ocultarla(self):
        self.assertIsNone(self.nueva().createPopupMenu())

    def test_el_indice_sigue_los_titulos_mientras_se_escribe(self):
        v = self.nueva()
        v.poner_modo(True)
        anclas = lambda: [ancla for ancla, _ in v.titulos]
        v.editor.setPlainText("# Uno\n\n## Dos\n")
        esperar(0.9)
        self.assertEqual(anclas(), ["uno", "dos"])
        elemento = v.titulos[1][1]
        v.editor.appendPlainText("texto")
        esperar(0.9)
        self.assertIs(v.titulos[1][1], elemento)  # sin cambios en los títulos no se rehace
        v.editor.setPlainText("Uno\n===\n\nDos\n---\n")
        esperar(0.9)
        self.assertIsNone(v.titulos[1][1].parent().parent())  # sigue siendo de segundo nivel
        v.editor.setPlainText("# Uno\n\n# Dos\n")
        esperar(0.9)
        self.assertIsNone(v.titulos[1][1].parent())  # cambia de nivel
        v.poner_modo(False)

    def test_el_indice_sigue_el_nivel_escrito_y_marca_los_errores(self):
        self.doc.write_text("# A\n\n### B\n\n## C\n\n```\ncodigo\n\n## D\n\n##\n", encoding="utf-8")
        v = self.nueva()
        v.poner_modo(True)
        items = [item for _, item in v.titulos]
        self.assertEqual([i.data(0, ROL_SALTO) for i in items], [0, 1, 0, 0, 0])
        causas = [i.data(0, ROL_AVISO) for i in items]
        self.assertEqual(causas, [[], ["Falta el nivel 2"], ["Bloque de código sin cerrar"], [], ["Título vacío"]])
        self.assertFalse(v.ver_errores())  # desactivado por defecto
        v.errores.trigger()
        self.assertTrue(v.ver_errores())
        self.assertEqual(items[1].toolTip(0), "Falta el nivel 2")
        v.ir_a("d")
        self.assertEqual(v.editor.textCursor().blockNumber(), 9)
        v.poner_modo(False)
        self.assertFalse(v.ver_errores())  # en la vista no hay marcas
        app.processEvents()
        self.assertFalse(v.errores.isVisible())
        v.poner_modo(True)
        v.errores.trigger()
        v.poner_modo(False)

    def test_el_ajuste_de_linea_viene_activado_y_se_recuerda(self):
        self.doc.write_text("palabra " * 400, encoding="utf-8")
        v = self.nueva()
        v.poner_modo(True)
        app.processEvents()
        barra = v.editor.horizontalScrollBar()
        self.assertTrue(v.ajuste.isChecked())
        self.assertEqual(barra.maximum(), 0)
        v.ajuste.trigger()
        app.processEvents()
        self.assertGreater(barra.maximum(), 0)
        v.close()
        v = self.nueva()
        self.assertFalse(v.ajuste.isChecked())
        v.ajuste.trigger()
        v.poner_modo(False)
        v.close()

    def test_deshacer_y_rehacer_se_activan_cuando_hay_algo_que_hacer(self):
        v = self.nueva()
        v.poner_modo(True)
        deshacer, rehacer = v.botones["deshacer"], v.botones["rehacer"]
        self.assertFalse(deshacer.isEnabled() or rehacer.isEnabled())
        original = v.editor.toPlainText()
        v.editor.insertPlainText("x")
        self.assertTrue(deshacer.isEnabled())
        deshacer.click()
        self.assertEqual(v.editor.toPlainText(), original)
        self.assertTrue(rehacer.isEnabled())
        rehacer.click()
        self.assertEqual(v.editor.toPlainText(), "x" + original)
        v.editor.document().setModified(False)
        v.abrir(self.doc)  # otro documento: sin historial
        v.poner_modo(True)
        self.assertFalse(deshacer.isEnabled() or rehacer.isEnabled())
        v.poner_modo(False)
        app.processEvents()
        self.assertFalse(deshacer.isVisible())

    def test_el_tamano_de_letra_tiene_limites_y_se_recuerda(self):
        v = self.nueva()
        letra = lambda v: (v.editor.font().pointSizeF(), v.titulos[0][1].font(0).pointSizeF())
        antes = letra(v)
        for _ in range(10):
            v.aumentar.trigger()
        self.assertEqual(v.escala, 150)
        self.assertFalse(v.aumentar.isEnabled())
        self.assertGreater(letra(v)[0], antes[0])
        self.assertGreater(letra(v)[1], antes[1])
        v.close()
        v = self.nueva()
        self.assertEqual(v.escala, 150)
        self.assertAlmostEqual(v.vista.zoomFactor(), 1.5)
        for _ in range(10):
            v.ampliar(-1)
        self.assertEqual(v.escala, 80)
        self.assertFalse(v.reducir.isEnabled())

        class Rueda:  # Ctrl + rueda hacia arriba
            type = lambda self: QEvent.Type.Wheel
            modifiers = lambda self: Qt.KeyboardModifier.ControlModifier
            angleDelta = lambda self: type("D", (), {"y": lambda s: 120})()

        self.assertTrue(v.eventFilter(v.editor.viewport(), Rueda()))
        self.assertEqual(v.escala, 90)
        next(a for a in v.actions() if a.shortcut().toString() == "Ctrl+0").trigger()
        self.assertEqual(v.escala, 100)

    def test_acerca_de_muestra_la_version(self):
        v = self.nueva()
        self.assertIn("F1", [a.shortcut().toString() for a in v.actions()])
        cuadro = v.acerca()
        commit, fecha = revision()  # las pruebas se ejecutan desde el repositorio
        self.assertEqual(cuadro.findChild(QLabel, "version").text(), f"Versión {__version__} ({commit})<br>{fecha}")
        self.assertIn("https://github.com/Zarrapo/visormd", cuadro.findChild(QLabel, "repositorio").text())
        self.assertIn("/blob/main/LICENSE", cuadro.findChild(QLabel, "licencia").text())
        self.assertIsNone(cuadro.findChild(QLabel, "ayuda"))  # la ayuda está en el menú
        cuadro.close()

    def test_en_la_vista_guardar_solo_aparece_con_cambios_pendientes(self):
        v = self.nueva()

        def visibles():
            app.processEvents()
            return v.boton_guardar.isVisible(), v.automatico.isVisible()

        v.poner_modo(True)
        self.assertEqual(visibles(), (True, True))
        v.poner_modo(False)
        self.assertEqual(visibles(), (False, False))
        v.poner_modo(True)
        v.editor.insertPlainText("x")
        v.poner_modo(False)
        self.assertEqual(visibles(), (True, False))
        v.botones["guardar"].trigger()  # Ctrl+S
        self.assertEqual(visibles(), (False, False))

    def test_el_indice_y_el_editor_comparten_el_estilo_de_barra(self):
        from visormd.tema import estilo
        for oscuro in (True, False):
            hoja = estilo(oscuro)
            self.assertEqual(hoja.count("QTreeWidget#indice QScrollBar"), hoja.count("QPlainTextEdit#editor QScrollBar"))
            self.assertNotIn("$", hoja)

    def test_el_indice_conserva_sus_margenes_con_la_hoja_de_estilos(self):
        v = self.nueva()
        v.aplicar_tema(not v.oscuro)
        v.aplicar_tema(not v.oscuro)
        esperar(0.2)
        zona = v.indice.viewport().geometry()
        self.assertEqual((zona.left(), zona.top()), (8, 15))

    def test_aspecto_del_indice(self):
        """Márgenes, separación entre cajas y barra, medidos sobre una captura."""
        self.doc.write_text("# Documento\n\n" + "".join(f"## Apartado {i}\n\ntexto\n\n" for i in range(60)),
                            encoding="utf-8")
        v = self.nueva()
        v.poner_modo(False)
        indice = v.indice
        esperar(1.0)  # el índice se rellena tras convertir el documento
        self.assertEqual(indice.topLevelItem(0).text(0), "Documento")
        for oscuro in (True, False):
            v.aplicar_tema(oscuro)
            indice.setCurrentItem(indice.topLevelItem(0))
            esperar(0.5)
            paleta = colores(oscuro)
            imagen = indice.grab().toImage()
            ancho, alto = imagen.width(), imagen.height()
            zona = indice.viewport().geometry()
            self.assertTrue(indice.verticalScrollBar().isVisible())
            self.assertEqual((zona.left(), zona.top()), (8, 15), "margen del índice")
            color = lambda x, y: imagen.pixelColor(x, y).name()
            # Caja del elemento marcado
            puntos = [(x, y) for y in range(alto) for x in range(ancho) if color(x, y) == paleta["item_marcado"]]
            izquierda, arriba = min(p[0] for p in puntos), min(p[1] for p in puntos)
            derecha, abajo = max(p[0] for p in puntos), max(p[1] for p in puntos)
            fila = indice.visualItemRect(indice.topLevelItem(0))
            self.assertEqual(izquierda, zona.left(), "margen izquierdo")
            self.assertEqual(arriba, zona.top() + 1, "margen superior")
            self.assertEqual(abajo - arriba + 1, fila.height() - 2, "separación entre cajas de 2 px")
            self.assertEqual(zona.right() - derecha, 8, "la caja no llega a la barra")
            # La barra, a todo el alto y pegada al borde
            for y in (0, alto // 2, alto - 1):
                self.assertEqual(color(ancho - 1, y), paleta["barra_fondo"], f"barra, fila {y}")
            self.assertEqual(color(zona.right() + 1, alto // 2), paleta["barra_fondo"], "sin hueco con el contenido")
    def test_reemplazar_en_el_editor(self):
        v = self.nueva()
        v.poner_modo(True)
        v.editor.setPlainText("uno Uno uno")
        b = v.busqueda
        b.abrir()
        self.assertFalse(b.nuevo.isVisible())  # por defecto, solo buscar
        b.flecha.click()
        self.assertTrue(b.nuevo.isVisible())
        self.assertFalse(b.iconos["siguiente"].isEnabled() or b.fila_reemplazar[1].isEnabled())
        b.campo.setText("uno")
        self.assertTrue(b.iconos["siguiente"].isEnabled() and b.fila_reemplazar[1].isEnabled())
        b.nuevo.setText("unos")
        b.reemplazar()
        self.assertEqual((v.editor.toPlainText(), b.cuenta.text()), ("unos Uno uno", "2 de 3"))
        b.reemplazar_todo()
        self.assertEqual(v.editor.toPlainText(), "unoss unos unos")
        v.editor.undo()
        self.assertEqual(v.editor.toPlainText(), "unos Uno uno")
        b.nuevo.setText("")
        mayusculas = Qt.KeyboardModifier.ShiftModifier
        with mock.patch.object(QApplication, "keyboardModifiers", return_value=mayusculas):
            b.nuevo.returnPressed.emit()
        self.assertEqual(v.editor.toPlainText(), "s  ")
        b.campo.setText("x" * 500)
        self.assertEqual((len(b.campo.text()), b.campo.property("lleno")), (100, True))
        b.borrados[0].trigger()
        self.assertFalse(b.campo.property("lleno"))
        self.assertEqual((b.campo.text(), b.borrados[0].isVisible()), ("", False))
        b.cerrar()
        b.abrir(reemplazar=True)
        self.assertTrue(b.nuevo.isVisible())
        v.poner_modo(False)
        esperar(0.5)
        self.assertFalse(b.nuevo.isVisible() or b.flecha.isVisible())

    def teclear(self, v, texto, tecla, mayusculas=False, columna=None):
        """Pone el texto, pulsa la tecla al final (o en esa columna de la última línea) y devuelve el resultado."""
        v.editor.setPlainText(texto)
        cursor = v.editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        if columna is not None:
            cursor.setPosition(cursor.block().position() + columna)
        v.editor.setTextCursor(cursor)
        modificador = Qt.KeyboardModifier.ShiftModifier if mayusculas else Qt.KeyboardModifier.NoModifier
        app.sendEvent(v.editor, QKeyEvent(QEvent.Type.KeyPress, tecla, modificador))
        return v.editor.toPlainText()

    def test_intro_continua_las_listas_y_las_citas(self):
        v = self.nueva()
        v.poner_modo(True)
        intro = Qt.Key.Key_Return
        for antes, despues in (
                ("* a", "* a\n* "), ("  - a", "  - a\n  - "), ("+ a", "+ a\n+ "), ("9. a", "9. a\n10. "),
                ("1) a", "1) a\n2) "), ("- [x] a", "- [x] a\n- [ ] "), ("> a", "> a\n> "), ("> - a", "> - a\n> - "),
                ("- a\n- ", "- a\n"), ("- [ ] ", ""), ("> a\n> ", "> a\n"), ("> - ", "> "),
                ("a", "a\n"), ("---", "---\n"), ("```\n- a", "```\n- a\n- "), ("```\n- a\n```", "```\n- a\n```\n")):
            self.assertEqual(self.teclear(v, antes, intro), despues, antes)
        self.assertEqual(self.teclear(v, "- uno dos", intro, columna=5), "- uno\n- dos")
        self.assertEqual(self.teclear(v, "- a", intro, columna=0), "\n- a")
        self.assertEqual(self.teclear(v, "```\n- a\n```\n```\n- b\n```".rsplit("\n", 1)[0], intro),
                         "```\n- a\n```\n```\n- b\n- ")  # un bloque sin cierre no es código
        v.editor.setPlainText("```\n- a\n```")
        cursor = v.editor.textCursor()
        cursor.setPosition(len("```\n- a"))
        v.editor.setTextCursor(cursor)
        app.sendEvent(v.editor, QKeyEvent(QEvent.Type.KeyPress, intro, Qt.KeyboardModifier.NoModifier))
        self.assertEqual(v.editor.toPlainText(), "```\n- a\n\n```")
        self.assertEqual(self.teclear(v, "- a", intro, mayusculas=True), "- a\n")
        self.assertEqual(v.editor.blockCount(), 2)
        self.teclear(v, "- a", intro)
        v.editor.undo()
        self.assertEqual(v.editor.toPlainText(), "- a")

    def test_tabulador_anida_las_listas(self):
        v = self.nueva()
        v.poner_modo(True)
        tab, atras = Qt.Key.Key_Tab, Qt.Key.Key_Backtab
        self.assertEqual(self.teclear(v, "- a\n- b", tab), "- a\n  - b")
        self.assertEqual(self.teclear(v, "1. a\n2. ", tab), "1. a\n   2. ")
        self.assertEqual(self.teclear(v, "> - a\n> - b", tab), "> - a\n>   - b")
        self.assertEqual(self.teclear(v, "- a", tab), "- a")  # el primero no tiene bajo qué anidarse
        self.assertEqual(self.teclear(v, "- a\n  - b", tab), "- a\n  - b")
        self.assertEqual(self.teclear(v, "- a\n  - b\n    - c", atras, mayusculas=True), "- a\n  - b\n  - c")
        self.assertEqual(self.teclear(v, "- a\n  - b", atras, mayusculas=True), "- a\n- b")
        v.editor.setPlainText("a")
        self.assertFalse(v.editor.anidar(1))  # fuera de una lista, el de siempre


if __name__ == "__main__":
    unittest.main()
