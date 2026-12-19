#!/usr/bin/env python3
"""VisorMD: visor y editor mínimo de Markdown."""

import html
import re
import sys
from pathlib import Path

import markdown
from PySide6.QtCore import QByteArray, QSaveFile, QIODevice, QSettings, QSize, Qt, QUrl, QTimer
from PySide6.QtGui import (QAction, QColor, QDesktopServices, QFont, QGuiApplication, QIcon, QKeySequence,
                           QPainter, QPixmap, QTextCursor)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (QApplication, QFileDialog, QMainWindow, QMessageBox, QPlainTextEdit,
                               QSizePolicy, QSplitter, QStackedWidget, QToolBar, QToolButton,
                               QTreeWidget, QTreeWidgetItem, QHBoxLayout, QWidget)

FONDO = "#1a1b1d"
EXTENSIONES_MD = {".md", ".markdown"}

# Tema oscuro de la barra, el índice y el editor
ESTILO = """
QMainWindow, QToolBar, QTreeWidget, QPlainTextEdit { background: #1a1b1d; color: #ececec; border: 0; }
QToolBar { border-bottom: 1px solid #34363a; padding: 4px; spacing: 4px; }
QToolButton { color: #ececec; border: 0; border-radius: 6px; padding: 5px 9px; }
QToolButton:hover { background: #2a2b2e; }
QToolButton:checked { background: #4a4b4f; }
QWidget#segmento { background: #232427; border: 1px solid #2f3135; border-radius: 8px; }
QTreeWidget { padding: 24px 8px 8px 8px; outline: 0; show-decoration-selected: 0; }
QTreeWidget::item { padding: 5px 8px; border: 0; border-radius: 6px; }
QTreeWidget::item:hover { background: #242528; }
QTreeWidget::item:selected { background: #26303d; color: #ffffff; }
QTreeView::branch, QTreeView::branch:selected, QTreeView::branch:hover { background: #1a1b1d; border-image: none; image: none; }
QSplitter::handle { background: #2b2d30; width: 1px; }
QPlainTextEdit { padding: 16px; selection-background-color: #33567a; }
"""

ICONO_COPIAR = ('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
                'stroke-width="1.8" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/>'
                '<path d="M15 5.5V5a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h.5"/></svg>')
ICONO_HECHO = ('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#7fd18b" '
               'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>')

# Trazos de los iconos propios de la barra (lienzo de 24 x 24)
TRAZOS = {
    "indice": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.5M4 12h.5M4 18h.5"/>',
    "abrir": '<path d="M3 7a2 2 0 0 1 2-2h4l2.5 2.5H19a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "guardar": '<path d="M5 3h11l5 5v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M7 3v5h8V3M7 21v-7h10v7"/>',
    "ver": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
    "codigo": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 5l-3 14"/>',
    "copiar": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M15 5.5V5a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h.5"/>',
    "pegar": '<rect x="5" y="5" width="14" height="16" rx="2"/><rect x="9" y="3" width="6" height="4" rx="1"/><path d="M9 12h6M9 16h4"/>',
    "hecho": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
}


def icono(nombre):
    color = "#7fd18b" if nombre == "hecho" else "#e2e3e6"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
           f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{TRAZOS[nombre]}</svg>')
    imagen = QPixmap(48, 48)
    imagen.fill(Qt.GlobalColor.transparent)
    pintor = QPainter(imagen)
    QSvgRenderer(QByteArray(svg.encode())).render(pintor)
    pintor.end()
    return QIcon(imagen)


CSS = """
html { background: #1a1b1d; color-scheme: dark; }
body { max-width: 760px; margin: 0 auto; padding: 32px 40px 80px; color: #ececec;
       font: 15px/1.6 "Noto Sans", "Inter", sans-serif; overflow-wrap: break-word; }
h1, h2, h3, h4 { line-height: 1.3; margin: 1.6em 0 .5em; font-weight: 600; }
h1 { font-size: 26px; } h2 { font-size: 21px; } h3 { font-size: 17px; } h4 { font-size: 15px; }
body > :first-child { margin-top: 0; }
h1, h2, h3, h4, h5, h6 { scroll-margin-top: 36px; }
a { color: #7ab4f5; text-decoration: none; } a:hover { text-decoration: underline; }
hr { border: 0; border-top: 1px solid #34363a; margin: 36px 6px; }
img { max-width: 100%; }
blockquote { margin: 1em 0; padding: 0 16px; border-left: 3px solid #44474c; color: #b9bbbf; }
code { font-family: "JetBrains Mono", "Hack", "Noto Sans Mono", monospace; font-size: .88em;
       background: #2a2b2e; border-radius: 4px; padding: 2px 4px; }

/* Tablas: caja redondeada, cabecera destacada y líneas finas entre filas */
.tabla { margin: 1em 0; border: 1px solid #2f3135; border-radius: 10px; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; vertical-align: top; padding: 7px 12px; }
th { background: #242528; font-weight: 600; font-size: 14px; }
td { font-size: 14px; border-top: 1px solid #2b2d30; }
tbody tr:hover { background: #202124; }

/* Caja de código con botón de copiar */
.caja { position: relative; margin: 1em 0; background: #222326; border: 1px solid #2f3135;
        border-radius: 10px; }
.caja pre { margin: 0; padding: 14px 52px 14px 16px; overflow-x: auto; line-height: 1.55; }
.caja pre code { background: none; padding: 0; font-size: 13px; }
.copiar { position: absolute; top: 8px; right: 8px; display: flex; padding: 6px; color: #a9abb0;
          background: #222326; border-radius: 6px; }
.copiar:hover { color: #fff; background: #34363a; }
"""


