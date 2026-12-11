# 🖱️ Gesture Mouse Controller

**Steuere deinen Mauszeiger mit Handgesten über die Kamera – kein Touchscreen, keine Maus nötig.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey?logo=windows)
![License](https://img.shields.io/badge/License-MIT-green)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10.30%2B-orange)
![Version](https://img.shields.io/badge/Version-3.0-brightgreen)

---

## 📸 Features

- **Echtzeit-Handerkennung** via MediaPipe Hand Landmarker
- **Mausbewegung, Klicks, Scrollen, Drag & Drop** – alles per Geste
- **Separates angepinntes Steuerungs-Fenster** (PyQt5, always-on-top)
- **Kamera-Auswahl** beim Start (automatische Erkennung)
- **Globale Hotkeys** (F8 / F9 / F10)
- **Screenshot** per Geste
- **Zoom, Alt+Tab, Kopieren, Einfügen, Rückgängig, Speichern**
- **Maus-Wiggle** (Maus suchen)
- Automatischer Modell-Download beim ersten Start

---

## 🖐️ Gesten-Übersicht

| Geste | Finger | Aktion |
|-------|--------|--------|
| ☝️ Zeigefinger | `(0,1,0,0,0)` | Maus bewegen |
| ✌️ Zeige + Mittel | `(0,1,1,0,0)` | Linksklick |
| 👌 OK-Geste | Pinch D+Z, M+R+P oben | Doppelklick |
| 🤙 Daumen + Pinky | `(1,0,0,0,1)` | Rechtsklick |
| ✊ Faust | `(0,0,0,0,0)` | Drag & Drop |
| 🖐️ Offene Hand | `(1,1,1,1,1)` | Scrollen |
| 🤘 3 Finger (3s halten) | `(0,1,1,1,0)` | Screenshot |
| ✋ 4 Finger | `(0,1,1,1,1)` | Zoom In/Out |
| 🖕 Mittelfinger | `(0,0,1,0,0)` | Alt+Tab |
| 🤟 Daumen+Zeige+Pinky | `(1,1,0,0,1)` | Maus suchen (Wiggle) |
| 👆 Daumen+Zeige+Mittel | `(1,1,1,0,0)` | Ctrl+C (Kopieren) |
| 🤘 Daumen+Ring+Pinky | `(1,0,0,1,1)` | Ctrl+V (Einfügen) |
| 👍 Daumen+Zeige (weit) | `(1,1,0,0,0)` weit | Ctrl+Z (Rückgängig) |
| 🤚 Daumen+M+R+Pinky | `(1,0,1,1,1)` | Ctrl+S (Speichern) |

---

## ⌨️ Hotkeys

| Taste | Funktion |
|-------|----------|
| `F8` | Steuerungs-Overlay ein/aus |
| `F9` | Pause / Fortsetzen |
| `F10` | Beenden |
| `M` im Kamerafenster | Zwischen allen Gesten und Nur-Zeiger-Modus wechseln |

**Sicherheit:** F9 pausiert und lässt eine gehaltene Maustaste los. F10 beendet das Programm. Im Kamerafenster funktionieren auch `P` (Pause) und `Q`/`Esc` (Beenden). Der PyAutoGUI-Notstopp ist aktiv: Maus in eine Bildschirmecke bewegen. Einzelaktionen wie Klick, Einfügen und Rückgängig lösen einmal pro bestätigter Geste aus; zum Wiederholen eine andere Geste zeigen. Kurze Erkennungsaussetzer lösen sie nicht erneut aus.

---

## 🚀 Installation

### Schnellstart (empfohlen)
```
Doppelklick auf install_and_run.bat
```
Erstellt eine virtuelle Umgebung `.venv`, installiert die Abhängigkeiten und startet das Programm. Getestet werden Python 3.10 und 3.11 unter Windows in CI.

### Manuell
```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python gesture_mouse.py
```

### Voraussetzungen
- **Python 3.10+** ([python.org](https://www.python.org/downloads/))
- **Windows 10/11** (64-bit)
- **Webcam** (USB oder integriert)
- Internetverbindung beim ersten Start (Modell-Download). Das Modell wird neben dem Skript gespeichert; Screenshots ebenfalls. Beide können sensible bzw. große lokale Dateien sein.

---

## 🆕 Startoptionen und sicherer Zeigermodus

Der **Nur-Zeiger-Modus** erlaubt ausschließlich die Zeigefinger-Bewegung; Klicks, Drag, Scrollen und Tastenkürzel sind deaktiviert. Mit `M` im fokussierten Kamerafenster lässt sich zwischen diesem Modus und allen Gesten wechseln. Ein aktiver Drag wird beim Wechsel losgelassen.

Beispiele in der Windows-Eingabeaufforderung im Projektordner:

```bat
run.bat --list-cameras
run.bat 0 --start-paused --pointer-only
run.bat 0 --sensitivity 0.25 --screenshot-hold 5 --screenshot-dir "%USERPROFILE%\Pictures\GestureMouse"
run.bat --help
```

Ohne Kamera-Index erscheint weiterhin die Kameraauswahl. `--list-cameras` lädt kein Modell herunter. `--start-paused` startet mit deaktivierter Steuerung; `F9` oder `P` im Kamerafenster setzt sie fort. Die Empfindlichkeit muss größer als 0 und höchstens 1 sein. Die Screenshot-Haltedauer ist in Sekunden anzugeben; der Zielordner wird bei Bedarf erstellt. Ohne `--screenshot-dir` werden Screenshots neben dem Programm gespeichert.

Beim Scrollen werden große Erkennungssprünge begrenzt. Screenshots erhalten eindeutige Dateinamen, damit schnell aufeinanderfolgende Aufnahmen einander praktisch nicht überschreiben.

---

## ⚙️ Konfiguration

Oben in `gesture_mouse.py` findest du alle Einstellungen:

```python
SENSITIVITY     = 0.39   # Glättung (kleiner = langsamer, Bildschirm bleibt vollständig erreichbar)
DEAD_ZONE       = 0.015  # Zitter-Unterdrückung
SCROLL_SPEED    = 35     # Scroll-Geschwindigkeit
FRAME_W         = 1280   # Kamera-Auflösung (Breite)
FRAME_H         = 720    # Kamera-Auflösung (Höhe)
CAM_MARGIN      = 0.04   # Erkennungsrand (kleiner = mehr Bereich)
```

---

## 🔧 Troubleshooting

Siehe [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) für häufige Probleme und Lösungen.

---

## 📁 Projektstruktur

```
GestureMouse/
├── gesture_mouse.py        # Hauptprogramm
├── gesture_core.py         # Bewegungs- und Zustandslogik
├── app_options.py          # Startoptionen
├── model_manager.py        # Sicherer Modell-Download
├── tests/                  # Hardware-unabhängige Tests
├── install_and_run.bat     # Installer + Starter (Windows)
├── run.bat                 # Nur Starter
├── hand_landmarker.task    # MediaPipe Modell (auto-download)
├── README.md
├── LICENSE
├── CHANGELOG.md
├── docs/
│   ├── TROUBLESHOOTING.md
│   └── GESTURES.md
└── .github/workflows/      # Automatisierte Tests
```

---

## 🤝 Beitragen

Pull Requests sind willkommen! Bitte lies zuerst [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 📄 Lizenz

MIT License – siehe [LICENSE](LICENSE)

---

## 🙏 Credits

- [MediaPipe](https://github.com/google-ai-edge/mediapipe) – Hand Landmark Detection
- [OpenCV](https://opencv.org/) – Kamera & Bildverarbeitung
- [PyAutoGUI](https://pyautogui.readthedocs.io/) – Maussteuerung
- [PyQt5](https://riverbankcomputing.com/software/pyqt/) – GUI

---

*Entwickelt von [Mandi040Gaming](https://github.com/Mandi040Gaming)*
