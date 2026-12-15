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

    def test_required_playback_source_rejects_tampered_constraint(self):
        import io
        from contextlib import redirect_stdout
        from tempfile import TemporaryDirectory

        from .run import main

        original = json.loads(Path("evidence/qnx-playback-pair.json").read_text())
        changed = json.loads(json.dumps(original))
        changed["links"][0]["offers"]["old"]["max"] -= 1
        with TemporaryDirectory() as directory:
            model_path = Path(directory) / "tampered.json"
            model_path.write_text(json.dumps(changed))
            argv = [
                "concord",
                str(model_path),
                "--require-source",
                directory,
            ]
            with (
                patch("sys.argv", argv),
                patch("evolution.playback.model", return_value=original),
                redirect_stdout(io.StringIO()) as output,
            ):
                self.assertEqual(main(), 2)
            self.assertEqual(json.loads(output.getvalue())["status"], "UNKNOWN")