def convertir(texto):
    """Devuelve (documento HTML, índice de títulos, contenido de cada caja de código)."""
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"])
    cuerpo = md.convert(texto)
    bloques = []

    def caja(m):
        bloques.append(html.unescape(m.group(1)).rstrip("\n"))
        return (f'<div class="caja"><a class="copiar" id="c{len(bloques) - 1}" title="Copiar" '
                f'href="copiar:{len(bloques) - 1}">{ICONO_COPIAR}</a><pre><code>{m.group(1)}</code></pre></div>')

    cuerpo = re.sub(r"<pre><code[^>]*>(.*?)</code></pre>", caja, cuerpo, flags=re.S)
    cuerpo = cuerpo.replace("<table>", '<div class="tabla"><table>').replace("</table>", "</table></div>")
    # La política de contenido impide que el documento ejecute código o cargue nada de internet.
    documento = ('<!DOCTYPE html><html><head><meta charset="utf-8">'
                 '<meta http-equiv="Content-Security-Policy" '
                 "content=\"default-src 'none'; img-src file: data:; style-src 'unsafe-inline'\">"
                 f"<style>{CSS}</style></head><body>{cuerpo}</body></html>")
    return documento, md.toc_tokens, bloques


class Pagina(QWebEnginePage):
    def __init__(self, ventana):
        super().__init__(ventana)
        self.ventana = ventana
        self.setBackgroundColor(QColor(FONDO))

    def acceptNavigationRequest(self, url, tipo, principal):
        if tipo != QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
            return True
        if url.scheme() == "copiar":
            self.ventana.copiar(int(url.path()))
        elif url.isLocalFile():
            destino = Path(url.toLocalFile())
            if url.hasFragment() and destino == self.ventana.carpeta():
                self.ventana.ir_a(url.fragment())
            elif destino.suffix.lower() in EXTENSIONES_MD and destino.is_file():
                QTimer.singleShot(0, lambda: self.ventana.abrir(destino))
        elif url.scheme() in ("http", "https", "mailto"):
            QDesktopServices.openUrl(url)
        return False


