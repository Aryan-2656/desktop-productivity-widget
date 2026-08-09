@echo off
rem install_shortcut.bat - Adds Desktop and Start Menu shortcuts pointing at
rem dist\StickyTasks.exe (build it first with build.bat if you haven't).
rem Double-click this file; it works no matter where you've placed this folder.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_shortcut.ps1"
pause
