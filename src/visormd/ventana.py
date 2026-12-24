"""Ventana principal: barra, árbol, vista, editor y preferencias."""

import html
import json
import tempfile
from pathlib import Path

from .acerca import Acerca
from .aviso import Aviso
from .buscar import Busqueda
from .conversor import convertir, firma_titulos, lineas_titulos, vallas_abiertas
from .disco import Disco
from .documentos import SINTAXIS, NOVEDADES
from .editor import Editor
from .enlaces import Enlaces
from .iconos import ICONO_COPIAR, ICONO_HECHO, icono
from .indice import ROL_AVISO, ROL_SALTO, Arbol, Sangrado
from .navegacion import ESCUCHAR_SALTOS, SALTAR, Navegacion, Pagina
from .posicion import MEDIR, interpolar, puntos
from .qt import (QAction, QApplication, QEvent, QColor, QFont, QGuiApplication, QHBoxLayout, QIcon, QKeySequence,
                 QMainWindow, QMenu, QPlainTextEdit, QSettings, QSize, QSizePolicy, QSplitter, QVBoxLayout,
                 QStackedWidget, Qt, QTextOption, QTimer, QToolBar, QToolButton, QTreeWidgetItem, QUrl,
                 QWebEnginePage, QWebEngineView, QWidget)
from .tema import colores, css, estilo

ANCHO_INDICE = 220
ANCHO_TEXTO = 540  # con menos, junto al índice no se lee bien: el índice se oculta
LETRA_EDITOR = 11  # puntos, al 100 %
ESCALA_MINIMA, ESCALA_MAXIMA, PASO_ESCALA = 80, 150, 10  # tamaño de letra, en %
PAUSA_GUARDADO = 2000  # milisegundos sin escribir antes del guardado automático
PAUSA_INDICE = 500  # milisegundos sin escribir antes de rehacer el índice
REVISION_DISCO = 1500  # milisegundos entre comprobaciones del fichero abierto
# setHtml no admite más de 2 MB una vez codificado (hasta el triple): a partir de aquí, por fichero
MAXIMO_DIRECTO = 600_000
ROL_NIVEL = Qt.ItemDataRole.UserRole + 1  # profundidad del título en el índice


