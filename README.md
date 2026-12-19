<h1 align="center">VisorMD</h1>

<p align="center">Visor y editor minimalista de Markdown para Linux.</p>

| Vista | Código |
| --- | --- |
| ![Documento en modo vista, con el índice a la izquierda](recursos/capturas/vista.png) | ![El mismo documento en modo código](recursos/capturas/codigo.png) |

- Tablas cuidadas y bloques de código con botón para copiar.
- Índice lateral para saltar a cada título, al leer y al editar.
- Edición en el mismo programa, con un clic.
- Tema claro y oscuro.
- Probado en Fedora y TUXEDO OS, con KDE. Licencia [MIT](LICENSE).

## Instalación

Para Fedora y distribuciones basadas en Ubuntu, con `git` instalado. Las
dependencias están en [Requisitos](#requisitos):

```bash
git clone https://github.com/Zarrapo/visormd.git
cd visormd
./instalar.sh
```

Se instala en la carpeta del usuario. Si faltan bibliotecas, pregunta si
instalarlas con `sudo` (por defecto, sí). El instalador pregunta si los
`.md` deben abrirse con VisorMD (por defecto, sí):

| Orden | Asociación de los `.md` |
| --- | --- |
| `./instalar.sh` | Pregunta. Sin terminal donde responder, no la cambia |
| `./instalar.sh --asociar` | La establece sin preguntar |
| `./instalar.sh --no-asociar` | No la cambia |

Al desinstalar, los `.md` vuelven a la aplicación anterior.

Si tras asociar el doble clic sigue abriendo KWrite, suele deberse a que
`~/.config/mimeapps.list` fija KWrite para `text/plain` o
`application/octet-stream` en `[Default Applications]`. El instalador no cambia
esas preferencias.

Para actualizar, ver [Actualizar](INSTALAR.md#actualizar). Para desinstalar:

```bash
~/.local/share/visormd/instalar.sh --desinstalar
```

Con `--desinstalar --todo` se borran también las preferencias.

## Uso

```bash
visormd documento.md
```

| Acción | Atajo |
| --- | --- |
| Abrir | `Ctrl+O` |
| Guardar | `Ctrl+S` |
| Alternar vista y código | `Ctrl+E` |
| Mostrar u ocultar el índice | `Ctrl+I` |
| Caracteres no imprimibles, en código | `Ctrl+F10` |

Las imágenes `http` y `https` del documento se cargan al abrirlo, de modo que su servidor
sabe que se ha consultado.

Cada bloque de código tiene un icono para copiarlo. Arriba a la derecha se puede
copiar la selección o todo el documento, y pegar texto.

El último botón de la barra alterna entre tema claro y oscuro. Por defecto se usa
el del sistema; si se elige el otro, se recuerda hasta volver a pulsarlo.

VisorMD se abre como se cerró: con o sin índice, con el ancho que se le haya dado
arrastrando su borde, y en vista o en código. Un documento vacío, o la aplicación
abierta sin documento, empiezan en código.

## Requisitos

Python 3.11 o posterior, `markdown` y PySide6 o PyQt6 (con QtWebEngine y QtSvg).

```bash
sudo dnf install python3-pyside6 python3-markdown
```

```bash
sudo apt install python3-markdown python3-pyside6.qtsvg python3-pyside6.qtwebenginewidgets
```

Si `apt` no puede instalar PySide6 porque no encaja con el Qt del sistema:

```bash
sudo apt install python3-markdown python3-pyqt6 python3-pyqt6.qtsvg python3-pyqt6.qtwebengine
```

## Estructura

| Ruta | Contenido |
| --- | --- |
| `src/visormd/` | La aplicación: arranque, ventana, conversor, iconos y temas claro y oscuro |
| `datos/visormd.desktop` | Plantilla de la entrada del menú |
| `recursos/iconos/` | Icono de la aplicación |
| `instalar.sh` | Instalación y desinstalación |
| `tests/` | Pruebas |

## Pruebas

Sin instalar, la aplicación se ejecuta con `python3 src/visormd documento.md`.

```bash
python3 -m unittest discover -s tests
```

## Licencia

[MIT](LICENSE).

## Autoría

Diseñado por Zarrapo y desarrollado por Claude, de Anthropic.
