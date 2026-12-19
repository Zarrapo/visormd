"""Colores y estilos de la aplicación y del documento."""

FONDO = "#1a1b1d"

# Tema oscuro de la barra, el índice y el editor
ESTILO = """
QMainWindow, QToolBar, QTreeWidget, QPlainTextEdit { background: #1a1b1d; color: #ececec; border: 0; }
QToolBar { border-bottom: 1px solid #34363a; padding: 4px; spacing: 4px; }
QToolButton { color: #ececec; border: 0; border-radius: 6px; padding: 5px 9px; }
QToolButton:hover { background: #2a2b2e; }
QToolButton:checked { background: #4a4b4f; }
QWidget#segmento { background: #232427; border: 1px solid #2f3135; border-radius: 8px; }
QTreeWidget { padding: 24px 8px 8px 8px; outline: 0; show-decoration-selected: 0; }
QTreeWidget::item { padding: 5px 8px; border: 0; border-radius: 6px; }
QTreeWidget::item:hover { background: #242528; }
QTreeWidget::item:selected { background: #26303d; color: #ffffff; }
QTreeView::branch, QTreeView::branch:selected, QTreeView::branch:hover { background: #1a1b1d; border-image: none; image: none; }
QSplitter::handle { background: #2b2d30; width: 1px; }
QPlainTextEdit { padding: 16px; selection-background-color: #33567a; }
"""

CSS = """
html { background: #1a1b1d; color-scheme: dark; }
body { max-width: 760px; margin: 0 auto; padding: 32px 40px 80px; color: #ececec;
       font: 15px/1.6 "Noto Sans", "Inter", sans-serif; overflow-wrap: break-word; }
h1, h2, h3, h4 { line-height: 1.3; margin: 1.6em 0 .5em; font-weight: 600; }
h1 { font-size: 26px; } h2 { font-size: 21px; } h3 { font-size: 17px; } h4 { font-size: 15px; }
body > :first-child { margin-top: 0; }
h1, h2, h3, h4, h5, h6 { scroll-margin-top: 36px; }
a { color: #7ab4f5; text-decoration: none; } a:hover { text-decoration: underline; }
hr { border: 0; border-top: 1px solid #34363a; margin: 36px 6px; }
img { max-width: 100%; }
blockquote { margin: 1em 0; padding: 0 16px; border-left: 3px solid #44474c; color: #b9bbbf; }
code { font-family: "JetBrains Mono", "Hack", "Noto Sans Mono", monospace; font-size: .88em;
       background: #2a2b2e; border-radius: 4px; padding: 2px 4px; }

/* Tablas: caja redondeada, cabecera destacada y líneas finas entre filas */
.tabla { margin: 1em 0; border: 1px solid #2f3135; border-radius: 10px; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; vertical-align: top; padding: 7px 12px; }
th { background: #242528; font-weight: 600; font-size: 14px; }
td { font-size: 14px; border-top: 1px solid #2b2d30; }
tbody tr:hover { background: #202124; }

/* Caja de código con botón de copiar */
.caja { position: relative; margin: 1em 0; background: #222326; border: 1px solid #2f3135;
        border-radius: 10px; }
.caja pre { margin: 0; padding: 14px 52px 14px 16px; overflow-x: auto; line-height: 1.55; }
.caja pre code { background: none; padding: 0; font-size: 13px; }
.copiar { position: absolute; top: 8px; right: 8px; display: flex; padding: 6px; color: #a9abb0;
          background: #222326; border-radius: 6px; }
.copiar:hover { color: #fff; background: #34363a; }
"""
