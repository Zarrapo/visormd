"""Editor de texto, con números de línea y caracteres no imprimibles."""

from .conversor import lineas_con_salto
from .qt import QColor, QPainter, QPlainTextEdit, QSyntaxHighlighter, Qt, QTextCharFormat, QTextCursor, QWidget
from .tema import colores


AIRE_ARRIBA, AIRE_LADOS = 12, 6  # margen alrededor del texto


class Numeros(QWidget):
    """Columna de números, a la izquierda del texto."""

    def paintEvent(self, evento):
        self.parent().pintar_numeros(self)


class Espacios(QSyntaxHighlighter):
    """Atenúa espacios y tabuladores: Qt dibuja sus marcas con el color del carácter."""

    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def highlightBlock(self, texto):
        formato = QTextCharFormat()
        formato.setForeground(QColor(colores(self.editor.oscuro)["tenue"]))
        for i, caracter in enumerate(texto):
            if caracter in " \t":
                self.setFormat(i, 1, formato)


class Editor(QPlainTextEdit):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.marcas = False
        self.oscuro = True
        self.aire_abajo = 0  # lo que ocupa la franja de búsqueda
        self.saltos = None  # se calcula al pintar y se descarta al cambiar el texto
        self.textChanged.connect(self.olvidar_saltos)
        self.espacios = Espacios(self)  # sin documento mientras no se piden las marcas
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

    def poner_marcas(self, ver):
        self.marcas = ver
        self.espacios.setDocument(self.document() if ver else None)
        self.viewport().update()

    def poner_tema(self, oscuro):
        self.oscuro = oscuro
        if self.marcas:
            self.espacios.rehighlight()
        self.numeros.update()

    def reservar_abajo(self, alto):
        self.aire_abajo = alto
        self.ajustar_margenes()

    def ancho_numeros(self):
        cifras = max(len(str(self.blockCount())), 2)
        return self.fontMetrics().horizontalAdvance("9" * cifras) + 16 if self.con_numeros else 0

    def ajustar_margenes(self):
        self.setViewportMargins(AIRE_LADOS + self.ancho_numeros(), AIRE_ARRIBA, AIRE_LADOS, self.aire_abajo)
        self.colocar_numeros()

    def colocar_numeros(self):
        borde = self.contentsRect()
        self.numeros.setGeometry(borde.left(), borde.top() + AIRE_ARRIBA, self.ancho_numeros(),
                                 borde.height() - AIRE_ARRIBA - self.aire_abajo)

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
        pintor = QPainter(self.viewport())
        pintor.setFont(self.font())
        pintor.setPen(QColor(colores(self.oscuro)["tenue"]))
        bloque = self.firstVisibleBlock()
        while bloque.isValid() and bloque.next().isValid():  # la última línea no tiene final
            cursor = QTextCursor(bloque)
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock)
            hueco = self.cursorRect(cursor)
            if hueco.top() > self.viewport().height():
                break
            pintor.drawText(hueco.left(), hueco.top(), 4 * hueco.height(), hueco.height(),
                            Qt.AlignmentFlag.AlignVCenter, "↵" if bloque.blockNumber() in self.saltos else "¶")
            bloque = bloque.next()
        pintor.end()
