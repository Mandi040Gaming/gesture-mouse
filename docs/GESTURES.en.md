# Gesture reference

[Deutsch](GESTURES.md) | **English** · [Home](../README.en.md)

MediaPipe identifies 21 landmarks. The app uses raised fingers in the order `(thumb, index, middle, ring, pinky)`; 1 means raised. Keep a gesture steady until it is confirmed. Gestures can be remapped or disabled in Settings; the table describes defaults.

| Fingers / gesture | Default action | How to use |
|---|---|---|
| `(0,1,0,0,0)` | Move | Move index finger within camera view. |
| `(0,1,1,0,0)` | Left click | Show index and middle, then another gesture to rearm. |
| Thumb/index pinch, other three raised | Double-click | Touch thumb and index tips. |
| `(1,0,0,0,1)` | Right-click | Raise thumb and pinky. |
| `(0,0,0,0,0)` | Drag and drop | Hold a fist while moving; release by changing gesture. |
| `(1,1,1,1,1)` | Scroll | Move the open hand vertically. Large jumps are capped. |
| `(0,1,1,1,0)` | Screenshot | Hold for the configured duration, default 3 seconds. |
| `(0,1,1,1,1)` | Zoom | Move four raised fingers vertically. |
| `(0,0,1,0,0)` | Alt+Tab | Raise only middle finger. |
| `(1,1,0,0,1)` | Find mouse | Raise thumb, index and pinky. |
| `(1,1,1,0,0)` | Copy | Raise thumb, index and middle. |
| `(1,0,0,1,1)` | Paste | Raise thumb, ring and pinky. |
| `(1,1,0,0,0)`, wide | Undo | Spread thumb and index. |
| `(1,0,1,1,1)` | Save | Fold index while other fingers are raised. |

Press **M** in the camera window for pointer-only mode. In training (**T**) gestures are previewed without mouse/keyboard input or screenshots. Pause with **F9** and exit with **F10**; physical screen corners activate the failsafe. Remappings and hand preference can change recognition and behavior; test them in training before live use.