class Ventana(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ruta = None
        self.mtime = None
        self.salto = "\n"
        self.bloques = []

        self.indice = QTreeWidget(headerHidden=True, indentation=22, rootIsDecorated=False,
                                  itemsExpandable=False)
        self.titulos = []  # (ancla, elemento) en el orden del documento
        self.indice.itemClicked.connect(lambda item, _: self.ir_a(item.data(0, Qt.ItemDataRole.UserRole)))

        self.vista = QWebEngineView()
        self.vista.setPage(Pagina(self))
        self.vista.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.vista.page().scrollPositionChanged.connect(self.seguir)
        self.vista.loadFinished.connect(self.seguir)
        self.editor = QPlainTextEdit()
        fuente = QFont("JetBrains Mono", 11)
        fuente.setStyleHint(QFont.StyleHint.Monospace)
        self.editor.setFont(fuente)
        self.editor.modificationChanged.connect(self.titulo)

        self.paginas = QStackedWidget()
        self.paginas.addWidget(self.vista)
        self.paginas.addWidget(self.editor)

        division = QSplitter()
        division.addWidget(self.indice)
        division.addWidget(self.paginas)
        division.setStretchFactor(1, 1)
        division.setSizes([310, 770])
        self.setCentralWidget(division)

        barra = QToolBar(movable=False)
        barra.setIconSize(QSize(20, 20))
        self.addToolBar(barra)
        ver_indice = self.accion(barra, "Índice", "indice", "Ctrl+I",
                                 lambda: self.indice.setVisible(self.indice.isHidden()))
        ver_indice.setToolTip("Mostrar u ocultar el índice (Ctrl+I)")
        self.accion(barra, "Abrir", "abrir", QKeySequence.StandardKey.Open, self.elegir)
        self.accion(barra, "Guardar", "guardar", QKeySequence.StandardKey.Save, self.guardar)
        hueco = QWidget()
        hueco.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        barra.addWidget(hueco)

        # Selector vista / código
        self.modo = QAction("Código", self, checkable=True)
        self.modo.setShortcut(QKeySequence("Ctrl+E"))
        self.modo.triggered.connect(lambda _=False: self.alternar())
        self.addAction(self.modo)
        segmento = QWidget(objectName="segmento")
        segmento.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        fila = QHBoxLayout(segmento)
        fila.setContentsMargins(2, 2, 2, 2)
        fila.setSpacing(2)
        ver = self.boton("ver", "Vista (Ctrl+E)", lambda: self.poner_modo(False))
        codigo = self.boton("codigo", "Código (Ctrl+E)", lambda: self.poner_modo(True))
        for b in (ver, codigo):
            b.setCheckable(True)
            fila.addWidget(b)
        self.sincronizar = lambda *_: (ver.setChecked(not self.modo.isChecked()),
                                       codigo.setChecked(self.modo.isChecked()))
        self.modo.toggled.connect(self.sincronizar)
        self.sincronizar()
        barra.addWidget(segmento)

        self.boton_copiar = self.boton("copiar", "Copiar la selección o todo el documento", self.copiar_todo)
        barra.addWidget(self.boton_copiar)
        barra.addWidget(self.boton("pegar", "Pegar", self.pegar))

        self.resize(1080, 820)
        self.mostrar()

        # Se abre como se cerró la última vez
        self.preferencias = QSettings("VisorMD", "VisorMD")
        self.indice.setVisible(self.preferencias.value("indice", True, type=bool))
        if self.preferencias.value("codigo", False, type=bool):
            self.modo.trigger()

    def accion(self, barra, texto, nombre, atajo, funcion):
        accion = QAction(icono(nombre), texto, self)
        accion.setShortcut(QKeySequence(atajo))
        accion.setToolTip(f"{texto} ({accion.shortcut().toString()})")
        accion.triggered.connect(lambda _=False: funcion())
        barra.addAction(accion)
        return accion

    def boton(self, nombre, ayuda, funcion):
        boton = QToolButton()
        boton.setIcon(icono(nombre))
        boton.setIconSize(QSize(20, 20))
        boton.setToolTip(ayuda)
        boton.clicked.connect(lambda _=False: funcion())
        return boton

    def poner_modo(self, codigo):
        if self.modo.isChecked() != codigo:
            self.modo.trigger()
        self.sincronizar()

    def copiar_todo(self):
        if self.modo.isChecked():
            texto = self.editor.textCursor().selectedText().replace("\u2029", "\n")
        else:
            texto = self.vista.page().selectedText()
        QGuiApplication.clipboard().setText(texto or self.editor.toPlainText())
        self.boton_copiar.setIcon(icono("hecho"))
        QTimer.singleShot(1200, lambda: self.boton_copiar.setIcon(icono("copiar")))

    def pegar(self):
        """En código pega en el cursor; desde la vista, pasa a código y pega al final."""
        if not QGuiApplication.clipboard().text():
            return
        if not self.modo.isChecked():
            self.modo.trigger()
            self.editor.moveCursor(QTextCursor.MoveOperation.End)
        self.editor.paste()
        self.editor.ensureCursorVisible()

    def carpeta(self):
        return self.ruta.parent if self.ruta else Path.home()

    def titulo(self, *_):
        nombre = self.ruta.name if self.ruta else "Sin documento"
        marca = " •" if self.editor.document().isModified() else ""
        self.setWindowTitle(f"{nombre}{marca} — VisorMD")

    def mostrar(self):
        documento, titulos, self.bloques = convertir(self.editor.toPlainText())
        self.vista.setHtml(documento, QUrl.fromLocalFile(str(self.carpeta()) + "/"))
        self.indice.clear()
        self.titulos = []

        def anadir(padre, lista):
            for t in lista:
                item = QTreeWidgetItem(padre, [html.unescape(t["name"])])
                item.setData(0, Qt.ItemDataRole.UserRole, t["id"])
                item.setToolTip(0, item.text(0))
                fuente = self.indice.font()
                base = fuente.pointSizeF()
                if not self.titulos:  # el título del documento
                    fuente.setPointSizeF(base * 1.08)
                    fuente.setWeight(QFont.Weight.DemiBold)
                elif t["level"] == 1:
                    fuente.setWeight(QFont.Weight.Medium)
                elif t["level"] == 2:
                    fuente.setPointSizeF(base * 0.92)
                else:
                    fuente.setPointSizeF(base * 0.88)
                    fuente.setItalic(True)
                item.setFont(0, fuente)
                item.setForeground(0, QColor("#ffffff"))
                self.titulos.append((t["id"], item))
                anadir(item, t["children"])

        anadir(self.indice.invisibleRootItem(), titulos)
        self.indice.expandAll()
        self.titulo()

    def seguir(self, *_):
        """Resalta en el índice la sección que se está leyendo."""
        self.vista.page().runJavaScript("""
            (() => {
                const h = [...document.querySelectorAll('h1[id],h2[id],h3[id],h4[id],h5[id],h6[id]')];
                if (!h.length) return '';
                if (scrollY > 0 && innerHeight + scrollY >= document.body.scrollHeight - 4) return h.at(-1).id;
                return (h.filter(e => e.getBoundingClientRect().top < 90).at(-1) || h[0]).id;
            })()""", 0, self.marcar)

    def marcar(self, ancla):
        for id_, item in self.titulos:
            if id_ == ancla:
                self.indice.setCurrentItem(item)

    def alternar(self):
        if self.modo.isChecked():
            self.paginas.setCurrentWidget(self.editor)
            self.editor.setFocus()
        else:
            self.mostrar()
            self.paginas.setCurrentWidget(self.vista)

    def ir_a(self, ancla):
        if self.modo.isChecked():
            self.modo.setChecked(False)
            self.alternar()
        self.vista.page().runJavaScript(f"document.getElementById({ancla!r})?.scrollIntoView()")

    def copiar(self, n):
        QGuiApplication.clipboard().setText(self.bloques[n])
        pagina = self.vista.page()
        pagina.runJavaScript(f"document.getElementById('c{n}').innerHTML = {ICONO_HECHO!r}")
        QTimer.singleShot(1200, lambda: pagina.runJavaScript(
            f"var b = document.getElementById('c{n}'); if (b) b.innerHTML = {ICONO_COPIAR!r}"))

    def descartar_cambios(self):
        """True si se puede abandonar el texto actual."""
        if not self.editor.document().isModified():
            return True
        botones = QMessageBox.StandardButton
        r = QMessageBox.question(self, "VisorMD", "Hay cambios sin guardar. ¿Guardarlos?",
                                 botones.Save | botones.Discard | botones.Cancel)
        if r == botones.Save:
            return self.guardar()
        return r == botones.Discard

    def elegir(self):
        nombre, _ = QFileDialog.getOpenFileName(self, "Abrir", str(self.carpeta()),
                                                "Markdown (*.md *.markdown);;Todos (*)")
        if nombre:
            self.abrir(Path(nombre))

    def abrir(self, ruta):
        if not self.descartar_cambios():
            return
        try:
            datos = ruta.read_bytes()
            texto = datos.decode("utf-8")
        except (OSError, UnicodeDecodeError) as error:
            QMessageBox.warning(self, "VisorMD", f"No se puede abrir {ruta}:\n{error}")
            return
        self.ruta = ruta.resolve()
        self.mtime = self.ruta.stat().st_mtime_ns
        self.salto = "\r\n" if b"\r\n" in datos else "\n"
        self.editor.setPlainText(texto.replace("\r\n", "\n"))
        self.editor.document().setModified(False)
        self.paginas.setCurrentWidget(self.editor if self.modo.isChecked() else self.vista)
        self.mostrar()

    def guardar(self):
        if not self.editor.document().isModified():
            return True
        if not self.ruta:
            nombre, _ = QFileDialog.getSaveFileName(self, "Guardar", str(Path.home() / "nuevo.md"),
                                                    "Markdown (*.md *.markdown)")
            if not nombre:
                return False
            self.ruta = Path(nombre)
            self.mtime = self.ruta.stat().st_mtime_ns if self.ruta.exists() else None
        if self.ruta.exists() and self.ruta.stat().st_mtime_ns != self.mtime:
            r = QMessageBox.question(self, "VisorMD", "El fichero ha cambiado en el disco. ¿Sobrescribirlo?")
            if r != QMessageBox.StandardButton.Yes:
                return False
        fichero = QSaveFile(str(self.ruta))
        datos = self.editor.toPlainText().replace("\n", self.salto).encode("utf-8")
        if not (fichero.open(QIODevice.OpenModeFlag.WriteOnly) and fichero.write(datos) == len(datos)
                and fichero.commit()):
            QMessageBox.warning(self, "VisorMD", f"No se ha podido guardar:\n{fichero.errorString()}")
            return False
        self.mtime = self.ruta.stat().st_mtime_ns
        self.editor.document().setModified(False)
        return True

    def closeEvent(self, evento):
        if self.descartar_cambios():
            self.preferencias.setValue("indice", not self.indice.isHidden())
            self.preferencias.setValue("codigo", self.modo.isChecked())
            evento.accept()
        else:
            evento.ignore()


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
