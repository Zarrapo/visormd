#!/bin/sh
# Instala VisorMD para el usuario actual, sin sudo.
#   ./instalar.sh                        instala o actualiza, y pregunta si abrir los .md
#   ./instalar.sh --asociar              abre los .md con VisorMD sin preguntar
#   ./instalar.sh --no-asociar           no cambia con qué se abren los ficheros
#   ./instalar.sh --desinstalar          quita la aplicación y conserva las preferencias
#   ./instalar.sh --desinstalar --todo   quita también preferencias y caché
set -eu

origen=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
datos=${XDG_DATA_HOME:-$HOME/.local/share}
destino=$datos/visormd
orden=$HOME/.local/bin/visormd
menu=$datos/applications/visormd.desktop
icono=$datos/icons/hicolor/scalable/apps/markdown.svg
# Entrada «Archivo Markdown…» del menú «Crear nuevo» de Dolphin
plantilla=$datos/templates/visormd-markdown.desktop
modelo=$datos/templates/.source/visormd.md

tipos="text/markdown text/x-markdown"
# Aplicaciones que abrían los .md antes de VisorMD, para devolvérselos al desinstalar
anterior=$destino/asociacion-anterior

# Preferencias del usuario sobre qué aplicación abre cada tipo
lista=${XDG_CONFIG_HOME:-$HOME/.config}/mimeapps.list

# Cierto solo si el usuario tiene VisorMD guardado como predeterminado. No vale
# «xdg-mime query», que puede darlo por ser candidato sin que nada esté guardado.
asociado() {
    awk -F= -v tipo="$1" '
        /^\[/ { seccion = $0 }
        seccion == "[Default Applications]" && $1 == tipo { split($2, apps, ";"); app = apps[1] }
        END { exit app != "visormd.desktop" }' "$lista" 2>/dev/null
}

asociar() {
    if ! command -v xdg-mime >/dev/null 2>&1; then
        echo "Falta xdg-mime: elige VisorMD en «Abrir con»." >&2
        return
    fi
    for tipo in $tipos; do
        asociado "$tipo" && continue
        previa=$(xdg-mime query default "$tipo" 2>/dev/null || true)
        [ "$previa" = "visormd.desktop" ] && previa=
        printf '%s %s\n' "$tipo" "$previa" >>"$anterior"
        # Sin qtpaths, xdg-mime avisa en KDE aunque guarde la asociación: se comprueba después
        xdg-mime default visormd.desktop "$tipo" 2>/dev/null || true
    done
    for tipo in $tipos; do
        if ! asociado "$tipo"; then
            echo "No se han podido asociar los .md." >&2
            return
        fi
    done
    echo "Los .md se abren ahora con VisorMD."
}

preguntar() {
    if asociado text/markdown && asociado text/x-markdown; then
        echo "Los .md ya se abren con VisorMD."
        return
    fi
    # Sin terminal donde responder no se cambian las preferencias
    if [ ! -t 0 ]; then
        echo "Asociación sin cambios. Para asociar los .md: $0 --asociar"
        return
    fi
    printf '¿Abrir los .md con VisorMD? [S/n] '
    read -r respuesta || respuesta=n
    case "$respuesta" in
        "" | [sSyY]*) asociar ;;
        *) echo "Asociación sin cambios." ;;
    esac
}

restaurar() {
    command -v xdg-mime >/dev/null 2>&1 || return 0
    for tipo in $tipos; do
        # Si el usuario ya eligió otra aplicación, se respeta
        asociado "$tipo" || continue
        previa=
        [ -f "$anterior" ] && previa=$(awk -v t="$tipo" '$1 == t { p = $2 } END { print p }' "$anterior")
        if [ -n "$previa" ]; then
            xdg-mime default "$previa" "$tipo"
        elif [ -f "$lista" ]; then
            sed -i "\|^$tipo=visormd.desktop;\{0,1\}$|d" "$lista"
        fi
    done
}

actualizar_menu() {
    command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$datos/applications" || true
    command -v kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 >/dev/null 2>&1 || true
}

desinstalar() {
    restaurar
    # El icono solo se borra si es el que instaló VisorMD
    if [ -f "$destino/markdown.svg" ] && cmp -s "$destino/markdown.svg" "$icono"; then
        rm -f "$icono"
    fi
    rm -rf "$destino"
    rm -f "$orden" "$menu" "$plantilla" "$modelo"
    if [ "${1:-}" = "--todo" ]; then
        rm -rf "${XDG_CONFIG_HOME:-$HOME/.config}/VisorMD" "${XDG_CACHE_HOME:-$HOME/.cache}/VisorMD"
    fi
    actualizar_menu
    echo "VisorMD desinstalado."
}

bibliotecas() {
    PYTHONPATH="$origen/src" /usr/bin/python3 -B -c 'import markdown, visormd.qt' 2>/dev/null
}

