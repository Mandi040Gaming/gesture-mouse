"""Local, validated configuration and gesture profiles; no network access."""
import copy
import json
import math
import os
from pathlib import Path
import tempfile

CONFIG_PATH = Path.home() / '.gesture_mouse' / 'settings.json'
GESTURES = ('ZEIGE', 'ZWEI', 'OK', 'SHAKA', 'FAUST', 'OFFEN', 'DREI', 'VIER',
            'MITTEL', 'SUCHE', 'KOPIEREN', 'EINFUEGEN', 'UNDO', 'SPEICHERN')
ACTIONS = ('KEINE',) + GESTURES
DEFAULT_PROFILE = {
    'language': 'de', 'camera': None, 'sensitivity': 0.39, 'dead_zone': 0.015,
    'screenshot_hold': 3.0, 'screenshot_dir': '', 'start_paused': False,
    'pointer_only': False, 'training': False, 'sound': False, 'visual_feedback': True,
    'bounds': None, 'hand': 'any', 'reverse_scroll': False, 'auto_update': True, 'mapping': {gesture: gesture for gesture in GESTURES},
}


def default_store():
    return {'active': 'Standard', 'profiles': {'Standard': copy.deepcopy(DEFAULT_PROFILE)}}


def validate_profile(profile):
    if not isinstance(profile, dict):
        raise ValueError('Profil muss ein Objekt sein / profile must be an object')
    result = copy.deepcopy(DEFAULT_PROFILE)
    unknown = set(profile) - set(result)
    if unknown:
        raise ValueError(f'Unbekannte Einstellungen / unknown settings: {sorted(unknown)}')
    result.update(profile)
    if result['language'] not in ('de', 'en'):
        raise ValueError('language: de/en')
    if result['hand'] not in ('any', 'left', 'right'):
        raise ValueError('hand: any/left/right')
    camera = result['camera']
    if camera is not None and (type(camera) is not int or camera < 0):
        raise ValueError('camera: null or non-negative integer')
    for key, low, high in [('sensitivity', 0.001, 1), ('dead_zone', 0, .25), ('screenshot_hold', .1, 120)]:
        value = result[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
            raise ValueError(f'{key}: {low}..{high}')
    for key in ('start_paused', 'pointer_only', 'training', 'sound', 'visual_feedback', 'reverse_scroll', 'auto_update'):
        if type(result[key]) is not bool:
            raise ValueError(f'{key}: true/false')
    if not isinstance(result['screenshot_dir'], str):
        raise ValueError('screenshot_dir: string')
    bounds = result['bounds']
    if bounds is not None:
        if (not isinstance(bounds, (list, tuple)) or len(bounds) != 4 or
            any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not 0 <= v <= 1 for v in bounds) or
            bounds[1] - bounds[0] < .1 or bounds[3] - bounds[2] < .1):
            raise ValueError('bounds: [xmin, xmax, ymin, ymax] with span >= 0.1')
        result['bounds'] = list(bounds)
    mapping = result['mapping']
    if not isinstance(mapping, dict) or set(mapping) - set(GESTURES) or any(v not in ACTIONS for v in mapping.values()):
        raise ValueError('mapping: invalid gesture/action')
    result['mapping'] = {**DEFAULT_PROFILE['mapping'], **mapping}
    return result


def load_store(path=CONFIG_PATH):
    path = Path(path)
    if not path.exists():
        return default_store()
    with path.open(encoding='utf-8') as f:
        store = json.load(f)
    if not isinstance(store, dict) or not isinstance(store.get('profiles'), dict) or not store['profiles']:
        raise ValueError('Ungültige Profil-Datei / invalid profiles')
    profiles = {}
    for name, profile in store['profiles'].items():
        if not isinstance(name, str) or not name.strip() or len(name) > 80:
            raise ValueError('Ungültiger Profilname / invalid profile name')
        profiles[name] = validate_profile(profile)
    if store.get('active') not in profiles:
        raise ValueError('Aktives Profil fehlt / active profile missing')
    return {'active': store['active'], 'profiles': profiles}


def save_store(store, path=CONFIG_PATH):
    path = Path(path)
    # Validate the complete document before overwriting the existing one.
    if not isinstance(store.get('profiles'), dict) or store.get('active') not in store['profiles']:
        raise ValueError('Invalid profiles')
    profiles = {}
    for name, profile in store['profiles'].items():
        if not isinstance(name, str) or not name.strip() or len(name) > 80:
            raise ValueError('Invalid profile name')
        profiles[name] = validate_profile(profile)
    data = {'active': store['active'], 'profiles': profiles}
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
            temp_path = f.name
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write('\n')
        os.replace(temp_path, path)
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
