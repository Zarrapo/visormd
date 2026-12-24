<h1 align="center">VisorMD</h1>

<p align="center">Visor y editor de Markdown para Linux.</p>

| Visor | Editor |
| --- | --- |
| ![Documento en modo vista, con el índice a la izquierda](recursos/capturas/vista.png) | ![El mismo documento en modo código](recursos/capturas/codigo.png) |

- Tablas cuidadas y bloques de código con botones de edición.
- Lo más habitual del Markdown de GitHub: tareas, tachado, alertas y notas al pie.
- Listas de definición.
- Índice lateral para saltar a cada título, al leer y al editar.
- Navegación entre documentos enlazados, con atrás y adelante.
- Búsqueda de texto en la vista y en el editor.
- Ayuda y guía de sintaxis Markdown dentro de la aplicación.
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
- **Enlaces:** llevan a otros documentos y a sus apartados. Los botones atrás y
  adelante recorren los documentos enlazados y los saltos dentro de cada uno, y
  recuperan la posición de lectura. Al pasar el ratón por un enlace, o por esos
  botones, se muestra el destino. Los enlaces pulsados cambian de color, y los rotos
  se distinguen.
- **Markdown:** tablas y listas sin línea en blanco delante, tareas, tachado,
  direcciones sin formato, notas al pie, alertas y bloques de código en listas y citas.
  También listas de definición.
- **Búsqueda:** franja al pie del documento que resalta las coincidencias y las recorre,
  sin distinguir mayúsculas. En el modo código también las reemplaza, una a una o todas.
- **Menú:** el botón de tres puntos reúne el tamaño de letra, el tema, las opciones del
  modo código, la ayuda, la sintaxis Markdown, las novedades y «Acerca de». La ayuda y la sintaxis se
  leen en la propia aplicación, sin posibilidad de editarlas, y «Atrás» devuelve al
  documento anterior.
- **Ventana estrecha:** el índice se oculta y vuelve al ensancharla.
- **Errores de estructura:** opción del menú que señala en el índice, con un punto
  ámbar, los saltos de nivel, los títulos vacíos y los bloques de código sin cerrar.
- **Vista:** icono de copia en cada bloque de código y menú contextual para copiar,
  seleccionar y copiar la dirección de un enlace.
- **Resaltado en el editor:** títulos, negrita, cursiva, código, enlaces, listas y
  citas, con las marcas atenuadas.
- **Tablas en el editor:** separadores atenuados, cabecera destacada y columnas
  alineadas en pantalla, sin modificar el archivo.
- **Listas en el editor:** `Intro` continúa listas, tareas y citas, y en un elemento
  vacío las termina; `Tab` y `Mayús+Tab` anidan y desanidan.
- **Edición:** deshacer, rehacer, copiar, pegar, seleccionar todo, números de línea,
  caracteres no imprimibles (con `↵` en los saltos de línea de Markdown) y ajuste de
  línea.
- **Tamaño de letra:** del 80 al 150 % en la vista, el editor y el índice, con el
  menú, los atajos o `Ctrl` y la rueda.
- **Guardado:** punto en el botón de guardar mientras hay cambios pendientes (en modo
  vista, el botón solo aparece entonces) y confirmación antes de sobrescribir un fichero modificado por otro programa.
  Guardado automático opcional (botón `A`, junto al de guardar): tras dos segundos sin
  escribir y al cambiar de ventana, nunca sobre cambios ajenos.
- **Cambios en el disco:** sin nada pendiente, el documento se recarga solo en el
  mismo sitio; con cambios sin guardar, una franja permite recargar o conservar los
  cambios.
- **Preferencias recordadas:** tema (por defecto, el del sistema), tamaño de la ventana, índice y su ancho,
  modo, guardado automático, errores de estructura, números de línea, caracteres no
  imprimibles, ajuste de línea, alineación de tablas y tamaño de letra.
- **Dolphin:** «Archivo Markdown…» en el menú «Crear nuevo».

