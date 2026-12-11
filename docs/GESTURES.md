# Gesten-Referenz

**Deutsch** | [English](GESTURES.en.md)

Detaillierte Anleitung zu allen unterstützten Handgesten. Im Nur-Zeiger-Modus (Taste `M` im Kamerafenster oder Startoption `--pointer-only`) ist nur die Zeigefinger-Bewegung aktiv.

---

## Wie die Erkennung funktioniert

Das Programm nutzt **MediaPipe Hand Landmarker** – ein KI-Modell, das 21 Handpunkte (Landmarks) erkennt. Aus diesen Punkten wird berechnet, welche Finger ausgestreckt sind.

**Finger-Tupel:** `(Daumen, Zeige, Mittel, Ring, Pinky)` – `1` = ausgestreckt, `0` = eingeklappt.

---

## Alle Gesten im Detail

### ☝️ Maus bewegen
- **Tupel:** `(0,1,0,0,0)`
- **So geht's:** Nur den Zeigefinger ausstrecken, alle anderen Finger eingefaltet.
- **Hinweis:** Der Zeigefinger steuert den Cursor – bewege die Hand langsam und gleichmäßig.

---

### ✌️ Linksklick
- **Tupel:** `(0,1,1,0,0)`
- **So geht's:** Zeige- und Mittelfinger ausstrecken, Ring und Pinky eingeklappt, Daumen eingefaltet.
- **Hinweis:** Ein Klick pro Geste; zum erneuten Klicken zuerst eine andere Geste zeigen.

---

### 👌 Doppelklick
- **Geste:** OK-Zeichen (Daumen und Zeigefinger bilden Kreis)
- **So geht's:** Daumen-Tip nah an Zeigefinger-Tip, Mittel+Ring+Pinky ausgestreckt.
- **Hinweis:** Normierter Abstand Daumen↔Zeige < 0.55 × Handbreite.

---

### 🤙 Rechtsklick
- **Tupel:** `(1,0,0,0,1)`
- **So geht's:** Daumen und kleiner Finger ausstrecken (Shaka-Geste), die drei mittleren Finger eingefaltet.

---

### ✊ Drag & Drop
- **Tupel:** `(0,0,0,0,0)` – Faust
- **So geht's:** Alle Finger komplett einfalten zur Faust.
- **Hinweis:** MouseDown wird gedrückt gehalten solange die Faust gezeigt wird. Zum Loslassen einfach Geste wechseln.

---

### 🖐️ Scrollen
- **Tupel:** `(1,1,1,1,1)` – offene Hand
- **So geht's:** Alle fünf Finger ausstrecken (offene Handfläche).
- **Bewegung:** Hand **nach oben** = Seite hoch scrollen, **nach unten** = runter.
- **Geschwindigkeit:** Schnelle Bewegung = schnelles Scrollen (exponentiell).

---

### 📸 Screenshot
- **Tupel:** `(0,1,1,1,0)`
- **So geht's:** Zeige, Mittel und Ringfinger ausstrecken, Daumen und Pinky eingefaltet. **standardmäßig 3 Sekunden halten** (konfigurierbar mit `--screenshot-hold`).
- **Hinweis:** Fortschrittsbalken im Kamerafenster zeigt den Countdown. Screenshot wird neben `gesture_mouse.py` gespeichert.

---

### 🔍 Zoom In / Out
- **Tupel:** `(0,1,1,1,1)` – 4 Finger ohne Daumen
- **So geht's:** Alle Finger außer Daumen ausstrecken.
- **Bewegung:** Hand **nach oben** = Ctrl+Plus (Zoom In), **nach unten** = Ctrl+Minus (Zoom Out).

---

### 🔄 Alt+Tab (Fenster wechseln)
- **Tupel:** `(0,0,1,0,0)` – nur Mittelfinger
- **So geht's:** Nur den Mittelfinger ausstrecken.
- **Hinweis:** Einmal pro Geste; zum Wiederholen zuerst eine andere Geste zeigen.

---

### 🔎 Maus suchen (Wiggle)
- **Tupel:** `(1,1,0,0,1)` – Spider-Man-Geste
- **So geht's:** Daumen, Zeigefinger und Pinky ausstrecken.
- **Effekt:** Maus dreht einen Kreis am aktuellen Ort, ein Overlay erscheint direkt am Mauszeiger: *"🔍 MAUS GEFUNDEN!"*.

---

### 📋 Kopieren (Ctrl+C)
- **Tupel:** `(1,1,1,0,0)` – Daumen+Zeige+Mittel
- **So geht's:** Daumen, Zeige- und Mittelfinger ausstrecken, Ring und Pinky eingefaltet.

---

### 📌 Einfügen (Ctrl+V)
- **Tupel:** `(1,0,0,1,1)` – Daumen+Ring+Pinky
- **So geht's:** Daumen, Ring- und Pinky-Finger ausstrecken, Zeige und Mittel eingefaltet.

---

### ↩️ Rückgängig (Ctrl+Z)
- **Tupel:** `(1,1,0,0,0)` – Daumen+Zeige, weit auseinander
- **So geht's:** Daumen und Zeigefinger ausstrecken (L-Form), die beiden Fingerspitzen müssen deutlich voneinander entfernt sein (kein Pinch).

---

### 💾 Speichern (Ctrl+S)
- **Tupel:** `(1,0,1,1,1)` – Daumen+Mittel+Ring+Pinky
- **So geht's:** Daumen und die drei letzten Finger ausstrecken, nur Zeigefinger eingeklappt.

---

## Tipps für zuverlässige Erkennung

1. **Beleuchtung:** Gleichmäßiges, helles Licht von vorne. Kein Gegenlicht (z.B. Fenster hinter dir).
2. **Hintergrund:** Möglichst einfarbig (nicht dasselbe wie deine Hautfarbe).
3. **Abstand:** Ca. 40–80 cm von der Kamera entfernt.
4. **Bewegungen:** Langsam und bewusst. Gesten kurz halten bis sie erkannt werden.
5. **Gestenpuffer:** Das Programm wartet auf 5 konsistente Frames bevor eine Geste ausgelöst wird – das verhindert Zufalls-Trigger.
6. **Daumen:** Besonders beim Falten wirklich komplett einfalten, nicht nur leicht.

---

## Konfiguration anpassen

```python
# gesture_mouse.py – Zeile ~87
GESTURE_FRAMES  = 5      # Frames bis Geste stabil gilt (mehr = stabiler aber langsamer)
SCROLL_SPEED    = 35     # Basis-Scroll-Geschwindigkeit
```
