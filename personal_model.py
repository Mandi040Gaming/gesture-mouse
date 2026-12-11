"""Experimental, local-only nearest-neighbour gesture suggestions.

This is diagnostic only; its output must never directly trigger OS input.
"""
import json
import math
import os
from pathlib import Path
import tempfile
from settings import GESTURES

MAX_SAMPLES = 2000


def features(landmarks):
    if len(landmarks) != 21:
        raise ValueError('Expected 21 landmarks')
    points = [(float(p.x), float(p.y)) for p in landmarks]
    if any(not math.isfinite(v) for point in points for v in point):
        raise ValueError('Invalid landmarks')
    x0, y0 = points[0]
    scale = math.dist(points[5], points[17])
    if scale < .02:
        raise ValueError('Hand too small')
    return [max(-10.0, min(10.0, (v - origin) / scale))
            for x, y in points for v, origin in ((x, x0), (y, y0))]


def validate(samples):
    if not isinstance(samples, list) or len(samples) > MAX_SAMPLES:
        raise ValueError('Invalid sample count')
    result = []
    for sample in samples:
        if not isinstance(sample, dict) or sample.get('label') not in GESTURES:
            raise ValueError('Invalid label')
        vector = sample.get('features')
        if not isinstance(vector, list) or len(vector) != 42 or any(
            isinstance(v, bool) or not isinstance(v, (float, int)) or not math.isfinite(v) or abs(v) > 10 for v in vector):
            raise ValueError('Invalid feature vector')
        result.append({'label': sample['label'], 'features': list(vector)})
    return result


def suggest(samples, vector):
    counts = {label: sum(s['label'] == label for s in samples) for label in GESTURES}
    eligible = {label for label, count in counts.items() if count >= 3}
    if len(eligible) < 2:
        return None
    best = {}
    for item in samples:
        label = item['label']
        if label in eligible:
            distance = math.sqrt(sum((a-b)**2 for a, b in zip(item['features'], vector)) / len(vector))
            best[label] = min(best.get(label, float('inf')), distance)
    ranked = sorted((distance, label) for label, distance in best.items())
    # Reject uncertain matches rather than guessing.
    if ranked[0][0] > .35 or ranked[1][0] - ranked[0][0] < .08:
        return None
    return ranked[0][1]


def load_samples(path):
    path = Path(path).expanduser()
    if not path.exists():
        return []
    with path.open(encoding='utf8') as f:
        return validate(json.load(f))


def save_samples(path, samples):
    samples = validate(samples)
    path = Path(path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf8', dir=path.parent, delete=False) as f:
            name = f.name
            json.dump(samples, f)
        os.replace(name, path)
    finally:
        if name and os.path.exists(name): os.unlink(name)
