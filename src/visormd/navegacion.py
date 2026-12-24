"""Enlaces, apartados y el recorrido de atrás y adelante."""

import json
from pathlib import Path

from .conversor import tiene_apartado
from .destinos import abrir_fuera, se_abre, se_abre_fuera
from .documentos import AYUDA, INCLUIDOS
from .qt import QDesktopServices, QTimer, QUrl, QWebEnginePage, QWebEngineSettings


# Los saltos dentro del documento se atienden aquí, para saber desde dónde se dan. El documento no
# puede ejecutar código, así que el aviso solo puede venir de esta función
ESCUCHAR_SALTOS = """document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a) return;
    e.preventDefault();
    console.log('visormd:apartado:' + scrollY + ':' + a.href);
}, true)"""
# Lleva a un título o a un ancla escrita en HTML, y dice si existe
SALTAR = """(n => { const d = document.getElementById(n) || document.getElementsByName(n)[0];
    if (d) d.scrollIntoView(); return !!d; })(%s)"""


class Pagina(QWebEnginePage):
    def __init__(self, ventana):
        super().__init__(ventana)
        self.ventana = ventana
        # El documento es local y lleva imágenes de internet y del disco: hacen falta los dos
        # permisos, porque activando solo el primero dejan de cargarse las del disco
        for permiso in ("LocalContentCanAccessRemoteUrls", "LocalContentCanAccessFileUrls"):
            self.settings().setAttribute(getattr(QWebEngineSettings.WebAttribute, permiso), True)

    def acceptNavigationRequest(self, url, tipo, principal):
        if tipo != QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
            # Solo se carga el propio documento (setHtml). Una recarga o un formulario
            # escritos en el .md llevarían a otra página, sin la protección de esta.
            return tipo == QWebEnginePage.NavigationType.NavigationTypeTyped and (
                url.scheme() == "data" or url == self.ventana.url_vista)
        if url.scheme() == "copiar":
            numero = url.path()  # un documento puede escribir «copiar:» con cualquier cosa
            if numero.isdigit() and int(numero) < len(self.ventana.bloques):
                self.ventana.copiar(int(numero))
        else:
            self.ventana.abrir_enlace(url)
        return False


    def javaScriptConsoleMessage(self, nivel, mensaje, linea, origen):
        if mensaje.startswith("visormd:apartado:"):
            altura, direccion = mensaje.split(":", 2)[2].split(":", 1)
            self.ventana.saltar(QUrl(direccion), float(altura))
        else:
            super().javaScriptConsoleMessage(nivel, mensaje, linea, origen)


