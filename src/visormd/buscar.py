"""Franja de búsqueda al pie del documento, en la vista y en el editor; en este, también reemplaza.

Mientras está abierta se reserva su altura al final del documento, para que no tape nada.
"""

import json

from .iconos import icono
from .qt import (QAction, QApplication, QColor, QEvent, QFrame, QGridLayout, QHBoxLayout, QKeySequence, QLabel, QLineEdit, QSize,
                 Qt, QTextCharFormat, QTextCursor,
                 QTextEdit, QToolButton)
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
# De los campos: un texto pegado por error, repetido por «Todo», dejaba la aplicación sin respuesta
_MAXIMO = 100


class Busqueda(QFrame):
    def __init__(self, ventana, contenedor):
        super().__init__(contenedor, objectName="busqueda")
        self.ventana = ventana
        self.coincidencias, self.actual = [], 0  # en el editor, los cursores; en la vista, cuántas
        self.total = 0
        self.campo = QLineEdit(placeholderText="Buscar")
        self.campo.setFixedWidth(240)
        self.nuevo = QLineEdit(placeholderText="Reemplazar por")
        self.cuenta = QLabel()
        rejilla = QGridLayout(self)
        rejilla.setContentsMargins(6, 5, 6, 5)
        rejilla.setSpacing(6)

        def boton(texto, ayuda, funcion, destino=None, *sitio):
            nuevo = QToolButton(text=texto)
            nuevo.setToolTip(ayuda)
            nuevo.clicked.connect(lambda _=False: funcion())
            (rejilla if destino is None else destino).addWidget(nuevo, *sitio)
            return nuevo

        self.borrados = []  # el retroceso de cada campo, solo mientras tiene texto
        for campo in (self.campo, self.nuevo):
            borrado = campo.addAction(icono("borrar"), QLineEdit.ActionPosition.TrailingPosition)
            borrado.setToolTip("Borrar")
            borrado.setVisible(False)
            borrado.triggered.connect(lambda _=False, c=campo: (c.clear(), c.setFocus()))
            campo.textChanged.connect(lambda texto, a=borrado: a.setVisible(bool(texto)))
            campo.setMaxLength(_MAXIMO)
            campo.textChanged.connect(lambda texto, c=campo: self.avisar_lleno(c))
            self.borrados.append(borrado)
        self.desplegado = False
        self.flecha = boton("", "Reemplazar (Ctrl+H)", self.alternar, None, 0, 0)
        rejilla.addWidget(self.campo, 0, 1)
        rejilla.addWidget(self.cuenta, 0, 2)
        grupo = QHBoxLayout()
        grupo.setSpacing(1)  # la línea que separa las dos flechas
        rejilla.addLayout(grupo, 0, 3)
        self.iconos = {"anterior": boton("", "Anterior (Mayús+Intro)", lambda: self.avanzar(-1), grupo),
                       "siguiente": boton("", "Siguiente (Intro)", lambda: self.avanzar(1), grupo),
                       "cerrar": boton("", "Cerrar (Esc)", self.cerrar, None, 0, 4)}
        for control in (self.flecha, *self.iconos.values()):
            control.setIconSize(QSize(16, 16))
        self.flecha.setIconSize(QSize(18, 18))
        self.nuevo.setFixedWidth(240)
        self.nuevo.returnPressed.connect(lambda: (
            self.reemplazar_todo if QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier
            else self.reemplazar)())
        rejilla.addWidget(self.nuevo, 1, 1)
        acciones = QHBoxLayout()
        acciones.setSpacing(1)
        rejilla.addLayout(acciones, 1, 3)  # bajo las flechas
        sustituir = boton("", "Reemplazar (Intro)", self.reemplazar, acciones)
        todo = boton("", "Reemplazar todo (Mayús+Intro)", self.reemplazar_todo, acciones)
        self.fila_reemplazar = [self.nuevo, sustituir, todo]
        self.iconos.update(sustituir=sustituir, sustituir_todo=todo)
        self.adorno = QLabel(alignment=Qt.AlignmentFlag.AlignCenter)  # junto al campo; no se pulsa
        rejilla.addWidget(self.adorno, 1, 0)
        for control in (self.flecha, self.iconos["cerrar"]):
            control.setFixedWidth(32)
        for control in (sustituir, todo):
            control.setIconSize(QSize(18, 18))
        # Cada pareja, unida sobre un fondo común
        for izquierdo, derecho in ((self.iconos["anterior"], self.iconos["siguiente"]), (sustituir, todo)):
            izquierdo.setObjectName("izquierdo")
            derecho.setObjectName("derecho")
            for control in (izquierdo, derecho):
                control.setFixedWidth(32)  # los dos grupos, del mismo ancho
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

    def avisar_lleno(self, campo):
        """Al llegar al máximo, lo que se escriba o pegue de más se pierde: se marca el borde."""
        campo.setProperty("lleno", len(campo.text()) >= _MAXIMO)
        campo.style().unpolish(campo)
        campo.style().polish(campo)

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

    def editable(self):
        return self.ventana.modo.isChecked() and not self.ventana.editor.isReadOnly()

    def disponer(self):
        """La flecha y la fila de reemplazar, solo sobre un documento que se está editando."""
        editable = self.editable()
        self.flecha.setVisible(editable)
        def dibujo(nombre, control):
            lado = round(control.iconSize().width() * self.devicePixelRatioF())
            control.setIcon(icono(nombre, self.ventana.oscuro, lado=lado))

        adorno = icono("reemplazar", color=colores(self.ventana.oscuro)["indice3"])
        self.adorno.setPixmap(adorno.pixmap(QSize(18, 18), self.devicePixelRatioF()))
        for borrado in self.borrados:
            borrado.setIcon(icono("borrar", lado=round(16 * self.devicePixelRatioF()),
                                  color=colores(self.ventana.oscuro)["indice3"]))
        dibujo("plegar" if self.desplegado else "reemplazar", self.flecha)
        for nombre, control in self.iconos.items():
            dibujo(nombre, control)
        for control in (self.adorno, *self.fila_reemplazar):
            control.setVisible(editable and self.desplegado)
        self.layout().activate()
        self.adjustSize()

    def alternar(self):
        self.desplegado = not self.desplegado
        self.buscar(mover=False)

    def abrir(self, reemplazar=False):
        self.desplegado = self.desplegado or reemplazar and self.editable()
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
        self.desplegado = False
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
        self.disponer()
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

    def reemplazar(self):
        """Sustituye la coincidencia marcada y pasa a la siguiente."""
        if not (self.total and self.editable()):
            return
        cursor = QTextCursor(self.coincidencias[self.actual])
        cursor.beginEditBlock()  # un paso propio al deshacer
        cursor.insertText(self.nuevo.text())
        cursor.endEditBlock()
        self.ventana.editor.setTextCursor(cursor)  # se sigue detrás de lo escrito
        self.buscar()

    def reemplazar_todo(self):
        if not (self.total and self.editable()):
            return
        hallados, texto = list(reversed(self.coincidencias)), self.nuevo.text()
        conjunto = self.ventana.editor.textCursor()
        conjunto.beginEditBlock()  # se deshace de una vez
        for hallado in hallados:
            QTextCursor(hallado).insertText(texto)
        conjunto.endEditBlock()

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
        # Sin coincidencias, lo que actúa sobre ellas queda atenuado
        for control in (self.iconos["anterior"], self.iconos["siguiente"], *self.fila_reemplazar[1:]):
            control.setEnabled(bool(self.total))
        actual = self.actual + 1 if self.total else 0
        self.cuenta.setText(f"{actual} de {self.total}" if self.campo.text() else "")
        self.colocar()
