"""Resaltado de Markdown en el editor. Orienta al escribir; lo que se muestra lo decide el conversor."""

import re

from .conversor import vallas_abiertas
from .github import _SEPARADOR
from .qt import QColor, QFont, QFontMetricsF, QPlainTextEdit, QSyntaxHighlighter, QTextCharFormat
from .tema import colores

_CITA = re.compile(r"(?: {0,3}> ?)+")
_VALLA = re.compile(r" *(`{3,}(?=[^`]*$)|~{3,})")
_TITULO = re.compile(r"#{1,6}")
_MARCA_LISTA = re.compile(r" *([-*+:]|\d{1,9}[.)])[ \t]+(\[[ xX]\][ \t]+)?")
_RAYA = re.compile(r" {0,3}([-*_])( *\1){2,} *$")
_CODIGO = re.compile(r"(?<![\\`])(`+)(?!`)(.+?)(?<!`)\1(?!`)")
_ENLACE = re.compile(r"(!?\[)((?:[^\[\]]|\[[^\[\]]*\])*)(\]\([^()]*(?:\([^()]*\)[^()]*)*\))")
_DIRECCION = re.compile(r"(?<![\w/])https?://[^\s<>()]+")
_ENFASIS = (
    (re.compile(r"(?<!\\)(\*\*)(?=\S)(.+?)(?<=\S)\*\*"), {"negrita": True}),
    (re.compile(r"(?<![\w\\])(__)(?=\S)(.+?)(?<=\S)__(?!\w)"), {"negrita": True}),
    (re.compile(r"(?<![\\*])(\*)(?![\s*])([^*]+?)(?<![\s*\\])\*(?!\*)"), {"cursiva": True}),
    (re.compile(r"(?<![\w\\])(_)(?![\s_])([^_]+?)(?<![\s_\\])_(?!\w)"), {"cursiva": True}),
    (re.compile(r"(?<!\\)(~~)(?=\S)(.+?)(?<=\S)~~"), {"tachado": True, "color": "cita"}),
)
_NIVELES = {1: "item_texto", 2: "indice2"}  # los colores de la vista y del índice
MARCA = "indice3"
CABECERA, SEPARADOR, FILA = range(3)
MAX_FILAS = 500  # alinear una tabla mayor se nota al escribir en ella


def _barras(linea):
    """Posiciones de las «|» que separan celdas: no las escapadas ni las de un tramo de código."""
    codigo = [m.span() for m in _CODIGO.finditer(linea)]
    return [m.start() for m in re.finditer(r"(?<!\\)\|", linea)
            if not any(a <= m.start() < b for a, b in codigo)]


def _tablas(lineas, abiertas):
    """Cada tabla como la lista de sus líneas, sin contar las de los bloques de código."""
    valla, n = None, 0
    while n < len(lineas):
        linea = lineas[n]
        cita = _CITA.match(linea)
        inicio = cita.end() if cita else 0
        if valla:
            limpia = linea.strip(" >")
            if limpia.startswith(valla) and not limpia.strip(valla[0]):
                valla = None
            n += 1
            continue
        abre = _VALLA.match(linea[inicio:])
        if abre and n not in abiertas:
            valla = abre.group(1)
        elif ("|" in linea and n + 1 < len(lineas) and "|" in lineas[n + 1]
              and _SEPARADOR.match(lineas[n + 1][inicio:])):
            fin = n + 2
            while fin < len(lineas) and "|" in lineas[fin]:
                fin += 1
            yield list(range(n, fin))
            n = fin
            continue
        n += 1


