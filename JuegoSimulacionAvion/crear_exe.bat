@echo off
REM Genera dist\JuegoAviones.exe  (ejecutar desde la carpeta del juego, donde esta main.py)
REM Requisitos: Python 3.12 o 3.13 para Windows (marcar "Add python.exe to PATH" al instalar)
python -m pip install --upgrade pip
python -m pip install pygame pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name JuegoAviones --add-data "assets;assets" main.py
echo.
echo Listo: dist\JuegoAviones.exe
echo Si al abrirlo se cierra solo, quita --windowed de este archivo y vuelve a ejecutarlo para ver el error.
pause
