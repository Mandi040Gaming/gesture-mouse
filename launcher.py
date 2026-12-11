"""Desktop launcher and user-initiated update UI for the packaged application."""
import os
from pathlib import Path
import queue
import runpy
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from updater import check_updates, download_update
from version import __version__
from i18n import tr
from settings import load_store
from app_options import DEFAULT_SCREENSHOTS
import webbrowser


def dispatch(args):
    # In the bundled executable sys.executable is this EXE; in development it is Python.
    command = ([sys.executable] if getattr(sys, 'frozen', False)
               else [sys.executable, str(Path(__file__).resolve())])
    return subprocess.Popen(command + args, cwd=str(Path.home()))


def main():
    try:
        store = load_store()
        profile = store['profiles'][store['active']]
    except (OSError, ValueError):
        profile = {'language': 'de', 'auto_update': True, 'screenshot_dir': ''}
    lang = profile['language']
    t = lambda key, **kw: tr(lang, key, **kw)
    root = tk.Tk()
    root.title(f'Gesture Mouse {__version__}')
    try:
        base = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
        icon = base / ('assets' if getattr(sys, 'frozen', False) else 'packaging') / 'gesture_mouse.ico'
        root.iconbitmap(str(icon))
    except tk.TclError:
        pass
    root.resizable(False, False)
    root.geometry('520x410')
    frame = ttk.Frame(root, padding=22)
    frame.pack(fill='both', expand=True)
    ttk.Label(frame, text='Gesture Mouse', font=('Segoe UI', 20, 'bold')).pack(anchor='w')
    ttk.Label(frame, text=f"{t('subtitle')}  ·  Version {__version__}",
              font=('Segoe UI', 10)).pack(anchor='w', pady=(0, 15))
    status = tk.StringVar(value=t('ready'))
    events = queue.Queue()
    busy = [False]
    children = []

    def start_child(args):
        # Avoid accidental parallel instances and competing access to the camera.
        children[:] = [p for p in children if p.poll() is None]
        if children:
            messagebox.showinfo('Gesture Mouse', t('already_open'), parent=root)
            return
        try:
            children.append(dispatch(args))
        except OSError as exc:
            messagebox.showerror(t('start_failed'), str(exc), parent=root)

    ttk.Button(frame, text='▶  ' + t('start'), command=lambda: start_child(['--run'])).pack(fill='x', pady=3)
    ttk.Button(frame, text='⚙  ' + t('settings'), command=lambda: start_child(['--settings'])).pack(fill='x', pady=3)
    ttk.Button(frame, text='▷  ' + t('training'), command=lambda: start_child(['--run', '--training'])).pack(fill='x', pady=3)

    def worker_check(manual):
        try:
            events.put(('checked', check_updates(__version__), manual))
        except Exception as exc:
            events.put(('check_error', str(exc), manual))

    def check(manual=True):
        if busy[0]:
            return
        busy[0] = True
        status.set(t('checking'))
        threading.Thread(target=worker_check, args=(manual,), daemon=True).start()

    def worker_download(update):
        try:
            downloads = Path.home() / 'Downloads'
            events.put(('downloaded', str(download_update(update, downloads)), True))
        except Exception as exc:
            events.put(('download_error', str(exc), True))

    def poll():
        try:
            while True:
                kind, data, manual = events.get_nowait()
                busy[0] = False
                if kind == 'checked':
                    if data is None:
                        status.set(t('no_updates'))
                        if manual:
                            messagebox.showinfo(t('updates'), t('no_updates'), parent=root)
                    else:
                        status.set(t("update_available", version=data["tag"]))
                        if messagebox.askyesno(t('updates'),
                            t('download_prompt', version=data['tag']), parent=root):
                            busy[0] = True
                            status.set(t('downloading'))
                            threading.Thread(target=worker_download, args=(data,), daemon=True).start()
                elif kind == 'downloaded':
                    status.set(t('downloaded'))
                    messagebox.showinfo(t('download_done'), t('download_path', path=data), parent=root)
                else:
                    status.set(t('update_error'))
                    if manual or kind == 'download_error':
                        messagebox.showerror('Update', str(data), parent=root)
        except queue.Empty:
            pass
        root.after(150, poll)

    ttk.Button(frame, text='↻  ' + t('updates'), command=check).pack(fill='x', pady=3)
    def open_screenshots():
        try:
            folder = Path(profile['screenshot_dir'] or DEFAULT_SCREENSHOTS).expanduser()
            folder.mkdir(parents=True, exist_ok=True)
            os.startfile(str(folder))
        except (OSError, AttributeError) as exc:
            messagebox.showerror(t('error'), str(exc), parent=root)
    ttk.Button(frame, text=t('open_screenshots'), command=open_screenshots).pack(fill='x', pady=3)
    help_url = ('https://github.com/Mandi040Gaming/gesture-mouse/blob/main/README.en.md'
                if lang == 'en' else 'https://github.com/Mandi040Gaming/gesture-mouse')
    ttk.Button(frame, text=t('help'), command=lambda: webbrowser.open(help_url)).pack(fill='x', pady=3)
    ttk.Label(frame, textvariable=status, wraplength=470).pack(anchor='w', pady=(8, 0))
    root.after(150, poll)
    if profile['auto_update']:
        root.after(500, lambda: check(False))
    root.mainloop()


def entrypoint():
    if getattr(sys, 'frozen', False):
        # Windowed executables have no console. Preserve diagnostics for support.
        try:
            directory = Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'GestureMouse'
            directory.mkdir(parents=True, exist_ok=True)
            logfile = (directory / 'gesture-mouse.log').open('a', encoding='utf-8', buffering=1)
            sys.stdout = sys.stderr = logfile
        except OSError:
            import io
            sys.stdout = sys.stderr = io.StringIO()
    if len(sys.argv) > 1 and sys.argv[1] == '--smoke-test':
        # Build verification without opening a webcam, network, microphone or GUI.
        import cv2, mediapipe, pyautogui, PyQt5.QtWidgets, vosk, sounddevice
        from mediapipe.tasks.python.vision import HandLandmarker
        import settings_ui, personal_model, voice_control
        return
    if len(sys.argv) > 1:
        if sys.argv[1] == '--run':
            del sys.argv[1]
        # Other arguments, including --settings, retain their normal behaviour.
        try:
            runpy.run_module('gesture_mouse', run_name='__main__')
        except SystemExit:
            raise
        except Exception as exc:
            import traceback
            traceback.print_exc()
            try:
                store = load_store()
                language = store['profiles'][store['active']]['language']
            except (OSError, ValueError):
                language = 'de'
            messagebox.showerror('Gesture Mouse', f'{exc}\n\n{tr(language, "app_error_log")}')
            raise
    else:
        main()


if __name__ == '__main__':
    entrypoint()
