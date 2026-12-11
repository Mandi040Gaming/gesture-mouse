"""Download and validate the MediaPipe task without leaving partial files."""
import os
import sys
import tempfile
import urllib.request
import zipfile


def valid_model(path):
    try:
        with zipfile.ZipFile(path) as model:
            names = set(model.namelist())
            return ("hand_detector.tflite" in names and
                    "hand_landmarks_detector.tflite" in names and
                    model.testzip() is None)
    except (OSError, zipfile.BadZipFile):
        return False


def ensure_model(path, url, callback=None, language="de"):
    if valid_model(path):
        return True
    if callback:
        callback("Downloading model..." if language == "en" else "Lade Modell herunter...")
    temp_path = None
    def progress(count, block_size, total):
        if total > 0 and callback:
            callback(f"Download: {min(100, int(count * block_size * 100 / total))}%")
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=os.path.dirname(os.path.abspath(path)),
                                         suffix=".download", delete=False) as temp:
            temp_path = temp.name
        urllib.request.urlretrieve(url, temp_path, progress)
        if not valid_model(temp_path):
            raise ValueError("Model archive is damaged or incomplete / Modellarchiv beschädigt oder unvollständig")
        os.replace(temp_path, path)
        return True
    except (OSError, ValueError) as exc:
        print(f"Model download failed / Modell-Download fehlgeschlagen: {exc}", file=sys.stderr)
        return False
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
