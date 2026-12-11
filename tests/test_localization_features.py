import copy
import string
import tempfile
import unittest
from pathlib import Path

from gesture_core import hand_matches, scroll_steps
from i18n import MESSAGES, GESTURE_LABELS, tr, gesture_label, gesture_name
from settings import GESTURES, ACTIONS, DEFAULT_PROFILE, default_store, load_store, save_store, validate_profile


class LocalizationAndFeaturesTests(unittest.TestCase):
    def test_every_message_has_matching_placeholder_names(self):
        formatter = string.Formatter()
        for key, values in MESSAGES.items():
            with self.subTest(key=key):
                self.assertEqual(len(values), 2)
                self.assertTrue(all(isinstance(v, str) and v for v in values))
                def fields(template):
                    return {field for _, field, _, _ in formatter.parse(template) if field is not None}
                self.assertEqual(fields(values[0]), fields(values[1]))

    def test_every_gesture_and_action_has_english_and_german_labels(self):
        for key in ACTIONS:
            self.assertIn(key, GESTURE_LABELS)
            for language in ('de', 'en'):
                self.assertTrue(gesture_label(language, key))
        for key in GESTURES:
            for language in ('de', 'en'):
                self.assertTrue(gesture_name(language, key))
        self.assertNotEqual(tr('de', 'start'), tr('en', 'start'))

    def test_old_profiles_inherit_new_defaults(self):
        profile = copy.deepcopy(DEFAULT_PROFILE)
        for key in ('hand', 'reverse_scroll', 'auto_update'):
            del profile[key]
        loaded = validate_profile(profile)
        self.assertEqual(loaded['hand'], 'any')
        self.assertFalse(loaded['reverse_scroll'])
        self.assertTrue(loaded['auto_update'])
        for key, value in [('hand', 'unknown'), ('reverse_scroll', 'false'), ('auto_update', 1)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_profile({key: value})

    def test_hand_preference_fails_closed_for_unknown(self):
        self.assertTrue(hand_matches(None, 'any'))
        self.assertFalse(hand_matches(None, 'left'))
        self.assertTrue(hand_matches('Left', 'left'))
        self.assertFalse(hand_matches('Right', 'left'))
        self.assertTrue(hand_matches('Right', 'right'))
        self.assertFalse(hand_matches('Left', 'right'))
        self.assertFalse(hand_matches('Left', 'invalid'))

    def test_reverse_scroll_keeps_magnitude_and_reverses_direction(self):
        for delta in (.01, -.01, 1.0, -1.0):
            self.assertEqual(scroll_steps(delta, 35, reverse=True), -scroll_steps(delta, 35))
        self.assertEqual(scroll_steps(.001, 35, reverse=True), 0)

    def test_backup_roundtrip_keeps_profile_settings(self):
        store = default_store()
        store['profiles']['Standard']['hand'] = 'left'
        store['profiles']['Standard']['reverse_scroll'] = True
        store['profiles']['Standard']['auto_update'] = False
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'backup.json'
            save_store(store, path)
            self.assertEqual(load_store(path), store)

if __name__ == '__main__':
    unittest.main()
