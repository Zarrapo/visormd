# Instalar VisorMD

Para Fedora y distribuciones basadas en Ubuntu. Los comandos se ejecutan con tu
usuario, sin anteponer `sudo` al instalador.

## 1. Instalar git

Ejecuta solo la orden de tu distribución.

Fedora:

```bash
sudo dnf install git
```

Ubuntu y derivadas:

```bash
sudo apt install git
```

## 2. Descargar

Se descarga en la carpeta donde estés, dentro de una nueva llamada `visormd`.
Elige antes dónde quieres tenerla.

```bash
git clone https://github.com/Zarrapo/visormd.git
```

```bash
cd visormd
```

## 3. Instalar

```bash
./instalar.sh
```

El instalador hace dos preguntas; pulsa Intro para aceptar:

- `¿Instalarlas ahora? [S/n]`, solo si faltan bibliotecas. Usa `sudo`, que pide
  tu contraseña, y después `dnf` o `apt` piden su propia confirmación; ahí
  escribe `s` o `y`, porque en `dnf` pulsar Intro significa no.
- `¿Abrir los .md con VisorMD? [S/n]`.

## 4. Comprobar

- [ ] **VisorMD** aparece en el menú de aplicaciones, con su icono.
- [ ] Se abre desde el menú.
- [ ] En Dolphin, «Crear nuevo» ofrece «Archivo Markdown…».
- [ ] El doble clic en un `.md` lo abre. Prueba con el `README.md` de la carpeta descargada.
- [ ] Las tablas y las cajas de código se ven bien, y el icono de copiar funciona.
- [ ] El último botón de la barra cambia entre tema claro y oscuro.

## Si algo falla

| Síntoma | Qué hacer |
| --- | --- |
| `No se han podido instalar las bibliotecas` | Leer el error de `dnf` o `apt`; en Ubuntu, probar antes `sudo apt update` |
| No aparece en el menú | Cerrar la sesión y volver a entrar |
| El menú no lo abre | Ejecutar `~/.local/bin/visormd` en un terminal y leer el error |
| `visormd: orden no encontrada` | Cerrar la sesión y volver a entrar, para que `~/.local/bin` entre en la ruta |
| El doble clic abre KWrite | Ver el apartado siguiente |

### El doble clic abre KWrite

Primero, clic derecho en un `.md` → **Abrir con** → **VisorMD**, marcando que lo
recuerde. Si sigue igual, mira si hay preferencias que le ganan:

```bash
grep -nE '^(text/plain|application/octet-stream)=' ~/.config/mimeapps.list
```

Las que estén bajo `[Default Applications]` y apunten a KWrite son la causa
probable. Antes de quitarlas, haz una copia del fichero:

```bash
cp ~/.config/mimeapps.list ~/.config/mimeapps.list.bak
```

## Actualizar

Cierra VisorMD y abre un terminal. Entra en la carpeta `visormd` que
descargaste; por ejemplo, si está en `Descargas`:

```bash
cd ~/Descargas/visormd
```

Descarga los cambios:

```bash
git pull
```

Instálalos:

```bash
./instalar.sh
```

Se conservan tus preferencias y la asociación de los `.md`. Al abrir VisorMD ya
es la versión nueva.

Si borraste la carpeta, repite los pasos 2 y 3.

## Desinstalar

```bash
~/.local/share/visormd/instalar.sh --desinstalar
```

Los `.md` vuelven a la aplicación anterior. Con `--desinstalar --todo` se borran
también las preferencias. La carpeta descargada se puede borrar aparte.
