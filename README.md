# VisorMD

Visor y editor mínimo de Markdown.

## Uso

```bash
python3 visormd.py documento.md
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
