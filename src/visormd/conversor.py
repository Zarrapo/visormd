"""Conversión de Markdown a HTML."""

import html
import re

import markdown

from .github import GitHub, numeradas
from .iconos import ICONO_COPIAR
from .tema import css


def lineas_titulos(texto):
    """Número de línea (desde 0) de cada título del texto, en orden."""
    return _recorrer(texto)[0]


def vallas_abiertas(texto):
    """Números de línea de los bloques de código que no se cierran."""
    return _recorrer(texto)[1]


def _recorrer(texto):
    lineas, abiertas, valla, anterior, libre = [], [], None, "", True
    todas = texto.split("\n")
    for n, linea in enumerate(todas):
        if valla:
            if re.sub(r"^(?: {0,3}> ?)+", "", linea).rstrip() == valla:
                valla = None
            anterior = ""
            continue
        sin_cita = re.sub(r"^(?: {0,3}> ?)+", "", linea)
        abre = re.match(r"(`{3,}|~{3,})", sin_cita)
        if abre:
            if any(re.sub(r"^(?: {0,3}> ?)+", "", otra).rstrip() == abre.group(1) for otra in todas[n + 1:]):
                valla, anterior, libre = abre.group(1), "", True
                continue
            abiertas.append(n)  # sin cierre no es un bloque: lo que sigue se formatea
        if re.match(r"#{1,6}", sin_cita):
            lineas.append(n)
            anterior, libre = "", True
            continue
        elif anterior and re.fullmatch(r"(=+|-+) *", sin_cita):
            lineas.append(n - 1)  # título subrayado
            anterior, libre = "", True
            continue
        else:
            # Solo la primera línea de un bloque puede ser un título subrayado
            anterior = sin_cita if sin_cita.strip() and libre else ""
        libre = not sin_cita.strip()
    return lineas, abiertas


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


def convertir(texto, oscuro=True):
    """Devuelve (documento HTML, índice de títulos, contenido de cada caja de código)."""
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc", "footnotes", GitHub()],
                           extension_configs={"toc": {"slugify": numeradas()}, "footnotes": {"BACKLINK_TITLE": "Volver al texto"}})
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
