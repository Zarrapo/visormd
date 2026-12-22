# Ayuda de VisorMD

VisorMD muestra y edita documentos Markdown, en modo vista o en modo código.

## Barra

Cada botón muestra su nombre al situar el puntero encima. Los de edición y guardado
solo aparecen en modo código; en modo vista, guardar aparece si hay cambios pendientes.

| Botón | Función | Atajo |
| --- | --- | --- |
| Índice | Muestra u oculta el índice | `Ctrl+I` |
| Abrir | Abre un documento | `Ctrl+O` |
| Atrás, adelante | Recorre los documentos enlazados; en modo vista, tras seguir un enlace | `Alt+←`, `Alt+→` |
| Guardar | Guarda; el punto ámbar indica cambios pendientes | `Ctrl+S` |
| `A` | Guardado automático | |
| Deshacer, rehacer | Historial del documento abierto | `Ctrl+Z`, `Ctrl+Mayús+Z` |
| Errores de estructura | Marca en el índice los errores de los títulos y bloques | |
| Números de línea | Numera las líneas | `F11` |
| `¶` | Muestra espacios, tabuladores y finales de línea | `Ctrl+F10` |
| Ajuste de línea | Parte las líneas largas | |
| Copiar | La selección o, sin ella, el documento | `Ctrl+C` |
| Pegar | Inserta en el cursor | `Ctrl+V` |
| Seleccionar todo | Selecciona el documento | `Ctrl+A` |
| Vista, código | Cambia de modo | `Ctrl+E` |
| `A−`, `A+` | Tamaño de letra, del 80 al 150 % | `Ctrl+-`, `Ctrl++` |
| Tema | Claro u oscuro | |

Otros atajos: `Ctrl+0` restablece el tamaño de letra, `Ctrl` y la rueda lo cambian, y
`F1` muestra la versión, el commit instalado y los enlaces.

## Índice

En un documento sin títulos el índice se oculta, y reaparece al escribir el primero.

El sangrado corresponde al número de `#` de cada título. Con los errores de estructura
activados, un punto ámbar señala:

| Error | Causa |
| --- | --- |
| Falta el nivel | Un título salta un nivel respecto al que lo contiene |
| Título vacío | `#` sin texto |
| Bloque de código sin cerrar | Comillas invertidas de apertura sin cierre; la marca va en el título anterior |

## Vista

- Cada bloque de código tiene un icono para copiar su contenido.
- El menú contextual copia la selección o la dirección de un enlace.
- Los enlaces a otros `.md` y a ficheros de texto sin extensión, como `LICENSE`, se
  abren en VisorMD; los web, de correo y a otros ficheros, en el programa del sistema.
- Por seguridad, un enlace no abre lanzadores, scripts, programas ni paquetes. Los
  ficheros con permiso de ejecución solo se abren si son PDF, imágenes, audio, vídeo,
  documentos de ofimática o texto.
- Tras seguir un enlace a otro `.md`, los botones atrás y adelante (`Alt+←`, `Alt+→`)
  recorren los documentos visitados. Al volver a uno, con los botones o con un enlace,
  se recupera la posición de lectura. Abrir otro archivo vacía el recorrido.
- Al pasar el ratón por un enlace, o por atrás y adelante, se muestra el destino.
- Los enlaces pulsados cambian a violeta, y a ámbar los que no llevan a nada: un archivo
  que no existe o que VisorMD no abre, o un apartado que no está en el documento. Los enlaces
  web no se comprueban. Los colores se conservan hasta cerrar la ventana.

## Ficheros

- El guardado automático actúa tras dos segundos sin escribir y al cambiar de ventana,
  solo en documentos con nombre.
- Si otro programa modifica el fichero y no hay cambios pendientes, el documento se
  recarga. Si los hay, una franja ofrece **Recargar** o **Conservar cambios**.
- Solo se admiten ficheros UTF-8.

## Markdown

VisorMD usa el dialecto de `python-markdown`, con diferencias respecto a GitHub:

- Un salto de línea dentro de un párrafo requiere dos espacios al final de la línea.
  En modo código, `¶` lo señala con `↵`.
- Las listas y las tablas requieren una línea en blanco antes.
- Las listas anidadas se sangran cuatro espacios.
- No hay texto tachado ni listas de tareas.
