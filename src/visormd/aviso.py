"""Franja que avisa de que el fichero ha cambiado en el disco."""

from .qt import QFrame, QHBoxLayout, QLabel, QPushButton


class Aviso(QFrame):
    def __init__(self, recargar, mantener):
        super().__init__(objectName="aviso")
        fila = QHBoxLayout(self)
        fila.setContentsMargins(16, 8, 12, 8)
        self.texto = QLabel()
        fila.addWidget(self.texto, 1)
        self.recargar = QPushButton("Recargar", clicked=lambda *_: recargar())
        self.recargar.setToolTip("Carga la versión del disco y descarta los cambios sin guardar")
        self.mantener = QPushButton("Conservar cambios", clicked=lambda *_: mantener())
        self.mantener.setToolTip("El siguiente guardado sustituye la versión del disco")
        fila.addWidget(self.recargar)
        fila.addWidget(self.mantener)
        self.hide()

    def mostrar(self, existe):
        """Si el fichero ya no existe, no hay nada que recargar."""
        self.texto.setText("El fichero ha cambiado en el disco." if existe
                           else "El fichero ya no existe en el disco.")
        self.recargar.setVisible(existe)
        self.show()
