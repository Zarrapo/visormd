# VisorMD

Visor y editor mínimo de Markdown.

## Uso

```bash
python3 src/visormd documento.md
```

| Acción | Atajo |
| --- | --- |
| Abrir | `Ctrl+O` |
| Guardar | `Ctrl+S` |
| Alternar vista y código | `Ctrl+E` |
| Mostrar u ocultar el índice | `Ctrl+I` |

Cada bloque de código tiene un icono para copiarlo. Arriba a la derecha se puede
copiar la selección o todo el documento, y pegar texto.

VisorMD se abre como se cerró: con o sin índice, y en vista o en código.

## Requisitos

Python 3 con `PySide6` (incluido QtWebEngine) y `markdown`.

## Estructura

| Ruta | Contenido |
| --- | --- |
| `src/visormd/` | La aplicación: arranque, ventana, conversor, iconos y tema |
| `datos/visormd.desktop` | Entrada del menú. Se copia a `~/.local/share/applications/`; lleva la ruta de esta carpeta |
| `tests/` | Pruebas |

## Pruebas

```bash
python3 -m unittest discover -s tests
```

## Licencia

[MIT](LICENSE).
