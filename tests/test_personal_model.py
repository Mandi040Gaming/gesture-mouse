from types import SimpleNamespace
import tempfile
import unittest
from pathlib import Path
from personal_model import features, suggest, save_samples, load_samples


class PersonalModelTests(unittest.TestCase):
    def test_feature_normalization_translation_and_scale(self):
        points = [SimpleNamespace(x=.1+i*.01, y=.2+i*.02) for i in range(21)]
        shifted = [SimpleNamespace(x=p.x*2+3, y=p.y*2-1) for p in points]
        for a, b in zip(features(points), features(shifted)):
            self.assertAlmostEqual(a, b)

    def test_needs_two_classes_and_rejects_ambiguous(self):
        samples = ([{'label':'ZEIGE','features':[0.0]*42}] * 3 +
                   [{'label':'ZWEI','features':[1.0]*42}] * 3)
        self.assertEqual(suggest(samples, [0.0]*42), 'ZEIGE')
        self.assertIsNone(suggest(samples[:3], [0.0]*42))
        self.assertIsNone(suggest(samples, [.5]*42))

    def test_samples_round_trip_and_invalid_data(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'model.json'
            samples = [{'label':'ZEIGE', 'features':[0.0]*42}]
            save_samples(path, samples)
            self.assertEqual(load_samples(path), samples)
            path.write_text('[{"label":"bad"}]')
            with self.assertRaises(ValueError): load_samples(path)

if __name__ == '__main__': unittest.main()
