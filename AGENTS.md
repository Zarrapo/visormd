# Instrucciones para asistentes

VisorMD: visor y editor de Markdown para Linux, en Python y Qt 6. La estructura del
código y los criterios de diseño constan en [README.md](README.md).

## Pruebas

Mientras se ajusta un cambio, solo las pruebas afectadas:

```bash
python3 -m unittest discover -s tests -k nombre_de_la_prueba
```

Antes de cada commit, la batería completa con las dos bibliotecas de Qt. No se repite si
desde la última pasada no ha cambiado el código ni las pruebas; si solo ha cambiado
documentación que las pruebas leen, como `AYUDA.md`, bastan las pruebas afectadas.

```bash
python3 -m unittest discover -s tests
VISORMD_QT=pyqt6 python3 -m unittest discover -s tests
```

## Documentación

Un cambio visible para el usuario no está terminado hasta revisar cada fila. Al
entregarlo se indica qué documentos se han actualizado y cuáles no lo requieren.

| Documento | Apartados |
| --- | --- |
| `README.md` | Presentación, «Funciones», tabla de atajos, tabla de componentes e «Instalación» |
| `AYUDA.md` | Tabla de la barra y apartado correspondiente |
| `CHANGELOG.md` | «Posterior a X.Y.Z» |
| `INSTALAR.md` | Instalación, actualización y desinstalación |
| `recursos/capturas/` | Capturas, si cambia lo que muestran |

## Versiones

- El número cambia en `pyproject.toml` y en `src/visormd/__init__.py`.
- En `CHANGELOG.md`, «Posterior a X.Y.Z» pasa a ser la versión nueva, con
  «Mejoras» y «Correcciones».
- La documentación se completa antes de crear la etiqueta anotada `vX.Y.Z`.

## Repositorio

- El contenido es público: sin nombres de equipos, direcciones de la red local ni
  datos personales.
- `test-montaigne.md` es un documento del autor y solo se modifica a petición suya.
