import json
from pathlib import Path
import unittest

from .run import analyze, replay


class DeclaredLifecycles(unittest.TestCase):
    def fixture(self):
        return json.loads(Path("evidence/ipc-stale-unblock.json").read_text())

    def test_stale_race_uses_reused_receive_id(self):
        model = self.fixture()
        result = analyze(model)
        self.assertEqual(result["status"], "NO_STRATEGY")
        self.assertTrue(result["checked"])
        self.assertTrue(result["replayed"])
        self.assertEqual(result["witness"]["failure"][-1], "stale unblock")
        witness = result["witness"]
        witness["events"][3] = "receive request B (rcvid 43)"
        self.assertFalse(replay(model, witness))
        model["links"][-1]["ipc"]["pulseRevalidate"] = True
        self.assertEqual(analyze(model)["status"], "PASS")

    def test_disconnect_record_loss_and_idempotence(self):
        model = self.fixture()
        link = model["links"][-1]
        link["observe"] = False
        link["ipc"].update(pulseRevalidate=True, disconnect="forget")
        rejected = analyze(model)
        self.assertEqual(rejected["status"], "NO_STRATEGY")
        self.assertTrue(rejected["replayed"])
        link["operation"] = "write"
        for contract in link["accepts"].values():
            contract["effect"] = "replace"
        accepted = analyze(model)
        self.assertEqual(accepted["status"], "PASS")
        self.assertTrue(accepted["checked"])
        link["accepts"][model["goal"][link["server"]]]["effect"] = "actuate"
        incompatible = analyze(model)
        self.assertEqual(incompatible["status"], "NO_STRATEGY")
        self.assertEqual(incompatible["witness"]["failure"][-1], "effect contract")
