"""Lo más habitual de GitHub que python-markdown no resuelve por sí solo."""

import html
import re
import xml.etree.ElementTree as etree

from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor, SimpleTagInlineProcessor, SubstituteTagInlineProcessor
from markdown.preprocessors import Preprocessor
from markdown.treeprocessors import Treeprocessor

_ELEMENTO = re.compile(r"( *)([-*+]|\d{1,9}[.)])( +)(?=\S)")
_RAYA = re.compile(r" {0,3}([-*_])( *\1){2,} *$")  # «* * *» no es una lista
_SEPARADOR = re.compile(r" {0,3}\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")


_CITA = re.compile(r"(?: {0,3}> ?)+")
_VACIO = re.compile(r"-[ \t]*$")  # un elemento de lista sin texto, todavía
_APERTURA = re.compile(r"( *)(`{3,}(?=[^`]*$)|~{3,})")


def ancla(titulo, separador):
    """El identificador que GitHub da a un título: conserva las tildes."""
    return re.sub(r"[^\w\- ]", "", titulo.lower()).replace(" ", separador)


def numeradas():
    """Como «ancla», y numera los títulos repetidos como GitHub: titulo, titulo-1, titulo-2."""
    vistas = {}

    def anclar(titulo, separador):
        base = candidata = ancla(titulo, separador)
        while candidata in vistas:
            vistas[base] += 1
            candidata = f"{base}{separador}{vistas[base]}"
        vistas[candidata] = 0
        return candidata

    return anclar


class Vallas(Preprocessor):
    """Bloques de código que no empiezan en la primera columna: en listas, citas o con sangría.

    Los de la primera columna los resuelve el conversor. Ante la duda (sin cierre, o más
    sangrado de lo que permite su sitio) el texto se deja como está.
    """

    def run(self, lineas):
        salida, niveles, en_blanco, n = [], [], True, 0
        while n < len(lineas):
            linea = lineas[n]
            cita = _CITA.match(linea)
            prefijo = cita.group(0) if cita else ""
            resto = linea[len(prefijo):]
            apertura = _APERTURA.match(resto)
            if apertura:
                sangria, valla = len(apertura.group(1)), apertura.group(2)
                if not prefijo and not sangria:  # primera columna: se salta entero
                    fin = next((i for i in range(n + 1, len(lineas)) if lineas[i].rstrip(" ") == valla), n)
                    salida.extend(lineas[n:fin + 1])
                    n, en_blanco = fin + 1, False
                    continue
                columnas = [] if prefijo else [c for c in niveles if c <= sangria]
                base = columnas[-1] if columnas else 0
                codigo, fin = self.contenido(lineas, n, prefijo.count(">"), sangria, base, valla)
                if fin and sangria - base < 4:
                    niveles = columnas if not prefijo else []
                    marca = self.md.htmlStash.store(f"<pre><code>{html.escape(codigo)}</code></pre>")
                    hueco = prefijo.rstrip() if prefijo else ""
                    salida.extend([hueco, (prefijo.rstrip() + " " if prefijo else " " * base) + marca, hueco])
                    n, en_blanco = fin + 1, True
                    continue
            elemento = None if prefijo or _RAYA.match(linea) else _ELEMENTO.match(linea)
            if elemento and len(elemento.group(1)) < (niveles[-1] + 4 if niveles else 4):
                niveles = [c for c in niveles if c <= len(elemento.group(1))] + [elemento.end()]
            elif linea.strip() and en_blanco:
                niveles = [c for c in niveles if c <= len(linea) - len(linea.lstrip(" "))]
            salida.append(linea)
            en_blanco = not linea.strip()
            n += 1
        return salida

    @staticmethod
    def contenido(lineas, inicio, citas, sangria, base, valla):
        """El código del bloque y la línea de su cierre; (None, 0) si no está bien formado."""
        codigo = []
        for n in range(inicio + 1, len(lineas)):
            linea = lineas[n]
            if citas:
                cita = _CITA.match(linea)
                if not cita or cita.group(0).count(">") < citas:
                    break  # la cita termina sin cerrar el bloque
                for _ in range(citas):
                    linea = re.sub(r"^ {0,3}> ?", "", linea)
            margen = len(linea) - len(linea.lstrip(" "))
            if linea.strip().startswith(valla) and not linea.strip().strip(valla[0]) and margen <= base + 3:
                return "".join(c + "\n" for c in codigo), n
            if linea.strip() and margen < base:
                break  # sale del elemento de la lista
            codigo.append(linea[min(margen, sangria):])
        return None, 0


