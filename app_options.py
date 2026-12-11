"""Command-line options kept independent of GUI and camera libraries."""
import argparse
import math
import sys
from pathlib import Path

DEFAULT_SCREENSHOTS = (Path.home() / "Pictures" / "GestureMouse"
                       if getattr(sys, "frozen", False) else Path(__file__).resolve().parent)


def positive_float(value):
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError('Enter a number / Bitte eine Zahl eingeben.')
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError('Enter a positive finite number / Bitte eine positive, endliche Zahl eingeben.')
    return number


def sensitivity_value(value):
    number = positive_float(value)
    if number > 1:
        raise argparse.ArgumentTypeError('Sensitivity must be between 0 and 1 / Empfindlichkeit muss zwischen 0 und 1 liegen.')
    return number


def camera_index(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError('Enter an integer camera index / Bitte einen ganzzahligen Kamera-Index eingeben.')
    if number < 0:
        raise argparse.ArgumentTypeError('Camera index cannot be negative / Kamera-Index darf nicht negativ sein.')
    return number


def parse_options(argv=None):
    parser = argparse.ArgumentParser(description='Mouse control with hand gestures / Maussteuerung über Handgesten')
    parser.add_argument('camera', type=camera_index, nargs='?', help='Camera index; omit for selector / Kamera-Index; leer für Auswahl')
    parser.add_argument('--personal-model', type=Path, help='Collect/show local samples in training / Lokale Gestenbeispiele im Training')
    parser.add_argument('--voice-model', type=Path, help='Enable microphone with local Vosk model / Mikrofon mit lokalem Vosk-Modell aktivieren')
    parser.add_argument('--settings', action='store_true', help='Open local settings and profiles / Lokale Einstellungen und Profile öffnen')
    parser.add_argument('--profile', help='Select a saved profile / Gespeichertes Profil auswählen')
    parser.add_argument('--training', action='store_true', default=None, help='Safe training without mouse/keyboard input / Sicheres Training ohne Eingaben')
    parser.add_argument('--list-cameras', action='store_true', help='List cameras without model download / Kameras ohne Modelldownload auflisten')
    parser.add_argument('--start-paused', action='store_true', default=None, help='Start paused / Pausiert starten')
    parser.add_argument('--pointer-only', action='store_true', default=None, help='Pointer only; M toggles mode / Nur Zeiger; M wechselt Modus')
    parser.add_argument('--sensitivity', type=sensitivity_value, default=None, metavar='0..1', help='Pointer smoothing (default: 0.39) / Zeigerglättung (Standard: 0.39)')
    parser.add_argument('--screenshot-hold', type=positive_float, default=None, metavar='SEKUNDEN', help='Screenshot hold (default: 3 seconds) / Screenshot-Haltedauer (Standard: 3 Sekunden)')
    parser.add_argument('--screenshot-dir', type=Path, default=None, metavar='ORDNER', help='Screenshot directory / Screenshot-Ordner')
    return parser.parse_args(argv)
