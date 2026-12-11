# 🖱️ Gesture Mouse Controller

**Deutsch** | [English](README.en.md)

**Steuere deinen Mauszeiger mit Handgesten über die Kamera – kein Touchscreen, keine Maus nötig.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey?logo=windows)
![License](https://img.shields.io/badge/License-MIT-green)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10.30%2B-orange)
![Version](https://img.shields.io/badge/Version-3.1-brightgreen)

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

### Windows-Programm installieren

Sobald ein Windows-Release veröffentlicht ist, lade unter [GitHub Releases](https://github.com/Mandi040Gaming/gesture-mouse/releases) die Datei `GestureMouse-Setup-vX.Y.Z.exe` herunter und starte sie. Der Installer erstellt einen Startmenüeintrag und optional eine Desktop-Verknüpfung. Python und der Quellcode sind für die installierte Version nicht nötig. Bei der ersten Nutzung lädt die Anwendung das MediaPipe-Modell herunter.

**Hinweis:** Ein Installer ist erst verfügbar, nachdem ein Release gebaut und veröffentlicht wurde. Der Installer ist derzeit nicht digital signiert; Windows SmartScreen kann daher warnen. Lade ihn ausschließlich aus dem offiziellen Repository herunter und prüfe die Herkunft.

### Updates

Wenn im aktiven Profil aktiviert, prüft das Startfenster beim Öffnen die neueste veröffentlichte stabile GitHub-Version; alternativ „Nach Updates suchen“ anklicken. Für die Prüfung wird eine Netzwerkverbindung zu GitHub aufgebaut. Wenn eine neuere Version mit Installer und passender `.sha256`-Datei vorhanden ist, erscheint eine Nachfrage. Nur nach Zustimmung wird der Installer in `Downloads` geladen und per SHA-256 auf Übereinstimmung geprüft. Danach die laufende Anwendung beenden und den Installer **selbst** starten. Es werden keine Updates automatisch ausgeführt. Die Prüfsumme schützt vor beschädigten Downloads, ersetzt aber keine digitale Signatur und schützt nicht vor einem kompromittierten Release-Konto. Git-Commits allein sind keine Updates: Es muss ein GitHub Release veröffentlicht werden.

### Aus dem Quellcode starten (Entwicklung)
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
- **Python 3.10+** nur für den Quellcode-Start ([python.org](https://www.python.org/downloads/)); für die installierte Version nicht erforderlich
- **Windows 10/11** (64-bit)
- **Webcam** (USB oder integriert)
- Internetverbindung für den ersten Modell-Download und Updateprüfungen. Installierte Version: Modell und Log unter `%LOCALAPPDATA%\GestureMouse`, Screenshots standardmäßig unter `%USERPROFILE%\Pictures\GestureMouse`, Profile unter `%USERPROFILE%\.gesture_mouse`. Beim Quellcode-Start liegen Modell und Screenshots weiterhin neben dem Skript.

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

Ohne Kamera-Index erscheint weiterhin die Kameraauswahl. `--list-cameras` lädt kein Modell herunter. `--start-paused` startet mit deaktivierter Steuerung; `F9` oder `P` im Kamerafenster setzt sie fort. Die Empfindlichkeit muss größer als 0 und höchstens 1 sein. Die Screenshot-Haltedauer ist in Sekunden anzugeben; der Zielordner wird bei Bedarf erstellt. Ohne `--screenshot-dir` werden Screenshots beim Quellcode-Start neben dem Skript und bei der installierten Version unter `Pictures\GestureMouse` gespeichert.

Beim Scrollen werden große Erkennungssprünge begrenzt. Screenshots erhalten eindeutige Dateinamen, damit schnell aufeinanderfolgende Aufnahmen einander praktisch nicht überschreiben.

---

## Profile, Training und Kalibrierung

```bat
run.bat --settings
run.bat --profile Standard --training
```

Im Einstellungsfenster können Profile angelegt, geladen und gespeichert werden. Dazu einen neuen Namen eintragen und speichern; mit „Profil laden“ werden vorhandene Werte geladen. Kamera, Empfindlichkeit, Totzone, Screenshot-Optionen, Startmodus, Töne und Diagnoseanzeige sind pro Profil einstellbar. Jeder erkannten Geste kann eine bestehende Aktion zugeordnet werden; „Keine“ deaktiviert sie. Bevorzugte Hand, umgekehrte Scrollrichtung und automatische Updateprüfung sind pro Profil einstellbar. Bei spezifischer Handwahl werden unerkannte Hände aus Sicherheitsgründen ignoriert. Die Erkennung verfolgt nur eine Hand gleichzeitig; wird die andere gewählt, nimm sie aus dem Bild. Mit Profil-Export und -Import lassen sich Einstellungen als JSON sichern bzw. nach Bestätigung ersetzen; persönliche Gestenbeispiele sind nicht enthalten. Die Kalibrierung kann im Einstellungsfenster zurückgesetzt werden. Einstellungen werden lokal in `%USERPROFILE%\.gesture_mouse\settings.json` gespeichert. Eine ungültige Datei wird nicht automatisch überschrieben. Die Sprachauswahl gilt nach erneutem Öffnen der Oberfläche.

Im **Trainingsmodus** erkennt und zeigt das Programm Gesten, sendet aber keine Maus- oder Tastatureingaben und erstellt keine Screenshots. Die Anzeige zeigt erkannte Geste, zugeordnete Aktion und die Anzahl übereinstimmender Frames (kein KI-Konfidenzwert). Mit `T` im Kamerafenster zwischen Training und Livebetrieb wechseln. Der Wechsel zurück aktiviert echte Eingaben; vorher Umgebung prüfen.

Für die Kalibrierung im Training `K` drücken, den Zeigefinger über den gewünschten Bereich bewegen und erneut `K` drücken. Mindestens 20 Bilder und ausreichend Bewegung sind nötig. `Y` übernimmt den vorgeschlagenen Bereich und speichert ihn im aktiven Profil, `N` verwirft ihn. Die Anwendung bleibt im Trainingsmodus. Die Kalibrierung ist ein statistischer Vorschlag, keine trainierte KI; mit einer neuen Kalibrierung kann sie ersetzt werden.

### Experimentelle persönliche Erkennung

```bat
run.bat --training --personal-model "%USERPROFILE%\.gesture_mouse\examples.json"
```

Eine Geste stabil halten und `L` drücken, um ein Beispiel der **aktuell regelbasiert erkannten** Geste im Speicher zu sammeln. Für mindestens zwei Gesten je mindestens drei Beispiele aufnehmen. Die experimentelle lokale Ähnlichkeitssuche zeigt ihren Vorschlag im Trainingsfenster an; sie steuert bewusst keine Aktionen. `J` speichert die Beispiele ausdrücklich in die angegebene Datei. Sie enthält normalisierte Hand-Landmark-Koordinaten und Gestenlabels, keine Kamerabilder. Die Datei kann sensible biometrische Merkmale enthalten: privat halten, nicht committen und zum Löschen entfernen. Ohne `--personal-model` werden keine Beispiele gesammelt oder geladen. Die Qualität ist nicht validiert und ersetzt die reguläre Erkennung nicht.

### Optionale lokale Sprachsteuerung

Sprachsteuerung ist standardmäßig aus. Im installierten Programm sind die Sprachpakete enthalten; ein **Vosk-Sprachmodell** muss separat bereitgestellt und beim Start per Befehlszeile angegeben werden. Beim Quellcode-Start zuerst `.venv\Scripts\python.exe -m pip install -r requirements-voice.txt` ausführen. Beispiel für den Quellcode-Start:

```bat
run.bat --voice-model "C:\Pfad\zum\entpackten-vosk-modell"
```

Nur mit dieser Option wird das Mikrofon aktiviert. Die Erkennung läuft mit dem angegebenen Modell lokal; die Anwendung sendet keine Audiodaten an einen Cloud-Dienst und lädt kein Sprachmodell herunter. Exakt erkannte Befehle sind `pause`/`pausieren`, `resume`/`fortsetzen`, `screenshot`/`bildschirmfoto` und `stop`/`beenden`. Welche davon verstanden werden, hängt von der Sprache des Modells ab. Im Training und während der Pause sind Sprach-Screenshots gesperrt. Spracherkennung kann Fehler machen; nicht als alleinigen Sicherheitsmechanismus verwenden. Der optionale Ton meldet bestätigte Gesten, Änderungen des Pausenzustands und per Geste erstellte Screenshots; er lässt sich unabhängig von der Diagnoseanzeige abschalten.

---

## ⚙️ Konfiguration

Im Einstellungsfenster lassen sich die wichtigsten Werte pro Profil ändern. Zusätzliche technische Standardwerte stehen oben in `gesture_mouse.py`; gespeicherte Profile können diese überschreiben:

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
├── settings.py             # Lokale Profile und Validierung
├── settings_ui.py          # Zweisprachiges Einstellungsfenster
├── personal_model.py       # Experimentelle lokale Diagnose
├── voice_control.py        # Optionale lokale Sprachsteuerung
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

## Windows-Build und Veröffentlichung (für Maintainer)

Auf Windows 10/11 mit Python 3.11 und Inno Setup 6:

```bat
python -m pip install -r requirements.txt -r requirements-voice.txt "pyinstaller>=6.10,<7"
pyinstaller --noconfirm packaging/GestureMouse.spec
"%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" /DAppVersion=3.1.0 /DReleaseTag=v3.1.0 packaging\installer.iss
```

Der Workflow **Windows installer** baut auf GitHub Actions das Programm und stellt den Installer samt SHA-256 als Workflow-Artefakt bereit. Nach Merge in den Standardbranch kann er manuell gestartet werden. Für ein veröffentlichtes Update muss die Version in `version.py` erhöht und ein passender Tag `vX.Y.Z` auf den Release-Commit gesetzt werden. Der Tag-Workflow erstellt anschließend ein GitHub Release mit Installer und Prüfsumme. Ein Branch-Push oder PR alleine veröffentlicht keinen Installer. Vor einer Veröffentlichung Installer, Deinstallation, bestehende Profile, Kamera, optionale Sprachfunktion und Update von einer älteren Version unter Windows manuell testen.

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
