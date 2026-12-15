#!/bin/bash
# =============================================================
#  Doble clic (Mac) o ./iniciar_mac_linux.command (Linux)
#  para correr el Buzón de Sugerencias.
#  La primera vez instala lo necesario (tarda un poco).
# =============================================================
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
    echo "No se encontró Python 3."
    echo "Instálalo desde https://www.python.org/downloads/"
    read -p "Presiona Enter para salir..."
    exit 1
fi

# Entorno virtual: una carpeta .venv con las librerías del proyecto
if [ ! -d ".venv" ]; then
    echo "Preparando el proyecto por primera vez..."
    python3 -m venv .venv
fi
source .venv/bin/activate
pip install -r requirements.txt --quiet --disable-pip-version-check

python app.py
