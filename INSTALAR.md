# Instalación de VisorMD

VisorMD, visor y editor de Markdown, en Fedora, openSUSE Tumbleweed,
Raspberry Pi OS (Debian) y distribuciones basadas en Ubuntu. La instalación es para el
usuario actual, sin `sudo`.

## Instalar

`git` es el único requisito previo (`sudo dnf install git`,
`sudo apt install git` o `sudo zypper install git`). La descarga crea la carpeta
`visormd` en la carpeta actual:

```bash
git clone https://github.com/Zarrapo/visormd.git
```

```bash
cd visormd
```

```bash
./instalar.sh
```

El instalador plantea dos preguntas, ambas con «sí» por defecto:

- `¿Instalarlas ahora? [S/n]`: solo si faltan bibliotecas. Usa `sudo`, y `dnf`,
  `apt` o `zypper` piden después su propia confirmación, que en `dnf` es «no» por defecto.
- `¿Abrir los .md con VisorMD? [S/n]`.

| Opción | Asociación de los `.md` |
| --- | --- |
| Sin opción | La pregunta. Sin terminal donde responder, no cambia |
| `--asociar` | Se establece sin preguntar |
| `--no-asociar` | No cambia |

El resultado es VisorMD en el menú de aplicaciones y en «Abrir con», la orden
`~/.local/bin/visormd` y «Archivo Markdown…» en el menú «Crear nuevo» de Dolphin.

## Actualizar

Desde la carpeta `visormd`, con VisorMD cerrado:

```bash
git pull
```

```bash
./instalar.sh
```

Se conservan las preferencias y la asociación. Sin la carpeta, la actualización es
una instalación nueva.

## Desinstalar

```bash
~/.local/share/visormd/instalar.sh --desinstalar
```

Los `.md` vuelven a la aplicación anterior. Con `--desinstalar --todo` se borran
también las preferencias. La carpeta descargada no se borra.

## Incidencias

| Síntoma | Causa o solución |
| --- | --- |
| `No se han podido instalar las bibliotecas` | El error de `dnf`, `apt` o `zypper` indica la causa; con `apt`, índices sin actualizar (`sudo apt update`) |
| No aparece en el menú, o `visormd: orden no encontrada` | La sesión no ha recargado el menú o la ruta `~/.local/bin`; se resuelve al iniciarla de nuevo |
| El menú no lo abre | El error se ve al ejecutar `~/.local/bin/visormd` en un terminal |
| El doble clic abre KWrite | `~/.config/mimeapps.list` asigna KWrite a `text/plain` o `application/octet-stream` en `[Default Applications]`; el instalador no cambia esas preferencias |
