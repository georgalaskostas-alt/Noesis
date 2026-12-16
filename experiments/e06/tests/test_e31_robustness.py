import unittest
from run_e31_robustness import audit,holdout,timing
from run_e28_compositional import exact_layers,enumerate_programs

class E31Tests(unittest.TestCase):
    def test_holdout(self):
        covered=set().union(*exact_layers(11).values())
        rows=holdout(covered,2)
        self.assertEqual(len(rows),4)
        self.assertEqual(len({t for _,t in rows}),4)
        self.assertTrue(all(t not in covered for _,t in rows))
    def test_audit_small(self):
        lib=enumerate_programs(3)
        r=audit(lib,set().union(*exact_layers(3).values()))
        self.assertGreater(r["hits"],0)
        self.assertEqual(sum(r["by_degree"].values()),r["hits"])
    def test_timing(self):
        r=timing([(3,0x1234),(4,0xBEEF)],enumerate_programs(7),2)
        self.assertEqual(len(r["records"]),4)
        self.assertEqual(r["records"][0]["order"],list(reversed(r["records"][1]["order"])))
        self.assertGreaterEqual(r["max_regret"],0)
