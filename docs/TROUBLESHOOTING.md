# Troubleshooting

**Deutsch** | [English](TROUBLESHOOTING.en.md)

---

## Häufige Fehler & Lösungen

---

### ❌ `AttributeError: module 'mediapipe' has no attribute 'solutions'`

**Ursache:** Zu neue Version von mediapipe (0.10.30+) hat die alte API entfernt.

**Lösung:** Das Programm nutzt bereits die neue Tasks-API. Falls der Fehler trotzdem erscheint:
```bash
pip install --upgrade mediapipe
```

---

### ❌ `TypeError: Button.__init__() takes from 1 to 2 positional arguments`

**Ursache:** tkinter erwartet `text=` als Keyword-Argument.

**Lösung:** Update auf die neueste Version der `gesture_mouse.py`.

---

### ❌ Kamera wird nicht erkannt / `Kamera 0 nicht gefunden`

**Mögliche Ursachen & Lösungen:**

1. **Andere App nutzt die Kamera** (Teams, Zoom, OBS etc.)
   → Schließe alle anderen Programme, die auf die Kamera zugreifen.

2. **Falscher Kamera-Index**
   → Starte mit einem anderen Index:
   ```bash
   python gesture_mouse.py 1
   ```

3. **Kamera-Treiber fehlt**
   → Prüfe den Geräte-Manager unter Windows.

4. **USB-Kamera nicht verbunden**
   → Trenne und verbinde die Kamera neu.

---

### ❌ Modell-Download schlägt fehl

**Lösung:** Lade die Datei manuell herunter:
```
https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```
Beim Quellcode-Start lege sie als `hand_landmarker.task` **neben** `gesture_mouse.py`. Bei der installierten Version gehört sie nach `%LOCALAPPDATA%\GestureMouse\hand_landmarker.task` (Ordner bei Bedarf erstellen).

---

### ❌ `ModuleNotFoundError: No module named 'cv2'`

```bash
python -m pip install -r requirements.txt
```

---

### ❌ `ModuleNotFoundError: No module named 'pyautogui'`

```bash
python -m pip install -r requirements.txt
```

---

### ❌ `ModuleNotFoundError: No module named 'PyQt5'`

```bash
python -m pip install -r requirements.txt
```

---

### ❌ `ModuleNotFoundError: No module named 'keyboard'`

```bash
python -m pip install -r requirements.txt
```
> **Hinweis:** `keyboard` benötigt auf manchen Systemen Administrator-Rechte.
> Starte `run.bat` als Administrator wenn Hotkeys nicht funktionieren.

---

### ❌ Hotkeys (F8/F9/F10) funktionieren nicht

**Lösung:** Starte `run.bat` mit Rechtsklick → *Als Administrator ausführen*.

---

### ❌ Maus bewegt sich zu schnell / zu langsam

Passe `SENSITIVITY` in `gesture_mouse.py` an:
```python
SENSITIVITY = 0.39   # Standard
SENSITIVITY = 0.25   # Langsamer
SENSITIVITY = 0.60   # Schneller
```

---

### ❌ Gesten werden nicht erkannt / falsche Geste

**Tipps für bessere Erkennung:**
- Gute, gleichmäßige Beleuchtung (kein Gegenlicht)
- Einfarbiger Hintergrund hinter der Hand
- Hand vollständig im Kamerabild (nicht abgeschnitten)
- Kamera-Auflösung auf 1280×720 setzen (Standard)
- `FRAME_W` / `FRAME_H` in der Config anpassen falls Kamera weniger unterstützt

---

### ❌ Steuerungs-Fenster schließt sich / ist nicht always-on-top

**Lösung:** Starte als Administrator. Manche Windows-Versionen blockieren `SetWindowPos` ohne erhöhte Rechte.

---

### ❌ Sehr niedrige FPS (unter 10)

**Mögliche Ursachen:**
- Zu alte CPU ohne XNNPACK-Unterstützung
- Andere CPU-intensive Programme laufen

**Lösung:** Reduziere die Kamera-Auflösung:
```python
FRAME_W = 640
FRAME_H = 480
```

---

### ❌ TensorFlow / MediaPipe Warnmeldungen in der Konsole

Diese Warnungen sind **harmlos** und können ignoriert werden:
```
INFO: Created TensorFlow Lite XNNPACK delegate for CPU.
W0000 ... inference_feedback_manager.cc ...
W0000 ... landmark_projection_calculator.cc ...
```
Diese Meldungen können zur Diagnose weiterhin angezeigt werden.

---

## Support

Erstelle ein Issue auf GitHub mit:
- Betriebssystem und Version
- Python-Version (`python --version`)
- Vollständige Fehlermeldung
- Was du versucht hast

→ [GitHub Issues](https://github.com/Mandi040Gaming/gesture-mouse/issues)
