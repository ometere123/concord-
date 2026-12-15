"""Check loss certificate closure, mutations and decoding compatibility."""

from copy import deepcopy
import unittest

from .core import canonical
from .graph import solve
from .graph_bench import model_at
from .graphcheck import check
from .graphcodec import compact_loss


class CompactLossTest(unittest.TestCase):
    def setUp(self):
        self.model = model_at("record-loss")
        self.legacy = solve(self.model)["loss"]
        self.proof = compact_loss(self.model, self.legacy)

    def test_legacy_and_compact(self):
        self.assertEqual(self.legacy["schema"], "graph-loss/1")
        self.assertTrue(check(self.model, self.legacy))
        self.assertTrue(check(self.model, self.proof))
        self.assertLess(len(canonical(self.proof)), len(canonical(self.legacy)))

    def test_corrupt_state_table(self):
        missing = self.proof["states"][1:]
        duplicate = sorted(self.proof["states"] + [self.proof["states"][0]])
        extra = sorted(self.proof["states"] + [[0, 0, 0, 0]])
        reversed_rows = list(reversed(self.proof["states"]))
        negative = [[-1, 0, 0, 0]]
        bool_index = [[0, 0, False, 0]]
        excessive_width = [[0, 0, 0, 0, 0]]
        for rows in (
            missing,
            duplicate,
            extra,
            reversed_rows,
            negative,
            bool_index,
            excessive_width,
        ):
            with self.subTest(rows=rows):
                self.assertFalse(check(self.model, dict(self.proof, states=rows)))

    def test_rebinding_a_losing_frontier_to_a_winner(self):
        winner = model_at("observed-recovery")
        unrelated = solve(winner)["digest"]
        self.assertFalse(check(winner, dict(self.proof, digest=unrelated)))

    def test_independent_initial_obstruction(self):
        blocked = deepcopy(self.model)
        blocked["links"][0]["accepts"]["1"]["wire"] = "u16le"
        proof = compact_loss(blocked, solve(blocked)["loss"])
        self.assertEqual(proof["states"], [])
        self.assertTrue(check(blocked, proof))
        self.assertFalse(check(blocked, dict(proof, initialBlocked=None)))
