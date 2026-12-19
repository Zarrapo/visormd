"""Conversión de Markdown a HTML."""

import html
import re

import markdown

from .iconos import ICONO_COPIAR
from .tema import css


def lineas_titulos(texto):
    """Número de línea (desde 0) de cada título del texto, en orden."""
    lineas, valla, anterior, libre = [], None, "", True
    for n, linea in enumerate(texto.split("\n")):
        if valla:
            if linea.rstrip() == valla:
                valla = None
            anterior = ""
            continue
        abre = re.match(r"(`{3,}|~{3,})", linea)
        if abre:
            valla, anterior, libre = abre.group(1), "", True
            continue
        sin_cita = re.sub(r"^(?: {0,3}> ?)+", "", linea)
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
    return lineas


def convertir(texto, oscuro=True):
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
    # La política de contenido impide que el documento ejecute código. De la red solo carga imágenes.
    documento = ('<!DOCTYPE html><html><head><meta charset="utf-8">'
                 '<meta http-equiv="Content-Security-Policy" '
                 "content=\"default-src 'none'; img-src file: data: http: https:; style-src 'unsafe-inline'\">"
                 f"<style>{css(oscuro)}</style></head><body>{cuerpo}</body></html>")
    return documento, md.toc_tokens, bloques
