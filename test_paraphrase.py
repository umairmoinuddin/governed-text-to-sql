import json
import unittest
from pathlib import Path

from paraphrase import rows


class Paraphrases(unittest.TestCase):
    def test_splits(self):
        test = {q for s, q, _ in rows() if s == "test"}
        self.assertEqual(len(test), 240)
        self.assertFalse(test & {q for s, q, _ in rows() if s != "test"})
        runs = json.loads(Path("paraphrase.json").read_text())
        self.assertEqual([r["seed"] for r in runs], [11, 29, 47])
        for r in runs:
            self.assertEqual(r["n"], len(test))
            self.assertEqual(r["steering"]["pairs"], 24)
            self.assertEqual(r["denials"], 48)
