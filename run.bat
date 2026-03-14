@echo off
title Gesture Mouse Controller v3.0
color 0B
cls

echo.
echo  Starte Gesture Mouse Controller v3.0...
echo.

python gesture_mouse.py
if errorlevel 1 (
    color 0C
    echo.
    echo  [FEHLER] Programm konnte nicht gestartet werden.
    echo  Starte "install_and_run.bat" um alle Abhaengigkeiten zu installieren.
    echo.
    pause
)
