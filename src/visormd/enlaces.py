"""Estado de los enlaces de la vista y destino del que está bajo el puntero.

El estado dura lo que la ventana: no se guarda ningún registro de lo visitado.
"""

import json
from pathlib import Path

from .qt import QLabel, Qt, QUrl

# Devuelve las direcciones como texto: las listas no llegan de vuelta desde el motor web
_DIRECCIONES = "JSON.stringify(Array.from(document.links, a => a.href))"
_MARCAR = """(clases => Array.from(document.links).forEach((a, i) => {
    a.classList.remove('usado', 'roto');
    if (clases[i]) a.classList.add(clases[i]);
}))(%s)"""


class Enlaces:
    def __init__(self, ventana):
        self.ventana = ventana
        self.estado = {}  # (documento o None, dirección) -> «usado» o «roto»
        self.destino = QLabel(ventana.vista, objectName="destino")
        self.destino.setTextFormat(Qt.TextFormat.PlainText)  # la dirección la escribe el documento
        self.destino.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.destino.hide()

    def es_apartado(self, url):
        """True si lleva a un apartado del propio documento."""
        return url.isLocalFile() and url.hasFragment() and Path(url.toLocalFile()) == self.ventana.carpeta()

    def clave(self, url):
        # «#apartado» es la misma dirección en todos los documentos de una carpeta
        documento = self.ventana.ruta if self.es_apartado(url) else None
        return documento, bytes(url.toEncoded())

    def anotar(self, url, valido):
        self.estado[self.clave(url)] = "usado" if valido else "roto"
        self.pintar()

    def anotar_apartado(self, url):
        """Anota un salto dentro del documento: roto si el apartado no está."""
        if not self.es_apartado(url):
            return
        url = QUrl(url)  # la respuesta llega después: se guarda una copia
        self.ventana.vista.page().runJavaScript(f"!!document.getElementById({json.dumps(url.fragment())})", 0,
                                                lambda existe: self.anotar(url, existe))

    def pintar(self):
        pagina = self.ventana.vista.page()

        def marcar(direcciones):
            if direcciones:
                clases = [self.estado.get(self.clave(QUrl(d)), "") for d in json.loads(direcciones)]
                pagina.runJavaScript(_MARCAR % json.dumps(clases))

        pagina.runJavaScript(_DIRECCIONES, 0, marcar)

    def texto(self, direccion):
        url = QUrl(direccion)
        if not direccion or url.scheme() == "copiar":
            return ""
        if self.es_apartado(url):
            return "#" + url.fragment()
        if not url.isLocalFile():
            return url.toDisplayString()
        ruta, casa = url.toLocalFile(), str(Path.home())
        if ruta.startswith(casa + "/"):
            ruta = "~" + ruta[len(casa):]
        return f"{ruta}#{url.fragment()}" if url.hasFragment() else ruta

    def sobrevolar(self, direccion):
        texto = self.texto(direccion)
        if not texto:
            self.destino.hide()
            return
        vista, etiqueta = self.ventana.vista, self.destino
        ancho = max(vista.width() * 4 // 5, 100)
        etiqueta.setText(etiqueta.fontMetrics().elidedText(texto, Qt.TextElideMode.ElideMiddle, ancho - 24))
        etiqueta.adjustSize()
        etiqueta.move(0, vista.height() - etiqueta.height())
        etiqueta.show()
        etiqueta.raise_()