class Citas(Preprocessor):
    """Una cita tras una alerta y una línea en blanco es otra cita, como en GitHub."""

    def run(self, lineas):
        salida, alerta, en_cita, en_blanco = [], False, False, False
        for linea in lineas:
            cita = _CITA.match(linea)
            if not linea.strip():
                en_blanco = True
            elif cita and (en_blanco or not en_cita):  # empieza una cita
                if en_cita and alerta:
                    salida.extend([self.md.htmlStash.store("<!-- -->"), ""])
                alerta = bool(Alertas.MARCA.match(linea[cita.end():]))
                en_cita, en_blanco = True, False
            elif en_blanco:
                en_cita, en_blanco = False, False
            salida.append(linea)
        return salida


class Bloques(Preprocessor):
    """Listas y tablas sin línea en blanco delante, y listas anidadas con menos de cuatro espacios."""

    def run(self, lineas):
        salida, niveles, en_blanco = [], [], True  # niveles: columna del texto de cada elemento abierto
        valla, desplazar = None, 0
        for n, linea in enumerate(lineas):
            if valla:  # un bloque de código sangrado se deja como está
                salida.append(linea)
                if linea.strip() == valla:
                    valla = None
                en_blanco = False
                continue
            linea = self.vacio(linea, salida)
            if not linea.strip():
                salida.append(linea)
                en_blanco, desplazar = True, 0
                continue
            abre = re.match(r" +(`{3,}|~{3,})", linea)
            if abre:
                valla = abre.group(1)
                if len(linea) - len(linea.lstrip(" ")) < 4:
                    niveles = []  # con menos de cuatro espacios, el conversor da por terminada la lista
                salida.append(linea)
                en_blanco, desplazar = False, 0
                continue
            sangria = len(linea) - len(linea.lstrip(" "))
            elemento = None if _RAYA.match(linea) else _ELEMENTO.match(linea)
            if elemento and sangria < (niveles[-1] + 4 if niveles else 4):
                # Como en GitHub, a un párrafo solo lo interrumpe una lista con viñeta o que empiece en 1
                interrumpe = elemento.group(2) in ("-", "*", "+", "1.", "1)")
                if not niveles and not en_blanco and interrumpe:
                    salida.append("")
                if niveles or en_blanco or interrumpe:
                    while niveles and sangria < niveles[-1]:
                        niveles.pop()
                    linea = " " * (4 * len(niveles)) + linea[sangria:]
                    niveles.append(elemento.end())
                    # Las líneas que continúan el elemento se mueven con él
                    desplazar = 4 * (len(niveles) - 1) - sangria
            elif niveles and en_blanco and sangria >= niveles[0]:
                # Otro párrafo del elemento: se lleva, entero, a la sangría que espera el conversor
                hondo = sum(columna <= sangria for columna in niveles)
                desplazar = 4 * hondo - niveles[hondo - 1]
                linea = " " * (sangria + desplazar) + linea[sangria:]
                del niveles[hondo:]
            elif desplazar:
                linea = " " * max(sangria + desplazar, 0) + linea[sangria:]
            elif en_blanco:
                niveles = []
            siguiente = lineas[n + 1] if n + 1 < len(lineas) else ""
            if (not en_blanco and not niveles and "|" in linea and "|" in siguiente and _SEPARADOR.match(siguiente)
                    and "|" not in salida[-1]):
                salida.append("")
            salida.append(linea)
            en_blanco = False
        return salida

    @staticmethod
    def vacio(linea, anteriores):
        """Un «-» solo bajo una lista es otro elemento; el conversor lo toma por subrayado de título."""
        cita = _CITA.match(linea)
        prefijo = cita.group(0) if cita else ""
        if not _VACIO.match(linea[len(prefijo):]):
            return linea
        for anterior in reversed(anteriores):
            cita = _CITA.match(anterior)
            inicio = cita.end() if cita else 0
            if anterior[:inicio].count(">") != prefijo.count(">") or not anterior[inicio:].strip():
                break
            elemento = _ELEMENTO.match(anterior[inicio:])
            if elemento:  # con «*» no puede ser un subrayado; bajo una numerada quedaría como texto
                return prefijo.rstrip() if elemento.group(2)[0].isdigit() else prefijo + "* "
        return linea