class Navegacion:
    """Parte de la ventana."""

    def abrir_enlace(self, url):
        """Abre lo pulsado en la vista y lo anota como usado o, si no lleva a nada, como roto."""
        if self.enlaces.es_apartado(url):
            self.saltar(url)
            return
        valido = url.scheme() in ("http", "https", "mailto")
        if valido:
            QDesktopServices.openUrl(url)
        elif url.isLocalFile():
            destino = Path(url.toLocalFile())
            ancla = url.fragment()
            valido = se_abre(destino, self.carpeta())
            if valido and ancla and destino.resolve() == self.ruta:
                self.saltar(url)  # el documento se nombra a sí mismo
                return
            if valido:
                if ancla:
                    valido = tiene_apartado(destino.read_text(encoding="utf-8", errors="replace"), ancla)
                QTimer.singleShot(0, lambda: self.seguir_enlace(destino, ancla))
            elif se_abre_fuera(destino):
                valido = abrir_fuera(destino)
        self.enlaces.anotar(url, valido)

    def saltar(self, url, desde=None):
        """Va a un apartado del documento; «Atrás» devuelve al punto desde el que se saltó."""
        if desde is None:
            desde = self.altura_lectura()
        url, ruta = QUrl(url), self.ruta

        def anotar(existe):
            self.enlaces.anotar(url, existe)
            if existe and ruta and ruta == self.ruta:
                self.anteriores.append((ruta, desde))
                self.siguientes.clear()
                self.actualizar_recorrido()

        self.vista.page().runJavaScript(SALTAR % json.dumps(url.fragment()), 0, anotar)

    def abrir_ayuda(self, documento=AYUDA):
        """La ayuda, como un documento enlazado; pedirla estando en ella sale de ella."""
        if self.ruta != documento:
            self.ayuda_abierta = True
            self.seguir_enlace(documento)
        elif documento == AYUDA and self.ayuda_abierta and not self.modo.isChecked():
            self.salir_de_ayuda()
        else:  # ya está delante, quizá abierto como fichero y en modo código
            self.fijar_modo(False)
            self.mostrar()

    def salir_de_ayuda(self):
        """Vuelve a lo que se hacía, sin pasar por los saltos ni las páginas de la ayuda."""
        actual = (self.ruta, self.altura_lectura())
        while self.anteriores:
            ruta, altura = self.anteriores.pop()
            if ruta not in INCLUIDOS and ruta.is_file() and self.cargar(ruta, altura):
                self.siguientes.append(actual)
                break
        else:
            self.quedar_sin_documento()
        self.actualizar_recorrido()

    def escapar(self):
        """Esc: cierra la búsqueda y, sin ella, la ayuda."""
        if not self.busqueda.isHidden():
            self.busqueda.cerrar()
        elif self.en_ayuda():
            self.salir_de_ayuda()

    def ajustar_escape(self):
        self.busqueda.escape.setEnabled(not self.busqueda.isHidden() or self.en_ayuda())

    def altura_lectura(self):
        return self.vista.page().scrollPosition().y() / self.vista.zoomFactor()  # en px de la página

    def seguir_enlace(self, ruta, ancla=""):
        altura = self.altura_lectura()
        if not self.descartar_cambios():
            return
        origen = self.ruta  # tras guardar: un documento nuevo ya tiene nombre
        self.alturas[origen] = altura
        self.ancla_pendiente = ancla or None
        cargado = self.cargar(ruta, None if ancla else self.alturas.get(ruta.resolve()))
        if cargado and ancla and self.modo.isChecked():
            self.ir_a_linea(ancla)
        if cargado and origen and origen != self.ruta:
            self.anteriores.append((origen, altura))
            self.siguientes.clear()
            self.actualizar_recorrido()

    def navegar(self, atras):
        desde, hacia = (self.anteriores, self.siguientes) if atras else (self.siguientes, self.anteriores)
        if desde and desde[-1][0] == self.ruta:  # un salto dentro del documento: sin recargarlo
            _, altura = desde.pop()
            hacia.append((self.ruta, self.altura_lectura()))
            self.vista.page().runJavaScript(f"window.scrollTo(0, {altura}); scrollY", 0, self.anotar_vista)
            self.actualizar_recorrido()
            return
        if not desde or not self.descartar_cambios():
            return
        actual = (self.ruta, self.altura_lectura())
        self.alturas[actual[0]] = actual[1]
        ruta, altura = desde[-1]
        if self.cargar(ruta, altura):
            desde.pop()
            hacia.append(actual)
        elif not ruta.is_file():
            desde.pop()  # ya no existe: no se vuelve a ofrecer
        self.actualizar_recorrido()

    def actualizar_recorrido(self, *_):
        vista = not self.modo.isChecked()
        for accion in self.acciones_recorrido:
            accion.setVisible(vista and bool(self.anteriores or self.siguientes))
        self.botones["atras"].setEnabled(vista and bool(self.anteriores))
        self.botones["adelante"].setEnabled(vista and bool(self.siguientes))
        if self.sobre and vista:  # tras pulsarlo, el puntero sigue encima
            self.mostrar_destino_recorrido()

    def mostrar_destino_recorrido(self):
        """Bajo el puntero, atrás y adelante muestran su destino, como los enlaces."""
        lista = self.anteriores if self.sobre == "atras" else self.siguientes
        self.enlaces.sobrevolar(QUrl.fromLocalFile(str(lista[-1][0])).toString() if lista else "")
