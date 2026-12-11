import contextlib
import io
from pathlib import Path
import unittest
from app_options import parse_options
from gesture_core import GestureLatch, allowed_gesture, scroll_steps


class OptionsTests(unittest.TestCase):
    def test_defaults_and_legacy_camera(self):
        options = parse_options(['2'])
        self.assertEqual(options.camera, 2)
        self.assertFalse(options.start_paused)
        self.assertFalse(options.pointer_only)
        self.assertEqual(options.sensitivity, .39)

    def test_new_options(self):
        opts = parse_options(['--list-cameras', '--start-paused', '--pointer-only',
                              '--sensitivity', '.2', '--screenshot-hold', '1.5',
                              '--screenshot-dir', 'my shots'])
        self.assertTrue(opts.list_cameras and opts.start_paused and opts.pointer_only)
        self.assertEqual((opts.sensitivity, opts.screenshot_hold), (.2, 1.5))
        self.assertEqual(opts.screenshot_dir, Path('my shots'))

    def test_invalid_options(self):
        for args in (['-1'], ['--sensitivity', '0'], ['--sensitivity', '1.1'],
                     ['--sensitivity', 'nan'], ['--screenshot-hold', 'inf'],
                     ['--screenshot-hold', '-1']):
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    parse_options(args)

    def test_pointer_only_suppresses_every_action(self):
        for gesture in ('FAUST', 'ZWEI', 'OK', 'SHAKA', 'OFFEN', 'DREI', 'VIER',
                        'MITTEL', 'SUCHE', 'KOPIEREN', 'EINFUEGEN', 'UNDO', 'SPEICHERN'):
            self.assertEqual(allowed_gesture(gesture, True), 'KEINE')
            self.assertEqual(allowed_gesture(gesture, False), gesture)
        self.assertEqual(allowed_gesture('ZEIGE', True), 'ZEIGE')

    def test_one_shot_is_not_rearmed_by_tracking_dropout(self):
        latch = GestureLatch()
        self.assertTrue(latch.enter('UNDO'))
        self.assertFalse(latch.enter('KEINE'))
        self.assertFalse(latch.enter('UNDO'))
        self.assertTrue(latch.enter('ZEIGE'))
        self.assertTrue(latch.enter('UNDO'))

    def test_scroll_is_bounded_and_directional(self):
        self.assertEqual(scroll_steps(0.001, 35), 0)
        self.assertLess(scroll_steps(.01, 35), 0)
        self.assertGreater(scroll_steps(-.01, 35), 0)
        self.assertEqual(scroll_steps(1, 35), -5)
        self.assertEqual(scroll_steps(-1, 35), 5)

if __name__ == '__main__':
    unittest.main()
