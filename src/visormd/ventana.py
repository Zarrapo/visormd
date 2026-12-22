"""Ventana principal: barra, árbol, vista, editor y preferencias."""

import html
import json
import os
import subprocess
import tempfile
from pathlib import Path

from .acerca import Acerca
from .aviso import Aviso
from .buscar import Busqueda
from .conversor import convertir, lineas_titulos, tiene_apartado, vallas_abiertas
from .editor import Editor
from .enlaces import Enlaces
from .iconos import ICONO_COPIAR, ICONO_HECHO, icono
from .indice import ROL_AVISO, ROL_SALTO, Arbol, Sangrado
from .posicion import MEDIR, interpolar, puntos
from .qt import (QAction, QApplication, QEvent, QColor, QDesktopServices, QFileDialog, QFont, QGuiApplication, QHBoxLayout, QIcon,
                 QIODevice, QKeySequence, QMainWindow, QMenu, QMimeDatabase, QMessageBox, QPlainTextEdit, QSaveFile, QSettings,
                 QSize, QSizePolicy, QSplitter, QVBoxLayout, QStackedWidget, Qt, QTextOption, QTimer, QToolBar,
                 QToolButton, QTreeWidget, QTreeWidgetItem, QUrl, QWebEnginePage, QWebEngineSettings,
                 QWebEngineView, QWidget)
from .tema import colores, css, estilo



def incluido(instalado, en_repositorio):
    """Un documento de VisorMD: junto al programa instalado o en su sitio del repositorio."""
    junto = Path(__file__).parent / instalado
    return next((r for r in (junto, Path(__file__).parents[2] / en_repositorio) if r.is_file()), junto).resolve()


AYUDA = incluido("AYUDA.md", "AYUDA.md")
SINTAXIS = incluido("documentos/sintaxis.md", "recursos/documentos/sintaxis.md")
EXTENSIONES_MD = {".md", ".markdown"}
ANCHO_INDICE = 220
LETRA_EDITOR = 11  # puntos, al 100 %
ESCALA_MINIMA, ESCALA_MAXIMA, PASO_ESCALA = 80, 150, 10  # tamaño de letra, en %
PAUSA_GUARDADO = 2000  # milisegundos sin escribir antes del guardado automático
PAUSA_INDICE = 500  # milisegundos sin escribir antes de rehacer el índice
# Lo que al abrirse puede ejecutar o instalar algo: un enlace nunca lo lanza
EXTENSIONES_EJECUTABLES = {".desktop", ".sh", ".bash", ".zsh", ".fish", ".py", ".pyw", ".pl", ".rb", ".js", ".jar",
                           ".appimage", ".run", ".bin", ".exe", ".msi", ".bat", ".cmd", ".com", ".ps1", ".vbs",
                           ".scr", ".rpm", ".deb", ".flatpak", ".flatpakref", ".snap"}
TIPOS_EJECUTABLES = ("application/x-executable", "application/x-shellscript", "application/x-desktop",
                     "application/x-ms-dos-executable", "application/x-msdownload")
# Tipos que se abren en un visor o editor
TIPOS_DOCUMENTO = ("application/pdf", "text/plain", "image/", "audio/", "video/", "application/rtf",
                   "application/msword", "application/vnd.oasis.opendocument.",
                   "application/vnd.openxmlformats-officedocument.")
REVISION_DISCO = 1500  # milisegundos entre comprobaciones del fichero abierto
# setHtml no admite más de 2 MB una vez codificado (hasta el triple): a partir de aquí, por fichero
MAXIMO_DIRECTO = 600_000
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
ROL_NIVEL = Qt.ItemDataRole.UserRole + 1  # profundidad del título en el índice


def oculto(ruta, carpeta):
    """True si el fichero, o alguna carpeta del camino desde el documento, está oculto."""
    camino = os.path.relpath(ruta.resolve(), carpeta.resolve())  # sigue los enlaces simbólicos
    return any(parte.startswith(".") and parte not in (".", "..") for parte in Path(camino).parts)


def se_abre(ruta, carpeta):
    """True si un enlace a este fichero se abre aquí: Markdown, o texto sin extensión (LICENSE).

    Sin extensión no se abren los ocultos: un documento ajeno podría apuntar a la configuración.
    """
    if not ruta.is_file():
        return False
    if ruta.suffix:
        return ruta.suffix.lower() in EXTENSIONES_MD
    if oculto(ruta, carpeta):
        return False
    try:
        datos = ruta.read_bytes()
        datos.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    return b"\0" not in datos


def se_abre_fuera(ruta):
    """True si un enlace a este fichero se abre en su aplicación: con extensión y no ejecutable."""
    ruta = ruta.resolve()  # un enlace simbólico se juzga por aquello a lo que apunta
    if not ruta.is_file() or not ruta.suffix or ruta.suffix.lower() in EXTENSIONES_EJECUTABLES:
        return False
    tipo = QMimeDatabase().mimeTypeForFile(str(ruta))
    if any(tipo.inherits(t) for t in TIPOS_EJECUTABLES):
        return False
    return not ruta.stat().st_mode & 0o111 or tipo.name().startswith(TIPOS_DOCUMENTO)


