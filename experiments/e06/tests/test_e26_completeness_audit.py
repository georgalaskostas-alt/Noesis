import unittest
from run_e26_completeness_audit import exact_layers, support, run

class E26Tests(unittest.TestCase):
    def test_atoms_and_support(self):
        layers=exact_layers(2)
        self.assertEqual(len(layers[1]),6)
        self.assertEqual(layers[2],{65535-t for t in layers[1]})
        self.assertEqual(support(0),0)
        self.assertEqual(support(0xAAAA),1)
        self.assertEqual(support(0x6996),4)
    def test_small_audit(self):
        r=run(7)
        self.assertTrue(r["pass_audit"])
        self.assertEqual(r["minimality_mismatches"],[])
        self.assertEqual(sum(r["covered_by_support"].values())+sum(r["uncovered_by_support"].values()),65536)
    def test_bounds(self):
        for c in (0,12):
            with self.assertRaises(ValueError):
                exact_layers(c)
