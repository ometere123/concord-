"""Regression checks for common CLI and browser entry points."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

from .run import analyze, parse_json


class Entrypoints(unittest.TestCase):
    def test_rejects_duplicate_and_nonstandard_json(self):
        for raw in (
            '{"x":1,"x":2}',
            '{"x":NaN}',
            '{"x":Infinity}',
            b"\xff",
            "[" + " " * 65536 + "]",
            '{"x":"\\ud800"}',
        ):
            with self.subTest(raw=str(raw)[:30]), self.assertRaises(ValueError):
                parse_json(raw)

    def test_fail_closed(self):
        model = json.loads(Path("evolution/sample.json").read_text())
        with patch("evolution.run.check", return_value=False):
            self.assertEqual(analyze(model)["status"], "UNKNOWN")
        with patch("evolution.run.replay", return_value=False):
            self.assertEqual(analyze(model)["status"], "UNKNOWN")
