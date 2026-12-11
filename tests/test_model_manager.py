import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from model_manager import ensure_model


def make_model(path):
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr('hand_detector.tflite', b'detector')
        archive.writestr('hand_landmarks_detector.tflite', b'landmarks')


class ModelTests(unittest.TestCase):
    def test_good_model_is_reused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'model.task')
            make_model(path)
            with patch('model_manager.urllib.request.urlretrieve') as download:
                self.assertTrue(ensure_model(path, 'https://example.com/model'))
                download.assert_not_called()

    def test_partial_download_is_removed_and_original_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'model.task'
            path.write_bytes(b'old')
            def interrupted(url, target, hook):
                Path(target).write_bytes(b'partial')
                raise OSError('interrupted')
            with patch('model_manager.urllib.request.urlretrieve', interrupted):
                self.assertFalse(ensure_model(path, 'https://example.com/model'))
            self.assertEqual(path.read_bytes(), b'old')
            self.assertEqual(list(Path(tmp).iterdir()), [path])

    def test_invalid_archive_rejected_and_valid_archive_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'model.task'
            def invalid(url, target, hook):
                Path(target).write_bytes(b'broken')
            with patch('model_manager.urllib.request.urlretrieve', invalid):
                self.assertFalse(ensure_model(path, 'https://example.com/model'))
            self.assertFalse(path.exists())
            def valid(url, target, hook):
                make_model(target)
            with patch('model_manager.urllib.request.urlretrieve', valid):
                self.assertTrue(ensure_model(path, 'https://example.com/model'))
            self.assertTrue(path.exists())

if __name__ == '__main__':
    unittest.main()
