"""Regression for the pinned playback contract projection."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

from .playback import frame, REVISIONS
from .run import analyze


class PlaybackPair(unittest.TestCase):
    def test_projected_pair(self):
        model = json.loads(Path("evidence/qnx-playback-pair.json").read_text())
        report = analyze(model)
        self.assertEqual(report["status"], "PASS")
        self.assertTrue(report["checked"])
        root = report["certificate"]["nodes"]["0"]
        self.assertEqual(len(root["choices"]), 1)
        self.assertEqual(
            root["choices"][0]["target"],
            {"Playback tool": "old", "Playback connector": "new"},
        )
        self.assertEqual(report["witness"]["failure"][-1], "contract")
        self.assertTrue(report["replayed"])

    @patch("evolution.playback.git_blob", return_value=b"unreviewed bytes")
    def test_refuse_unknown_artifacts(self, blob):
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            frame("/unused", next(iter(REVISIONS)))
