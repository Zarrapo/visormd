"""Franja de búsqueda al pie del documento, en la vista y en el editor.

Mientras está abierta se reserva su altura al final del documento, para que no tape nada.
"""

import json

from .qt import (QAction, QApplication, QColor, QEvent, QFrame, QHBoxLayout, QKeySequence, QLabel, QLineEdit, Qt,
                 QTextCharFormat, QTextCursor, QTextEdit, QToolButton)
from .tema import colores

# Marca las coincidencias en la vista y devuelve cuántas hay y la primera a la vista. La búsqueda
# del motor web no admite otros colores
_HALLAR = """((texto) => {
    const trozos = [], nodos = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let todo = '', nodo;
    while (nodo = nodos.nextNode()) { trozos.push([todo.length, nodo]); todo += nodo.data; }
    const patron = texto.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&').replace(/ +/g, '\\\\s+');
    const sitio = (pos) => {
        let i = trozos.length - 1;
        while (trozos[i][0] > pos) i--;
        return [trozos[i][1], pos - trozos[i][0]];
    };
    window.hallados = Array.from(todo.matchAll(new RegExp(patron, 'giu')), (m) => {
        const rango = new Range();
        rango.setStart(...sitio(m.index));
        const [fin, hasta] = sitio(m.index + m[0].length - 1);
        rango.setEnd(fin, hasta + 1);
        return rango;
    });
    const primero = hallados.findIndex((r) => r.getBoundingClientRect().top >= 0);
    return JSON.stringify([hallados.length, Math.max(primero, 0)]);
})(%s)"""
_SENALAR = """((n, alto) => {
    document.documentElement.style.paddingBottom = alto + 'px';
    CSS.highlights.set('otras', new Highlight(...hallados.filter((_, i) => i !== n)));
    CSS.highlights.set('actual', new Highlight(...hallados.slice(n, n + 1)));
    const caja = hallados[n] && hallados[n].getBoundingClientRect();
    if (caja && (caja.top < 0 || caja.bottom > innerHeight - alto)) scrollBy(0, caja.top - innerHeight / 2);
})(%d, %d)"""
_BORRAR = "document.documentElement.style.paddingBottom = ''; window.CSS && CSS.highlights.clear()"
_MARGEN = 10  # de la franja al borde


