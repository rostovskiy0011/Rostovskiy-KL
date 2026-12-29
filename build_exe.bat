@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -m pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --clean --windowed --name "Rostovskiy KL" --collect-all pynput main.py
echo.
echo Сборка завершена. Исполняемый файл находится в папке dist.
pause