class Ventana(Disco, Navegacion, QMainWindow):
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
        self.division.setChildrenCollapsible(False)  # el índice se oculta con su botón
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
        self.tablas = self.opcion("Alinear tablas")
        self.tablas.setChecked(True)
        self.tablas.toggled.connect(self.editor.alinear_tablas)
        self.numeros = self.opcion("Números de línea", "F11")
        self.numeros.toggled.connect(self.editor.ver_numeros)
        self.errores = self.opcion("Errores de estructura")
        self.errores.toggled.connect(self.avisar_errores)
        self.modo.toggled.connect(self.avisar_errores)
        for accion in (self.numeros, self.ajuste, self.tablas, self.marcas, self.errores):
            self.modo.toggled.connect(accion.setVisible)  # solo al editar

        self.aumentar = self.entrada("Aumentar letra", ("Ctrl++", "Ctrl+="), lambda: self.ampliar(1))
        self.reducir = self.entrada("Reducir letra", ("Ctrl+-",), lambda: self.ampliar(-1))
        normal = self.entrada("Letra al 100 %", ("Ctrl+0",), lambda: self.poner_escala(100))
        self.accion_tema = self.entrada("Tema claro", (), self.alternar_tema)
        ayuda = self.entrada("Ayuda", ("F1",), self.abrir_ayuda)
        sintaxis = self.entrada("Sintaxis Markdown", (), lambda: self.abrir_ayuda(SINTAXIS))
        novedades = self.entrada("Novedades", (), lambda: self.abrir_ayuda(NOVEDADES))
        acerca = self.entrada("Acerca de VisorMD", (), self.acerca)
        self.botones.update({"mas": self.aumentar, "menos": self.reducir, "normal": normal, "numeros": self.numeros,
                             "ajuste": self.ajuste, "tablas": self.tablas, "marcas": self.marcas, "errores": self.errores,
                             "ayuda": ayuda, "sintaxis": sintaxis, "novedades": novedades, "acerca": acerca})  # para que su icono cambie con el tema

        menu = QMenu(self)
        menu.setObjectName("menu")
        for grupo in ((self.aumentar, self.reducir, normal),
                      (self.numeros, self.ajuste, self.tablas, self.marcas, self.errores),
                      (self.accion_tema,), (ayuda, sintaxis, novedades, acerca)):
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
        atajo = QAction(self)
        atajo.setShortcut(QKeySequence("Ctrl+H"))
        atajo.triggered.connect(lambda _=False: self.busqueda.abrir(reemplazar=True))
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
        if self.preferencias.contains("geometria"):  # tamaño y si estaba maximizada
            self.restoreGeometry(self.preferencias.value("geometria"))
        self.mostrar()

        # Se abre como se cerró la última vez
        self.ancho_indice = self.preferencias.value("ancho_indice", ANCHO_INDICE, type=int)
        self.division.setSizes([self.ancho_indice, self.width() - self.ancho_indice])
        self.indice.setVisible(self.preferencias.value("indice", True, type=bool))
        self.indice_previo = None  # si un documento vacío lo ha ocultado, cómo estaba
        self.estrecha = False
        self.indice_estrecho = False  # activado, pero apartado porque la ventana es estrecha
        self.encajar_indice()
        self.marcas.setChecked(self.preferencias.value("marcas", False, type=bool))
        self.numeros.setChecked(self.preferencias.value("numeros", False, type=bool))
        self.automatico.setChecked(self.preferencias.value("automatico", False, type=bool))
        self.errores.setChecked(self.preferencias.value("errores", False, type=bool))
        self.ajuste.setChecked(self.preferencias.value("ajuste", True, type=bool))
        self.tablas.setChecked(self.preferencias.value("tablas", True, type=bool))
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
        self.editor.resaltado.revisar()
        self.firma = None  # el índice se rehace con el nuevo tamaño
        self.actualizar_indice()

    def preparar_vista(self):
        self.vista.setZoomFactor(self.escala / 100)
        if self.vista.focusProxy():  # es quien recibe el ratón
            self.vista.focusProxy().installEventFilter(self)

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
        self.editor.resaltado.revisar()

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
        self.indice_estrecho = self.estrecha  # en una ventana estrecha no se desactiva
        self.ver_indice(self.indice.isHidden())

    def ver_indice(self, ver):
        self.indice.setVisible(ver)
        if ver and self.division.sizes()[0] == 0:  # ocultado desde el arranque
            self.division.setSizes([self.ancho_indice, self.width() - self.ancho_indice])

    def encajar_indice(self):
        """Aparta el índice al estrecharse la ventana y lo devuelve al ensancharse."""
        estrecha = self.width() < self.ancho_indice + ANCHO_TEXTO
        if estrecha == self.estrecha:
            return
        self.estrecha = estrecha
        if estrecha and not self.indice.isHidden():
            self.indice_estrecho = True
            self.ver_indice(False)
        elif not estrecha and self.indice_estrecho:
            self.indice_estrecho = False
            if self.indice_previo is None:
                self.ver_indice(True)
            else:  # documento sin títulos: volverá con el primero
                self.indice_previo = True

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        if hasattr(self, "estrecha"):
            self.encajar_indice()

    def indice_para(self, sin_titulos):
        """Un documento sin títulos se muestra sin índice; el estado anterior se recupera después."""
        if sin_titulos and self.indice_previo is None:
            self.indice_previo = self.indice_estrecho or not self.indice.isHidden()
            self.indice_estrecho = False
        if sin_titulos:
            self.indice.setVisible(False)
        elif self.indice_previo is not None:
            self.indice_estrecho = self.indice_previo and self.estrecha
            self.ver_indice(self.indice_previo and not self.estrecha)
            self.indice_previo = None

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

    def closeEvent(self, evento):
        if self.descartar_cambios():
            visible = (self.indice_previo if self.indice_previo is not None
                       else self.indice_estrecho or not self.indice.isHidden())
            self.preferencias.setValue("geometria", self.saveGeometry())
            self.preferencias.setValue("indice", visible)
            self.preferencias.setValue("codigo", self.codigo_preferido)
            self.preferencias.setValue("marcas", self.marcas.isChecked())
            self.preferencias.setValue("numeros", self.numeros.isChecked())
            self.preferencias.setValue("automatico", self.automatico.isChecked())
            self.preferencias.setValue("errores", self.errores.isChecked())
            self.preferencias.setValue("ajuste", self.ajuste.isChecked())
            self.preferencias.setValue("tablas", self.tablas.isChecked())
            self.preferencias.setValue("escala", self.escala)
            self.preferencias.setValue("ancho_indice", self.ancho_indice)
            evento.accept()
        else:
            evento.ignore()