class Direccion(InlineProcessor):
    """Una dirección escrita sin más es un enlace."""

    ANCESTOR_EXCLUDES = ("a",)

    def handleMatch(self, m, datos):
        direccion = m.group(0).rstrip(".,:;!?*_~'\"")
        while direccion.endswith(")") and direccion.count(")") > direccion.count("("):
            direccion = direccion[:-1]
        enlace = etree.Element("a", href=direccion)
        enlace.text = direccion
        return enlace, m.start(0), m.start(0) + len(direccion)


class Tareas(Treeprocessor):
    def run(self, raiz):
        for elemento in raiz.iter("li"):
            # En una lista con líneas en blanco el texto va dentro de un párrafo
            destino = elemento
            if not (elemento.text or "").strip() and len(elemento) and elemento[0].tag == "p":
                destino = elemento[0]
            marca = re.match(r"\[([ xX])\]\s+", destino.text or "")
            if not marca:
                continue
            casilla = etree.Element("input", type="checkbox", disabled="disabled")
            if marca.group(1) != " ":
                casilla.set("checked", "checked")
            casilla.tail, destino.text = destino.text[marca.end():], ""
            destino.insert(0, casilla)
            elemento.set("class", "tarea")


ALERTAS = {"NOTE": ("nota", "Nota"), "TIP": ("consejo", "Consejo"), "IMPORTANT": ("importante", "Importante"),
           "WARNING": ("aviso", "Aviso"), "CAUTION": ("precaucion", "Precaución")}


class Alertas(Treeprocessor):
    MARCA = re.compile(r"\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\][ \t]*(\n|$)")

    def run(self, raiz):
        for padre in list(raiz.iter()):
            for cita in [hijo for hijo in padre if hijo.tag == "blockquote"]:
                self.repartir(padre, cita)

    def repartir(self, padre, cita):
        """Markdown junta las citas separadas por una línea en blanco: cada marca empieza otra."""
        hijos = list(cita)
        for hijo in hijos:
            cita.remove(hijo)
        actual, sitio = cita, list(padre).index(cita)
        for hijo in hijos:
            marca = hijo.tag == "p" and self.MARCA.match(hijo.text or "")
            if not marca:
                actual.append(hijo)
                continue
            if len(actual):  # hay algo delante: la alerta va en una cita propia
                actual, sitio = etree.Element("blockquote"), sitio + 1
                actual.tail = "\n"
                padre.insert(sitio, actual)
            clase, nombre = ALERTAS[marca.group(1)]
            actual.set("class", "alerta " + clase)
            etree.SubElement(actual, "p", {"class": "titulo"}).text = nombre
            hijo.text = hijo.text[marca.end():]
            if hijo.text or len(hijo):
                actual.append(hijo)


class GitHub(Extension):
    def extendMarkdown(self, md):
        md.preprocessors.register(Vallas(md), "vallas_github", 27)  # antes que los bloques del conversor
        md.preprocessors.register(Citas(md), "citas_github", 22)  # antes que los bloques de HTML
        md.preprocessors.register(Bloques(md), "bloques_github", 15)  # tras apartar el código y el HTML
        md.inlinePatterns.register(SimpleTagInlineProcessor(r"(~~)(?=\S)(.+?)(?<=\S)~~", "del"), "tachado", 65)
        md.inlinePatterns.register(Direccion(r"(?<![\w/])https?://[^\s<>\x02\x03]+", md), "direccion", 75)
        md.treeprocessors.register(Tareas(md), "tareas", 15)
        md.treeprocessors.register(Alertas(md), "alertas", 25)
        md.inlinePatterns.register(SubstituteTagInlineProcessor(r"\\\n", "br"), "salto_barra", 185)
