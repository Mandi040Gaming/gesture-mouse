import json
from pathlib import Path
import tempfile
import unittest
from settings import default_store, load_store, save_store, validate_profile
from gesture_core import AdaptiveMouse, suggest_calibration
from voice_control import parse_command


class SettingsTests(unittest.TestCase):
    def test_profiles_round_trip_and_defaults(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'config.json'
            store = default_store()
            store['profiles']['Left'] = {**store['profiles']['Standard'], 'language': 'en', 'mapping': {'ZWEI': 'KEINE'}}
            store['active'] = 'Left'
            save_store(store, path)
            actual = load_store(path)
            self.assertEqual(actual['active'], 'Left')
            self.assertEqual(actual['profiles']['Left']['mapping']['ZWEI'], 'KEINE')
            self.assertEqual(actual['profiles']['Left']['mapping']['FAUST'], 'FAUST')

    def test_invalid_file_does_not_get_silently_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'config.json'
            path.write_text('{invalid', encoding='utf8')
            with self.assertRaises(ValueError): load_store(path)
            self.assertEqual(path.read_text(encoding='utf8'), '{invalid')

    def test_reject_bad_settings(self):
        for profile in ({'sensitivity': float('nan')}, {'camera': -1}, {'training': 'false'},
                        {'mapping': {'FAUST': 'delete'}}, {'bounds': [0, 0, 0, 1]}, {'foo': 1}):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                validate_profile(profile)

    def test_calibration_maps_bounds_and_rejects_bad_samples(self):
        with self.assertRaises(ValueError): suggest_calibration([(0.5, 0.5)] * 30)
        samples = [(i / 100, i / 100) for i in range(20, 81)]
        bounds = suggest_calibration(samples)
        mouse = AdaptiveMouse(100, 100, bounds=bounds, sensitivity=1)
        self.assertEqual(mouse.update(bounds[0], bounds[2]), (0, 0))
        self.assertEqual(mouse.update(bounds[1], bounds[3]), (99, 99))

    def test_voice_commands_are_exact(self):
        self.assertEqual(parse_command('  PAUSIEREN '), 'pause')
        self.assertEqual(parse_command('bildschirmfoto'), 'screenshot')
        self.assertIsNone(parse_command('please stop talking'))
        self.assertIsNone(parse_command(''))

if __name__ == '__main__':
    unittest.main()
