# Build on Windows with: pyinstaller --noconfirm packaging/GestureMouse.spec
from PyInstaller.utils.hooks import collect_all

block_cipher = None
datas, binaries, hiddenimports = [('packaging/gesture_mouse.ico', 'assets')], [], ['gesture_mouse', 'settings_ui', 'voice_control', 'personal_model']
for package in ('mediapipe', 'vosk', 'sounddevice', '_sounddevice_data'):
    d, b, h = collect_all(package)
    datas += d
    binaries += b
    hiddenimports += h

a = Analysis(['launcher.py'], pathex=[], binaries=binaries, datas=datas,
             hiddenimports=hiddenimports, hookspath=[], runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='GestureMouse',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False, icon='packaging/gesture_mouse.ico', disable_windowed_traceback=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='GestureMouse')
