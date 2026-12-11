"""Release checks and verified, user-initiated downloads from our GitHub repo.

Checksums detect corruption, not a compromised release or signing identity.
The downloaded installer is never executed by this module.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import quote, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

REPOSITORY = 'Mandi040Gaming/gesture-mouse'
API_URL = f'https://api.github.com/repos/{REPOSITORY}/releases/latest'
MAX_INSTALLER = 1024 * 1024 * 1024
_VERSION = re.compile(r'^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$')
_ALLOWED_HOSTS = {'api.github.com', 'github.com', 'release-assets.githubusercontent.com', 'objects.githubusercontent.com'}


def parse_version(value):
    match = _VERSION.fullmatch(value) if isinstance(value, str) else None
    if not match:
        raise ValueError('Invalid release version')
    return tuple(map(int, match.groups()))


def safe_url(url):
    parsed = urlparse(url)
    if parsed.scheme != 'https' or parsed.hostname not in _ALLOWED_HOSTS or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise ValueError('Untrusted update URL')
    return url


class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        safe_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_url(url):
    req = Request(safe_url(url), headers={'User-Agent': 'GestureMouse-Updater', 'Accept': 'application/vnd.github+json'})
    return build_opener(SafeRedirect()).open(req, timeout=20)


def find_update(release, current_version):
    if not isinstance(release, dict) or release.get('draft') or release.get('prerelease'):
        return None
    tag = release.get('tag_name')
    if parse_version(tag) <= parse_version(current_version):
        return None
    name = f'GestureMouse-Setup-{tag}.exe'
    assets = release.get('assets')
    if not isinstance(assets, list):
        raise ValueError('Release has no assets')
    by_name = {asset.get('name'): asset for asset in assets if isinstance(asset, dict)}
    urls = []
    for asset_name in (name, name + '.sha256'):
        asset = by_name.get(asset_name)
        if not asset:
            raise ValueError(f'Release asset missing: {asset_name}')
        url = asset.get('browser_download_url', '')
        expected = f'https://github.com/{REPOSITORY}/releases/download/{quote(tag, safe="")}/{asset_name}'
        if url != expected:
            raise ValueError('Unexpected release asset URL')
        urls.append(url)
    return {'tag': tag, 'name': name, 'url': urls[0], 'checksum_url': urls[1]}


def check_updates(current_version):
    with open_url(API_URL) as response:
        data = response.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise ValueError('Release response too large')
    return find_update(json.loads(data), current_version)


def download_update(update, directory):
    """Download to a temporary file, verify SHA-256, then publish atomically."""
    tag = update.get('tag')
    parse_version(tag)
    name = f'GestureMouse-Setup-{tag}.exe'
    base = f'https://github.com/{REPOSITORY}/releases/download/{quote(tag, safe="")}/'
    if (update.get('name') != name or update.get('url') != base + name or
            update.get('checksum_url') != base + name + '.sha256'):
        raise ValueError('Invalid release asset')
    with open_url(update['checksum_url']) as response:
        raw = response.read(1025)
    if len(raw) > 1024:
        raise ValueError('Checksum too large')
    checksum = raw.decode('ascii').split()
    if not checksum or not re.fullmatch(r'[0-9a-fA-F]{64}', checksum[0]):
        raise ValueError('Invalid SHA-256 checksum')
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / update['name']
    if Path(update['name']).name != update['name']:
        raise ValueError('Invalid installer name')
    temporary = None
    try:
        digest = hashlib.sha256()
        size = 0
        with open_url(update['url']) as response, tempfile.NamedTemporaryFile(dir=directory, suffix='.part', delete=False) as f:
            temporary = f.name
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_INSTALLER:
                    raise ValueError('Installer too large')
                digest.update(chunk)
                f.write(chunk)
        if not size or digest.hexdigest().lower() != checksum[0].lower():
            raise ValueError('SHA-256 mismatch')
        os.replace(temporary, target)
        return target
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)
