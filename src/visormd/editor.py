"""Editor de texto, con números de línea y la marca de los saltos de Markdown."""

from .conversor import lineas_con_salto
from .qt import QColor, QPainter, QPlainTextEdit, Qt, QTextCursor, QWidget
from .tema import colores


AIRE_ARRIBA, AIRE_LADOS = 12, 6  # margen alrededor del texto


class Numeros(QWidget):
    """Columna de números, a la izquierda del texto."""

    def paintEvent(self, evento):
        self.parent().pintar_numeros(self)


class Editor(QPlainTextEdit):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.marcas = False
        self.oscuro = True
        self.saltos = None  # se calcula al pintar y se descarta al cambiar el texto
        self.textChanged.connect(self.olvidar_saltos)
        self.numeros = Numeros(self)
        self.numeros.hide()
        self.con_numeros = False
        self.blockCountChanged.connect(lambda *_: self.ajustar_margenes())
        self.updateRequest.connect(lambda *_: self.numeros.update())
        self.ajustar_margenes()

    def ver_numeros(self, ver):
        self.con_numeros = ver
        self.numeros.setVisible(ver)
        self.ajustar_margenes()

    def ancho_numeros(self):
        cifras = max(len(str(self.blockCount())), 2)
        return self.fontMetrics().horizontalAdvance("9" * cifras) + 16 if self.con_numeros else 0

    def ajustar_margenes(self):
        self.setViewportMargins(AIRE_LADOS + self.ancho_numeros(), AIRE_ARRIBA, AIRE_LADOS, 0)
        self.colocar_numeros()

    def colocar_numeros(self):
        borde = self.contentsRect()
        self.numeros.setGeometry(borde.left(), borde.top() + AIRE_ARRIBA, self.ancho_numeros(),
                                 borde.height() - AIRE_ARRIBA)

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self.colocar_numeros()

    def pintar_numeros(self, columna):
        pintor = QPainter(columna)
        pintor.fillRect(columna.rect(), QColor(colores(self.oscuro)["fondo"]))
        pintor.setFont(self.font())
        pintor.setPen(QColor(colores(self.oscuro)["indice3"]))
        bloque = self.firstVisibleBlock()
        while bloque.isValid():
            fila = self.cursorRect(QTextCursor(bloque))  # la primera si la línea se parte
            if fila.top() > columna.height():
                break
            pintor.drawText(0, fila.top(), columna.width() - 8, fila.height(),
                            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                            str(bloque.blockNumber() + 1))
            bloque = bloque.next()
        pintor.end()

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
