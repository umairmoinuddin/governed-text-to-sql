import json
import unittest
from pathlib import Path


class OpenWeights(unittest.TestCase):
    def test_recorded(self):
        s = json.loads(Path("open_weights/study.json").read_text())
        self.assertEqual(len(set(s["prompts"])), 48)
        self.assertEqual(len(s["margins"]), 48)
        self.assertEqual([r["seed"] for r in s["trials"]], [11, 29, 47])
        for r in s["trials"]:
            self.assertEqual(len(r["random"]), 20)
            self.assertLess(r["held_fve"], 0)
            self.assertEqual(r["strength"]["0"]["correct"], 32)
            self.assertEqual(r["strength"]["1"]["denied_no_to_yes"], 2)
            self.assertEqual(r["strength"]["1"]["control_flips"], 0)
