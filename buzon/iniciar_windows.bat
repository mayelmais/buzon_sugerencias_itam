@echo off
REM =============================================================
REM  Doble clic para correr el Buzón de Sugerencias en Windows.
REM  La primera vez instala lo necesario (tarda un poco).
REM =============================================================
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo No se encontro Python.
    echo Instalalo desde https://www.python.org/downloads/
    echo y marca la casilla "Add Python to PATH" al instalar.
    pause
    exit /b
)

REM Entorno virtual: una carpeta .venv con las librerias del proyecto
if not exist .venv (
    echo Preparando el proyecto por primera vez...
    python -m venv .venv
)
call .venv\Scripts\activate.bat
pip install -r requirements.txt --quiet --disable-pip-version-check

python app.py
pause
