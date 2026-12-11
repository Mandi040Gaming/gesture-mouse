# Troubleshooting

[Deutsch](TROUBLESHOOTING.md) | **English** · [Home](../README.en.md)

## Installation or startup

Use Windows 10/11 64-bit and download the installer from the official GitHub Releases page. The installer is unsigned; SmartScreen may warn. For source execution use Python 3.10 or 3.11, a virtual environment and `python -m pip install -r requirements.txt`. For optional voice packages use `python -m pip install -r requirements-voice.txt`. The installed application's log is `%LOCALAPPDATA%\GestureMouse\gesture-mouse.log`.

## Camera not found

Close other apps using the camera, check Windows camera permissions and drivers, reconnect USB devices, and try another index (`run.bat --list-cameras`, then `run.bat 1`). If a preferred hand is selected, an unmatched or unknown handedness is deliberately ignored. Select `any` in Settings to accept either hand.

## Model download failed

Download `https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task` manually. For the installed version put it at `%LOCALAPPDATA%\GestureMouse\hand_landmarker.task`; for source execution put it next to `gesture_mouse.py`. The application validates the archive before use.

## Gestures are wrong, slow or shaky

Use even lighting, keep the whole hand in view, select the correct preferred hand or `any`, and test without input in training mode. Adjust smoothing and dead zone in Settings; calibrate with **K** in training. Verify gesture remappings and pointer-only mode. Lower camera resolution in source configuration if CPU load is too high. The displayed frame count is not a confidence score.

## Hotkeys or input fail

**F9** pauses, **F10** exits. In the focused camera window use **P** and **Q/Esc** as fallbacks. Move the physical pointer to a screen corner for the failsafe. Confirm the app is not paused or in training or pointer-only mode. Some applications running with higher privileges may reject simulated input; avoid running this app as administrator unless necessary.

## Updates and data

Update notifications require a published stable release containing an installer and checksum, not merely a Git commit. Verify Internet access and the auto-update setting; manual checks remain available. Downloads require confirmation and are not executed automatically. Profiles live in `%USERPROFILE%\.gesture_mouse\settings.json`. JSON backup/import replaces profiles only after confirmation; personal gesture examples are separate sensitive files.

## Voice

Voice is optional and disabled without `--voice-model`. Supply a separately downloaded compatible Vosk model and microphone permissions; source builds also need `requirements-voice.txt`. The installed version bundles voice dependencies. Recognition is local, but may misrecognize commands. Screenshots are blocked during training and pause.

For support, open a GitHub issue with the app version, Windows and Python versions if applicable, relevant error and steps to reproduce. Do not share private logs, screenshots or biometric samples without reviewing them first.
