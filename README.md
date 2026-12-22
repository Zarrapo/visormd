<h1 align="center">VisorMD</h1>

<p align="center">Visor y editor minimalista de Markdown para Linux.</p>

| Visor | Editor |
| --- | --- |
| ![Documento en modo vista, con el índice a la izquierda](recursos/capturas/vista.png) | ![El mismo documento en modo código](recursos/capturas/codigo.png) |

- Tablas cuidadas y bloques de código con botones de edición.
- Índice lateral para saltar a cada título, al leer y al editar.
- Navegación entre documentos enlazados, con atrás y adelante.
- Edición en el mismo programa, con guardado automático opcional, números de línea
  y caracteres no imprimibles.
- Tema claro y oscuro.
- Probado en Raspberry Pi OS, Fedora, openSUSE Tumbleweed y TUXEDO OS (Ubuntu), con KDE.
- Licencia [MIT](LICENSE).

## Instalación

Fedora, openSUSE Tumbleweed, Raspberry Pi OS (Debian) y distribuciones basadas en
Ubuntu, con `git`:

```bash
git clone https://github.com/Zarrapo/visormd.git
cd visormd
./instalar.sh
```

Opciones, actualización y desinstalación: [INSTALAR.md](INSTALAR.md).

## Funciones

- **Modos:** vista y código. Un documento vacío, o la aplicación abierta sin
  documento, empiezan en código; los demás, en el último modo elegido. Al cambiar
  se mantiene el sitio, con precisión de sección.
- **Índice:** salta a cada título en ambos modos y se actualiza al escribir. El
  sangrado y el color siguen el nivel escrito. En los documentos sin títulos se oculta.
- **Enlaces:** los botones atrás y adelante recorren los documentos enlazados y
  recuperan la posición de lectura. Al pasar el ratón por un enlace, o por esos
  botones, se muestra el destino. Los enlaces pulsados cambian de color, y los rotos
  se distinguen.
- **Errores de estructura:** botón opcional que señala en el índice, con un punto
  ámbar, los saltos de nivel, los títulos vacíos y los bloques de código sin cerrar.
- **Vista:** icono de copia en cada bloque de código y menú contextual para copiar,
  seleccionar y copiar la dirección de un enlace.
- **Edición:** deshacer, rehacer, copiar, pegar, seleccionar todo, números de línea,
  caracteres no imprimibles (con `↵` en los saltos de línea de Markdown) y ajuste de
  línea.
- **Tamaño de letra:** del 80 al 150 % en la vista, el editor y el índice, con los
  botones `A−` y `A+` o `Ctrl` y la rueda.
- **Guardado:** punto en el botón de guardar mientras hay cambios pendientes (en modo
  vista, el botón solo aparece entonces) y confirmación antes de sobrescribir un fichero modificado por otro programa.
  Guardado automático opcional (botón `A`, junto al de guardar): tras dos segundos sin
  escribir y al cambiar de ventana, nunca sobre cambios ajenos.
- **Cambios en el disco:** sin nada pendiente, el documento se recarga solo en el
  mismo sitio; con cambios sin guardar, una franja permite recargar o conservar los
  cambios.
- **Preferencias recordadas:** tema (por defecto, el del sistema), índice y su ancho,
  modo, guardado automático, errores de estructura, números de línea, caracteres no
  imprimibles, ajuste de línea y tamaño de letra.
- **Dolphin:** «Archivo Markdown…» en el menú «Crear nuevo».

| Acción | Atajo |
| --- | --- |
| Abrir | `Ctrl+O` |
| Guardar | `Ctrl+S` |
| Deshacer y rehacer | `Ctrl+Z`, `Ctrl+Mayús+Z` |
| Alternar vista y código | `Ctrl+E` |
| Documento anterior y siguiente | `Alt+←`, `Alt+→` |
| Aumentar, reducir y restablecer la letra | `Ctrl++`, `Ctrl+-`, `Ctrl+0` |
| Mostrar u ocultar el índice | `Ctrl+I` |
| Caracteres no imprimibles | `Ctrl+F10` |
| Números de línea | `F11` |
| Acerca de VisorMD | `F1` |

```bash
visormd documento.md
```

Uso y particularidades de Markdown: [AYUDA.md](AYUDA.md).

## Arquitectura

Python 3.11 o posterior, con Qt 6 mediante PySide6 o, donde este no es compatible
con el Qt del sistema, PyQt6. La vista usa Qt WebEngine; la conversión a HTML,
`python-markdown`.

| Componente | Función |
| --- | --- |
| `src/visormd/__main__.py` | Arranque |
| `src/visormd/ventana.py` | Ventana, barra, índice, modos, ficheros y preferencias |
| `src/visormd/conversor.py` | Markdown a HTML, posición de los títulos y saltos de línea |
| `src/visormd/editor.py` | Editor, números de línea y caracteres no imprimibles |
| `src/visormd/acerca.py`, `revision.py` | Cuadro «Acerca de» y commit instalado |
| `src/visormd/aviso.py` | Franja de aviso de cambios en el disco |
| `src/visormd/indice.py` | Sangrado y marcas de error del índice |
| `src/visormd/enlaces.py` | Enlaces usados y rotos, y destino al pasar el ratón |
| `src/visormd/posicion.py` | Correspondencia de posiciones entre los dos modos |
| `src/visormd/tema.py`, `iconos.py` | Temas claro y oscuro, e iconos |
| `src/visormd/qt.py` | Elección entre PySide6 y PyQt6 |
| `instalar.sh`, `datos/` | Instalación, entrada de menú y plantilla de Dolphin |
| `tests/` | Pruebas |

## Criterios de diseño

- El documento no ejecuta código: la política de contenido solo admite estilos e
  imágenes, y la vista no navega fuera del propio documento.
- Los enlaces a otros `.md` y a ficheros de texto sin extensión, como `LICENSE`, se
  abren en VisorMD; los web, de correo y a otros ficheros, en el programa del sistema.
- Un enlace no abre ficheros que puedan ejecutar o instalar algo: lanzadores, scripts,
  programas y paquetes. Los ficheros con permiso de ejecución solo se abren si son
  PDF, imágenes, audio, vídeo, documentos de ofimática o texto.
- Las imágenes `http` y `https` se cargan al abrir el documento, por lo que su
  servidor registra la consulta.
- El arranque define de antemano las variables de entorno que el motor web añadiría
  con sus hilos en marcha, causa de cierres ocasionales.

## Limitaciones

- Dialecto de `python-markdown` (tablas, bloques de código, listas estrictas e
  índice), no CommonMark ni GitHub: sin tachado, listas de tareas ni salto con
  barra invertida.
- Solo ficheros UTF-8.

## Desarrollo

La aplicación se ejecuta sin instalar con `python3 src/visormd documento.md`. La
variable `VISORMD_QT=pyqt6` fuerza PyQt6.

```bash
python3 -m unittest discover -s tests
```

## Licencia

[MIT](LICENSE).

## Autoría

Diseñado por Zarrapo y desarrollado por Claude, de Anthropic.
