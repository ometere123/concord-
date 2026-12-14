import unittest
from oracle import retry_effect, safe_pair, safe_upgrade_orders, safe_unknown_outcome_strategy

class ReferenceCases(unittest.TestCase):
    def test_homogeneous(self):
        self.assertTrue(safe_pair(1,1))
        self.assertTrue(safe_pair(2,2))
    def test_mixed_duplicate(self):
        self.assertEqual(retry_effect(1,2,True,True), 2)
        self.assertFalse(safe_pair(1,2))
    def test_other_mixed(self):
        self.assertTrue(safe_pair(2,1))
    def test_order(self):
        self.assertEqual(safe_upgrade_orders(), ["client-first"])
    def test_observation_policy(self):
        self.assertTrue(safe_unknown_outcome_strategy({False:"retry", True:"skip"}))
    def test_blind_retry(self):
        self.assertFalse(safe_unknown_outcome_strategy({False:"retry", True:"retry"}))
    def test_blind_skip(self):
        self.assertFalse(safe_unknown_outcome_strategy({False:"skip", True:"skip"}))
    def test_incomplete_policy(self):
        self.assertFalse(safe_unknown_outcome_strategy({False:"retry"}))

if __name__ == '__main__': unittest.main()
