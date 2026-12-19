"""Correspondencia entre las líneas del texto y la altura en la vista.

Los títulos son los puntos comunes; entre uno y otro se reparte en proporción.
"""

# Devuelve [desplazamiento, alto de la ventana, alto del documento, altura de cada título].
# Como texto: las listas no llegan de vuelta desde el motor web
MEDIR = """(() => JSON.stringify([scrollY, innerHeight, document.body.scrollHeight,
    [...document.querySelectorAll('h1[id],h2[id],h3[id],h4[id],h5[id],h6[id]')]
        .map(e => e.getBoundingClientRect().top + scrollY)]))()"""
MARGEN = 16  # lo que deja la vista sobre un título al saltar a él


def interpolar(x, desde, hasta):
    """Valor de «hasta» que corresponde a x, dado en la escala creciente «desde»."""
    for i in range(len(desde) - 1):
        a, b = desde[i], desde[i + 1]
        if x < b:
            return hasta[i] + (hasta[i + 1] - hasta[i]) * max(x - a, 0) / (b - a) if b > a else hasta[i]
    return hasta[-1]


def puntos(lineas_titulos, total_lineas, alturas_titulos, alto_documento):
    """Parejas (líneas, alturas) que se corresponden."""
    n = min(len(lineas_titulos), len(alturas_titulos))
    lineas = [0, *lineas_titulos[:n], total_lineas]
    alturas = [0, *(max(y - MARGEN, 0) for y in alturas_titulos[:n]), alto_documento]
    return lineas, alturas
