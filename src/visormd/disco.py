"""Abrir, guardar y seguir los cambios del fichero."""

from pathlib import Path

from .documentos import INCLUIDOS
from .qt import QFileDialog, QIODevice, QMessageBox, QSaveFile


class Disco:
    """Parte de la ventana."""

    def descartar_cambios(self):
        """True si se puede abandonar el texto actual."""
        self.guardar_solo()
        if not self.editor.document().isModified():
            return True
        botones = QMessageBox.StandardButton
        r = QMessageBox.question(self, "VisorMD", "Hay cambios sin guardar.",
                                 botones.Save | botones.Discard | botones.Cancel)
        if r == botones.Save:
            return self.guardar()
        return r == botones.Discard

    def elegir(self):
        nombre, _ = QFileDialog.getOpenFileName(self, "Abrir", str(self.carpeta()),
                                                "Markdown (*.md *.markdown);;Todos (*)")
        if nombre:
            self.abrir(Path(nombre))

    def abrir(self, ruta):
        """Abre un documento elegido fuera de la vista: empieza un recorrido nuevo."""
        if not self.descartar_cambios():
            return
        self.ayuda_abierta = False
        if self.cargar(ruta):
            self.alturas.clear()
            self.anteriores.clear()
            self.siguientes.clear()
            self.actualizar_recorrido()

    def cargar(self, ruta, altura=None):
        """Lee el documento y lo muestra, a la altura indicada. Devuelve si ha podido."""
        try:
            datos = ruta.read_bytes()
            texto = datos.decode("utf-8")
        except (OSError, UnicodeDecodeError) as error:
            QMessageBox.warning(self, "VisorMD", f"No se puede abrir {ruta}:\n{error}")
            return False
        if self.ruta:
            self.cursores[self.ruta] = self.estado_editor()
        self.ruta = ruta.resolve()
        self.mtime = self.ruta.stat().st_mtime_ns
        self.salto = "\r\n" if b"\r\n" in datos else "\n"
        self.busqueda.cerrar()
        self.editor.setPlainText(texto.replace("\r\n", "\n"))
        self.editor.document().setModified(False)
        if altura is not None and self.ruta in self.cursores:  # al volver, el editor como estaba
            posicion, desplazado = self.cursores[self.ruta]
            cursor = self.editor.textCursor()
            cursor.setPosition(min(posicion, self.editor.document().characterCount() - 1))
            self.editor.setTextCursor(cursor)
            self.editor.verticalScrollBar().setValue(desplazado)
        self.editor_dejado = self.estado_editor()
        self.destino = None
        self.aviso.hide()
        # Las ayudas son de solo lectura: se muestra en la vista y sin paso al editor
        solo_lectura = self.en_ayuda()
        self.editor.setReadOnly(solo_lectura)
        self.modo.setEnabled(not solo_lectura)
        self.botones["codigo"].setEnabled(not solo_lectura)
        # Un documento vacío se abre para escribir; los demás, en el modo que se recuerda
        self.fijar_modo(not solo_lectura and (self.codigo_preferido or not texto.strip()))
        self.altura_pendiente = altura
        self.mostrar()
        self.indice_para(not self.titulos)
        self.ajustar_escape()
        return True

    def quedar_sin_documento(self):
        """Como al arrancar: vacío y listo para escribir."""
        self.ruta, self.mtime, self.ayuda_abierta = None, None, False
        self.busqueda.cerrar()
        self.editor.setPlainText("")
        self.editor.document().setModified(False)
        self.editor.setReadOnly(False)
        self.modo.setEnabled(True)
        self.botones["codigo"].setEnabled(True)
        self.anteriores.clear()
        self.siguientes.clear()
        self.fijar_modo(True)
        self.mostrar()
        self.indice_para(True)
        self.ajustar_escape()

    def en_ayuda(self):
        return self.ayuda_abierta and self.ruta in INCLUIDOS

    def guardar(self):
        if not self.editor.document().isModified():
            return True
        if not self.ruta:
            nombre, _ = QFileDialog.getSaveFileName(self, "Guardar", str(Path.home() / "nuevo.md"),
                                                    "Markdown (*.md *.markdown)")
            if not nombre:
                return False
            self.ruta = Path(nombre)
            self.mtime = self.ruta.stat().st_mtime_ns if self.ruta.exists() else None
        if self.ruta.exists() and self.ruta.stat().st_mtime_ns != self.mtime:
            r = QMessageBox.question(self, "VisorMD", "El fichero ha cambiado en el disco. ¿Sobrescribirlo?")
            if r != QMessageBox.StandardButton.Yes:
                return False
        error = self.escribir()
        if error:
            QMessageBox.warning(self, "VisorMD", f"No se ha podido guardar:\n{error}")
        return not error

    def cambiado_en_disco(self):
        """True si otro programa ha modificado, borrado o creado el fichero."""
        if not self.ruta:
            return False
        actual = self.ruta.stat().st_mtime_ns if self.ruta.exists() else None
        return actual != self.mtime

    def guardar_solo(self):
        """Guardado automático: sin preguntas, y nunca encima de cambios ajenos."""
        if not (self.automatico.isChecked() and self.ruta and self.editor.document().isModified()):
            return
        if self.cambiado_en_disco():
            self.avisar_cambios()
        else:
            self.escribir()  # si falla, el punto sigue en el botón

    def revisar_disco(self):
        """Si otro programa ha cambiado el fichero: recarga, o avisa si hay algo sin guardar."""
        if not self.cambiado_en_disco():
            if self.aviso.isHidden():
                return  # lo habitual: ni se toca la interfaz
            self.aviso.hide()
        elif not self.ruta.exists():
            self.aviso.mostrar(existe=False)
        elif not self.editor.document().isModified():
            self.recargar()
        else:
            self.aviso.mostrar(existe=True)
        self.avisar_cambios()

    def recargar(self):
        """Vuelve a leer el fichero, sin mover el sitio en el que se está."""
        try:
            mtime = self.ruta.stat().st_mtime_ns
            datos = self.ruta.read_bytes()
            texto = datos.decode("utf-8").replace("\r\n", "\n")
        except (OSError, UnicodeDecodeError):
            self.aviso.mostrar(existe=self.ruta.exists())  # quizá a medio escribir
            return
        self.mtime = mtime
        self.salto = "\r\n" if b"\r\n" in datos else "\n"
        self.aviso.hide()
        if texto == self.editor.toPlainText():
            self.editor.document().setModified(False)
            return
        posicion, desplazado = self.estado_editor()
        altura = self.altura_lectura()
        self.editor.setPlainText(texto)
        self.editor.document().setModified(False)
        cursor = self.editor.textCursor()
        cursor.setPosition(min(posicion, len(self.editor.toPlainText())))
        self.editor.setTextCursor(cursor)
        self.editor.verticalScrollBar().setValue(desplazado)
        self.editor_dejado = self.estado_editor()
        self.destino = None
        self.altura_pendiente = altura
        self.mostrar()

    def mantener(self):
        """Se queda lo escrito aquí: deja de considerarse ajeno lo que hay en el disco."""
        self.mtime = self.ruta.stat().st_mtime_ns if self.ruta.exists() else None
        self.editor.document().setModified(True)
        self.aviso.hide()
        self.avisar_cambios()
        self.pausa.start()

    def escribir(self):
        """Escribe el documento en su fichero. Devuelve el error, o nada."""
        fichero = QSaveFile(str(self.ruta))
        datos = self.editor.toPlainText().replace("\n", self.salto).encode("utf-8")
        if not (fichero.open(QIODevice.OpenModeFlag.WriteOnly) and fichero.write(datos) == len(datos)
                and fichero.commit()):
            return fichero.errorString() or "error de escritura"
        self.mtime = self.ruta.stat().st_mtime_ns
        self.editor.document().setModified(False)
        self.aviso.hide()
        return ""
