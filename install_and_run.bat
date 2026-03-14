@echo off
title Gesture Mouse Controller - Installer
color 0A
cls

echo.
echo  =====================================================
echo   GESTURE MOUSE CONTROLLER v3.0
echo   Automatischer Installer + Starter
echo  =====================================================
echo.

:: Python prüfen
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo  [FEHLER] Python wurde nicht gefunden!
    echo.
    echo  Bitte installiere Python 3.9+ von:
    echo  https://www.python.org/downloads/
    echo.
    echo  WICHTIG: "Add Python to PATH" beim Installieren aktivieren!
    echo.
    pause
    exit /b 1
)

echo  [OK] Python gefunden.
python --version

:: pip prüfen
pip --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo  [FEHLER] pip nicht gefunden. Reinstalliere Python.
    pause
    exit /b 1
)

echo.
echo  [1/6] Installiere mediapipe...
pip install mediapipe --quiet
if errorlevel 1 ( echo  [FEHLER] mediapipe Installation fehlgeschlagen! & pause & exit /b 1 )
echo  [OK] mediapipe

echo  [2/6] Installiere opencv-python...
pip install opencv-python --quiet
if errorlevel 1 ( echo  [FEHLER] opencv Installation fehlgeschlagen! & pause & exit /b 1 )
echo  [OK] opencv-python

echo  [3/6] Installiere pyautogui...
pip install pyautogui --quiet
if errorlevel 1 ( echo  [FEHLER] pyautogui Installation fehlgeschlagen! & pause & exit /b 1 )
echo  [OK] pyautogui

echo  [4/6] Installiere numpy...
pip install numpy --quiet
echo  [OK] numpy

echo  [5/6] Installiere keyboard...
pip install keyboard --quiet
echo  [OK] keyboard

echo  [6/6] Installiere PyQt5...
pip install PyQt5 --quiet
echo  [OK] PyQt5

echo.
echo  =====================================================
echo   Alle Pakete installiert!
echo   Starte Gesture Mouse...
echo  =====================================================
echo.

:: Starte das Programm
python gesture_mouse.py
if errorlevel 1 (
    color 0C
    echo.
    echo  [FEHLER] Programm beendet mit Fehler.
    echo  Siehe docs\TROUBLESHOOTING.md fuer Hilfe.
    echo.
    pause
)
