"""Commit del que procede el programa que se está ejecutando."""

import subprocess
from pathlib import Path


def revision():
    """(commit, fecha), o None si no consta."""
    anotada = Path(__file__).with_name("revision")  # la escribe instalar.sh
    raiz = Path(__file__).resolve().parents[2]
    try:
        if anotada.is_file():
            texto = anotada.read_text(encoding="utf-8")
        elif (raiz / ".git").exists():  # ejecutado desde el repositorio
            texto = subprocess.run(["git", "-C", str(raiz), "log", "-1", "--format=%h %cs"],
                                   capture_output=True, text=True, timeout=2, check=True).stdout
        else:
            return None
    except (OSError, UnicodeError, subprocess.SubprocessError):
        return None
    partes = texto.split()
    return tuple(partes) if len(partes) == 2 else None
