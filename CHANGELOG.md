# Cambios

## Posterior a 1.6.0

### Mejoras

- Ayuda reescrita, con una introducción y cada apartado explicado desde el principio.
- **Novedades** en el menú, con los cambios de cada versión.
- `Esc` cierra la ayuda, la sintaxis y las novedades.

### Correcciones

- `F1` sale siempre de la ayuda: también tras seguir un enlace dentro de ella y si se
  abrió sin ningún documento.

## 1.6.0

### Mejoras

- Interlineado de la vista más compacto.
- Listas en el editor: `Intro` continúa listas, tareas y citas, `Mayús+Intro` salta
  sin marca, y `Tab` y `Mayús+Tab` anidan y desanidan.
- `F1` en la ayuda vuelve al documento anterior.
- Reemplazar en el modo código, una coincidencia o todas (`Ctrl+H`).

### Correcciones

- El índice y el documento no se pueden plegar arrastrando el separador.
- Un elemento de lista vacío ya no convierte en título el anterior.

## 1.5.0

### Mejoras

- Listas de definición: el término en una línea y cada definición, debajo, tras
  dos puntos.
- Resaltado de Markdown en el editor.
- Tablas alineadas en el editor, sin modificar el archivo, con la opción
  **Alinear tablas** en el menú.
- El índice se oculta en una ventana estrecha y vuelve al ensancharla.
- La ventana se abre con el tamaño con el que se cerró.

### Correcciones

- `F1` muestra la ayuda en modo vista también cuando su fichero ya estaba abierto
  en modo código.

## 1.4.1

### Mejoras

- Un enlace solo abre en otra aplicación tipos conocidos como seguros.

### Correcciones

- El índice muestra los mismos títulos que la vista, y al pulsarlo en modo código va
  a la línea correcta.

## 1.4.0

### Mejoras

- Markdown de GitHub: listas y tablas sin línea en blanco, listas anidadas con dos
  espacios, tareas, tachado, direcciones sueltas, notas al pie, alertas y salto de
  línea con `\`.
- Los bloques de código dentro de listas, citas y alertas se muestran en su caja,
  con botón de copiar.
- Los enlaces a apartados conservan las tildes (`#más-información`).
- Ayuda dentro de la aplicación (`F1`), de solo lectura, e iconos en el menú.
- «Sintaxis Markdown» en el menú: cómo se escribe cada elemento y cómo se ve.
- Búsqueda de texto en la vista y en el editor (`Ctrl+F`).
- Menú de tres puntos con el tamaño de letra, el tema, las opciones del modo código y «Acerca de».
- Un enlace no abre ficheros ocultos sin extensión.
- Los enlaces a otros ficheros se abren en su aplicación, salvo los ejecutables.
- El índice se oculta en los documentos sin títulos.
- Los enlaces a ficheros de texto sin extensión, como `LICENSE`, se abren en VisorMD.

### Correcciones

- La cita que sigue a una alerta se muestra aparte y no dentro de ella.
- Los enlaces a un apartado de otro documento llevan a ese apartado.
- «Atrás» vuelve al punto de partida tras saltar a un apartado.
- Los documentos grandes se muestran en la vista en lugar de quedar en blanco.
- Los títulos repetidos se numeran como en GitHub y las anclas `<a name>` funcionan.
- Una línea de una lista que empieza por `#` ya no aparece como título.
- «Copiar» no altera un título llamado como `C0`, y un enlace `copiar:` no válido se ignora.

## 1.3.0

### Mejoras

- Botones atrás y adelante en la vista para recorrer los documentos enlazados.
- Los enlaces pulsados cambian de color y los rotos se distinguen.
- El destino se muestra al pasar el ratón por un enlace, o por atrás y adelante.
- Un documento vacío se abre en modo texto y sin índice, también al iniciar sin archivo.
- Índice con filas más juntas, fondos separados y la misma barra de desplazamiento que el
  editor y la vista.
- En el visor no se muestran los botones de guardado si no hay cambios pendientes.
- Caracteres no imprimibles en un tono atenuado.
- Tamaño de letra ajustable, del 80 al 150 %.
- «Acerca de» con la versión, el commit instalado, la ayuda, la licencia y el
  repositorio (`F1`).
- El instalador instala las bibliotecas también en openSUSE.

### Correcciones

- El instalador ya no muestra avisos de `xdg-mime` y comprueba la asociación de los
  `.md`.

## 1.2.0

### Mejoras

- El índice se actualiza al escribir.
- El sangrado del índice respeta el nivel escrito de cada título.
- Marcas de error opcionales en el índice: salto de nivel, título vacío y bloque de
  código sin cerrar.
- Botones de deshacer y rehacer en modo texto.
- Ajuste de línea opcional en modo texto, activado por defecto.
- Copiar, pegar y seleccionar todo agrupados.
- Ayudas emergentes y avisos más breves.

### Correcciones

- Con un bloque de código sin cerrar, el índice situaba mal los títulos siguientes.

## 1.1.0

### Mejoras

- Botón «Seleccionar todo». Pegar y seleccionar todo solo aparecen en modo texto.
- Se detectan los cambios hechos por otro programa: recarga, o aviso si hay algo sin
  guardar.
- Guardado automático opcional, con un botón junto al de guardar.
- Números de línea opcionales en modo código.
- Al cambiar de modo se mantiene el sitio: la vista va adonde está el cursor y el
  editor, a lo que se estaba leyendo.
- En modo código, botón para ver espacios, tabuladores y finales de línea. Los saltos
  de línea de Markdown (dos espacios al final) se marcan con ↵.
- Un documento vacío, y la aplicación abierta sin documento, empiezan en modo código.
- El instalador añade «Archivo Markdown…» al menú «Crear nuevo» de Dolphin.
- El botón de guardar lleva un punto ámbar mientras haya cambios sin guardar.
- Menú contextual en la vista: copiar, seleccionar todo y copiar la dirección de un
  enlace.
- Los niveles de título se distinguen por color, en el índice y en la vista.
- Letra del índice algo mayor.
- En modo código, pulsar un título del índice lleva el cursor a ese título sin salir
  del editor.
- Se muestran las imágenes de internet (`http` y `https`) que incluya el documento.
- Instalador para Fedora y distribuciones basadas en Ubuntu, con desinstalación.
- El instalador pregunta antes de instalar las bibliotecas que falten y antes de
  asociar los `.md`.
- Funciona con PyQt6 cuando PySide6 no encaja con el Qt del sistema.
- Tema claro y oscuro, con un botón para alternar; por defecto, el del sistema.
- El índice es más estrecho y se recuerda su ancho.
- Icono propio en el menú de aplicaciones.

### Correcciones

- El clic derecho en la barra ya no permite ocultarla.
- Cierres ocasionales al arrancar, por variables de entorno que se añadían con el
  motor web ya en marcha.
- Los diálogos de abrir y guardar ya no toman los estilos de VisorMD.
- Seguridad: un `.md` preparado podía llevar la vista a otra página y ejecutar
  código en ella. Ahora la vista solo carga el propio documento.
- Menos margen sobre los títulos al saltar desde el índice.
- La asociación de los `.md` se comprueba en las preferencias guardadas, y ya no
  se omite cuando el sistema da VisorMD como candidata.
- La barra de desplazamiento del modo código es igual que la de la vista.
