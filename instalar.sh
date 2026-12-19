#!/bin/sh
# Instala VisorMD para el usuario actual. No usa sudo ni cambia las asociaciones de ficheros.
#   ./instalar.sh                        instala o actualiza
#   ./instalar.sh --desinstalar          quita la aplicación y conserva las preferencias
#   ./instalar.sh --desinstalar --todo   quita también preferencias y caché
set -eu

origen=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
datos=${XDG_DATA_HOME:-$HOME/.local/share}
destino=$datos/visormd
orden=$HOME/.local/bin/visormd
menu=$datos/applications/visormd.desktop
icono=$datos/icons/hicolor/scalable/apps/markdown.svg

actualizar_menu() {
    command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$datos/applications" || true
    command -v kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 >/dev/null 2>&1 || true
}

desinstalar() {
    # El icono solo se borra si es el que instaló VisorMD
    if [ -f "$destino/markdown.svg" ] && cmp -s "$destino/markdown.svg" "$icono"; then
        rm -f "$icono"
    fi
    rm -rf "$destino"
    rm -f "$orden" "$menu"
    if [ "${1:-}" = "--todo" ]; then
        rm -rf "${XDG_CONFIG_HOME:-$HOME/.config}/VisorMD" "${XDG_CACHE_HOME:-$HOME/.cache}/VisorMD"
    fi
    actualizar_menu
    echo "VisorMD desinstalado."
}

comprobar() {
    if ! /usr/bin/python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
        echo "Se necesita Python 3.11 o posterior en /usr/bin/python3." >&2
        exit 1
    fi
    if /usr/bin/python3 -c 'import markdown, PySide6.QtSvg, PySide6.QtWebEngineWidgets' 2>/dev/null; then
        return
    fi
    echo "Faltan bibliotecas. No se ha instalado nada." >&2
    if command -v dnf >/dev/null 2>&1; then
        echo "  sudo dnf install python3-pyside6 python3-markdown" >&2
    elif command -v apt >/dev/null 2>&1; then
        echo "  sudo apt install python3-markdown python3-pyside6.qtsvg python3-pyside6.qtwebenginewidgets" >&2
    else
        echo "  Instala PySide6 (con QtWebEngine y QtSvg) y markdown." >&2
    fi
    exit 1
}

instalar() {
    comprobar
    mkdir -p "$destino/app/visormd" "$(dirname "$orden")" "$(dirname "$menu")" "$(dirname "$icono")"
    rm -f "$destino/app/visormd/"*.py
    cp "$origen/src/visormd/"*.py "$destino/app/visormd/"
    # Copia del instalador, para poder desinstalar aunque se borre el repositorio
    cp "$origen/instalar.sh" "$destino/instalar.sh"
    cp "$origen/recursos/iconos/markdown.svg" "$destino/markdown.svg"
    # Si el usuario ya tiene un icono propio con ese nombre, se respeta
    [ -e "$icono" ] || cp "$destino/markdown.svg" "$icono"

    printf '#!/bin/sh\nexec /usr/bin/python3 "%s" "$@"\n' "$destino/app/visormd" >"$orden"
    chmod +x "$orden" "$destino/instalar.sh"
    sed "s|^Exec=visormd |Exec=\"$orden\" |" "$origen/datos/visormd.desktop" >"$menu"
    actualizar_menu

    echo "VisorMD instalado. Está en el menú de aplicaciones y en «Abrir con»."
    echo "Para desinstalar: $destino/instalar.sh --desinstalar"
}

case "${1:-}" in
    "") instalar ;;
    --desinstalar) desinstalar "${2:-}" ;;
    *) echo "Uso: $0 [--desinstalar [--todo]]" >&2; exit 2 ;;
esac
