"""Conversión de Markdown a HTML."""

import functools
import html
import re

import markdown

from .github import GitHub, numeradas
from .iconos import ICONO_COPIAR
from .tema import css


# Dónde puede empezar un título: con «#», también dentro de una cita o de una lista
_ALMOHADILLA = re.compile(r"(?:[ \t]*>)*[ \t]*(?:(?:[-*+]|\d+\.)[ \t]+)*#{1,6}[ \t]*")
_SUBRAYADO = re.compile(r"(?:[ \t]*>)*[ \t]*(?:=+|-+)[ \t]*$")


def _candidatas(lineas):
    """(número de línea, columna de la marca) de lo que podría ser un título."""
    for n, linea in enumerate(lineas):
        almohadilla = _ALMOHADILLA.match(linea)
        if almohadilla:
            yield n, almohadilla.end()
        elif linea.strip() and n + 1 < len(lineas) and _SUBRAYADO.match(lineas[n + 1]):
            yield n, len(linea.rstrip())


@functools.lru_cache(maxsize=4)
def lineas_titulos(texto):
    """Número de línea (desde 0) de cada título, en el orden del índice.

    Decide el propio conversor, para no tener dos criterios: se marca cada línea que podría ser un
    título y se mira qué marcas acaban dentro de uno.
    """
    lineas = texto.split("\n")
    marcadas = list(lineas)
    for n, columna in _candidatas(lineas):
        marcadas[n] = f"{lineas[n][:columna]}\ue000{n}\ue001{lineas[n][columna:]}"
    cuerpo = _conversor().convert("\n".join(marcadas))
    halladas = []
    for titulo in re.findall(r"<h[1-6] id=.*?</h[1-6]>", cuerpo, re.S):
        marca = re.search("\ue000(\\d+)\ue001", titulo)
        if marca:
            halladas.append(int(marca.group(1)))
    return tuple(halladas)


def firma_titulos(texto):
    """Lo que decide los títulos: comparar esto evita convertir el documento a cada pulsación."""
    lineas = texto.split("\n")
    firma = [(lineas[n], lineas[n + 1][:1] if n + 1 < len(lineas) else "") for n, _ in _candidatas(lineas)]
    # Lo que puede convertir un título en texto, o al revés
    firma += [linea for linea in lineas if linea.lstrip(" >").startswith(("```", "~~~", "<"))
              or "-->" in linea]
    return firma + vallas_abiertas(texto)


def vallas_abiertas(texto):
    """Números de línea de los bloques de código que no se cierran."""
    abiertas, valla = [], None
    todas = [re.sub(r"^(?: {0,3}> ?)+", "", linea) for linea in texto.split("\n")]
    for n, linea in enumerate(todas):
        if valla:
            if linea.rstrip() == valla:
                valla = None
            continue
        abre = re.match(r"(`{3,}|~{3,})", linea)
        if abre:
            if any(otra.rstrip() == abre.group(1) for otra in todas[n + 1:]):
                valla = abre.group(1)
            else:
                abiertas.append(n)  # sin cierre no es un bloque: lo que sigue se formatea
    return abiertas


def lineas_con_salto(texto):
    """Números de línea (desde 0) que Markdown corta por acabar en dos espacios o en «\\»."""
    lineas = texto.split("\n")
    con_salto, valla, sangrado, anterior_vacia = set(), None, False, True
    for n, linea in enumerate(lineas):
        vacia = not linea.strip()
        if valla:
            if linea.strip(" >") == valla:
                valla = None
            anterior_vacia = False
            continue
        abre = re.match(r"(?:[ >]{0,3})(`{3,}|~{3,})|[ >]+(`{3,}|~{3,})(?=\w*$)", linea)
        if abre:
            valla = abre.group(1) or abre.group(2)
            continue
        # Bloque de código por sangría: empieza tras una línea en blanco
        sangrado = linea.startswith(("    ", "\t")) and (sangrado or anterior_vacia) or sangrado and vacia
        anterior_vacia = vacia
        sigue = n + 1 < len(lineas) and lineas[n + 1].strip()
        if linea.endswith(("  ", "\\")) and not vacia and sigue and not sangrado and not linea.startswith("#"):
            con_salto.add(n)
    return con_salto


def tiene_apartado(texto, ancla):
    """True si el documento tiene un destino con ese nombre: un título o un ancla escrita en HTML."""
    cuerpo = convertir(texto)[0].split("<body>", 1)[1]
    return any(html.unescape(v) == ancla for v in re.findall(r'\s(?:id|name)="([^"]*)"', cuerpo))


def _conversor():
    return markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc", "footnotes",
                                         "def_list", GitHub()],
                             extension_configs={"toc": {"slugify": numeradas()},
                                                "footnotes": {"BACKLINK_TITLE": "Volver al texto"}})


def convertir(texto, oscuro=True):
    """Devuelve (documento HTML, índice de títulos, contenido de cada caja de código)."""
    md = _conversor()
    cuerpo = md.convert(texto)
    bloques = []

    def caja(m):
        bloques.append(html.unescape(m.group(1)).rstrip("\n"))
        # Con «:», que ningún título conserva: «## C0» no puede llamarse igual que un botón
        return (f'<div class="caja"><a class="copiar" id="copiar:{len(bloques) - 1}" title="Copiar" '
                f'href="copiar:{len(bloques) - 1}">{ICONO_COPIAR}</a><pre><code>{m.group(1)}</code></pre></div>')

    cuerpo = re.sub(r"<pre><code[^>]*>(.*?)</code></pre>", caja, cuerpo, flags=re.S)
    cuerpo = cuerpo.replace("<table>", '<div class="tabla"><table>').replace("</table>", "</table></div>")
    # La política de contenido impide que el documento ejecute código. De la red solo carga imágenes.
    documento = ('<!DOCTYPE html><html><head><meta charset="utf-8">'
                 '<meta http-equiv="Content-Security-Policy" '
                 "content=\"default-src 'none'; img-src file: data: http: https:; style-src 'unsafe-inline'\">"
                 f"<style>{css(oscuro)}</style></head><body>{cuerpo}</body></html>")
    return documento, md.toc_tokens, bloques
