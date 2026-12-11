@echo off
setlocal
cd /d "%~dp0"
title Gesture Mouse Controller
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" gesture_mouse.py %*
) else (
    python gesture_mouse.py %*
)
if errorlevel 1 (
    echo [FEHLER] Programm konnte nicht gestartet werden. Siehe docs\TROUBLESHOOTING.md.
    pause
    exit /b 1
)