def abrir_fuera(ruta):
    """Abre el fichero en su aplicación por defecto, como el gestor de archivos.

    Qt lo haría a través del portal del escritorio, que puede preguntar la aplicación.
    """
    entorno = dict(os.environ)
    for propia in ("EGL_PLATFORM", "force_s3tc_enable"):  # las del motor web, solo para VisorMD
        entorno.pop(propia, None)
    try:
        subprocess.Popen(["xdg-open", str(ruta)], env=entorno, start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        return False
    return True


def firma_titulos(texto):
    """Las líneas que forman los títulos: comparar esto evita convertir todo el documento."""
    lineas = texto.split("\n")
    firma = []
    for n in lineas_titulos(texto):
        subrayado = lineas[n + 1][:1] if n + 1 < len(lineas) else ""
        firma.append((lineas[n], subrayado if subrayado in ("=", "-") else ""))
    return firma + vallas_abiertas(texto)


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


class Ventana(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ruta = None
        self.mtime = None
        self.salto = "\n"
        self.bloques = []
        self.temporal, self.url_vista, self.cargas = None, QUrl(), 0  # para documentos grandes
        self.ancla_pendiente = None  # apartado al que ir cuando cargue el documento enlazado
        self.botones = {}  # nombre del icono -> acción o botón que lo lleva
        self.preferencias = QSettings("VisorMD", "VisorMD")
        self.oscuro = self.tema_elegido()

        self.indice = Arbol(headerHidden=True, indentation=22, rootIsDecorated=False, itemsExpandable=False)
        self.indice.setObjectName("indice")
        self.titulos = []  # (ancla, elemento) en el orden del documento
        self.indice.setItemDelegate(Sangrado(self.indice, self.ver_errores, lambda: colores(self.oscuro)["marca"]))
        self.indice.itemClicked.connect(lambda item, _: self.ir_a(item.data(0, Qt.ItemDataRole.UserRole)))

        # Para que los dos modos se sigan: lo que se dejó en cada uno al salir de él
        self.mostrado = None  # texto que tiene cargado la vista
        self.destino = None  # (línea, fracción de ventana) pendiente de que cargue la vista
        self.editor_dejado = (0, 0)  # cursor y desplazamiento
        self.vista_dejada = 0  # desplazamiento
        self.altura_pendiente = None  # altura a recuperar en la vista tras recargar
        self.escala = 100  # tamaño de letra, en %

        self.vista = QWebEngineView()
        self.vista.setPage(Pagina(self))
        # Menú propio: el del motor web trae órdenes de navegador (atrás, recargar)
        self.vista.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.vista.customContextMenuRequested.connect(self.abrir_menu)
        self.vista.page().scrollPositionChanged.connect(self.seguir)
        self.vista.loadFinished.connect(self.seguir)
        # Al pulsar un enlace llega antes un final fallido, el de la navegación rechazada
        self.vista.loadFinished.connect(lambda ok: ok and self.situar_vista())
        self.enlaces = Enlaces(self)
        self.vista.loadFinished.connect(lambda ok: ok and self.enlaces.pintar())
        self.vista.loadFinished.connect(lambda ok: ok and self.vista.page().runJavaScript(ESCUCHAR_SALTOS))
        self.vista.page().linkHovered.connect(self.enlaces.sobrevolar)
        self.editor = Editor(objectName="editor")
        fuente = QFont("JetBrains Mono", LETRA_EDITOR)
        fuente.setStyleHint(QFont.StyleHint.Monospace)
        self.editor.setFont(fuente)
        self.editor.document().setDocumentMargin(10)
        self.editor.document().setModified(False)  # el margen cuenta como cambio
        self.editor.document().clearUndoRedoStacks()
        self.editor.modificationChanged.connect(self.titulo)

        self.paginas = QStackedWidget()
        self.paginas.addWidget(self.vista)
        self.paginas.addWidget(self.editor)

        self.division = QSplitter(objectName="division")
        self.division.addWidget(self.indice)
        self.aviso = Aviso(self.recargar, self.mantener)
        documento = QWidget()
        columna = QVBoxLayout(documento)
        columna.setContentsMargins(0, 0, 0, 0)
        columna.setSpacing(0)
        columna.addWidget(self.aviso)
        columna.addWidget(self.paginas)
        self.division.addWidget(documento)
        self.division.setStretchFactor(1, 1)
        self.division.splitterMoved.connect(lambda *_: self.anotar_ancho())
        self.setCentralWidget(self.division)

        barra = QToolBar(movable=False, objectName="barra")
        barra.setIconSize(QSize(20, 20))
        self.addToolBar(barra)
        ver_indice = self.accion(barra, "Índice", "indice", "Ctrl+I",
                                 self.alternar_indice)
        ver_indice.setToolTip("Índice (Ctrl+I)")
        self.accion(barra, "Abrir", "abrir", QKeySequence.StandardKey.Open, self.elegir)
        # Atrás y adelante entre documentos enlazados: solo en la vista y si hay recorrido
        self.anteriores, self.siguientes = [], []  # (ruta, altura de lectura)
        self.cursores = {}  # dónde estaba el editor en cada documento del recorrido
        self.ayuda_abierta = False  # abierta como ayuda, no como un fichero cualquiera
        self.botones_recorrido, self.sobre = {}, None  # el que está bajo el puntero
        self.alturas = {}  # dónde se dejó cada documento del recorrido
        hueco = QWidget()
        hueco.setFixedWidth(8)
        recorrido = QWidget(objectName="segmento")
        recorrido.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        sentidos = QHBoxLayout(recorrido)
        sentidos.setContentsMargins(2, 2, 2, 2)
        sentidos.setSpacing(2)
        for nombre, ayuda, atajo, atras in (("atras", "Atrás (Alt+←)", "Alt+Left", True),
                                            ("adelante", "Adelante (Alt+→)", "Alt+Right", False)):
            accion = QAction(icono(nombre), ayuda, self)
            accion.setShortcut(QKeySequence(atajo))
            accion.setToolTip(ayuda)
            accion.setEnabled(False)
            accion.triggered.connect(lambda _=False, a=atras: self.navegar(a))
            self.addAction(accion)
            self.botones[nombre] = accion
            boton = QToolButton()
            boton.setIconSize(QSize(20, 20))
            boton.setDefaultAction(accion)
            boton.installEventFilter(self)  # para mostrar a qué documento lleva
            self.botones_recorrido[boton] = nombre
            sentidos.addWidget(boton)
        self.acciones_recorrido = (barra.addWidget(hueco), barra.addWidget(recorrido))
        for accion in self.acciones_recorrido:
            accion.setVisible(False)
        # Guardar y guardado automático, agrupados como el selector de modo
        guardar = QAction(icono("guardar"), "Guardar", self)
        guardar.setShortcut(QKeySequence(QKeySequence.StandardKey.Save))
        guardar.triggered.connect(lambda _=False: self.guardar())
        self.addAction(guardar)
        self.botones["guardar"] = guardar
        boton_guardar = QToolButton()
        boton_guardar.setIconSize(QSize(20, 20))
        boton_guardar.setDefaultAction(guardar)
        self.automatico = self.boton("automatico", "Guardado automático", lambda: None)
        self.automatico.setCheckable(True)
        grupo = QWidget(objectName="segmento")
        grupo.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        par = QHBoxLayout(grupo)
        par.setContentsMargins(2, 2, 2, 2)
        par.setSpacing(2)
        par.addWidget(boton_guardar)
        par.addWidget(self.automatico)
        self.grupo_guardar, self.boton_guardar = grupo, boton_guardar
        self.accion_guardado = barra.addWidget(grupo)

        # Deshacer y rehacer: solo al editar, y atenuados si no hay nada que hacer
        separacion = QWidget()
        separacion.setFixedWidth(8)
        historial = QWidget(objectName="segmento")
        historial.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        pasos = QHBoxLayout(historial)
        pasos.setContentsMargins(2, 2, 2, 2)
        pasos.setSpacing(2)
        for nombre, ayuda, funcion, disponible in (
                ("deshacer", "Deshacer (Ctrl+Z)", self.editor.undo, self.editor.undoAvailable),
                ("rehacer", "Rehacer (Ctrl+Mayús+Z)", self.editor.redo, self.editor.redoAvailable)):
            paso = self.boton(nombre, ayuda, funcion)
            paso.setEnabled(False)
            disponible.connect(paso.setEnabled)
            pasos.addWidget(paso)
        self.acciones_historial = (barra.addWidget(separacion), barra.addWidget(historial))
        self.pausa = QTimer(self, singleShot=True, interval=PAUSA_GUARDADO)
        self.pausa.timeout.connect(self.guardar_solo)
        self.editor.textChanged.connect(lambda: self.automatico.isChecked() and self.pausa.start())
        self.automatico.toggled.connect(lambda *_: (self.pausa.start(), self.avisar_cambios()))
        hueco = QWidget()
        hueco.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        barra.addWidget(hueco)

        # Selector vista / código
        self.modo = QAction("Código", self, checkable=True)
        self.modo.setShortcut(QKeySequence("Ctrl+E"))
        self.modo.triggered.connect(lambda _=False: self.elegir_modo())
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
        self.modo.toggled.connect(self.ajustar_guardado)
        self.modo.toggled.connect(self.actualizar_recorrido)
        for accion in self.acciones_historial:
            self.modo.toggled.connect(accion.setVisible)
        self.sincronizar()
        accion_segmento = barra.addWidget(segmento)

        def separar(antes):
            separacion = QWidget()
            separacion.setFixedWidth(8)
            return barra.insertWidget(antes, separacion)

        # Lo que depende del modo va delante del selector: al aparecer no desplaza lo fijo
        hueco_modo = separar(accion_segmento)
        self.boton_copiar = self.boton("copiar", "Copiar", self.copiar_todo)
        edicion = QWidget(objectName="segmento")
        edicion.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        trio = QHBoxLayout(edicion)
        trio.setContentsMargins(2, 2, 2, 2)
        trio.setSpacing(2)
        trio.addWidget(self.boton_copiar)
        for nombre, ayuda, funcion in (("pegar", "Pegar", self.editor.paste),
                                       ("seleccionar", "Seleccionar todo", self.editor.selectAll)):
            boton = self.boton(nombre, ayuda, funcion)
            trio.addWidget(boton)
            self.modo.toggled.connect(boton.setVisible)
        accion_copiar = barra.insertWidget(hueco_modo, edicion)

        def encajar(codigo):
            """La caja agrupa: con copiar solo, en la vista, no hay nada que agrupar."""
            edicion.setObjectName("segmento" if codigo else "")
            edicion.style().unpolish(edicion)
            edicion.style().polish(edicion)

        self.modo.toggled.connect(encajar)

        # Menú de tres puntos: opciones que no necesitan estar siempre a la vista
        self.marcas = self.opcion("Caracteres no imprimibles", "Ctrl+F10")
        self.marcas.toggled.connect(self.ver_marcas)
        self.ajuste = self.opcion("Ajuste de línea")
        self.ajuste.setChecked(True)
        self.ajuste.toggled.connect(self.ver_ajuste)
        self.numeros = self.opcion("Números de línea", "F11")
        self.numeros.toggled.connect(self.editor.ver_numeros)
        self.errores = self.opcion("Errores de estructura")
        self.errores.toggled.connect(self.avisar_errores)
        self.modo.toggled.connect(self.avisar_errores)
        for accion in (self.numeros, self.ajuste, self.marcas, self.errores):
            self.modo.toggled.connect(accion.setVisible)  # solo al editar

        self.aumentar = self.entrada("Aumentar letra", ("Ctrl++", "Ctrl+="), lambda: self.ampliar(1))
        self.reducir = self.entrada("Reducir letra", ("Ctrl+-",), lambda: self.ampliar(-1))
        normal = self.entrada("Letra al 100 %", ("Ctrl+0",), lambda: self.poner_escala(100))
        self.accion_tema = self.entrada("Tema claro", (), self.alternar_tema)
        ayuda = self.entrada("Ayuda", ("F1",), self.abrir_ayuda)
        sintaxis = self.entrada("Sintaxis Markdown", (), lambda: self.abrir_ayuda(SINTAXIS))
        acerca = self.entrada("Acerca de VisorMD", (), self.acerca)
        self.botones.update({"mas": self.aumentar, "menos": self.reducir, "normal": normal, "numeros": self.numeros,
                             "ajuste": self.ajuste, "marcas": self.marcas, "errores": self.errores,
                             "ayuda": ayuda, "sintaxis": sintaxis, "acerca": acerca})  # para que su icono cambie con el tema

        menu = QMenu(self)
        menu.setObjectName("menu")
        for grupo in ((self.aumentar, self.reducir, normal),
                      (self.numeros, self.ajuste, self.marcas, self.errores),
                      (self.accion_tema,), (ayuda, sintaxis, acerca)):
            menu.addActions(grupo)
            menu.addSeparator()  # los de un grupo oculto se funden
        separacion = QWidget()
        separacion.setFixedWidth(8)
        barra.addWidget(separacion)
        self.busqueda = Busqueda(self, documento)
        lupa = QAction(icono("buscar"), "Buscar", self, checkable=True)
        lupa.setToolTip("Buscar (Ctrl+F)")
        lupa.triggered.connect(lambda ver: self.busqueda.abrir() if ver else self.busqueda.cerrar())
        # El atajo va aparte: con la búsqueda abierta vuelve al campo, no la cierra
        atajo = QAction(self)
        atajo.setShortcut(QKeySequence(QKeySequence.StandardKey.Find))
        atajo.triggered.connect(lambda _=False: self.busqueda.abrir())
        self.addAction(atajo)
        self.botones["buscar"] = lupa
        boton_lupa = QToolButton()
        boton_lupa.setIconSize(QSize(20, 20))
        boton_lupa.setDefaultAction(lupa)
        barra.addWidget(boton_lupa)
        boton_menu = self.boton("menu", "Menú", lambda: None)
        boton_menu.setObjectName("tres_puntos")
        boton_menu.setMenu(menu)
        boton_menu.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        barra.addWidget(boton_menu)
        self.menu = menu
        # Ctrl + rueda, sobre el texto, el índice o la vista (esta, al cargarse)
        for zona in (self.editor.viewport(), self.indice.viewport()):
            zona.installEventFilter(self)
        self.vista.loadFinished.connect(lambda *_: self.preparar_vista())
        self.vista.loadFinished.connect(lambda ok: ok and self.busqueda.repetir())
        self.modo.toggled.connect(lambda *_: QTimer.singleShot(0, self.busqueda.repetir))
        self.editor.textChanged.connect(self.busqueda.repetir_al_escribir)
        self.aplicar_tema(self.oscuro)
        QGuiApplication.styleHints().colorSchemeChanged.connect(
            lambda *_: self.aplicar_tema(self.tema_elegido()))

        self.resize(1080, 820)
        self.mostrar()

        # Se abre como se cerró la última vez
        self.ancho_indice = self.preferencias.value("ancho_indice", ANCHO_INDICE, type=int)
        self.division.setSizes([self.ancho_indice, self.width() - self.ancho_indice])
        self.indice.setVisible(self.preferencias.value("indice", True, type=bool))
        self.indice_previo = None  # si un documento vacío lo ha ocultado, cómo estaba
        self.marcas.setChecked(self.preferencias.value("marcas", False, type=bool))
        self.numeros.setChecked(self.preferencias.value("numeros", False, type=bool))
        self.automatico.setChecked(self.preferencias.value("automatico", False, type=bool))
        self.errores.setChecked(self.preferencias.value("errores", False, type=bool))
        self.ajuste.setChecked(self.preferencias.value("ajuste", True, type=bool))
        self.poner_escala(self.preferencias.value("escala", 100, type=int))
        self.codigo_preferido = self.preferencias.value("codigo", False, type=bool)
        self.fijar_modo(True)  # sin documento solo tiene sentido escribir
        self.indice_para(True)
        QTimer(self, interval=REVISION_DISCO, timeout=self.revisar_disco).start()
        # El índice sigue lo que se escribe
        self.pausa_indice = QTimer(self, singleShot=True, interval=PAUSA_INDICE)
        self.pausa_indice.timeout.connect(self.actualizar_indice)
        self.editor.textChanged.connect(self.pausa_indice.start)

    def tema_sistema(self):
        """True si el sistema usa tema oscuro, o si no lo dice."""
        return QGuiApplication.styleHints().colorScheme() != Qt.ColorScheme.Light

    def tema_elegido(self):
        """El guardado por el usuario; si no ha guardado ninguno, el del sistema."""
        tema = self.preferencias.value("tema", "")
        return tema == "oscuro" if tema else self.tema_sistema()

    def alternar_tema(self):
        oscuro = not self.oscuro
        if oscuro == self.tema_sistema():
            self.preferencias.remove("tema")  # vuelve a seguir al sistema
        else:
            self.preferencias.setValue("tema", "oscuro" if oscuro else "claro")
        self.aplicar_tema(oscuro)

    def aplicar_tema(self, oscuro):
        self.oscuro = oscuro
        self.editor.poner_tema(oscuro)
        QApplication.instance().setStyleSheet(estilo(oscuro))
        pagina = self.vista.page()
        pagina.setBackgroundColor(QColor(colores(oscuro)["fondo"]))
        # Se cambia solo la hoja de estilos, para no perder la posición de lectura
        pagina.runJavaScript(f"var s = document.querySelector('style'); if (s) s.textContent = {json.dumps(css(oscuro))}")
        for nombre, boton in self.botones.items():
            boton.setIcon(icono(nombre, oscuro))
        self.avisar_cambios()
        self.accion_tema.setText("Tema claro" if oscuro else "Tema oscuro")
        self.accion_tema.setIcon(icono("sol" if oscuro else "luna", oscuro))
        for _, item in self.titulos:
            self.pintar(item)
        if hasattr(self, "busqueda"):
            self.busqueda.repetir()  # las marcas del editor llevan el color del tema

    def pintar(self, item):
        """Cuanto más hondo el título en el índice, más apagado su color."""
        clave = ("item_texto", "indice2", "indice3")[min(item.data(0, ROL_NIVEL), 2)]
        item.setForeground(0, QColor(colores(self.oscuro)[clave]))

    def anotar_ancho(self):
        # Al arrastrar; con el árbol plegado (ancho 0) se conserva el anterior
        self.ancho_indice = self.division.sizes()[0] or self.ancho_indice

    def accion(self, barra, texto, nombre, atajo, funcion):
        accion = QAction(icono(nombre), texto, self)
        accion.setShortcut(QKeySequence(atajo))
        accion.setToolTip(f"{texto} ({accion.shortcut().toString()})")
        accion.triggered.connect(lambda _=False: funcion())
        barra.addAction(accion)
        self.botones[nombre] = accion
        return accion

    def entrada(self, texto, atajos, funcion):
        """Entrada del menú con su atajo, que funciona también con el menú cerrado."""
        accion = QAction(texto, self)
        accion.setShortcuts([QKeySequence(a) for a in atajos])
        accion.triggered.connect(lambda _=False: funcion())
        self.addAction(accion)
        return accion

    def opcion(self, texto, atajo=""):
        """Entrada del menú que se activa y desactiva."""
        accion = QAction(texto, self, checkable=True)
        if atajo:
            accion.setShortcut(QKeySequence(atajo))
        self.addAction(accion)
        return accion

    def boton(self, nombre, ayuda, funcion):
        boton = QToolButton()
        boton.setIcon(icono(nombre))
        boton.setIconSize(QSize(20, 20))
        boton.setToolTip(ayuda)
        if ayuda:  # el del tema elige su icono en aplicar_tema
            self.botones[nombre] = boton
        boton.clicked.connect(lambda _=False: funcion())
        return boton

    def acerca(self):
        cuadro = Acerca(self, colores(self.oscuro)["enlace"])
        cuadro.open()
        return cuadro

    def ampliar(self, pasos):
        self.poner_escala(self.escala + pasos * PASO_ESCALA)

    def poner_escala(self, escala):
        """Tamaño de letra de la vista, el editor y el índice."""
        self.escala = max(ESCALA_MINIMA, min(ESCALA_MAXIMA, escala))
        self.reducir.setEnabled(self.escala > ESCALA_MINIMA)
        self.aumentar.setEnabled(self.escala < ESCALA_MAXIMA)
        self.vista.setZoomFactor(self.escala / 100)
        fuente = self.editor.font()
        fuente.setPointSizeF(LETRA_EDITOR * self.escala / 100)
        self.editor.setFont(fuente)
        self.editor.ajustar_margenes()
        self.firma = None  # el índice se rehace con el nuevo tamaño
        self.actualizar_indice()

    def preparar_vista(self):
        self.vista.setZoomFactor(self.escala / 100)
        if self.vista.focusProxy():  # es quien recibe el ratón
            self.vista.focusProxy().installEventFilter(self)

    def mostrar_destino_recorrido(self):
        """Bajo el puntero, atrás y adelante muestran su destino, como los enlaces."""
        lista = self.anteriores if self.sobre == "atras" else self.siguientes
        self.enlaces.sobrevolar(QUrl.fromLocalFile(str(lista[-1][0])).toString() if lista else "")

    def eventFilter(self, objeto, evento):
        if objeto in self.botones_recorrido and evento.type() in (QEvent.Type.Enter, QEvent.Type.Leave):
            entra = evento.type() == QEvent.Type.Enter
            self.sobre = self.botones_recorrido[objeto] if entra else None
            if entra:
                self.mostrar_destino_recorrido()
            else:
                self.enlaces.destino.hide()
        if (evento.type() == QEvent.Type.Wheel
                and evento.modifiers() & Qt.KeyboardModifier.ControlModifier):
            giro = evento.angleDelta().y()
            if giro:
                self.ampliar(1 if giro > 0 else -1)
            return True
        return super().eventFilter(objeto, evento)

    def ver_ajuste(self, ajustar):
        """Parte las líneas largas en la ventana, o las deja enteras con desplazamiento."""
        modo = QPlainTextEdit.LineWrapMode
        self.editor.setLineWrapMode(modo.WidgetWidth if ajustar else modo.NoWrap)

    def ver_marcas(self, ver):
        """Muestra espacios, tabuladores y finales de línea, sin tocar el documento."""
        documento = self.editor.document()
        cambiado = documento.isModified()
        opcion = documento.defaultTextOption()
        marcas = QTextOption.Flag.ShowTabsAndSpaces  # los finales de línea los pinta el editor
        opcion.setFlags(opcion.flags() | marcas if ver else opcion.flags() & ~marcas)
        documento.setDefaultTextOption(opcion)
        self.editor.poner_marcas(ver)
        documento.setModified(cambiado)

    def alternar_indice(self):
        self.indice_previo = None  # la elección del usuario prevalece
        self.indice.setVisible(self.indice.isHidden())

    def indice_para(self, sin_titulos):
        """Un documento sin títulos se muestra sin índice; el estado anterior se recupera después."""
        if sin_titulos and self.indice_previo is None:
            self.indice_previo = not self.indice.isHidden()
        if sin_titulos:
            self.indice.setVisible(False)
        elif self.indice_previo is not None:
            self.indice.setVisible(self.indice_previo)
            self.indice_previo = None
            if self.indice.isVisible() and self.division.sizes()[0] == 0:  # ocultado desde el arranque
                self.division.setSizes([self.ancho_indice, self.width() - self.ancho_indice])

    def elegir_modo(self):
        """Cambio de modo hecho por el usuario: es el que se recuerda."""
        self.codigo_preferido = self.modo.isChecked()
        self.alternar()

    def fijar_modo(self, codigo):
        """Cambia de modo sin alterar el que se recuerda."""
        self.modo.setChecked(codigo)
        self.sincronizar()
        self.paginas.setCurrentWidget(self.editor if codigo else self.vista)
        if codigo:
            self.editor.setFocus()

    def poner_modo(self, codigo):
        if self.modo.isChecked() != codigo:
            self.modo.trigger()
        self.sincronizar()

    def menu_vista(self, enlace=QUrl()):
        pagina = self.vista.page()
        menu = QMenu(self)
        dibujo = QIcon.fromTheme  # los iconos del sistema, como en cualquier otro menú
        copiar = menu.addAction(dibujo("edit-copy"), "Copiar", lambda: pagina.triggerAction(QWebEnginePage.WebAction.Copy))
        copiar.setEnabled(bool(pagina.selectedText()))
        menu.addAction(dibujo("edit-select-all"), "Seleccionar todo", lambda: pagina.triggerAction(QWebEnginePage.WebAction.SelectAll))
        if enlace.isValid() and enlace.scheme() != "copiar":  # «copiar:» es el botón de las cajas
            direccion = enlace.toLocalFile() if enlace.isLocalFile() else enlace.toString()
            menu.addAction(dibujo("insert-link"), "Copiar dirección", lambda: QGuiApplication.clipboard().setText(direccion))
        return menu

    def abrir_menu(self, punto):
        peticion = self.vista.lastContextMenuRequest()
        menu = self.menu_vista(peticion.linkUrl() if peticion else QUrl())
        menu.exec(self.vista.mapToGlobal(punto))
        menu.deleteLater()

    def copiar_todo(self):
        if self.modo.isChecked():
            texto = self.editor.textCursor().selectedText().replace("\u2029", "\n")
        else:
            texto = self.vista.page().selectedText()
        QGuiApplication.clipboard().setText(texto or self.editor.toPlainText())
        self.boton_copiar.setIcon(icono("hecho", self.oscuro))
        QTimer.singleShot(1200, lambda: self.boton_copiar.setIcon(icono("copiar", self.oscuro)))

    def carpeta(self):
        return self.ruta.parent if self.ruta else Path.home()

    def titulo(self, *_):
        nombre = self.ruta.name if self.ruta else "Sin documento"
        marca = " •" if self.editor.document().isModified() else ""
        self.setWindowTitle(f"{nombre}{marca} — VisorMD")
        self.avisar_cambios()

    def avisar_cambios(self):
        """Marca el botón de guardar mientras haya cambios sin guardar."""
        accion = self.botones.get("guardar")
        if not accion:
            return
        pendiente = self.editor.document().isModified()
        accion.setIcon(icono("guardar", self.oscuro, pendiente))
        ayuda = f"Guardar ({accion.shortcut().toString()})"
        if pendiente:
            ayuda += " · hay cambios sin guardar"
            if self.cambiado_en_disco():
                ayuda += "; el fichero ha cambiado en el disco"
        accion.setToolTip(ayuda)
        self.ajustar_guardado()

    def ajustar_guardado(self, *_):
        """En la vista no se edita: el automático sobra, y guardar solo aparece si queda algo."""
        if not hasattr(self, "modo"):
            return  # la barra aún se está montando
        codigo = self.modo.isChecked()
        pendiente = self.editor.document().isModified()
        self.automatico.setVisible(codigo)
        self.accion_guardado.setVisible(codigo or pendiente)
        caja = "segmento" if codigo else ""
        if self.grupo_guardar.objectName() != caja:
            self.grupo_guardar.setObjectName(caja)
            self.grupo_guardar.style().unpolish(self.grupo_guardar)
            self.grupo_guardar.style().polish(self.grupo_guardar)

    def mostrar(self):
        self.mostrado = self.editor.toPlainText()
        self.vista_dejada = 0
        self.enlaces.destino.hide()
        documento, titulos, self.bloques = convertir(self.mostrado, self.oscuro)
        self.cargar_vista(documento)
        self.firma = firma_titulos(self.mostrado)
        self.indexar(titulos, self.mostrado)
        self.titulo()

    def cargar_vista(self, documento):
        base = QUrl.fromLocalFile(str(self.carpeta()) + "/")
        if len(documento.encode()) <= MAXIMO_DIRECTO:
            self.url_vista = QUrl()
            self.vista.setHtml(documento, base)
            return
        if not self.temporal:
            self.temporal = tempfile.TemporaryDirectory(prefix="visormd-")  # solo del usuario
        for anterior in Path(self.temporal.name).iterdir():
            anterior.unlink()
        self.cargas += 1  # cada vez otro nombre: repetirlo sería una recarga
        fichero = Path(self.temporal.name) / f"{self.cargas}.html"
        direccion = html.escape(base.toEncoded().data().decode())
        fichero.write_text(documento.replace("<head>", f'<head><base href="{direccion}">', 1), encoding="utf-8")
        self.url_vista = QUrl.fromLocalFile(str(fichero))
        self.vista.load(self.url_vista)

    def actualizar_indice(self):
        """Rehace el índice solo si los títulos han cambiado; la vista no se toca."""
        texto = self.editor.toPlainText()
        firma = firma_titulos(texto)
        if firma == self.firma:
            return
        self.firma = firma
        elegido = self.indice.currentItem()
        ancla = elegido and elegido.data(0, Qt.ItemDataRole.UserRole)
        self.indexar(convertir(texto, self.oscuro)[1], texto)
        self.marcar(ancla)

    def indexar(self, titulos, texto):
        self.indice.clear()
        self.titulos = []

        def niveles(lista):
            for t in lista:
                yield t["level"]
                yield from niveles(t["children"])

        minimo = min(niveles(titulos), default=1)  # el nivel más alto del documento

        def anadir(padre, lista, hondo, superior):
            for t in lista:
                item = QTreeWidgetItem(padre, [html.unescape(t["name"])])
                item.setData(0, Qt.ItemDataRole.UserRole, t["id"])
                nivel = t["level"] - minimo  # el escrito, no el de dependencia
                item.setData(0, ROL_NIVEL, nivel)
                item.setData(0, ROL_SALTO, nivel - hondo)
                causas = []
                if superior and t["level"] > superior + 1:
                    causas.append(f"Falta el nivel {superior + 1}")
                if not item.text(0).strip():
                    causas.append("Título vacío")
                item.setData(0, ROL_AVISO, causas)
                fuente = self.indice.font()
                base = (fuente.pointSizeF() + 1.5) * self.escala / 100
                escala = 1.08 if not self.titulos else (1, 1, 0.95)[min(nivel, 2)]  # 1.08: título del documento
                fuente.setPointSizeF(base * escala)
                if not nivel:
                    fuente.setWeight(QFont.Weight.DemiBold)
                item.setFont(0, fuente)
                self.pintar(item)
                self.titulos.append((t["id"], item))
                anadir(item, t["children"], hondo + 1, t["level"])

        anadir(self.indice.invisibleRootItem(), titulos, 0, None)
        self.indice.expandAll()
        lineas = lineas_titulos(texto)
        for abierta in vallas_abiertas(texto):
            if not self.titulos:
                break
            # La marca va en el título bajo el que está el bloque
            anteriores = sum(n < abierta for n in lineas)
            item = self.titulos[min(max(anteriores - 1, 0), len(self.titulos) - 1)][1]
            causas = item.data(0, ROL_AVISO)
            if "Bloque de código sin cerrar" not in causas:
                item.setData(0, ROL_AVISO, causas + ["Bloque de código sin cerrar"])
        self.avisar_errores()
        if self.titulos and self.indice_previo is not None:
            self.indice_para(False)  # se ha escrito el primer título

    def ver_errores(self):
        """Las marcas solo acompañan al texto: la vista representa el código tal cual."""
        return hasattr(self, "errores") and self.errores.isChecked() and self.modo.isChecked()

    def avisar_errores(self, *_):
        ver = self.ver_errores()
        for _, item in self.titulos:
            causas = item.data(0, ROL_AVISO)
            item.setToolTip(0, " · ".join(causas) if ver and causas else item.text(0))
        self.indice.viewport().update()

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
            self.editor_dejado = self.estado_editor()
            self.vista.page().runJavaScript(MEDIR, 0, self.situar_editor)
            return
        texto = self.editor.toPlainText()
        movido = texto != self.mostrado or self.estado_editor() != self.editor_dejado
        self.destino = self.posicion_editor() if movido else None
        self.paginas.setCurrentWidget(self.vista)
        if texto != self.mostrado:
            self.mostrar()
        else:
            self.situar_vista()  # sin recargar: la vista conserva su sitio

    def estado_editor(self):
        return self.editor.textCursor().position(), self.editor.verticalScrollBar().value()

    def posicion_editor(self):
        """Línea de referencia y a qué altura de la ventana está: la del cursor si se ve."""
        alto = max(self.editor.viewport().height(), 1)
        cursor = self.editor.cursorRect()
        if 0 <= cursor.top() < alto:
            return self.editor.textCursor().blockNumber(), cursor.top() / alto
        return self.editor.cursorForPosition(cursor.topLeft() * 0).blockNumber(), 0

    def situar_vista(self):
        altura, self.altura_pendiente = self.altura_pendiente, None
        ancla, self.ancla_pendiente = self.ancla_pendiente, None
        if ancla:
            self.vista.page().runJavaScript(SALTAR % json.dumps(ancla))
        if altura is not None:
            self.vista.page().runJavaScript(f"window.scrollTo(0, {altura}); scrollY", 0, self.anotar_vista)
        destino, self.destino = self.destino, None
        if destino is None:
            return
        linea, fraccion = destino
        texto = self.mostrado

        def colocar(medidas):
            if not medidas:
                return
            _, ventana, alto, titulos = json.loads(medidas)
            lineas, alturas = puntos(lineas_titulos(texto), texto.count("\n") + 1, titulos, alto)
            y = max(interpolar(linea, lineas, alturas) - fraccion * ventana, 0)
            self.vista.page().runJavaScript(f"window.scrollTo(0, {y}); scrollY", 0, self.anotar_vista)

        self.vista.page().runJavaScript(MEDIR, 0, colocar)

    def anotar_vista(self, y):
        self.vista_dejada = y or 0

    def situar_editor(self, medidas):
        """Lleva el editor a lo que se estaba leyendo, si la vista se ha desplazado."""
        if not medidas or not self.modo.isChecked():
            return
        y, _, alto, titulos = json.loads(medidas)
        if abs(y - self.vista_dejada) < 2:
            return  # sin moverse: el cursor sigue donde estaba
        self.vista_dejada = y
        texto = self.editor.toPlainText()
        lineas, alturas = puntos(lineas_titulos(texto), texto.count("\n") + 1, titulos, alto)
        bloque = self.editor.document().findBlockByNumber(
            min(round(interpolar(y, alturas, lineas)), self.editor.blockCount() - 1))
        cursor = self.editor.textCursor()
        cursor.setPosition(bloque.position())
        self.editor.setTextCursor(cursor)
        self.editor.verticalScrollBar().setValue(bloque.firstLineNumber())
        self.editor_dejado = self.estado_editor()

    def ir_a(self, ancla):
        if self.modo.isChecked():
            self.ir_a_linea(ancla)
            return
        self.vista.page().runJavaScript(f"document.getElementById({ancla!r})?.scrollIntoView()")

    def ir_a_linea(self, ancla):
        """En código, lleva el cursor al título y lo deja arriba."""
        texto = self.editor.toPlainText()
        # El índice puede estar atrasado respecto a lo que se ha escrito
        documento = convertir(texto, self.oscuro)[1]
        def planas(lista):
            for t in lista:
                yield t["id"]
                yield from planas(t["children"])
        actuales = list(planas(documento))
        lineas = lineas_titulos(texto)
        if ancla not in actuales or actuales.index(ancla) >= len(lineas):
            return
        bloque = self.editor.document().findBlockByNumber(lineas[actuales.index(ancla)])
        cursor = self.editor.textCursor()
        cursor.setPosition(bloque.position())
        self.editor.setTextCursor(cursor)
        self.editor.verticalScrollBar().setValue(bloque.firstLineNumber())
        self.editor.setFocus()

    def copiar(self, n):
        QGuiApplication.clipboard().setText(self.bloques[n])
        pagina = self.vista.page()
        pagina.runJavaScript(f"document.getElementById('copiar:{n}').innerHTML = {ICONO_HECHO!r}")
        QTimer.singleShot(1200, lambda: pagina.runJavaScript(
            f"var b = document.getElementById('copiar:{n}'); if (b) b.innerHTML = {ICONO_COPIAR!r}"))

    def descartar_cambios(self):
        """True si se puede abandonar el texto actual."""
        self.guardar_solo()
        if not self.editor.document().isModified():
            return True
        botones = QMessageBox.StandardButton
        r = QMessageBox.question(self, "VisorMD", "Hay cambios sin guardar.",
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
        """Abre un documento elegido fuera de la vista: empieza un recorrido nuevo."""
        if not self.descartar_cambios():
            return
        self.ayuda_abierta = False
        if self.cargar(ruta):
            self.alturas.clear()
            self.anteriores.clear()
            self.siguientes.clear()
            self.actualizar_recorrido()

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
        """La ayuda, como un documento enlazado: «Atrás» devuelve al que se estaba leyendo."""
        self.ayuda_abierta = True
        if self.ruta != documento:
            self.seguir_enlace(documento)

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

    def cargar(self, ruta, altura=None):
        """Lee el documento y lo muestra, a la altura indicada. Devuelve si ha podido."""
        try:
            datos = ruta.read_bytes()
            texto = datos.decode("utf-8")
        except (OSError, UnicodeDecodeError) as error:
            QMessageBox.warning(self, "VisorMD", f"No se puede abrir {ruta}:\n{error}")
            return False
        if self.ruta:
            self.cursores[self.ruta] = self.estado_editor()
        self.ruta = ruta.resolve()
        self.mtime = self.ruta.stat().st_mtime_ns
        self.salto = "\r\n" if b"\r\n" in datos else "\n"
        self.busqueda.cerrar()
        self.editor.setPlainText(texto.replace("\r\n", "\n"))
        self.editor.document().setModified(False)
        if altura is not None and self.ruta in self.cursores:  # al volver, el editor como estaba
            posicion, desplazado = self.cursores[self.ruta]
            cursor = self.editor.textCursor()
            cursor.setPosition(min(posicion, self.editor.document().characterCount() - 1))
            self.editor.setTextCursor(cursor)
            self.editor.verticalScrollBar().setValue(desplazado)
        self.editor_dejado = self.estado_editor()
        self.destino = None
        self.aviso.hide()
        # Las ayudas son de solo lectura: se muestra en la vista y sin paso al editor
        solo_lectura = self.ayuda_abierta and self.ruta in (AYUDA, SINTAXIS)
        self.editor.setReadOnly(solo_lectura)
        self.modo.setEnabled(not solo_lectura)
        self.botones["codigo"].setEnabled(not solo_lectura)
        # Un documento vacío se abre para escribir; los demás, en el modo que se recuerda
        self.fijar_modo(not solo_lectura and (self.codigo_preferido or not texto.strip()))
        self.altura_pendiente = altura
        self.mostrar()
        self.indice_para(not self.titulos)
        return True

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
        error = self.escribir()
        if error:
            QMessageBox.warning(self, "VisorMD", f"No se ha podido guardar:\n{error}")
        return not error

    def cambiado_en_disco(self):
        """True si otro programa ha modificado, borrado o creado el fichero."""
        if not self.ruta:
            return False
        actual = self.ruta.stat().st_mtime_ns if self.ruta.exists() else None
        return actual != self.mtime

    def guardar_solo(self):
        """Guardado automático: sin preguntas, y nunca encima de cambios ajenos."""
        if not (self.automatico.isChecked() and self.ruta and self.editor.document().isModified()):
            return
        if self.cambiado_en_disco():
            self.avisar_cambios()
        else:
            self.escribir()  # si falla, el punto sigue en el botón

    def createPopupMenu(self):
        """Sin el menú que Qt añade para ocultar la barra: no hay forma de recuperarla."""
        return None

    def changeEvent(self, evento):
        super().changeEvent(evento)
        if evento.type() == QEvent.Type.ActivationChange and hasattr(self, "automatico"):
            if self.isActiveWindow():
                self.revisar_disco()  # al volver a la ventana se revisa sin esperar
            else:
                self.guardar_solo()

    def revisar_disco(self):
        """Si otro programa ha cambiado el fichero: recarga, o avisa si hay algo sin guardar."""
        if not self.cambiado_en_disco():
            if self.aviso.isHidden():
                return  # lo habitual: ni se toca la interfaz
            self.aviso.hide()
        elif not self.ruta.exists():
            self.aviso.mostrar(existe=False)
        elif not self.editor.document().isModified():
            self.recargar()
        else:
            self.aviso.mostrar(existe=True)
        self.avisar_cambios()

    def recargar(self):
        """Vuelve a leer el fichero, sin mover el sitio en el que se está."""
        try:
            mtime = self.ruta.stat().st_mtime_ns
            datos = self.ruta.read_bytes()
            texto = datos.decode("utf-8").replace("\r\n", "\n")
        except (OSError, UnicodeDecodeError):
            self.aviso.mostrar(existe=self.ruta.exists())  # quizá a medio escribir
            return
        self.mtime = mtime
        self.salto = "\r\n" if b"\r\n" in datos else "\n"
        self.aviso.hide()
        if texto == self.editor.toPlainText():
            self.editor.document().setModified(False)
            return
        posicion, desplazado = self.estado_editor()
        altura = self.altura_lectura()
        self.editor.setPlainText(texto)
        self.editor.document().setModified(False)
        cursor = self.editor.textCursor()
        cursor.setPosition(min(posicion, len(self.editor.toPlainText())))
        self.editor.setTextCursor(cursor)
        self.editor.verticalScrollBar().setValue(desplazado)
        self.editor_dejado = self.estado_editor()
        self.destino = None
        self.altura_pendiente = altura
        self.mostrar()

    def mantener(self):
        """Se queda lo escrito aquí: deja de considerarse ajeno lo que hay en el disco."""
        self.mtime = self.ruta.stat().st_mtime_ns if self.ruta.exists() else None
        self.editor.document().setModified(True)
        self.aviso.hide()
        self.avisar_cambios()
        self.pausa.start()

    def escribir(self):
        """Escribe el documento en su fichero. Devuelve el error, o nada."""
        fichero = QSaveFile(str(self.ruta))
        datos = self.editor.toPlainText().replace("\n", self.salto).encode("utf-8")
        if not (fichero.open(QIODevice.OpenModeFlag.WriteOnly) and fichero.write(datos) == len(datos)
                and fichero.commit()):
            return fichero.errorString() or "error de escritura"
        self.mtime = self.ruta.stat().st_mtime_ns
        self.editor.document().setModified(False)
        self.aviso.hide()
        return ""

    def closeEvent(self, evento):
        if self.descartar_cambios():
            visible = self.indice_previo if self.indice_previo is not None else not self.indice.isHidden()
            self.preferencias.setValue("indice", visible)
            self.preferencias.setValue("codigo", self.codigo_preferido)
            self.preferencias.setValue("marcas", self.marcas.isChecked())
            self.preferencias.setValue("numeros", self.numeros.isChecked())
            self.preferencias.setValue("automatico", self.automatico.isChecked())
            self.preferencias.setValue("errores", self.errores.isChecked())
            self.preferencias.setValue("ajuste", self.ajuste.isChecked())
            self.preferencias.setValue("escala", self.escala)
            self.preferencias.setValue("ancho_indice", self.ancho_indice)
            evento.accept()
        else:
            evento.ignore()
