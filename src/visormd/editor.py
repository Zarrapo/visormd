"""Editor de texto, con números de línea, caracteres no imprimibles y resaltado de Markdown."""

import re

from .conversor import lineas_con_salto
from .qt import QColor, QPainter, QPlainTextEdit, Qt, QTextCursor, QWidget
from .resaltado import _CITA, _RAYA, Resaltado
from .tema import colores


AIRE_ARRIBA, AIRE_LADOS = 12, 6  # margen alrededor del texto
# Sangría y, si es un elemento de lista, marca, número, cierre del número, hueco y casilla
_ELEMENTO = re.compile(r"([ \t]*)(?:([-*+]|(\d{1,9})([.)]))([ \t]+)(\[[ xX]\](?:[ \t]+|$))?)?")


def _partes(linea):
    """La cita de una línea, o nada, y el resto descompuesto como elemento de lista."""
    cita = _CITA.match(linea)
    cita = cita.group() if cita else ""
    resto = linea[len(cita):]
    return cita, _ELEMENTO.match("" if _RAYA.match(resto) else resto)


class Numeros(QWidget):
    """Columna de números, a la izquierda del texto."""

    def paintEvent(self, evento):
        self.parent().pintar_numeros(self)


class Editor(QPlainTextEdit):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.marcas = False
        self.alinear = True  # columnas de las tablas, solo en pantalla
        self.oscuro = True
        self.aire_abajo = 0  # lo que ocupa la franja de búsqueda
        self.saltos = None  # se calcula al pintar y se descarta al cambiar el texto
        self.textChanged.connect(self.olvidar_saltos)
        self.ancho_medido = 0
        self.resaltado = Resaltado(self)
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
        self.resaltado.repintar()
        self.viewport().update()

    def poner_tema(self, oscuro):
        self.oscuro = oscuro
        self.resaltado.repintar()
        self.numeros.update()

    def alinear_tablas(self, ver):
        self.alinear = ver
        self.resaltado.revisar()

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

    def keyPressEvent(self, evento):
        tecla, teclas = evento.key(), Qt.KeyboardModifier
        sin_mas = evento.modifiers() in (teclas.NoModifier, teclas.KeypadModifier)
        mayusculas = bool(evento.modifiers() & teclas.ShiftModifier)
        if not self.isReadOnly():
            if tecla in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                if sin_mas and self.continuar_lista():
                    return
                if mayusculas:  # Qt metería un separador que no abre línea nueva en el documento
                    self.textCursor().insertBlock()
                    self.ensureCursorVisible()
                    return
            elif tecla == Qt.Key.Key_Tab and sin_mas and self.anidar(1):
                return
            elif tecla == Qt.Key.Key_Backtab and self.anidar(-1):
                return
        super().keyPressEvent(evento)

    def en_codigo(self, bloque):
        """Si la línea abre un bloque de código o está dentro de uno, según el resaltado."""
        return bloque.userState() > 0 or bloque.previous().userState() > 0

    def continuar_lista(self):
        """Intro en una lista o una cita. Devuelve False si la línea no es ninguna de las dos."""
        cursor = self.textCursor()
        bloque = self.document().findBlock(cursor.selectionStart())
        cita, elemento = _partes(bloque.text())
        sangria, marca, numero, cierre, hueco, casilla = elemento.groups()
        inicio = len(cita) + elemento.end()
        if not (cita or marca) or self.en_codigo(bloque) or cursor.selectionStart() - bloque.position() < inicio:
            return False
        cursor.beginEditBlock()  # un solo paso al deshacer
        if not cursor.hasSelection() and not bloque.text()[inicio:].strip():
            # Elemento vacío: se quita la marca, y dentro de una cita esta se conserva
            cursor.setPosition(bloque.position() + (len(cita) if marca else 0))
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
            cursor.removeSelectedText()
        else:
            cursor.removeSelectedText()
            while self.document().characterAt(cursor.position()) in (" ", "\t"):
                cursor.deleteChar()
            nuevo = cita
            if marca:
                nuevo += sangria + (f"{int(numero) + 1}{cierre}" if numero else marca) + hueco
                nuevo += "[ ] " if casilla else ""
            cursor.insertBlock()
            cursor.insertText(nuevo)
        cursor.endEditBlock()
        self.setTextCursor(cursor)
        self.ensureCursorVisible()
        return True

    def anidar(self, sentido):
        """Tab y Mayús+Tab en un elemento de lista. Devuelve False fuera de una lista."""
        cursor = self.textCursor()
        bloque = self.document().findBlock(cursor.selectionStart())
        cita, elemento = _partes(bloque.text())
        if (not elemento.group(2) or self.en_codigo(bloque)
                or self.document().findBlock(cursor.selectionEnd()) != bloque):
            return False
        actual = len(elemento.group(1))
        # Anidar: bajo la marca del elemento anterior. Desanidar: a la altura del que lo contiene
        nueva = actual if sentido > 0 else 0
        anterior = bloque.previous()
        while anterior.isValid():
            otra_cita, otro = _partes(anterior.text())
            if otra_cita.count(">") != cita.count(">"):
                break
            if otro.group(2):
                sangria = len(otro.group(1))
                if sentido > 0 and sangria <= actual:
                    nueva = max(actual, otro.end(5))
                    break
                if sentido < 0 and sangria < actual:
                    nueva = sangria
                    break
            elif not otro.group(1) and anterior.text()[len(otra_cita):].strip():
                break  # un párrafo sin sangría termina la lista
            anterior = anterior.previous()
        if nueva != actual:
            cursor = QTextCursor(bloque)
            cursor.setPosition(bloque.position() + len(cita))
            cursor.setPosition(bloque.position() + len(cita) + actual, QTextCursor.MoveMode.KeepAnchor)
            cursor.insertText(" " * nueva)
        return True

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self.colocar_numeros()
        if self.viewport().width() != self.ancho_medido:  # una tabla puede dejar de caber, o volver
            self.ancho_medido = self.viewport().width()
            self.resaltado.revisar()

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