class Resaltado(QSyntaxHighlighter):
    """También atenúa espacios y tabuladores: Qt dibuja sus marcas con el color del carácter."""

    def __init__(self, editor):
        super().__init__(editor.document())
        self.editor = editor
        self.abiertas = set()  # líneas que abren un bloque de código sin cierre
        self.filas = {}  # línea de tabla: (tipo de fila, barras, huecos para alinearla)
        self.lineas = 0
        editor.textChanged.connect(self.revisar)

    def revisar(self):
        """Vuelve a pintar lo que un cambio altera fuera de la línea tocada, que Qt no repinta."""
        lineas = self.editor.toPlainText().split("\n")
        abiertas = set(vallas_abiertas("\n".join(lineas)))
        filas = self.medir(lineas, abiertas)
        antes, desplazadas = self.filas, len(lineas) - self.lineas
        self.filas, self.lineas = filas, len(lineas)
        if abiertas != self.abiertas:
            self.abiertas = abiertas
            self.repintar()
        elif filas != antes:
            tocadas = set(filas) | set(antes)
            if desplazadas:  # las filas han cambiado de número: se repintan todas
                self.repintar(tocadas | {n + desplazadas for n in antes})
            else:
                self.repintar({n for n in tocadas if filas.get(n) != antes.get(n)})

    def medir(self, lineas, abiertas):
        """Las filas de las tablas y, si caben en la ventana, el hueco que iguala sus columnas."""
        filas = {}
        medida = QFontMetricsF(self.editor.font())
        sin_ajuste = self.editor.lineWrapMode() == QPlainTextEdit.LineWrapMode.NoWrap
        disponible = self.editor.viewport().width() - 2 * self.editor.document().documentMargin()
        for tabla in _tablas(lineas, abiertas):
            barras = {n: _barras(lineas[n]) for n in tabla}
            anchos = {n: [medida.horizontalAdvance(lineas[n][a:b])
                          for a, b in zip([0] + [p + 1 for p in barras[n]], barras[n])] for n in tabla}
            columnas = [max(f[i] for f in anchos.values() if i < len(f))
                        for i in range(max(map(len, anchos.values()), default=0))]
            huecos = {n: tuple((p - 1, columnas[i] - ancho) for i, (p, ancho) in enumerate(zip(barras[n], anchos[n]))
                               if p and columnas[i] - ancho > 0.5) for n in tabla}
            caben = sin_ajuste or all(medida.horizontalAdvance(lineas[n]) + sum(h for _, h in huecos[n]) <= disponible
                                      for n in tabla)
            for orden, n in enumerate(tabla):
                filas[n] = (min(orden, FILA), tuple(barras[n]),
                            huecos[n] if caben and self.editor.alinear and len(tabla) <= MAX_FILAS else ())
        return filas

    def repintar(self, lineas=None):
        """Vuelve a pintar esas líneas, o todas."""
        # Cambiar colores no es cambiar el texto, pero Qt marca el documento como modificado
        documento = self.editor.document()
        modificado = documento.isModified()
        antes = self.editor.blockSignals(True)
        if lineas is None:
            self.rehighlight()
        else:
            for n in sorted(lineas):
                bloque = documento.findBlockByNumber(n)
                if bloque.isValid():
                    self.rehighlightBlock(bloque)
        if not modificado:
            documento.setModified(False)
        self.editor.blockSignals(antes)

    def highlightBlock(self, texto):
        # Qt cuenta en UTF-16: un emoji ocupa dos posiciones
        self.posiciones = None
        if any(c > "\uffff" for c in texto):
            self.posiciones = [0]
            for c in texto:
                self.posiciones.append(self.posiciones[-1] + (2 if c > "\uffff" else 1))
        self.markdown(texto)
        if self.editor.marcas:
            tenue = QColor(colores(self.editor.oscuro)["tenue"])
            for i, caracter in enumerate(texto):
                if caracter in " \t":
                    sitio = self.sitio(i)
                    formato = self.format(sitio)
                    formato.setForeground(tenue)
                    self.setFormat(sitio, 1, formato)
        self.tabla(texto)

    def tabla(self, texto):
        fila = self.filas.get(self.currentBlock().blockNumber())
        # Mientras no se revisa el cambio, la medida puede ser de otra línea
        if not fila or any(p >= len(texto) or texto[p] != "|" for p in fila[1]):
            return
        tipo, barras, huecos = fila
        if tipo == CABECERA:
            self.pintar(0, len(texto), negrita=True)
        elif tipo == SEPARADOR:
            self.pintar(0, len(texto), color=MARCA)
        for p in barras:
            self.pintar(p, p + 1, color=MARCA)
        for posicion, hueco in huecos:
            if posicion < len(texto):
                sitio = self.sitio(posicion + 1) - 1
                formato = QTextCharFormat(self.format(sitio))
                formato.setFontLetterSpacingType(QFont.SpacingType.AbsoluteSpacing)
                formato.setFontLetterSpacing(hueco)
                self.setFormat(sitio, 1, formato)

    def sitio(self, i):
        return self.posiciones[i] if self.posiciones else i

    def pintar(self, inicio, fin, color=None, fondo=None, negrita=False, cursiva=False, tachado=False):
        """Añade estilo a un tramo, sin perder el que ya tenga."""
        tono = colores(self.editor.oscuro)
        for i in range(self.sitio(inicio), self.sitio(fin)):
            formato = QTextCharFormat(self.format(i))
            if color:
                formato.setForeground(QColor(tono[color]))
            if fondo:
                formato.setBackground(QColor(tono[fondo]))
            if negrita:
                formato.setFontWeight(QFont.Weight.Bold)
            if cursiva:
                formato.setFontItalic(True)
            if tachado:
                formato.setFontStrikeOut(True)
            self.setFormat(i, 1, formato)

    def markdown(self, texto):
        cita = _CITA.match(texto)
        inicio = cita.end() if cita else 0
        resto = texto[inicio:]

        # Estado de la línea: 0 fuera de un bloque de código; si no, el tipo y largo de su valla
        estado = max(self.previousBlockState(), 0)
        valla = _VALLA.match(resto)
        if estado:
            cierre = ("~" if estado % 2 else "`") * (estado // 2)
            limpia = texto.strip(" >")
            if limpia.startswith(cierre) and not limpia.strip(cierre[0]):
                self.pintar(0, len(texto), color=MARCA)
                self.setCurrentBlockState(0)
            else:
                self.pintar(0, len(texto), color="indice2", fondo="caja")
                self.setCurrentBlockState(estado)
            return
        if valla and self.currentBlock().blockNumber() not in self.abiertas:
            self.pintar(0, len(texto), color=MARCA)
            self.setCurrentBlockState(len(valla.group(1)) * 2 + valla.group(1).startswith("~"))
            return
        self.setCurrentBlockState(0)

        if cita:
            self.pintar(0, inicio, color=MARCA)
            self.pintar(inicio, len(texto), color="cita")
        if _RAYA.match(resto):
            self.pintar(inicio, len(texto), color=MARCA)
            return
        titulo = _TITULO.match(resto)
        if titulo:
            self.pintar(inicio, len(texto), color=_NIVELES.get(titulo.end(), "indice3"), negrita=True)
            self.pintar(inicio, inicio + titulo.end(), color=MARCA)
        else:
            lista = _MARCA_LISTA.match(resto)
            if lista:
                self.pintar(inicio, inicio + lista.end(), color=MARCA)
        self.en_linea(texto)

    def en_linea(self, texto):
        codigo = []  # dentro del código y de las direcciones no hay otras marcas
        for m in _CODIGO.finditer(texto):
            self.pintar(m.start(2), m.end(2), fondo="codigo")
            self.pintar(m.start(), m.start(2), color=MARCA)
            self.pintar(m.end(2), m.end(), color=MARCA)
            codigo.append(m.span())
        vetado = list(codigo)

        def libre(*posiciones):
            return not any(a <= p < b for p in posiciones for a, b in vetado)

        for m in _ENLACE.finditer(texto):
            if libre(m.start(), m.start(3)):
                self.pintar(m.start(), m.end(1), color=MARCA)
                self.pintar(m.start(2), m.end(2), color="enlace")
                self.pintar(m.start(3), m.end(), color=MARCA)
                vetado.append(m.span(3))
        for m in _DIRECCION.finditer(texto):
            if libre(m.start()):
                self.pintar(m.start(), m.end(), color="enlace")
                vetado.append(m.span())
        for patron, estilo in _ENFASIS:
            for m in patron.finditer(texto):
                largo = len(m.group(1))
                if libre(m.start(), m.end() - 1):
                    self.pintar(m.start() + largo, m.end() - largo, **estilo)
                    self.pintar(m.start(), m.start() + largo, color=MARCA)
                    self.pintar(m.end() - largo, m.end(), color=MARCA)
