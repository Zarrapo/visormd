"""Colores y estilos de la aplicación y del documento, en claro y en oscuro."""

from pathlib import Path
from string import Template

FLECHAS = Path(__file__).resolve().parent.as_posix()

OSCURO = {
    "fondo": "#1a1b1d", "texto": "#ececec", "linea": "#34363a",
    "boton_hover": "#2a2b2e", "boton_marcado": "#4a4b4f", "segmento": "#232427",
    "borde": "#2f3135", "item_hover": "#242528", "item_marcado": "#26303d",
    "item_texto": "#ffffff", "indice2": "#c3c6cc", "indice3": "#8b9098", "asa": "#2b2d30", "seleccion": "#33567a",
    "enlace": "#7ab4f5", "cita_linea": "#44474c", "cita": "#b9bbbf",
    "codigo": "#2a2b2e", "cabecera": "#242528", "fila": "#2b2d30",
    "fila_hover": "#202124", "caja": "#222326", "copiar": "#a9abb0",
    "copiar_texto": "#fff", "copiar_hover": "#34363a", "esquema": "dark", "barra": "#9f9f9f", "barra_fondo": "#2c2c2c",
    "tema": "oscuro", "hallado": "#6b5330", "actual_texto": "#000000", "visitado": "#b794f6", "tenue": "#5c6068", "enlace": "#7aa8f0", "marca": "#d9a04a",
}

CLARO = {
    "fondo": "#ffffff", "texto": "#1f2023", "linea": "#dfe0e4",
    "boton_hover": "#eeeff1", "boton_marcado": "#dddee2", "segmento": "#f4f4f6",
    "borde": "#dcdde1", "item_hover": "#f0f1f3", "item_marcado": "#dce8f8",
    "item_texto": "#10233d", "indice2": "#414a58", "indice3": "#737983", "asa": "#e4e5e8", "seleccion": "#b8d4f5",
    "enlace": "#1a63c4", "cita_linea": "#c9cbd0", "cita": "#55585e",
    "codigo": "#eeeef1", "cabecera": "#f3f4f6", "fila": "#e6e7ea",
    "fila_hover": "#f8f9fa", "caja": "#f6f7f8", "copiar": "#6b6e75",
    "copiar_texto": "#111", "copiar_hover": "#e4e5e8", "esquema": "light", "barra": "#8b8b8b", "barra_fondo": "#fcfcfc",
    "tema": "claro", "hallado": "#f1dfbf", "actual_texto": "#ffffff", "visitado": "#7b3fb0", "tenue": "#b4b8c0", "enlace": "#1f5fbf", "marca": "#b4761f",
}

# Barra, índice y editor
_ESTILO = Template("""
QMainWindow, QToolBar#barra, QTreeWidget#indice, QPlainTextEdit#editor { background: $fondo; color: $texto; border: 0; }
QToolBar#barra { border-bottom: 1px solid $linea; padding: 4px; spacing: 4px; }
QToolBar#barra QToolButton { color: $texto; border: 0; border-radius: 6px; padding: 5px 9px; }
QToolBar#barra QToolButton:hover { background: $boton_hover; }
QToolBar#barra QToolButton:checked { background: $boton_marcado; }
QToolBar#barra QToolButton::menu-indicator { image: none; }
QMenu#menu { background: $segmento; color: $texto; border: 1px solid $borde; padding: 5px; }
QMenu#menu::item { padding: 8px 24px 8px 22px; border-radius: 5px; }
QMenu#menu::icon { left: 12px; padding: 4px; }
QMenu#menu::icon:checked { background: $boton_marcado; border: 0; border-radius: 5px; }
QMenu#menu::item:selected { background: $boton_marcado; }
QMenu#menu::item:disabled { color: $indice3; }
QMenu#menu::separator { height: 1px; background: $linea; margin: 4px 6px; }
QFrame#busqueda { background: $segmento; border: 1px solid $borde; border-radius: 8px; }
QFrame#busqueda QLabel { color: $texto; }
QFrame#busqueda QLineEdit { background: $fondo; color: $texto; border: 1px solid transparent; border-radius: 5px; padding: 3px 7px; }
QFrame#busqueda QLineEdit[lleno="true"] { border-color: $marca; }
QFrame#busqueda QToolButton { background: $copiar_hover; color: $texto; border: 0; border-radius: 6px; padding: 3px 7px; }
QFrame#busqueda QToolButton:hover { background: $boton_marcado; }
QFrame#busqueda QToolButton:disabled:hover { background: $copiar_hover; }
QFrame#busqueda QToolButton#izquierdo { border-top-right-radius: 0; border-bottom-right-radius: 0; }
QFrame#busqueda QToolButton#derecho { border-top-left-radius: 0; border-bottom-left-radius: 0; }
QWidget#segmento { background: $segmento; border: 1px solid $borde; border-radius: 8px; }
QTreeWidget#indice { outline: 0; show-decoration-selected: 0; }
QTreeWidget#indice::item { padding: 2px 8px; margin: 1px 8px 1px 0; border: 0; border-radius: 6px; }
QTreeWidget#indice::item:hover { background: $item_hover; }
QTreeWidget#indice::item:selected { background: $item_marcado; color: $item_texto; }
QTreeWidget#indice::branch, QTreeWidget#indice::branch:selected, QTreeWidget#indice::branch:hover { background: $fondo; border-image: none; image: none; }
QSplitter#division::handle { background: $asa; width: 1px; }
QLabel#destino { background: $segmento; color: $texto; border: 1px solid $borde; border-left: 0; border-bottom: 0;
                 border-top-right-radius: 6px; padding: 3px 9px; font-size: 12px; }
QDialog#acerca { background: $fondo; }
QDialog#acerca QLabel { color: $texto; }
QDialog#acerca QLabel#nombre { font-size: 19px; font-weight: 600; }
QFrame#aviso { background: $segmento; border: 0; border-bottom: 1px solid $linea; }
QFrame#aviso QLabel { color: $texto; }
QFrame#aviso QPushButton { background: $boton_marcado; color: $texto; border: 0; border-radius: 6px; padding: 5px 12px; }
QPlainTextEdit#editor { selection-background-color: $seleccion; }
""")

