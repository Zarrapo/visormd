"""Qué abre un enlace: en VisorMD, en otra aplicación o en ninguna."""

import os
import subprocess
from pathlib import Path

from .qt import QMimeDatabase


EXTENSIONES_MD = {".md", ".markdown"}
# Lo único que un enlace abre en otra aplicación: lo que se ve o se edita, sin ejecutar ni instalar nada
EXTENSIONES_SEGURAS = {
    # texto, datos y código que se abre en un editor
    ".txt", ".log", ".csv", ".tsv", ".json", ".xml", ".yaml", ".yml", ".toml", ".ini", ".conf", ".cfg",
    ".tex", ".rst", ".diff", ".patch", ".sql", ".c", ".h", ".cpp", ".hpp", ".java", ".rs", ".go", ".css",
    ".html", ".htm",
    # documentos de ofimática, sin los que admiten macros en su extensión
    ".pdf", ".rtf", ".epub", ".odt", ".ods", ".odp", ".odg", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    # imágenes, audio y vídeo
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".svg", ".ico", ".avif", ".heic",
    ".mp3", ".ogg", ".oga", ".opus", ".flac", ".wav", ".m4a", ".aac",
    ".mp4", ".mkv", ".webm", ".avi", ".mov", ".ogv",
    # archivos comprimidos
    ".zip", ".tar", ".gz", ".xz", ".bz2", ".7z"}
# Aunque la extensión sea de las anteriores, el contenido no puede ser de estos
TIPOS_EJECUTABLES = ("application/x-executable", "application/x-shellscript", "application/x-desktop",
                     "application/x-ms-dos-executable", "application/x-msdownload")
# Con permiso de ejecución, solo estos tipos
TIPOS_DOCUMENTO = ("application/pdf", "text/plain", "image/", "audio/", "video/", "application/rtf",
                   "application/msword", "application/vnd.oasis.opendocument.",
                   "application/vnd.openxmlformats-officedocument.")


def oculto(ruta, carpeta):
    """True si el fichero, o alguna carpeta del camino desde el documento, está oculto."""
    camino = os.path.relpath(ruta.resolve(), carpeta.resolve())  # sigue los enlaces simbólicos
    return any(parte.startswith(".") and parte not in (".", "..") for parte in Path(camino).parts)


def se_abre(ruta, carpeta):
    """True si un enlace a este fichero se abre aquí: Markdown, o texto sin extensión (LICENSE).

    Sin extensión no se abren los ocultos: un documento ajeno podría apuntar a la configuración.
    """
    if not ruta.is_file():
        return False
    if ruta.suffix:
        return ruta.suffix.lower() in EXTENSIONES_MD
    if oculto(ruta, carpeta):
        return False
    try:
        datos = ruta.read_bytes()
        datos.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    return b"\0" not in datos


def se_abre_fuera(ruta):
    """True si un enlace a este fichero se abre en su aplicación: solo los tipos conocidos como seguros."""
    ruta = ruta.resolve()  # un enlace simbólico se juzga por aquello a lo que apunta
    if not ruta.is_file() or ruta.suffix.lower() not in EXTENSIONES_SEGURAS:
        return False
    tipo = QMimeDatabase().mimeTypeForFile(str(ruta))
    if any(tipo.inherits(t) for t in TIPOS_EJECUTABLES):
        return False
    return not ruta.stat().st_mode & 0o111 or tipo.name().startswith(TIPOS_DOCUMENTO)


def abrir_fuera(ruta):
    """Abre el fichero en su aplicación por defecto, como el gestor de archivos.

    Qt lo haría a través del portal del escritorio, que puede preguntar la aplicación.
    """
    entorno = dict(os.environ)
    for propia in ("EGL_PLATFORM", "force_s3tc_enable"):  # las del motor web, solo para VisorMD
        entorno.pop(propia, None)
    try:
        subprocess.Popen(["xdg-open", str(ruta)], env=entorno, start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        return False
    return True
