# Gesture Mouse Controller

[Deutsch](README.md) | **English**

Control your mouse with hand gestures using a webcam. Gesture Mouse runs on 64-bit Windows 10/11 and uses MediaPipe hand landmarks, OpenCV, PyAutoGUI and PyQt5.

## Install the Windows application

Download `GestureMouse-Setup-vX.Y.Z.exe` from [GitHub Releases](https://github.com/Mandi040Gaming/gesture-mouse/releases), run it, and start **Gesture Mouse** from the Start menu. Python and source code are not required. The installer is currently unsigned, so Windows SmartScreen may warn. Only download it from the official repository.

The launcher offers normal start, settings, safe training, screenshot folder, online help, and update checks. The model downloads the first time the camera starts. If auto-update checks are enabled in the active profile, the launcher asks GitHub for the latest published stable release on startup. A newer installer is downloaded only after confirmation, checked with SHA-256 and saved to Downloads; you must close the app and run it yourself. Checksums detect corruption but are not a digital signature. Commits are not releases.

## Gestures

| Gesture | Default action |
|---|---|
| Index finger | Move pointer |
| Index + middle | Left click |
| OK pinch + other three fingers raised | Double-click |
| Thumb + pinky | Right-click |
| Fist | Drag and drop |
| Open hand | Scroll |
| Index + middle + ring | Screenshot after a hold (3 seconds by default) |
| Four fingers | Zoom |
| Middle finger | Alt+Tab |
| Thumb + index + pinky | Find mouse |
| Thumb + index + middle | Copy |
| Thumb + ring + pinky | Paste |
| Thumb + index, far apart | Undo |
| Thumb + middle + ring + pinky | Save |

Actions and gesture availability are configurable per profile. Discrete actions fire once per confirmed gesture. Tracking interruptions do not rearm them; show a different stable gesture first. See the [gesture reference](docs/GESTURES.en.md).

## Controls and safety

- **F8**: toggle control overlay; **F9**: pause/resume; **F10**: exit.
- In the focused camera window: **P** pause, **Q/Esc** quit, **C** toggle overlay, **M** toggle pointer-only mode, **T** toggle training.
- Pointer-only mode permits movement only. Switching modes releases active drag.
- Training detects and displays gestures but sends no mouse or keyboard input and creates no screenshots. Pressing **T** again returns to live control.
- PyAutoGUI's failsafe is enabled: move the physical pointer to a screen corner to stop the program. Pausing releases active drag.

## Settings and profiles

Open **Settings and profiles** from the launcher. Choose German (`de`) or English (`en`), then reopen the launcher and settings to apply. Each profile saves camera, language, pointer smoothing and dead zone, screenshot settings, preferred hand, scroll direction, startup mode, diagnostic feedback, sound, update checks, calibrated bounds and gesture/action mapping. `None` disables an action. With a specific hand selected, unrecognized handedness is ignored for safety. The detector tracks one hand at a time; if it selects the other hand, move that hand out of view. Settings are stored locally in `%USERPROFILE%\.gesture_mouse\settings.json`.

Type a new name and save to create a profile; **Load profile** loads existing values. Export creates a JSON backup of saved profiles; import explicitly replaces the local profile file after confirmation. These backups contain settings and mappings, not trained gesture samples. Reset calibration clears the current profile's bounds when saved.

### Calibration

Start training, press **K**, move your index finger across the desired range, and press **K** again. At least 20 samples and enough movement are required. **Y** accepts and stores the proposed range for the active profile; **N** cancels. This is a statistical proposal, not a trained AI model. The app stays in training mode until you explicitly switch.

### Experimental personal recognition

From a source checkout, run:

```bat
run.bat --training --personal-model "%USERPROFILE%\.gesture_mouse\examples.json"
```

Show a stable gesture and press **L** to collect its current rule-based label in memory. Collect at least three examples for each of at least two gestures. The local nearest-neighbour model shows suggestions only in training; it never triggers actions. **J** explicitly saves samples to the chosen file. It stores normalized hand-landmark coordinates and labels, not video. Treat the file as sensitive biometric data; delete it to remove the samples. Without this option no samples are loaded or collected. Recognition quality is not validated.

### Optional local voice control

Voice control is off by default. The Windows package includes optional voice dependencies, but a compatible local Vosk model must be supplied separately. For source builds install `requirements-voice.txt`, then run, for example:

```bat
run.bat --voice-model "C:\path\to\unpacked-vosk-model"
```

The microphone is enabled only with `--voice-model`; recognition is local and the app does not send audio to a cloud service. Exact commands: `pause` / `pausieren`, `resume` / `fortsetzen`, `screenshot` / `bildschirmfoto`, and `stop` / `beenden`. Supported commands depend on the language of the installed model. Voice screenshots are blocked in training and while paused. Speech recognition can make mistakes: do not rely on it as the only safety mechanism.

## Source setup and command-line options

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python launcher.py
```

Alternatively use `install_and_run.bat` and `run.bat`. `run.bat --help` lists options; examples:

```bat
run.bat --list-cameras
run.bat --settings
run.bat --profile Standard --training
run.bat 0 --start-paused --pointer-only
run.bat 0 --sensitivity 0.25 --screenshot-hold 5 --screenshot-dir "%USERPROFILE%\Pictures\GestureMouse"
```

No camera index opens the camera selector. Model and log files for the installed version live in `%LOCALAPPDATA%\GestureMouse`; screenshots default to `%USERPROFILE%\Pictures\GestureMouse`. Source execution uses the script folder by default. Profile and personal data may be sensitive.

## Help and development

See [troubleshooting](docs/TROUBLESHOOTING.en.md), [contributing](CONTRIBUTING.md) and [security policy](SECURITY.md). Run tests with `python -m unittest discover -s tests -v`. Windows-specific tests and manual webcam/microphone checks are needed for release confidence.

The **Windows installer** GitHub Actions workflow builds an installer artifact. For a published release, bump `version.py` to a numeric `X.Y.Z` and tag the release commit `vX.Y.Z`; the tag workflow creates a GitHub Release with installer and SHA-256 checksum. Test installation, uninstall, profile migration, webcam, voice and upgrading on Windows before release. The installer is unsigned. See the [German README](README.md) for local build commands.

MIT License; see [LICENSE](LICENSE).
