# Ayuda de VisorMD

## Introducción

> `F1` cierra esta ayuda y te devuelve al trabajo en curso; la puedes volver a abrir con
> la misma tecla. `Esc` también la cierra.

Con VisorMD puedes leer y escribir documentos Markdown (ficheros `.md`): texto corriente
en el que unos signos indican títulos, listas, enlaces o tablas. Cada documento lo puedes
ver de dos maneras, y con `Ctrl+E` pasas de una a otra:

- **Modo vista:** con su formato, para leerlo.
- **Modo código:** tal como está escrito, para cambiarlo.

| Para | Cómo | Más |
| --- | --- | --- |
| Abrir un documento | Carpeta o `Ctrl+O` | [Abrir, crear y guardar](#abrir-crear-y-guardar) |
| Leer y seguir enlaces | Ojo o `Ctrl+E` | [Leer en modo vista](#leer-en-modo-vista) |
| Cambiarlo y guardarlo | `</>`, escribir y `Ctrl+S` | [Escribir en modo código](#escribir-en-modo-código) |
| Ir a una parte | Títulos de la izquierda | [Columna de títulos](#columna-de-títulos) |
| Encontrar un texto | Lupa o `Ctrl+F` | [Buscar](#buscar) |
| Cambiar un texto por otro | `Ctrl+H`, en modo código | [Buscar y reemplazar](#buscar-y-reemplazar) |

Tienes todos los botones en [Barra](#barra) y [Menú](#menú), y la forma de escribir cada
elemento, en [Markdown](#markdown).

## Abrir, crear y guardar

- **Abrir:** usa el botón de la carpeta o `Ctrl+O`, o haz doble clic sobre un fichero `.md`
  en el gestor de ficheros, si lo tienes asociado a VisorMD.
- **Crear:** en Dolphin, elige «Crear nuevo» y «Archivo Markdown…». También puedes escribir
  en VisorMD abierto sin documento; al guardar te pedirá nombre y carpeta.
- **Guardar:** pulsa el botón del disquete o `Ctrl+S`. Si cierras la ventana o abres otro
  documento con cambios sin guardar, te preguntará qué hacer con ellos.
- **Guardado automático:** actívalo con el botón de la A y guardará solo, tras dos segundos
  sin escribir y al cambiar de ventana. El documento tiene que tener ya nombre.
- **Cambios hechos por otro programa:** si no tienes nada pendiente, el
  documento se recarga. Si tienes cambios sin guardar, puedes elegir **Recargar** o
  **Conservar cambios**.

VisorMD abre ficheros en UTF-8, la codificación habitual.

## Leer en modo vista

Aquí lees el documento con su formato. Cada bloque de código tiene un icono para copiar su
contenido, y con el botón derecho copias la selección o la dirección de un enlace.

### Seguir enlaces

- Al pasar el ratón por un enlace ves a dónde lleva.
- Los enlaces a otros `.md` y a ficheros de texto como `LICENSE` se abren en VisorMD. Los
  web, de correo y a otros ficheros se abren en el programa del sistema.
- Un enlace puede llevar a un apartado, del mismo documento o de otro (`otro.md#apartado`).
- **Atrás** y **adelante** (`Alt+←`, `Alt+→`) te llevan por lo que has visitado y recuperan
  el punto de lectura. Al abrir otro archivo empiezas de nuevo.
- Los enlaces que has pulsado cambian a violeta. En ámbar ves los rotos, como los que
  apuntan a un archivo o a un apartado que falta. Los colores se conservan hasta cerrar la
  ventana.
- Para protegerte, los enlaces abren en otra aplicación texto, documentos de ofimática,
  PDF, imágenes, audio, vídeo y archivos comprimidos; el resto se marca como roto.

## Escribir en modo código

Aquí editas el texto del documento tal como está escrito. Entras con el botón `</>`.
Los títulos, la negrita, la cursiva, el tachado, el código, los enlaces, las listas y las
citas se resaltan, con sus signos atenuados. Para ver cómo queda, pasa al modo vista.

### Tablas

Ves las columnas alineadas, y el archivo queda como estaba. Con **Ajuste de línea**
activado, se alinean las tablas que caben en la ventana.

### Listas y citas

Cuando escribes una lista o una cita, VisorMD añade por ti los signos del comienzo de
línea.

| Tecla | Efecto |
| --- | --- |
| `Intro` | Empieza otro elemento con el mismo signo y sangría, o continúa la cita. Los números avanzan y las tareas quedan sin marcar. A mitad de línea, el resto pasa al elemento nuevo |
| `Intro` en un elemento vacío | Quita el signo y termina la lista |
| `Mayús+Intro` | Salta de línea sin signo |
| `Tab`, `Mayús+Tab` | Mete el elemento dentro del anterior, o lo saca |

«Deshacer» (`Ctrl+Z`) revierte a la vez el salto y el signo.

## Columna de títulos

En la columna de la izquierda tienes los títulos del documento abierto, el que estás
leyendo o editando. Pulsa uno para ir a ese punto. La sangría de cada uno indica su
nivel, es decir, el número de `#` con que está escrito.

Con el botón **Índice** (`Ctrl+I`) la muestras u ocultas. En un documento sin títulos no
aparece. En una ventana estrecha se oculta: vuelve cuando la ensanchas o pulsas el botón.

Si activas **Errores de estructura** en el menú, en modo código, un punto ámbar te señala:

| Error | Causa |
| --- | --- |
| Falta el nivel | Un título salta un nivel respecto al que lo contiene |
| Título vacío | `#` sin texto |
| Bloque de código sin cerrar | Faltan las comillas invertidas de cierre; el punto va en el título anterior |

## Buscar

Te ayuda a encontrar una palabra o una frase en el documento abierto, en modo vista y en
modo código.

Pulsa la lupa, arriba a la derecha, o `Ctrl+F`: la franja de búsqueda se abre al pie del
documento. Escribe en el campo **Buscar** y verás resaltadas las coincidencias, sin
distinguir mayúsculas; «2 de 5» indica que está marcada la segunda de cinco.

| Botón de la franja | Dibujo | Función | Tecla |
| --- | --- | --- | --- |
| Siguiente, Anterior | `↓`, `↑` | Marca otra coincidencia | `Intro`, `Mayús+Intro` |
| Borrar | Flecha de retroceso, dentro del campo | Vacía el campo | |
| Cerrar | `✕` | Cierra la franja | `Esc` |

### Buscar y reemplazar

Sirve para cambiar un texto por otro, por ejemplo un nombre que repites a lo largo del
documento. Lo tienes en modo código, con el botón `</>`.

1. Abre la franja de búsqueda con la lupa o `Ctrl+F`.
2. Pulsa el botón de dos flechas opuestas, a la izquierda del campo **Buscar**: debajo
   aparece el campo **Reemplazar por**. Con `Ctrl+H` haces los pasos 1 y 2 de una vez.
3. Escribe en **Buscar** el texto actual y en **Reemplazar por** el nuevo.
4. Haz el cambio con los botones de la segunda fila.

| Botón | Dibujo | Función | Tecla en «Reemplazar por» |
| --- | --- | --- | --- |
| Reemplazar | Una flecha hacia una barra | Cambia la coincidencia marcada y pasa a la siguiente | `Intro` |
| Reemplazar todo | Dos flechas hacia una barra | Cambia todas a la vez | `Mayús+Intro` |

Antes de cambiarlo todo, ten en cuenta que se cambian todas las apariciones, también las que forman parte de otra
palabra y las que difieren en mayúsculas: si sustituyes «sol», cambian también «solo» y
«Sol». El texto nuevo se escribe tal como lo pones. Con **Reemplazar**, de uno en uno,
puedes revisar cada caso.

Si dejas **Reemplazar por** vacío, el texto buscado se elimina. Y si algo no sale como
esperabas, con **Deshacer** (`Ctrl+Z`) vuelves atrás. El botón `⌃` oculta la segunda fila.

En cada campo caben 100 caracteres; cuando llegas al límite, su borde se vuelve ámbar.

## Barra

Es la fila de botones de arriba. Si sitúas el puntero sobre uno, ves su nombre. La tabla
los recorre de izquierda a derecha; los de guardar, deshacer, pegar y seleccionar son de
modo código, y **Guardar** aparece también en modo vista si hay cambios pendientes.

| Botón | Dibujo | Función | Atajo |
| --- | --- | --- | --- |
| Índice | Lista de líneas | Muestra u oculta la [columna de títulos](#columna-de-títulos) | `Ctrl+I` |
| Abrir | Carpeta | Abre un documento | `Ctrl+O` |
| Atrás, Adelante | Flechas izquierda y derecha | Vuelven a lo que leías antes de seguir un enlace; aparecen entonces, en modo vista | `Alt+←`, `Alt+→` |
| Guardar | Disquete | Guarda los cambios; un punto ámbar indica que los hay | `Ctrl+S` |
| Guardado automático | A en un círculo | Guarda por ti mientras trabajas | |
| Deshacer, Rehacer | Flechas curvas | Deshace un cambio o lo recupera | `Ctrl+Z`, `Ctrl+Mayús+Z` |
| Copiar | Dos hojas | Copia la selección o, sin ella, todo el documento | `Ctrl+C` (la selección) |
| Pegar | Portapapeles | Inserta lo copiado donde tengas el cursor | `Ctrl+V` |
| Seleccionar todo | Cuadro discontinuo | Selecciona el documento entero | `Ctrl+A` |
| Vista, Código | Ojo y `</>` | Cambia de modo | `Ctrl+E` |
| Buscar | Lupa | Abre o cierra la franja de búsqueda | `Ctrl+F` |
| Menú | Tres puntos | Las opciones de [Menú](#menú) | |

## Menú

Las encuentras en el botón de tres puntos. Las de edición aparecen en modo código.

| Entrada | Función | Atajo |
| --- | --- | --- |
| Aumentar y reducir letra | Cambia el tamaño de la letra, del 80 al 150 % | `Ctrl++`, `Ctrl+-` |
| Letra al 100 % | Restablece el tamaño | `Ctrl+0` |
| Números de línea | Numera las líneas; en modo código | `F11` |
| Ajuste de línea | Parte las líneas que no caben en la ventana; en modo código | |
| Alinear tablas | Muestra alineadas las columnas de las tablas; en modo código | |
| Caracteres no imprimibles | Muestra espacios, tabuladores y finales de línea; en modo código | `Ctrl+F10` |
| Errores de estructura | Señala en el índice los títulos y bloques mal escritos; en modo código | |
| Tema claro u oscuro | Cambia los colores de la aplicación | |
| Ayuda | Este documento; `F1` o `Esc` vuelven al trabajo en curso | `F1` |
| Sintaxis Markdown | Cómo se escribe cada elemento y cómo se ve | |
| Novedades | Los cambios de cada versión; `Esc` vuelve al trabajo en curso | |
| Acerca de VisorMD | Versión instalada y enlaces del proyecto | |

También cambias el tamaño de la letra con `Ctrl` y la rueda del ratón. La ayuda y la
sintaxis son de solo lectura.

## Markdown

En **Sintaxis Markdown**, en el menú, ves cómo se escribe cada elemento. Además de lo
básico, puedes usar:

- Listas y tablas sin línea en blanco delante, y listas anidadas con dos espacios.
- Listas de tareas (`- [x]`), texto `~~tachado~~` y direcciones escritas sin formato.
- Notas al pie (`[^1]`), que se reúnen al final del documento.
- Alertas: `[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]` y `[!CAUTION]` al
  comienzo de una cita.
- Enlaces a un apartado con el título en minúsculas y con guiones, tildes incluidas
  (`#más-información`).
- Bloques de código dentro de listas, citas y alertas, con su botón de copiar.
- Salto de línea con dos espacios o `\` al final; con los caracteres no imprimibles,
  se señala con `↵` en lugar de `¶`.
- Listas de definición: el término en una línea y, debajo, cada definición tras dos puntos
  (`: texto`).

## ¿Te ha gustado?

Ojalá VisorMD te resulte cómodo. Si echas algo en falta, tienes una idea o algo falla,
[cuéntalo aquí](https://github.com/Zarrapo/visormd/issues).

VisorMD es un proyecto libre, con licencia MIT: puedes usarlo, ver cómo está hecho y
adaptarlo a tu gusto. Está alojado en [GitHub](https://github.com/Zarrapo/visormd), y si
te gusta, puedes [dejarle una estrella](https://github.com/Zarrapo/visormd) con el botón
**Star**, arriba a la derecha: ayuda a que otras personas lo encuentren y anima a seguir.
