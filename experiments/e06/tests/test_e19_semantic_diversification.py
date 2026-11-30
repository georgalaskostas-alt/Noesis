import unittest
from run_e19_semantic_diversification import generate_frontier

class E19Tests(unittest.TestCase):
    def test_accounting(self):
        for policy in ("random_parent","diverse_parent"):
            f,t=generate_frontier(policy,42,300,100)
            self.assertLessEqual(t["work"],300)
            self.assertLessEqual(t["attempts"],100)
            self.assertEqual(t["unique"],len(f))
            self.assertEqual(t["duplicates"]+len(f),t["attempts"])
    def test_determinism(self):
        for policy in ("random_parent","diverse_parent"):
            self.assertEqual(generate_frontier(policy,42,300,100),
                             generate_frontier(policy,42,300,100))
    def test_small_budget(self):
        f,t=generate_frontier("diverse_parent",42,1,1)
        self.assertEqual(len(f),1)
        self.assertEqual(t["work"],1)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            generate_frontier("oracle",42)
    def test_distance_accounting(self):
        _,a=generate_frontier("random_parent",42,300,100)
        _,b=generate_frontier("diverse_parent",42,300,100)
        self.assertEqual(a["distance_evaluations"],0)
        self.assertGreater(b["distance_evaluations"],0)
