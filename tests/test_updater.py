import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError
from updater import check_updates, download_update, find_update, parse_version, safe_url


def release(tag='v3.1.0'):
    name = f'GestureMouse-Setup-{tag}.exe'
    base = f'https://github.com/Mandi040Gaming/gesture-mouse/releases/download/{tag}/'
    return {'tag_name': tag, 'draft': False, 'prerelease': False, 'assets': [
        {'name': name, 'browser_download_url': base+name},
        {'name': name+'.sha256', 'browser_download_url': base+name+'.sha256'}]}


class UpdateTests(unittest.TestCase):
    def test_semver_and_no_update(self):
        self.assertEqual(parse_version('v3.10.2'), (3,10,2))
        self.assertIsNone(find_update(release('v3.0.0'), '3.0.0'))
        self.assertIsNone(find_update({**release(), 'prerelease': True}, '3.0.0'))
        with self.assertRaises(ValueError): parse_version('v3.1.0-rc1')
        self.assertEqual(find_update(release(), '3.0.0')['tag'], 'v3.1.0')

    def test_reject_untrusted_url_and_missing_assets(self):
        with self.assertRaises(ValueError): safe_url('https://github.com.evil.invalid/file')
        with self.assertRaises(ValueError): safe_url('http://github.com/file')
        bad = release()
        bad['assets'][0]['browser_download_url'] = 'https://github.com/other/file'
        with self.assertRaises(ValueError): find_update(bad, '3.0.0')
        with self.assertRaises(ValueError): find_update({**release(), 'assets': []}, '3.0.0')

    def test_download_verified_and_no_execution(self):
        update = find_update(release(), '3.0.0')
        content = b'fake installer data'
        checksum = hashlib.sha256(content).hexdigest().encode()
        def fake(url): return io.BytesIO(checksum if url.endswith('.sha256') else content)
        with tempfile.TemporaryDirectory() as tmp, patch('updater.open_url', fake):
            path = download_update(update, tmp)
            self.assertEqual(path.read_bytes(), content)
            self.assertEqual(list(Path(tmp).iterdir()), [path])

    def test_bad_checksum_and_network_error_leave_existing_file_untouched(self):
        update = find_update(release(), '3.0.0')
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / update['name']
            target.write_bytes(b'previous')
            def fake(url): return io.BytesIO(b'0'*64 if url.endswith('.sha256') else b'wrong')
            with patch('updater.open_url', fake), self.assertRaises(ValueError):
                download_update(update, tmp)
            self.assertEqual(target.read_bytes(), b'previous')
            self.assertEqual(list(Path(tmp).iterdir()), [target])
        with patch('updater.open_url', side_effect=URLError('offline')), self.assertRaises(URLError):
            check_updates('3.0.0')

if __name__ == '__main__': unittest.main()
