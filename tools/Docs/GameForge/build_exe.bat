@echo off
cd /d "%~dp0"
py -m pip install PySide6 ruamel.yaml pyinstaller || goto :fail
py -m PyInstaller --onefile --windowed --name GameForge gameforge.py || goto :fail
echo Done. Your app is dist\GameForge.exe
pause
exit /b
:fail
echo Build failed. Read the message above.
pause
