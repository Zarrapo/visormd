"""Arranque de la aplicación."""

import os
import sys
from pathlib import Path

if not __package__:  # ejecutado como «python3 src/visormd»
    sys.path[0] = str(Path(__file__).resolve().parent.parent)

from visormd.qt import QApplication, QIcon

from visormd.ventana import Ventana


def preparar_entorno(entorno):
    """Define ya las variables que el motor web añadiría con sus hilos en marcha.

    Añadir una variable mueve la lista de sitio en memoria, y si otro hilo la está
    leyendo en ese momento el programa se cae al arrancar.
    """
    entorno.setdefault("force_s3tc_enable", "true")
    if entorno.get("WAYLAND_DISPLAY") and entorno.get("QT_QPA_PLATFORM", "wayland").startswith("wayland"):
        entorno.setdefault("EGL_PLATFORM", "wayland")


def main():
    preparar_entorno(os.environ)
    app = QApplication(sys.argv)
    app.setApplicationName("VisorMD")
    app.setDesktopFileName("visormd")
    app.setWindowIcon(QIcon.fromTheme("markdown"))
    ventana = Ventana()
    ventana.show()
    if len(app.arguments()) > 1:
        ventana.abrir(Path(app.arguments()[1]))
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
