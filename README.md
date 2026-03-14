# 🖱️ Gesture Mouse Controller

**Steuere deinen Mauszeiger mit Handgesten über die Kamera – kein Touchscreen, keine Maus nötig.**

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)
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

---

## 🚀 Installation

### Schnellstart (empfohlen)
```
Doppelklick auf install_and_run.bat
```
Installiert automatisch alle Abhängigkeiten und startet das Programm.

### Manuell
```bash
pip install mediapipe opencv-python pyautogui numpy keyboard PyQt5
python gesture_mouse.py
```

### Voraussetzungen
- **Python 3.9+** ([python.org](https://www.python.org/downloads/))
- **Windows 10/11** (64-bit)
- **Webcam** (USB oder integriert)
- Internetverbindung beim ersten Start (Modell-Download ~26 MB)

---

## ⚙️ Konfiguration

Oben in `gesture_mouse.py` findest du alle Einstellungen:

```python
SENSITIVITY     = 0.39   # Mausgeschwindigkeit (kleiner = langsamer)
DEAD_ZONE       = 0.015  # Zitter-Unterdrückung
SCROLL_SPEED    = 35     # Scroll-Geschwindigkeit
CLICK_COOLDOWN  = 0.38   # Sekunden zwischen Klicks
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
├── install_and_run.bat     # Installer + Starter (Windows)
├── run.bat                 # Nur Starter
├── hand_landmarker.task    # MediaPipe Modell (auto-download)
├── README.md
├── LICENSE
├── CHANGELOG.md
├── docs/
│   ├── TROUBLESHOOTING.md
│   └── GESTURES.md
└── .github/
    ├── ISSUE_TEMPLATE/
    │   ├── bug_report.md
    │   └── feature_request.md
    └── CONTRIBUTING.md
```

---

## 🤝 Beitragen

Pull Requests sind willkommen! Bitte lies zuerst [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md).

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
