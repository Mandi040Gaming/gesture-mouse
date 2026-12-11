@echo off
setlocal
cd /d "%~dp0"
title Gesture Mouse Controller - Installer
python --version >nul 2>&1
if errorlevel 1 (
    echo [FEHLER] Python wurde nicht gefunden. Python 3.10 oder neuer installieren und zu PATH hinzufuegen.
    pause
    exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 (echo [FEHLER] Virtuelle Umgebung konnte nicht erstellt werden. & pause & exit /b 1)
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (echo [FEHLER] Installation fehlgeschlagen. & pause & exit /b 1)
call run.bat
exit /b %errorlevel%
