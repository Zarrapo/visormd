"""Dibujos de los botones."""

from .qt import QByteArray, QColor, QIcon, QPainter, QPixmap, QSvgRenderer, Qt

ICONO_COPIAR = ('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
                'stroke-width="1.8" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/>'
                '<path d="M15 5.5V5a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h.5"/></svg>')
ICONO_HECHO = ('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#3fa45b" '
               'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>')

# Trazos de los iconos propios de la barra (lienzo de 24 x 24)
TRAZOS = {
    "reemplazar": '<path d="M4 8h16M16 4l4 4-4 4M20 16H4M8 12l-4 4 4 4"/>',
    "borrar": '<path d="M21 5H9l-6 7 6 7h12a1 1 0 0 0 1-1V6a1 1 0 0 0-1-1zM17.5 9.5l-5 5M12.5 9.5l5 5"/>',
    # Coordenadas para 18 px de lado, con las rectas sobre la rejilla de píxeles
    "sustituir": '<path d="M2.67 12h12M10 7.33L14.67 12 10 16.67M20 4v16"/>',
    "sustituir_todo": ('<path d="M2.67 6.67h12M10.67 2.67l4 4-4 4M2.67 17.33h12M10.67 13.33l4 4-4 4'
                       'M20 2.67v18.67"/>'),
    "anterior": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "siguiente": '<path d="M12 5v14M6 13l6 6 6-6"/>',
    "cerrar": '<path d="M18 6L6 18M6 6l12 12"/>',
    "plegar": '<path d="M6 15l6-6 6 6"/>',
    "indice": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.5M4 12h.5M4 18h.5"/>',
    "atras": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "adelante": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "buscar": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>',
    "menu": '<g fill="currentColor" stroke="none"><circle cx="12" cy="5" r="2.1"/><circle cx="12" cy="12" r="2.1"/><circle cx="12" cy="19" r="2.1"/></g>',
    # Entradas del menú
    "mas": '<path d="M3 19L8.5 5 14 19M5 14h7M16 12h6M19 9v6"/>',
    "menos": '<path d="M3 19L8.5 5 14 19M5 14h7M16 12h6"/>',
    "normal": '<path d="M5 19l7-14 7 14M7.5 14h9"/>',
    "numeros": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18M5.5 7.5h1M5.5 12h1M5.5 16.5h1M12 8h6M12 12h6M12 16h4"/>',
    "tablas": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 4v16M15 4v16"/>',
    "ajuste": '<path d="M4 6h16M4 12h13a3 3 0 0 1 0 6h-4M15.5 15.5L13 18l2.5 2.5M4 18h5"/>',
    "marcas": '<path d="M13 4v16M17.5 4v16M19.5 4H9.5a4.5 4.5 0 0 0 0 9H13"/>',
    "errores": '<path d="M4 6h11M8 12h7M12 18h3M20 6v7M20 17.5h.01"/>',
    "sol": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M18.7 5.3l-1.8 1.8M7.1 16.9l-1.8 1.8"/>',
    "luna": '<path d="M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11z"/>',
    "ayuda": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.4-1 .9-1 1.7M12 17h.01"/>',
    "sintaxis": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M5.5 15V9l3 3.5 3-3.5v6M17 9v6M14.5 12.5L17 15l2.5-2.5"/>',
    "novedades": '<path d="M11 4l2 5.5 5.5 2-5.5 2-2 5.5-2-5.5-5.5-2 5.5-2zM19 3v4M17 5h4"/>',
    "acerca": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>',
    "abrir": '<path d="M3 7a2 2 0 0 1 2-2h4l2.5 2.5H19a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "guardar": '<path d="M5 3h11l5 5v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M7 3v5h8V3M7 21v-7h10v7"/>',
    "ver": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
    "codigo": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 5l-3 14"/>',
    "copiar": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M15 5.5V5a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h.5"/>',
    "pegar": '<rect x="5" y="5" width="14" height="16" rx="2"/><rect x="9" y="3" width="6" height="4" rx="1"/><path d="M9 12h6M9 16h4"/>',
    "deshacer": '<path d="M9 14L4 9l5-5M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
    "rehacer": '<path d="M15 14l5-5-5-5M20 9H9.5a5.5 5.5 0 0 0 0 11H13"/>',
    "seleccionar": '<path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3M11 4h2M11 20h2M4 11v2M20 11v2M8.5 9.5h7M8.5 12h7M8.5 14.5h7"/>',
    "automatico": '<circle cx="12" cy="12" r="9"/><path d="M8.5 16L12 7.5 15.5 16M9.8 13h4.4"/>',
    "hecho": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
}


# Lados en píxeles: los de la barra, el menú y la franja (16, 18 y 20) a las escalas habituales.
# Con el exacto, Qt no reduce el dibujo y las líneas finas no se emborronan
LADOS = (16, 18, 20, 22, 24, 25, 27, 30, 32, 36, 40, 48)


def icono(nombre, oscuro=True, aviso=False, color=None):
    """Icono de la barra; con «aviso», lleva un punto ámbar en la esquina."""
    color = color or ("#3fa45b" if nombre == "hecho" else "#e2e3e6" if oscuro else "#3c3e43")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
           f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{TRAZOS[nombre].replace("currentColor", color)}</svg>')
    trazado = QSvgRenderer(QByteArray(svg.encode()))
    dibujo = QIcon()
    for lado in LADOS:
        imagen = QPixmap(lado, lado)
        imagen.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(imagen)
        trazado.render(pintor)
        if aviso:
            pintor.scale(lado / 48, lado / 48)  # el punto se mide sobre un lienzo de 48
            pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
            pintor.setPen(Qt.PenStyle.NoPen)
            # Primero se borra alrededor, para que el punto no toque el dibujo
            pintor.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            pintor.setBrush(QColor("black"))
            pintor.drawEllipse(26, -2, 24, 24)
            pintor.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            pintor.setBrush(QColor("#d9a04a" if oscuro else "#b4761f"))
            pintor.drawEllipse(30, 2, 16, 16)
        pintor.end()
        dibujo.addPixmap(imagen)
        tenue = QPixmap(imagen.size())  # botón sin nada que hacer
        tenue.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(tenue)
        pintor.setOpacity(0.3)
        pintor.drawPixmap(0, 0, imagen)
        pintor.end()
        dibujo.addPixmap(tenue, QIcon.Mode.Disabled)
    return dibujo
