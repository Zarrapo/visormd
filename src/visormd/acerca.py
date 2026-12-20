"""Cuadro «Acerca de»: versión, ayuda, licencia y repositorio."""

from . import __version__
from .qt import QDialog, QLabel, Qt, QVBoxLayout
from .revision import revision

REPOSITORIO = "github.com/Zarrapo/visormd"


class Acerca(QDialog):
    def __init__(self, ventana, enlace):
        super().__init__(ventana, objectName="acerca")
        self.setWindowTitle("Acerca de VisorMD")
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        tipo = Qt.WindowType
        self.setWindowFlags(tipo.Dialog | tipo.CustomizeWindowHint | tipo.WindowTitleHint | tipo.WindowCloseButtonHint)
        columna = QVBoxLayout(self)
        columna.setContentsMargins(36, 26, 36, 26)
        columna.setSpacing(6)
        def vinculo(ruta, texto):
            return f'<a href="https://{REPOSITORIO}{ruta}" style="color:{enlace}">{texto}</a>'

        commit, fecha = revision() or ("", "")
        version = f"Versión {__version__}" + (f" ({commit})<br>{fecha}" if commit else "")
        for nombre, texto in (("nombre", "VisorMD"),
                              ("version", version),
                              ("ayuda", vinculo("/blob/main/AYUDA.md", "Ayuda")),
                              ("licencia", vinculo("/blob/main/LICENSE", "Licencia MIT")),
                              ("repositorio", vinculo("", REPOSITORIO))):
            etiqueta = QLabel(texto, objectName=nombre)
            etiqueta.setAlignment(Qt.AlignmentFlag.AlignCenter)
            etiqueta.setOpenExternalLinks(True)  # en el navegador del sistema
            columna.addWidget(etiqueta)
        # De tamaño fijo: es lo que hace que KWin no ofrezca maximizar
        columna.setSizeConstraint(QVBoxLayout.SizeConstraint.SetFixedSize)
