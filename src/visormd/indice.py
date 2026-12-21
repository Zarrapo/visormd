"""Dibujo del índice: sangrado según el nivel escrito y marca de error."""

from .qt import QColor, QPainter, QStyledItemDelegate, QStyleOptionViewItem, Qt, QTreeWidget

ROL_SALTO = Qt.ItemDataRole.UserRole + 2  # niveles que faltan por encima del título
ROL_AVISO = Qt.ItemDataRole.UserRole + 3  # causas del error, o nada
HUECO_MARCA = 14


class Arbol(QTreeWidget):
    """Índice con aire alrededor de los títulos pero con la barra a todo el alto y al borde."""

    MARGENES = (8, 15, 0, 8)  # izquierda, arriba, derecha, abajo

    def updateGeometries(self):
        # El árbol fija sus márgenes a cero cada vez que se recoloca
        super().updateGeometries()
        if self.viewportMargins().left() != self.MARGENES[0]:
            self.setViewportMargins(*self.MARGENES)


class Sangrado(QStyledItemDelegate):
    """El árbol sangra por dependencia; aquí se añade lo que falte hasta el nivel escrito."""

    def __init__(self, arbol, marcar, color):
        super().__init__(arbol)
        self.marcar = marcar  # () -> True si las marcas están a la vista
        self.color = color    # () -> color de la marca

    def paint(self, pintor, opcion, indice):
        opcion = QStyleOptionViewItem(opcion)
        opcion.rect.setLeft(opcion.rect.left() + (indice.data(ROL_SALTO) or 0) * self.parent().indentation())
        if not (indice.data(ROL_AVISO) and self.marcar()):
            super().paint(pintor, opcion, indice)
            return
        x, y = opcion.rect.left(), opcion.rect.center().y()
        opcion.rect.setLeft(x + HUECO_MARCA)
        super().paint(pintor, opcion, indice)
        pintor.save()
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        pintor.setPen(Qt.PenStyle.NoPen)
        pintor.setBrush(QColor(self.color()))
        pintor.drawEllipse(x + 2, y - 3, 8, 8)
        pintor.restore()
