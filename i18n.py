"""English/German user-facing messages and gesture names."""
MESSAGES = {
    'subtitle': ('Handgesten-Steuerung', 'Hand gesture control'),
    'ready': ('Bereit.', 'Ready.'), 'start': ('Gesture Mouse starten', 'Start Gesture Mouse'),
    'training': ('Trainingsmodus starten', 'Start training mode'),
    'settings': ('Einstellungen und Profile', 'Settings and profiles'),
    'updates': ('Nach Updates suchen', 'Check for updates'), 'help': ('Online-Hilfe', 'Online help'),
    'open_screenshots': ('Screenshot-Ordner öffnen', 'Open screenshot folder'),
    'already_open': ('Programm oder Einstellungen sind bereits geöffnet.', 'The app or settings are already open.'),
    'start_failed': ('Start fehlgeschlagen', 'Could not start'),
    'checking': ('Suche auf GitHub nach Updates …', 'Checking GitHub for updates …'),
    'no_updates': ('Keine neuere veröffentlichte Version gefunden.', 'No newer published version found.'),
    'update_available': ('Update {version} verfügbar.', 'Update {version} available.'),
    'download_prompt': ('Version {version} ist verfügbar. Den Windows-Installer nach Downloads herunterladen?\n\nDer Download wird per SHA-256 geprüft, aber nicht automatisch ausgeführt. Der Installer ist nicht digital signiert.', 'Version {version} is available. Download the Windows installer to Downloads?\n\nThe download is checked using SHA-256, but is not run automatically. The installer is not digitally signed.'),
    'downloading': ('Update wird heruntergeladen …', 'Downloading update …'),
    'downloaded': ('Update heruntergeladen und SHA-256 geprüft.', 'Update downloaded and SHA-256 verified.'),
    'download_done': ('Download abgeschlossen', 'Download complete'),
    'download_path': ('Installer gespeichert: {path}\n\nGesture Mouse beenden und den Installer selbst starten.', 'Installer saved: {path}\n\nClose Gesture Mouse and start the installer yourself.'),
    'update_error': ('Updateprüfung bzw. Download nicht möglich.', 'Update check or download failed.'),
    'exit': ('Beenden', 'Exit'), 'cancel': ('Abbrechen', 'Cancel'),
    'camera_intro': ('Kamera-Maussteuerung via Handgesten', 'Camera mouse control with hand gestures'),
    'initializing': ('Initialisiere...', 'Initializing...'), 'search_cameras': ('Suche Kameras...', 'Searching for cameras...'),
    'camera_ready': ('Bereit · {count} Kamera(s) gefunden · Modell OK', 'Ready · {count} camera(s) found · Model OK'),
    'no_camera': ('Keine Kamera gefunden', 'No camera found'), 'camera': ('Kamera', 'Camera'),
    'error': ('Fehler', 'Error'), 'wait': ('Warten', 'Wait'), 'please_wait': ('Bitte kurz warten...', 'Please wait...'),
    'model_missing': ('Modell fehlt.', 'Model missing.'),
    'model_failed': ('Modell-Download fehlgeschlagen!\nBitte manuell herunterladen:\n', 'Model download failed!\nPlease download manually:\n'),
    'control': ('Steuerung', 'Controls'), 'gesture': ('Geste', 'Gesture'), 'mouse': ('Maus', 'Mouse'),
    'hand_detected': ('Hand erkannt', 'Hand detected'), 'no_hand': ('Keine Hand erkannt', 'No hand detected'),
    'paused': ('PAUSIERT', 'PAUSED'), 'find_mouse': ('Maus suchen', 'Find mouse'),
    'pointer_only': ('NUR ZEIGER [M]', 'POINTER ONLY [M]'), 'all_gestures': ('ALLE GESTEN [M]', 'ALL GESTURES [M]'),
    'calibrating': ('KALIBRIERUNG', 'CALIBRATING'), 'apply_cancel': ('UEBERNEHMEN [Y] / ABBRECHEN [N]', 'APPLY [Y] / CANCEL [N]'),
    'camera_not_found': ('Kamera {index} nicht gefunden!', 'Camera {index} not found!'),
    'camera_started': ('Kamera {index}: {width}x{height} – Gesture Mouse läuft', 'Camera {index}: {width}x{height} – Gesture Mouse running'),
    'hotkey_failed': ('Globale Hotkeys nicht verfügbar: {error}. P/Q/Esc im Kamerafenster verwenden.', 'Global hotkeys unavailable: {error}. Use P/Q/Esc in the camera window.'),
    'calibration_start': ('Kalibrierung: Zeigefinger bewegen; K beendet.', 'Calibration: move index finger; press K to finish.'),
    'calibration_proposal': ('Vorschlag {bounds}: Y annehmen, N verwerfen.', 'Proposal {bounds}: Y to accept, N to discard.'),
    'calibration_failed': ('Kalibrierung fehlgeschlagen: {error}', 'Calibration failed: {error}'),
    'calibration_save_failed': ('Kalibrierung konnte nicht gespeichert werden: {error}', 'Could not save calibration: {error}'),
    'calibration_applied': ('Kalibrierung angewendet; weiterhin im Trainingsmodus.', 'Calibration applied; still in training mode.'),
    'example_added': ('Lokales Beispiel gesammelt: {gesture} ({count}). J speichert.', 'Local sample collected: {gesture} ({count}). Press J to save.'),
    'example_invalid': ('Beispiel ungültig: {error}', 'Invalid sample: {error}'),
    'example_saved': ('Lokale Gestenbeispiele gespeichert: {path}', 'Local gesture samples saved: {path}'),
    'save_failed': ('Speichern fehlgeschlagen: {error}', 'Save failed: {error}'),
    'sample_help': ('LERNEN [L] SPEICHERN [J]', 'LEARN [L] SAVE [J]'),
    'program_ended': ('Gesture Mouse beendet.', 'Gesture Mouse stopped.'),
    'cancelled': ('Abgebrochen.', 'Cancelled.'),
    'configuration_failed': ('Einstellungen konnten nicht geladen werden: {error}', 'Could not load settings: {error}'),
    'download_error': ('Screenshot konnte nicht gespeichert werden: {error}', 'Could not save screenshot: {error}'),
    'app_error_log': ('Siehe gesture-mouse.log im lokalen App-Datenordner.', 'See gesture-mouse.log in the local application data folder.'),
    'profile': ('Profil', 'Profile'), 'reset_calibration': ('Kalibrierung zurücksetzen', 'Reset calibration'),
    'calibration_reset': ('Kalibrierung wird beim Speichern zurückgesetzt.', 'Calibration will be reset when saved.'),
}
GESTURE_LABELS = {
 'ZEIGE': ('Bewegen', 'Move'), 'ZWEI': ('Linksklick', 'Left click'), 'OK': ('Doppelklick', 'Double click'),
 'SHAKA': ('Rechtsklick', 'Right click'), 'FAUST': ('Ziehen', 'Drag'), 'OFFEN': ('Scrollen', 'Scroll'),
 'DREI': ('Screenshot', 'Screenshot'), 'VIER': ('Zoom', 'Zoom'), 'MITTEL': ('Alt+Tab', 'Alt+Tab'),
 'SUCHE': ('Maus suchen', 'Find mouse'), 'KOPIEREN': ('Kopieren', 'Copy'), 'EINFUEGEN': ('Einfügen', 'Paste'),
 'UNDO': ('Rückgängig', 'Undo'), 'SPEICHERN': ('Speichern', 'Save'), 'KEINE': ('Keine', 'None'),
 'UNBEKANNT': ('Unbekannt', 'Unknown'),
}
GESTURE_NAMES = {
 'ZEIGE': ('Zeigefinger', 'Index finger'), 'ZWEI': ('Zeige + Mittel', 'Index + middle'),
 'OK': ('OK-Geste', 'OK gesture'), 'SHAKA': ('Daumen + Pinky', 'Thumb + pinky'),
 'FAUST': ('Faust', 'Fist'), 'OFFEN': ('Offene Hand', 'Open hand'), 'DREI': ('3 Finger', '3 fingers'),
 'VIER': ('4 Finger', '4 fingers'), 'MITTEL': ('Mittelfinger', 'Middle finger'),
 'SUCHE': ('Daumen+Zeige+Pinky', 'Thumb+index+pinky'), 'KOPIEREN': ('Daumen+Zeige+Mittel', 'Thumb+index+middle'),
 'EINFUEGEN': ('Daumen+Ring+Pinky', 'Thumb+ring+pinky'), 'UNDO': ('Daumen+Zeige (weit)', 'Thumb+index (wide)'),
 'SPEICHERN': ('Daumen+M+R+Pinky', 'Thumb+middle+ring+pinky'),
}


def tr(language, key, **values):
    return MESSAGES[key][1 if language == 'en' else 0].format(**values)


def gesture_label(language, gesture):
    return GESTURE_LABELS.get(gesture, (gesture, gesture))[1 if language == 'en' else 0]


def gesture_name(language, gesture):
    return GESTURE_NAMES.get(gesture, (gesture, gesture))[1 if language == 'en' else 0]
