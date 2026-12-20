import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from python.train import train, load_model


class LearningTest(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(StringIO()):
            path = Path(directory) / "model.json"
            train(5, 10, path=path)
            model, games = load_model(path)
            self.assertEqual(games, 5)
            self.assertTrue(any(model.weights))
            train(2, 10, path=path)
            resumed, games = load_model(path)
            self.assertEqual(games, 7)
            other = path.with_name("continuous.json")
            train(7, 10, path=other)
            continuous, _ = load_model(other)
            self.assertEqual(list(resumed.weights), list(continuous.weights))
