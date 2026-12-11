"""Optional local-only Vosk voice control. No model downloads or network requests."""
import json
import queue
import threading

COMMANDS = {
    'pause': 'pause', 'pausieren': 'pause',
    'resume': 'resume', 'fortsetzen': 'resume',
    'screenshot': 'screenshot', 'bildschirmfoto': 'screenshot',
    'stop': 'stop', 'beenden': 'stop',
}


def parse_command(text):
    # Exact commands only: ordinary conversation must not trigger substrings.
    return COMMANDS.get(' '.join(text.lower().strip().split()))


class VoiceControl:
    def __init__(self, model_path):
        self.model_path = str(model_path)
        self.commands = queue.Queue(maxsize=16)
        self.stop_event = threading.Event()
        self.thread = None

    def start(self):
        # Import only when explicitly requested, and surface dependency errors.
        import vosk
        import sounddevice
        vosk.SetLogLevel(-1)
        model = vosk.Model(self.model_path)
        samples = queue.Queue(maxsize=32)
        def callback(data, frames, timing, status):
            try:
                samples.put_nowait(bytes(data))
            except queue.Full:
                pass
        def listen():
            try:
                recognizer = vosk.KaldiRecognizer(model, 16000)
                with sounddevice.RawInputStream(samplerate=16000, blocksize=8000,
                                                dtype='int16', channels=1, callback=callback):
                    while not self.stop_event.is_set():
                        try:
                            data = samples.get(timeout=.2)
                        except queue.Empty:
                            continue
                        if recognizer.AcceptWaveform(data):
                            command = parse_command(json.loads(recognizer.Result()).get('text', ''))
                            if command:
                                try: self.commands.put_nowait(command)
                                except queue.Full: pass
            except Exception as exc:
                print(f'Sprachsteuerung beendet / voice control stopped: {exc}')
        self.thread = threading.Thread(target=listen, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join(timeout=2)
