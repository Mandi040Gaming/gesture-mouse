"""Command-line options kept independent of GUI and camera libraries."""
import argparse
import math
from pathlib import Path

DEFAULT_SCREENSHOTS = Path(__file__).resolve().parent


def positive_float(value):
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError('Bitte eine Zahl eingeben.')
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError('Bitte eine positive, endliche Zahl eingeben.')
    return number


def sensitivity_value(value):
    number = positive_float(value)
    if number > 1:
        raise argparse.ArgumentTypeError('Die Empfindlichkeit muss zwischen 0 und 1 liegen.')
    return number


def camera_index(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError('Bitte einen ganzzahligen Kamera-Index eingeben.')
    if number < 0:
        raise argparse.ArgumentTypeError('Der Kamera-Index darf nicht negativ sein.')
    return number


def parse_options(argv=None):
    parser = argparse.ArgumentParser(description='Maussteuerung über Handgesten')
    parser.add_argument('camera', type=camera_index, nargs='?', help='Kamera-Index; ohne Angabe Kameraauswahl öffnen')
    parser.add_argument('--list-cameras', action='store_true', help='Kameras suchen und beenden, ohne Modelldownload')
    parser.add_argument('--start-paused', action='store_true', help='Pausiert starten')
    parser.add_argument('--pointer-only', action='store_true', help='Nur Zeigergeste zulassen; M schaltet den Modus um')
    parser.add_argument('--sensitivity', type=sensitivity_value, default=0.39, metavar='0..1', help='Zeigerglättung (Standard: 0.39)')
    parser.add_argument('--screenshot-hold', type=positive_float, default=3.0, metavar='SEKUNDEN', help='Haltedauer für Screenshots (Standard: 3)')
    parser.add_argument('--screenshot-dir', type=Path, default=DEFAULT_SCREENSHOTS, metavar='ORDNER', help='Zielordner für Screenshots')
    return parser.parse_args(argv)
