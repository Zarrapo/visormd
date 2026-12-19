"""Conversión de Markdown a HTML."""

import html
import re

import markdown

from .iconos import ICONO_COPIAR
from .tema import css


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
