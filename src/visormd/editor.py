"""Editor de texto, con la marca de los saltos de línea de Markdown."""

from .conversor import lineas_con_salto
from .qt import QColor, QPainter, QPlainTextEdit, Qt, QTextCursor
from .tema import colores


class Editor(QPlainTextEdit):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.marcas = False
        self.oscuro = True
        self.saltos = None  # se calcula al pintar y se descarta al cambiar el texto
        self.textChanged.connect(self.olvidar_saltos)

    def olvidar_saltos(self):
        self.saltos = None
        if self.marcas:
            self.viewport().update()

    def paintEvent(self, evento):
        super().paintEvent(evento)
        if not self.marcas:
            return
        if self.saltos is None:
            self.saltos = lineas_con_salto(self.toPlainText())
        ancho = self.fontMetrics().horizontalAdvance("¶")
        seleccion = self.textCursor()
        pintor = QPainter(self.viewport())
        pintor.setFont(self.font())
        bloque = self.firstVisibleBlock()
        while bloque.isValid():
            cursor = QTextCursor(bloque)
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock)
            hueco = self.cursorRect(cursor)
            if hueco.top() > self.viewport().height():
                break
            if bloque.blockNumber() in self.saltos:
                fin = cursor.position()
                marcado = seleccion.selectionStart() <= fin < seleccion.selectionEnd()
                # Se tapa la ¶ que pinta Qt. Si el cursor está ahí, se le dejan sus píxeles
                zona = hueco.adjusted(hueco.width() if seleccion.position() == fin else 0, 0, 0, 0)
                zona.setWidth(ancho)
                pintor.fillRect(zona, QColor(colores(self.oscuro)["seleccion" if marcado else "fondo"]))
                pintor.setPen(QColor(colores(self.oscuro)["texto"]))  # como las demás marcas
                pintor.drawText(zona, Qt.AlignmentFlag.AlignCenter, "↵")
            bloque = bloque.next()
        pintor.end()
