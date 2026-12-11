# Beitragen

1. Unter Windows Python 3.10 oder 3.11 installieren.
2. `python -m venv .venv` und `.venv\Scripts\activate` ausführen.
3. `python -m pip install -r requirements.txt` ausführen.
4. Hardware-unabhängige Tests mit `python -m unittest discover -s tests -v` starten.
5. Änderungen an Gesten zusätzlich unter Windows mit Webcam, F9-Pause, F10 und dem PyAutoGUI-Notstopp manuell prüfen. Beschreibe Betriebssystem, Python-Version und Testergebnisse im Pull Request.

Das Modell wird beim ersten Start heruntergeladen. Screenshots und das Modell gehören nicht in Commits.

## Contributing (English)

Use Windows with Python 3.10 or 3.11. Create a virtual environment, install `requirements.txt`, and run `python -m unittest discover -s tests -v`. For gesture changes, also manually test camera detection, F9 pause, F10 exit and the PyAutoGUI failsafe. Describe OS, Python version and results in the pull request. Do not commit model files, screenshots or private landmark samples. See [README.en.md](README.en.md) for build and release instructions.
