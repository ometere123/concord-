"""Regression tests for proof, rollback and resource boundaries."""

import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from .graph import solve
from .graphcheck import check, replay


class ReleaseGraph(unittest.TestCase):
    def fixture(self, name):
        return json.loads(Path(f"evidence/graph/{name}.json").read_text())

    def test_checked_mixed_failure_and_alternate(self):
        model = self.fixture("drained-key-change")
        result = solve(model)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(check(model, result["certificate"]))
        self.assertTrue(replay(model, result["witness"]))
        corrupted = copy.deepcopy(result["witness"])
        corrupted["effects"][-1] = 1
        self.assertFalse(replay(model, corrupted))
        proof = copy.deepcopy(result["certificate"])
        proof["nodes"][proof["root"]]["choices"][0]["next"] = proof["root"]
        self.assertFalse(check(model, proof))

    def test_blocked_by_architecture(self):
        model = self.fixture("drained-key-change")
        model["links"][0]["allowedPairs"] = []
        result = solve(model)
        self.assertEqual(result["status"], "NO_STRATEGY")
        self.assertEqual(result["witness"]["failure"][2], "architectural permission")
        self.assertTrue(check(model, result["loss"]))
        self.assertTrue(replay(model, result["witness"]))

    def test_loss_requires_coverage(self):
        model = self.fixture("record-loss")
        result = solve(model)
        self.assertTrue(check(model, result["loss"]))
        proof = copy.deepcopy(result["loss"])
        proof["nodes"][proof["root"]]["choices"].pop()
        self.assertFalse(check(model, proof))

    def test_budget_and_unknown_operation(self):
        model = self.fixture("drained-key-change")
        with patch("evolution.graph.MAX_NODES", 1):
            self.assertEqual(solve(model)["status"], "UNKNOWN")
        model["links"][0]["operation"] = "unmodeled"
        self.assertEqual(solve(model)["status"], "UNKNOWN")

    def test_rollback_from_intermediate_assignment(self):
        model = self.fixture("rollback")
        model["initial"]["actuator"] = model["goal"]["actuator"]
        result = solve(model)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(check(model, result["certificate"]))
        self.assertNotEqual(
            result["certificate"]["digest"], solve(self.fixture("rollback"))["digest"]
        )
