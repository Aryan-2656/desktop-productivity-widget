@echo off
rem build.bat - Packages Sticky Tasks into a standalone dist\StickyTasks.exe
rem that runs on any Windows PC with no Python install required.
rem
rem Run this from anywhere - it always operates on the folder it lives in.

cd /d "%~dp0"

echo Installing dependencies (PySide6 + PyInstaller)...
python -m pip install --quiet -r requirements.txt pyinstaller
if errorlevel 1 (
    echo.
    echo Failed to install dependencies. Is Python 3.11+ and pip on your PATH?
    exit /b 1
)

echo.
echo Building StickyTasks.exe...
pyinstaller --noconfirm --onefile --windowed --name "StickyTasks" ^
    --icon assets\icon.ico --add-data "assets;assets" src\main.py
if errorlevel 1 (
    echo.
    echo Build failed - see the PyInstaller output above.
    exit /b 1
)

echo.
echo Done! Your app is at: %~dp0dist\StickyTasks.exe
echo Run install_shortcut.bat to add it to your Desktop and Start Menu.