| Acción | Atajo |
| --- | --- |
| Abrir | `Ctrl+O` |
| Buscar, siguiente, anterior y cerrar | `Ctrl+F`, `Intro`, `Mayús+Intro`, `Esc` |
| Reemplazar en modo código: abrir, una y todas | `Ctrl+H`, `Intro`, `Mayús+Intro` |
| Guardar | `Ctrl+S` |
| Deshacer y rehacer | `Ctrl+Z`, `Ctrl+Mayús+Z` |
| Continuar una lista o cita, y saltar de línea sin marca | `Intro`, `Mayús+Intro` |
| Anidar y desanidar un elemento de lista | `Tab`, `Mayús+Tab` |
| Alternar vista y código | `Ctrl+E` |
| Documento anterior y siguiente | `Alt+←`, `Alt+→` |
| Aumentar, reducir y restablecer la letra | `Ctrl++`, `Ctrl+-`, `Ctrl+0` |
| Mostrar u ocultar el índice | `Ctrl+I` |
| Caracteres no imprimibles | `Ctrl+F10` |
| Números de línea | `F11` |
| Ayuda, y volver desde ella | `F1` |
| Cerrar la ayuda o las novedades | `Esc` |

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
| `src/visormd/ventana.py` | Ventana, barra, índice, modos y preferencias |
| `src/visormd/disco.py` | Abrir, guardar y seguir los cambios del fichero |
| `src/visormd/navegacion.py` | Enlaces, apartados y recorrido de atrás y adelante |
| `src/visormd/destinos.py`, `documentos.py` | Qué abre un enlace, y la ayuda y la sintaxis |
| `src/visormd/conversor.py` | Markdown a HTML, líneas de los títulos y saltos de línea |
| `src/visormd/github.py` | Ampliaciones del conversor para el Markdown de GitHub |
| `src/visormd/editor.py` | Editor, números de línea y caracteres no imprimibles |
| `src/visormd/resaltado.py` | Resaltado de Markdown en el editor |
| `src/visormd/acerca.py`, `revision.py` | Cuadro «Acerca de» y commit instalado |
| `src/visormd/buscar.py` | Búsqueda en la vista y en el editor |
| `src/visormd/aviso.py` | Franja de aviso de cambios en el disco |
| `src/visormd/indice.py` | Sangrado y marcas de error del índice |
| `src/visormd/enlaces.py` | Enlaces usados y rotos, y destino al pasar el ratón |
| `src/visormd/posicion.py` | Correspondencia de posiciones entre los dos modos |
| `src/visormd/tema.py`, `iconos.py` | Temas claro y oscuro, e iconos |
| `src/visormd/qt.py` | Elección entre PySide6 y PyQt6 |
| `recursos/documentos/`, `recursos/imagenes/` | Documento de sintaxis Markdown del menú e imágenes de ejemplo |
| `instalar.sh`, `datos/` | Instalación, entrada de menú y plantilla de Dolphin |
| `tests/`, `.github/workflows/` | Pruebas, y su ejecución automática en GitHub |
| `.forgejo/workflows/` | Instalación en los escritorios con ejecutor propio, desde Forgejo |

## Criterios de diseño

- El documento no ejecuta código: la política de contenido solo admite estilos e
  imágenes, y la vista no navega fuera del propio documento.
- Los enlaces a otros `.md` y a ficheros de texto sin extensión, como `LICENSE`, se
  abren en VisorMD, salvo los ocultos; los web, de correo y a otros ficheros, en el programa del sistema.
- En otra aplicación, un enlace solo abre tipos conocidos que no ejecutan ni instalan
  nada: texto, ofimática, PDF, imágenes, audio, vídeo y archivos comprimidos. Los
  ficheros con permiso de ejecución han de ser además documentos, imágenes o texto.
- El índice toma los títulos del propio conversor, para coincidir con la vista.
- Las imágenes `http` y `https` se cargan al abrir el documento, por lo que su
  servidor registra la consulta.
- Los documentos de gran tamaño llegan a la vista a través de un fichero temporal,
  porque el motor web limita a 2 MB lo que se le entrega directamente.
- El arranque define de antemano las variables de entorno que el motor web añadiría
  con sus hilos en marcha, causa de cierres ocasionales.

## Limitaciones

- El conversor es `python-markdown`, no CommonMark: cubre lo más habitual de GitHub,
  sin diagramas, fórmulas, coloreado del código ni emojis por nombre.
- Solo ficheros UTF-8.

## Desarrollo

La aplicación se ejecuta sin instalar con `python3 src/visormd documento.md`. La
variable `VISORMD_QT=pyqt6` fuerza PyQt6.

```bash
python3 -m unittest discover -s tests
```

`tests/referencia/` contiene documentos de muestra y su conversión aprobada. Tras un
cambio buscado, se regenera con `VISORMD_ACTUALIZAR=1` y se revisa la diferencia.

## Licencia

[MIT](LICENSE).

## Autoría

Diseñado por Zarrapo y desarrollado por Claude, de Anthropic.
