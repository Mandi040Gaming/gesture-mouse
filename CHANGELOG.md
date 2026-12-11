# Changelog

## Unreleased / Noch nicht veröffentlicht (3.1.0)
- EN: English/German launcher, camera selector, controls, installer and documentation. New profile backup/restore, hand preference, reverse scrolling, calibration reset, optional update checks, and quick-access training and screenshots.
- DE: Englischer/deutscher Launcher, Kameraauswahl, Steuerung, Installer und Dokumentation. Neue Profil-Sicherung, Handwahl, umgekehrtes Scrollen, Kalibrierungs-Reset, optionale Updatesuche sowie Schnellzugriff auf Training und Screenshots.


All notable changes to Gesture Mouse Controller are documented here.

---

## [3.0] - 2026

### Added
- Separate pinned PyQt5 control window (always-on-top)
- Ctrl+C / Ctrl+V / Ctrl+Z / Ctrl+S gestures
- Mouse wiggle overlay at cursor position
- Velocity-based exponential scrolling
- Extended camera detection range (CAM_MARGIN)
- HD camera support (1280×720)
- Live gesture highlight in control window

### Changed
- Complete rewrite of `fingers_up()` – tuple-based matching, no more false positives
- Complete rewrite of `classify_gesture()` – exact finger combinations
- Zoom gesture no longer triggers on open hand
- MediaPipe warnings fully suppressed at startup and runtime

### Fixed
- VIER (Zoom) false positive when opening hand
- SUCHE gesture not triggering reliably
- OFFEN (scroll) not registering when thumb is borderline
- Control window closing when clicking other apps
- Button `__init__` TypeError in camera selector

---

## [2.0] - 2026

### Added
- Adaptive mouse movement (dead zone, velocity smoothing, prediction)
- Screenshot gesture (3-finger hold 3s)
- Zoom gesture (4 fingers up/down)
- Alt+Tab gesture (middle finger)
- Mouse wiggle / search gesture
- Global hotkeys via `keyboard` library (F8/F9/F10)
- Click flash effect
- Cursor trail visualization
- No-hand warning overlay
- FPS counter

### Changed
- Camera resolution increased to 1280x720
- Detection confidence lowered for wider range

---

## [1.0] - 2026

### Initial Release
- Basic hand gesture detection via MediaPipe
- Mouse move, left click, right click, double click
- Drag & drop
- Scroll
- Camera selector GUI
- Auto model download
