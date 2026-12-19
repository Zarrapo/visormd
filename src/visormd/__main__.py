"""Arranque de la aplicación."""

import sys
from pathlib import Path

if not __package__:  # ejecutado como «python3 src/visormd»
    sys.path[0] = str(Path(__file__).resolve().parent.parent)

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from visormd.tema import ESTILO
from visormd.ventana import Ventana


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("VisorMD")
    app.setDesktopFileName("visormd")
    app.setStyleSheet(ESTILO)
    app.setWindowIcon(QIcon.fromTheme("markdown"))
    ventana = Ventana()
    ventana.show()
    if len(app.arguments()) > 1:
        ventana.abrir(Path(app.arguments()[1]))
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
