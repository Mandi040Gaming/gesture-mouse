import unittest
from gesture_core import AdaptiveMouse, gesture_entered, should_release_drag


class MouseTests(unittest.TestCase):
    def test_full_screen_edges(self):
        mouse = AdaptiveMouse(1920, 1080)
        mouse.update(.5, .5)
        for _ in range(50):
            xy = mouse.update(1, 1)
        self.assertEqual(xy, (1919, 1079))
        for _ in range(50):
            xy = mouse.update(0, 0)
        self.assertEqual(xy, (0, 0))

    def test_slow_movement_accumulates(self):
        mouse = AdaptiveMouse(1000, 1000)
        start, _ = mouse.update(.5, .5)
        for x in (.504, .508, .512, .516, .520, .524):
            end, _ = mouse.update(x, .5)
        self.assertGreater(end, start)

    def test_release_for_all_non_fist_transitions_and_pause(self):
        for gesture in ('ZEIGE', 'ZWEI', 'OK', 'SHAKA', 'OFFEN', 'VIER',
                        'DREI', 'MITTEL', 'SUCHE', 'KOPIEREN', 'EINFUEGEN',
                        'UNDO', 'SPEICHERN', 'UNBEKANNT', 'KEINE'):
            with self.subTest(gesture=gesture):
                self.assertTrue(should_release_drag(True, gesture))
        self.assertFalse(should_release_drag(True, 'FAUST'))
        self.assertTrue(should_release_drag(True, 'FAUST', paused=True))
        self.assertFalse(should_release_drag(False, 'KEINE'))

    def test_actions_only_on_entry(self):
        self.assertTrue(gesture_entered('UNDO', 'ZEIGE'))
        self.assertFalse(gesture_entered('UNDO', 'UNDO'))
        self.assertTrue(gesture_entered('UNDO', 'KEINE'))

if __name__ == '__main__':
    unittest.main()