comprobar() {
    if ! /usr/bin/python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
        echo "Se necesita Python 3.11 o posterior en /usr/bin/python3." >&2
        exit 1
    fi
    bibliotecas && return
    if command -v dnf >/dev/null 2>&1; then
        paquetes="dnf install python3-pyside6 python3-markdown"
    elif command -v apt >/dev/null 2>&1; then
        paquetes="apt install python3-markdown python3-pyside6.qtsvg python3-pyside6.qtwebenginewidgets"
        # Si el PySide6 disponible no encaja con el Qt del sistema, se usa PyQt6
        # shellcheck disable=SC2086
        if ! apt-get -s ${paquetes#apt } >/dev/null 2>&1; then
            paquetes="apt install python3-markdown python3-pyqt6 python3-pyqt6.qtsvg python3-pyqt6.qtwebengine"
        fi
    elif command -v zypper >/dev/null 2>&1; then
        # En openSUSE el nombre del paquete lleva la versión de Python
        py=python$(/usr/bin/python3 -c 'import sys; print("%d%d" % sys.version_info[:2])')
        paquetes="zypper install $py-PyQt6 $py-PyQt6-WebEngine $py-Markdown"
    else
        echo "Faltan bibliotecas. Instala PySide6 o PyQt6 (con QtWebEngine y QtSvg) y markdown." >&2
        exit 1
    fi
    echo "Faltan bibliotecas. Se instalan con:"
    echo "  sudo $paquetes"
    respuesta=n
    # Sin terminal donde responder no se instala nada
    if [ -t 0 ]; then
        printf '¿Instalarlas ahora? [S/n] '
        read -r respuesta || respuesta=n
    fi
    case "$respuesta" in
        "" | [sSyY]*) ;;
        *)
            echo "No se ha instalado nada." >&2
            exit 1
            ;;
    esac
    # shellcheck disable=SC2086 # la orden debe separarse en palabras
    if ! sudo $paquetes || ! bibliotecas; then
        echo "No se han podido instalar las bibliotecas. VisorMD no se ha instalado." >&2
        exit 1
    fi
}

instalar() {
    modo=$1
    comprobar
    mkdir -p "$destino/app/visormd" "$(dirname "$orden")" "$(dirname "$menu")" "$(dirname "$icono")"
    rm -f "$destino/app/visormd/"*.py "$destino/app/visormd/revision"
    cp "$origen/src/visormd/"*.py "$origen/src/visormd/"*.svg "$destino/app/visormd/"
    cp "$origen/AYUDA.md" "$origen/CHANGELOG.md" "$destino/app/visormd/"
    # La sintaxis y sus imágenes conservan sus carpetas, para que las rutas relativas sirvan
    mkdir -p "$destino/app/visormd/documentos" "$destino/app/visormd/imagenes"
    cp "$origen/recursos/documentos/sintaxis.md" "$destino/app/visormd/documentos/"
    cp "$origen/recursos/imagenes/Sintaxis.png" "$destino/app/visormd/imagenes/"
    rm -f "$destino/app/visormd/sintaxis.md"
    # Commit instalado, que muestra «Acerca de». Sin Git no se anota
    if [ -e "$origen/.git" ]; then
        git -C "$origen" log -1 --format='%h %cs' >"$destino/app/visormd/revision" 2>/dev/null || true
    fi
    # Copia del instalador, para poder desinstalar aunque se borre el repositorio
    cp "$origen/instalar.sh" "$destino/instalar.sh"
    cp "$origen/recursos/iconos/markdown.svg" "$destino/markdown.svg"
    # Si el usuario ya tiene un icono propio con ese nombre, se respeta
    [ -e "$icono" ] || cp "$destino/markdown.svg" "$icono"

    printf '#!/bin/sh\nexec /usr/bin/python3 "%s" "$@"\n' "$destino/app/visormd" >"$orden"
    chmod +x "$orden" "$destino/instalar.sh"
    # Sin comillas salvo que la ruta lleve espacios: xdg-mime no reconoce una ruta entrecomillada
    case "$orden" in
        *" "*) ejecutar="\"$orden\"" ;;
        *) ejecutar=$orden ;;
    esac
    sed "s|^Exec=visormd |Exec=$ejecutar |" "$origen/datos/visormd.desktop" >"$menu"
    mkdir -p "$(dirname "$modelo")"
    cp "$origen/datos/plantilla-markdown.desktop" "$plantilla"
    : >"$modelo"
    actualizar_menu

    echo "VisorMD instalado. Está en el menú de aplicaciones y en «Abrir con»."
    echo "Para desinstalar: $destino/instalar.sh --desinstalar"
    case "$modo" in
        --asociar) asociar ;;
        --no-asociar) ;;
        *) preguntar ;;
    esac
}

case "${1:-}" in
    "" | --asociar | --no-asociar) instalar "${1:-}" ;;
    --desinstalar) desinstalar "${2:-}" ;;
    *) echo "Uso: $0 [--asociar | --no-asociar | --desinstalar [--todo]]" >&2; exit 2 ;;
esac
