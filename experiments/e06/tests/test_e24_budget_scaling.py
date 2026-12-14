import unittest
from run_e24_budget_scaling import run

class E24Tests(unittest.TestCase):
    def test_invalid(self):
        for budgets in ((),(4,2),(2,2),(0,)):
            with self.assertRaises(ValueError):
                run(budgets=budgets)
    def test_scaling(self):
        r=run(seeds=(25000,),n_target=3,budgets=(8000,16000,32000),repeats=1)
        prev=0
        for budget,t in r["telemetry"].items():
            self.assertLessEqual(t["work"],int(budget))
            self.assertLessEqual(t["attempts"],t["work"])
            self.assertGreaterEqual(t["unique"],prev)
            self.assertEqual(t["constructed"],t["unique"])
            self.assertTrue(all(t["complete_layers_verified"].values()))
            prev=t["unique"]
        for cells in r["summary"].values():
            for t in cells.values():
                self.assertEqual(t["lost"],0)
                self.assertGreaterEqual(t["recall"],cells["8000"]["recall"])
