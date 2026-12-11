"""Integration coverage with a simulated camera and mouse; no hardware required."""
import sys
import unittest
from unittest.mock import MagicMock, patch
from types import SimpleNamespace


@unittest.skipUnless(sys.platform == 'win32', 'Application dependencies require Windows desktop')
class ApplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import gesture_mouse
        cls.app = gesture_mouse

    def test_handedness_is_independent_of_screen_position(self):
        app = self.app
        for hand, thumb_direction in [('Right', -1), ('Left', 1)]:
            for wrist_x in (.2, .8):
                landmarks = [SimpleNamespace(x=wrist_x, y=.5) for _ in range(21)]
                landmarks[4].x = wrist_x + .1 * thumb_direction
                result = SimpleNamespace(hand_landmarks=[landmarks],
                                         handedness=[[SimpleNamespace(category_name=hand)]])
                with self.subTest(hand=hand, wrist_x=wrist_x):
                    self.assertEqual(app.fingers_up(result)[0], 1)

    def test_screenshot_creates_target_folder_and_unique_names(self):
        import tempfile
        from pathlib import Path
        app = self.app
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'new' / 'screenshots'
            fake_gui = MagicMock()
            with patch.object(app, 'HAS_GUI', True), patch.object(app, 'pyautogui', fake_gui):
                first = app.take_screenshot(folder)
                second = app.take_screenshot(folder)
            self.assertTrue(folder.is_dir())
            self.assertNotEqual(first, second)
            self.assertEqual(first.parent, folder)
            self.assertEqual(fake_gui.screenshot.return_value.save.call_count, 2)

    def test_drag_released_when_detector_raises(self):
        app = self.app
        cap = MagicMock()
        cap.isOpened.return_value = True
        cap.read.return_value = (True, MagicMock())
        cap.get.return_value = 640
        cv = MagicMock()
        cv.VideoCapture.return_value = cap
        io = MagicMock()
        result = SimpleNamespace(hand_landmarks=[[SimpleNamespace(x=.5, y=.5) for _ in range(21)]])
        detector = MagicMock()
        detector.detect.side_effect = [result] * app.GESTURE_FRAMES + [RuntimeError('camera failure')]
        landmarker = MagicMock()
        landmarker.create_from_options.return_value.__enter__.return_value = detector
        drawing = ['draw_hand_zone', 'draw_no_hand', 'draw_trail', 'draw_click_flash',
                   'draw_screenshot_overlay', 'draw_zoom_indicator', 'draw_badge',
                   'draw_status_bar', 'draw_skeleton']
        with patch.object(app, 'cv2', cv), patch.object(app, 'pyautogui', io), \
             patch.object(app, 'HAS_GUI', True), patch.object(app, 'HAS_KB', False), \
             patch.object(app, 'make_controls_window', return_value=(None, None)), \
             patch.object(app, 'HandLandmarker', landmarker), \
             patch.object(app, 'HandLandmarkerOptions'), patch.object(app, 'BaseOptions'), \
             patch.object(app, 'classify_gesture', return_value='FAUST'), \
             patch.object(app.mp, 'Image'), \
             patch.multiple(app, **{name: MagicMock() for name in drawing}):
            with self.assertRaisesRegex(RuntimeError, 'camera failure'):
                app.run(0)
        io.mouseDown.assert_called_once()
        io.mouseUp.assert_called_once()
        cap.release.assert_called_once()

    def test_training_never_sends_input(self):
        app = self.app
        cap = MagicMock()
        cap.isOpened.return_value = True
        cap.read.return_value = (True, MagicMock())
        cap.get.return_value = 640
        cv, io = MagicMock(), MagicMock()
        cv.VideoCapture.return_value = cap
        result = SimpleNamespace(hand_landmarks=[[SimpleNamespace(x=.5, y=.5) for _ in range(21)]])
        detector = MagicMock()
        detector.detect.side_effect = [result] * app.GESTURE_FRAMES + [RuntimeError('end')]
        landmarker = MagicMock()
        landmarker.create_from_options.return_value.__enter__.return_value = detector
        drawing = ['draw_hand_zone', 'draw_no_hand', 'draw_trail', 'draw_click_flash',
                   'draw_screenshot_overlay', 'draw_zoom_indicator', 'draw_badge',
                   'draw_status_bar', 'draw_skeleton']
        with patch.object(app, 'cv2', cv), patch.object(app, 'pyautogui', io), \
             patch.object(app, 'HAS_GUI', True), patch.object(app, 'HAS_KB', False), \
             patch.object(app, 'make_controls_window', return_value=(None, None)), \
             patch.object(app, 'HandLandmarker', landmarker), \
             patch.object(app, 'HandLandmarkerOptions'), patch.object(app, 'BaseOptions'), \
             patch.object(app, 'classify_gesture', return_value='FAUST'), \
             patch.object(app.mp, 'Image'), \
             patch.multiple(app, **{name: MagicMock() for name in drawing}):
            with self.assertRaisesRegex(RuntimeError, 'end'):
                app.run(0, training=True)
        for name in ('mouseDown', 'mouseUp', 'moveTo', 'click', 'hotkey', 'screenshot'):
            getattr(io, name).assert_not_called()

    def test_preferred_hand_rejects_other_and_unknown_hands(self):
        app = self.app
        for category in ('Right', None):
            with self.subTest(category=category):
                cap, cv, io = MagicMock(), MagicMock(), MagicMock()
                cap.isOpened.return_value = True
                cap.read.return_value = (True, MagicMock())
                cap.get.return_value = 640
                cv.VideoCapture.return_value = cap
                result = SimpleNamespace(
                    hand_landmarks=[[SimpleNamespace(x=.5, y=.5) for _ in range(21)]],
                    handedness=[[SimpleNamespace(category_name=category)]] if category else [])
                detector = MagicMock()
                detector.detect.side_effect = [result] * app.GESTURE_FRAMES + [RuntimeError('end')]
                landmarker = MagicMock()
                landmarker.create_from_options.return_value.__enter__.return_value = detector
                drawing = ['draw_hand_zone', 'draw_no_hand', 'draw_trail', 'draw_click_flash',
                           'draw_screenshot_overlay', 'draw_zoom_indicator', 'draw_badge',
                           'draw_status_bar', 'draw_skeleton']
                with patch.object(app, 'cv2', cv), patch.object(app, 'pyautogui', io), \
                     patch.object(app, 'HAS_GUI', True), patch.object(app, 'HAS_KB', False), \
                     patch.object(app, 'make_controls_window', return_value=(None, None)), \
                     patch.object(app, 'HandLandmarker', landmarker), \
                     patch.object(app, 'HandLandmarkerOptions'), patch.object(app, 'BaseOptions'), \
                     patch.object(app, 'classify_gesture', return_value='FAUST') as classify, \
                     patch.object(app.mp, 'Image'), \
                     patch.multiple(app, **{name: MagicMock() for name in drawing}):
                    with self.assertRaisesRegex(RuntimeError, 'end'):
                        app.run(0, preferred_hand='left')
                classify.assert_not_called()
                io.mouseDown.assert_not_called()
                io.moveTo.assert_not_called()

if __name__ == '__main__':
    unittest.main()