# Barras de desplazamiento del editor y del índice, iguales a las de la vista previa
# (que dibuja el motor web); $c es el contenedor
_BARRA = Template("""
$c QScrollBar:vertical { width: 15px; margin: 18px 0; border: 0; background: $barra_fondo; }
$c QScrollBar::handle:vertical { min-height: 24px; margin: 0 3px; border-radius: 4px; background: $barra; }
$c QScrollBar::sub-line:vertical, $c QScrollBar::add-line:vertical {
    height: 18px; border: 0; background: $barra_fondo; subcontrol-origin: margin; }
$c QScrollBar::sub-line:vertical { subcontrol-position: top; }
$c QScrollBar::add-line:vertical { subcontrol-position: bottom; }
$c QScrollBar::up-arrow:vertical { width: 9px; height: 5px; image: url("$flechas/flecha-arriba-$tema.svg"); }
$c QScrollBar::down-arrow:vertical { width: 9px; height: 5px; image: url("$flechas/flecha-abajo-$tema.svg"); }
$c QScrollBar::add-page:vertical, $c QScrollBar::sub-page:vertical { background: none; }
$c QScrollBar:horizontal { height: 15px; border: 0; background: $barra_fondo; }
$c QScrollBar::handle:horizontal { min-width: 24px; margin: 3px 0; border-radius: 4px; background: $barra; }
$c QScrollBar::sub-line:horizontal, $c QScrollBar::add-line:horizontal { width: 0; border: 0; }
$c QScrollBar::add-page:horizontal, $c QScrollBar::sub-page:horizontal { background: none; }
""")

# Documento
_CSS = Template("""
html { background: $fondo; color-scheme: $esquema; }
body { max-width: 760px; margin: 0 auto; padding: 16px 40px 80px; color: $texto;
       font: 15px/1.5 "Noto Sans", "Inter", sans-serif; overflow-wrap: break-word; }
h1, h2, h3, h4 { line-height: 1.3; margin: 1.6em 0 .5em; font-weight: 600; }
h1 { font-size: 26px; } h2 { font-size: 21px; } h3 { font-size: 17px; } h4 { font-size: 15px; }
h1 { color: $item_texto; } h2 { color: $indice2; } h3, h4, h5, h6 { color: $indice3; }
body > :first-child { margin-top: 0; }
h1, h2, h3, h4, h5, h6 { scroll-margin-top: 16px; }
a { color: $enlace; text-decoration: none; } a:hover { text-decoration: underline; }
::highlight(otras) { background-color: $hallado; color: $texto; }
::highlight(actual) { background-color: $marca; color: $actual_texto; }
del { color: $cita; }
li.tarea { list-style: none; } li.tarea input { margin: 0 .5em 0 -1.4em; }
blockquote.alerta { border-left-color: var(--alerta); color: inherit; }
blockquote.alerta .titulo { color: var(--alerta); font-weight: 600; margin-bottom: .3em; }
.nota { --alerta: #4f8ff7; } .consejo { --alerta: #3fa45b; } .importante { --alerta: #9a6ee8; }
.aviso { --alerta: #c9922e; } .precaucion { --alerta: #e0605e; }
dt { font-weight: 600; margin-top: .8em; } dd { margin: 0 0 0 2em; }
.footnote { font-size: .9em; color: $cita; }
a.usado { color: $visitado; } a.roto { color: $marca; text-decoration: underline; }
hr { border: 0; border-top: 1px solid $linea; margin: 36px 6px; }
img { max-width: 100%; }
blockquote { margin: 1em 0; padding: 0 16px; border-left: 3px solid $cita_linea; color: $cita; }
code { font-family: "JetBrains Mono", "Hack", "Noto Sans Mono", monospace; font-size: .88em;
       background: $codigo; border-radius: 4px; padding: 2px 4px; }

/* Tablas: caja redondeada, cabecera destacada y líneas finas entre filas */
.tabla { margin: 1em 0; border: 1px solid $borde; border-radius: 10px; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; vertical-align: top; padding: 7px 12px; }
th { background: $cabecera; font-weight: 600; font-size: 14px; }
td { font-size: 14px; border-top: 1px solid $fila; }
tbody tr:hover { background: $fila_hover; }

/* Caja de código con botón de copiar */
.caja { position: relative; margin: 1em 0; background: $caja; border: 1px solid $borde;
        border-radius: 10px; }
.caja pre { margin: 0; padding: 14px 52px 14px 16px; overflow-x: auto; line-height: 1.55; }
.caja pre code { background: none; padding: 0; font-size: 13px; }
.copiar { position: absolute; top: 8px; right: 8px; display: flex; padding: 6px; color: $copiar;
          background: $caja; border-radius: 6px; }
.copiar:hover { color: $copiar_texto; background: $copiar_hover; }
""")


def colores(oscuro):
    return OSCURO if oscuro else CLARO


def estilo(oscuro):
    datos = dict(colores(oscuro), flechas=FLECHAS)
    barras = "".join(_BARRA.substitute(datos, c=c) for c in ("QPlainTextEdit#editor", "QTreeWidget#indice"))
    return _ESTILO.substitute(datos) + barras


def css(oscuro):
    return _CSS.substitute(colores(oscuro))
