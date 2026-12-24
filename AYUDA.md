# Ayuda de VisorMD

VisorMD muestra y edita documentos Markdown, en modo vista o en modo código.

## Barra

Cada botón muestra su nombre al situar el puntero encima. Los de edición y guardado
solo aparecen en modo código; en modo vista, guardar aparece si hay cambios pendientes.

| Botón | Función | Atajo |
| --- | --- | --- |
| Índice | Muestra u oculta el índice | `Ctrl+I` |
| Abrir | Abre un documento | `Ctrl+O` |
| Atrás, adelante | Recorre los documentos enlazados y los saltos a apartados; en modo vista, tras seguir un enlace | `Alt+←`, `Alt+→` |
| Guardar | Guarda; el punto ámbar indica cambios pendientes | `Ctrl+S` |
| `A` | Guardado automático | |
| Deshacer, rehacer | Historial del documento abierto | `Ctrl+Z`, `Ctrl+Mayús+Z` |
| Copiar | La selección o, sin ella, el documento | `Ctrl+C` |
| Pegar | Inserta en el cursor | `Ctrl+V` |
| Seleccionar todo | Selecciona el documento | `Ctrl+A` |
| Vista, código | Cambia de modo | `Ctrl+E` |
| Buscar | Abre o cierra la búsqueda; marcado mientras está abierta | `Ctrl+F` |
| Menú (tres puntos) | Opciones de la tabla siguiente | |

## Menú

| Entrada | Función | Atajo |
| --- | --- | --- |
| Aumentar y reducir letra | Tamaño de letra, del 80 al 150 % | `Ctrl++`, `Ctrl+-` |
| Letra al 100 % | Restablece el tamaño | `Ctrl+0` |
| Números de línea | Numera las líneas; en modo código | `F11` |
| Ajuste de línea | Parte las líneas largas; en modo código | |
| Alinear tablas | Iguala en pantalla el ancho de las columnas; en modo código | |
| Caracteres no imprimibles | Muestra espacios, tabuladores y finales de línea; en modo código | `Ctrl+F10` |
| Errores de estructura | Marca en el índice los errores de títulos y bloques; en modo código | |
| Tema claro u oscuro | Cambia el tema | |
| Ayuda | Este documento, de solo lectura; «Atrás», o `F1` otra vez, devuelve al anterior | `F1` |
| Sintaxis Markdown | Cómo se escribe cada elemento y cómo se ve; de solo lectura | |
| Acerca de VisorMD | Versión, commit instalado y enlaces | |

`Ctrl` y la rueda también cambian el tamaño de letra.

## Búsqueda

`Intro` y `Mayús+Intro` recorren las coincidencias. La franja se cierra con `Esc`,
con ✕ o con el botón Buscar. No distingue mayúsculas. Los campos admiten 100 caracteres;
al alcanzarlos, el borde se muestra en ámbar.

En el modo código, la flecha de la izquierda, o `Ctrl+H`, despliega el reemplazo:
el botón de una flecha (o `Intro` en el segundo campo) sustituye la coincidencia marcada y
pasa a la siguiente, y el de dos flechas (o `Mayús+Intro`), todas. Con el campo vacío se eliminan. Se revierte con
«Deshacer».

## Índice

En un documento sin títulos el índice se oculta, y reaparece al escribir el primero.

En una ventana estrecha también se oculta, sin desactivarse: vuelve al ensancharla.
Con la ventana estrecha, el botón lo muestra.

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
  abren en VisorMD, salvo los ocultos; los web, de correo y a otros ficheros, en el programa del sistema.
- Por seguridad, en otra aplicación un enlace solo abre texto, documentos de ofimática,
  PDF, imágenes, audio, vídeo y archivos comprimidos. No abre lanzadores, scripts,
  programas, paquetes, documentos con macros ni tipos desconocidos, que se marcan como
  rotos.
- Tras seguir un enlace a otro `.md`, los botones atrás y adelante (`Alt+←`, `Alt+→`)
  recorren los documentos visitados. Al volver a uno, con los botones o con un enlace,
  se recupera la posición de lectura. Abrir otro archivo vacía el recorrido.
- Un enlace puede llevar a un apartado, del mismo documento o de otro
  (`otro.md#apartado`); tras saltar, «Atrás» vuelve al punto de partida.
- Al pasar el ratón por un enlace, o por atrás y adelante, se muestra el destino.
- Los enlaces pulsados cambian a violeta, y a ámbar los que no llevan a nada: un archivo
  que no existe o que VisorMD no abre, o un apartado que no está en el documento. Los enlaces
  web no se comprueban. Los colores se conservan hasta cerrar la ventana.

## Modo código

El editor resalta títulos, negrita, cursiva, tachado, código, enlaces, listas y citas,
y atenúa las marcas. Es una ayuda para escribir: el resultado definitivo es el del modo
vista.

En las tablas, las columnas se alinean sin modificar el archivo. Con **Ajuste de línea**
activado, solo las tablas que caben en el ancho de la ventana. Las de más de 500 filas no se alinean.

En las listas y las citas, fuera de los bloques de código:

| Tecla | Efecto |
| --- | --- |
| `Intro` | Añade un elemento con la misma marca y sangría. Las numeradas avanzan, sin renumerar las siguientes, y las tareas quedan sin marcar. A mitad de línea, el resto pasa al elemento nuevo |
| `Intro` en un elemento vacío | Quita la marca y termina la lista |
| `Mayús+Intro` | Salta de línea sin marca |
| `Tab`, `Mayús+Tab` | Anida y desanida el elemento |

`Ctrl+Z` deshace a la vez el salto y la marca.

## Ficheros

- El guardado automático actúa tras dos segundos sin escribir y al cambiar de ventana,
  solo en documentos con nombre.
- Si otro programa modifica el fichero y no hay cambios pendientes, el documento se
  recarga. Si los hay, una franja ofrece **Recargar** o **Conservar cambios**.
- Solo se admiten ficheros UTF-8.

## Markdown

VisorMD admite lo más habitual de GitHub:

- Listas y tablas sin línea en blanco delante, y listas anidadas con dos espacios.
- Listas de tareas (`- [x]`), texto `~~tachado~~` y direcciones escritas sin formato.
- Notas al pie (`[^1]`), que se reúnen al final del documento.
- Alertas: `[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]` y `[!CAUTION]` al
  comienzo de una cita.
- Enlaces a un apartado con el título en minúsculas y con guiones, tildes incluidas
  (`#más-información`).
- Bloques de código dentro de listas, citas y alertas, con su botón de copiar.
- Salto de línea con dos espacios o `\` al final; en modo código, `¶` lo señala con `↵`.

Además, listas de definición, que GitHub no admite: el término en una línea y, debajo,
cada definición tras dos puntos (`: texto`).

No admite diagramas, fórmulas, coloreado del código ni emojis por nombre.