class Busqueda(QFrame):
    def __init__(self, ventana, contenedor):
        super().__init__(contenedor, objectName="busqueda")
        self.ventana = ventana
        self.coincidencias, self.actual = [], 0  # en el editor, los cursores; en la vista, cuántas
        self.total = 0
        self.campo = QLineEdit()
        self.campo.setFixedWidth(210)
        self.cuenta = QLabel()
        fila = QHBoxLayout(self)
        fila.setContentsMargins(6, 5, 6, 5)
        fila.setSpacing(6)
        fila.addWidget(self.campo)
        fila.addWidget(self.cuenta)
        for texto, ayuda, funcion in (("↑", "Anterior (Mayús+Intro)", lambda: self.avanzar(-1)),
                                      ("↓", "Siguiente (Intro)", lambda: self.avanzar(1)),
                                      ("✕", "Cerrar (Esc)", self.cerrar)):
            boton = QToolButton(text=texto)
            boton.setToolTip(ayuda)
            boton.clicked.connect(lambda _=False, f=funcion: f())
            fila.addWidget(boton)
        self.campo.textChanged.connect(lambda *_: self.buscar())
        self.campo.returnPressed.connect(lambda: self.avanzar(
            -1 if QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier else 1))
        # Esc cierra esté donde esté el foco, y solo mientras la franja está abierta
        self.escape = QAction(ventana)
        self.escape.setShortcut(QKeySequence("Esc"))
        self.escape.triggered.connect(lambda _=False: self.cerrar())
        self.escape.setEnabled(False)
        ventana.addAction(self.escape)
        ventana.paginas.installEventFilter(self)  # para seguir su tamaño y su sitio
        self.hide()

    def eventFilter(self, objeto, evento):
        if evento.type() in (QEvent.Type.Resize, QEvent.Type.Move):
            self.colocar()
        return False

    def colocar(self):
        self.adjustSize()
        zona = self.ventana.paginas.geometry()
        barra = self.ventana.editor.horizontalScrollBar()
        hueco = barra.height() if self.ventana.modo.isChecked() and barra.isVisible() else 0
        # 24: la barra de desplazamiento vertical
        self.move(zona.right() - self.width() - 24, zona.bottom() - self.height() - _MARGEN - hueco)

    def alto_reservado(self):
        return self.height() + 2 * _MARGEN

    def abrir(self):
        self.show()
        self.raise_()
        self.ventana.botones["buscar"].setChecked(True)
        self.escape.setEnabled(True)
        self.colocar()
        self.campo.setFocus()
        self.campo.selectAll()
        self.buscar()

    def cerrar(self):
        if self.isHidden():
            return
        self.hide()
        self.ventana.botones["buscar"].setChecked(False)
        self.escape.setEnabled(False)
        self.borrar()
        (self.ventana.editor if self.ventana.modo.isChecked() else self.ventana.vista).setFocus()

    def borrar(self):
        self.ventana.vista.page().runJavaScript(_BORRAR)
        self.ventana.editor.setExtraSelections([])
        self.ventana.editor.reservar_abajo(0)
        self.coincidencias, self.total = [], 0

    def repetir(self):
        """Tras cambiar de modo o recargar la vista."""
        if not self.isHidden():
            self.buscar()

    def repetir_al_escribir(self):
        if not self.isHidden() and self.ventana.modo.isChecked():
            self.buscar(mover=False)  # sin llevarse el cursor de donde se escribe

    def buscar(self, mover=True):
        texto = self.campo.text()
        self.borrar()
        if self.ventana.modo.isChecked():
            self.ventana.editor.reservar_abajo(self.alto_reservado())
        if not texto:
            self.poner_cuenta()
        elif self.ventana.modo.isChecked():
            documento = self.ventana.editor.document()
            hallada = documento.find(texto)
            while not hallada.isNull():
                self.coincidencias.append(hallada)
                hallada = documento.find(texto, hallada)
            self.total = len(self.coincidencias)
            desde = self.ventana.editor.textCursor().selectionStart()
            self.actual = next((i for i, c in enumerate(self.coincidencias) if c.selectionStart() >= desde), 0)
            self.senalar(mover)
        else:
            def contar(respuesta):
                # La respuesta llega después: puede que ya se busque otra cosa
                if respuesta and texto == self.campo.text() and not self.isHidden():
                    self.total, self.actual = json.loads(respuesta)
                    self.senalar(True)

            self.ventana.vista.page().runJavaScript(_HALLAR % json.dumps(texto), 0, contar)

    def avanzar(self, paso):
        if self.total:
            self.actual = (self.actual + paso) % self.total
            self.senalar(True)

    def senalar(self, mover):
        if not self.ventana.modo.isChecked():
            self.ventana.vista.page().runJavaScript(_SENALAR % (self.actual, self.alto_reservado()))
        else:
            self.marcar_editor(mover)
        self.poner_cuenta()

    def marcar_editor(self, mover):
        editor, paleta, marcas = self.ventana.editor, colores(self.ventana.oscuro), []
        for i, cursor in enumerate(self.coincidencias):
            formato = QTextCharFormat()
            formato.setBackground(QColor(paleta["marca" if i == self.actual else "hallado"]))
            formato.setForeground(QColor(paleta["actual_texto" if i == self.actual else "texto"]))
            marca = QTextEdit.ExtraSelection()
            marca.cursor, marca.format = cursor, formato
            marcas.append(marca)
        editor.setExtraSelections(marcas)
        if mover and self.coincidencias:
            cursor = QTextCursor(self.coincidencias[self.actual])
            cursor.setPosition(cursor.selectionStart())  # al repetir, se sigue en la misma
            editor.setTextCursor(cursor)
            editor.ensureCursorVisible()

    def poner_cuenta(self):
        actual = self.actual + 1 if self.total else 0
        self.cuenta.setText(f"{actual} de {self.total}" if self.campo.text() else "")
        self.colocar()
