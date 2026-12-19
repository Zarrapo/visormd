# Instalar VisorMD

Para Fedora y distribuciones basadas en Ubuntu. Los comandos se ejecutan con tu
usuario; `sudo` solo se usa para las dependencias.

## 1. Dependencias

Ejecuta solo la orden de tu distribución.

Fedora:

```bash
sudo dnf install git python3-pyside6 python3-markdown
```

Ubuntu y derivadas:

```bash
sudo apt install git python3-markdown python3-pyside6.qtsvg python3-pyside6.qtwebenginewidgets
```

## 2. Descargar

```bash
git clone https://github.com/Zarrapo/visormd.git ~/visormd
```

## 3. Instalar

```bash
~/visormd/instalar.sh
```

Pregunta `¿Abrir los .md con VisorMD? [S/n]`. Pulsa Intro para aceptar.

## 4. Comprobar

- [ ] **VisorMD** aparece en el menú de aplicaciones, con su icono.
- [ ] Se abre desde el menú.
- [ ] El doble clic en un `.md` lo abre. Prueba con `~/visormd/README.md`.
- [ ] Las tablas y las cajas de código se ven bien, y el icono de copiar funciona.

## Si algo falla

| Síntoma | Qué hacer |
| --- | --- |
| `Faltan bibliotecas` | Repetir el paso 1. No se ha instalado nada |
| No aparece en el menú | Cerrar la sesión y volver a entrar |
| `apt` no encuentra `python3-pyside6` | Tu versión no lo incluye en sus repositorios; hace falta una más reciente |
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

```bash
git -C ~/visormd pull
```

```bash
~/visormd/instalar.sh
```

## Desinstalar

```bash
~/.local/share/visormd/instalar.sh --desinstalar
```

Los `.md` vuelven a la aplicación anterior. Con `--desinstalar --todo` se borran
también las preferencias. La carpeta `~/visormd` se puede borrar aparte.
