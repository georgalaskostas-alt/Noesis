import unittest
from run_e25_depth_expansion import run
from run_e22_semantic_pruning import frontier

class E25Tests(unittest.TestCase):
    def test_invalid(self):
        for depths in ((),(4,2),(2,2),(0,)):
            with self.assertRaises(ValueError):
                run(depths=depths)
    def test_scaling(self):
        r=run(seeds=(26000,),n_target=3,depths=(9,10,11),repeats=1)
        prev=0
        for depth,t in r["telemetry"].items():
            self.assertLessEqual(t["work"],1000000)
            self.assertLessEqual(t["attempts"],t["work"])
            self.assertLessEqual(t["completed_cost"],int(depth))
            self.assertGreaterEqual(t["unique"],prev)
            self.assertEqual(t["constructed"],t["unique"])
            self.assertTrue(all(t["complete_layers_verified"].values()))
            prev=t["unique"]
        for cells in r["summary"].values():
            for t in cells.values():
                self.assertEqual(t["lost"],0)
    def test_baseline(self):
        a,_=frontier("precheck_discount",128000,128000,max_cost=9)
        b,_=frontier("precheck_discount",1000000,1000000,max_cost=9)
        self.assertEqual(a,b)
        self.assertEqual(len(b),4500)
