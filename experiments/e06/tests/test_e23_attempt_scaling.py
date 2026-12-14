import unittest
from run_e23_attempt_scaling import run

class E23Tests(unittest.TestCase):
    def test_invalid(self):
        for caps in ((),(4,2),(2,2),(0,)):
            with self.assertRaises(ValueError):
                run(caps=caps)
    def test_nested_and_accounting(self):
        r=run(seeds=(24000,),n_target=3,caps=(2000,4000,8000),repeats=1)
        prev=0
        for cap,t in r["telemetry"].items():
            self.assertLessEqual(t["attempts"],int(cap))
            self.assertLessEqual(t["work"],8000)
            self.assertGreaterEqual(t["unique"],prev)
            self.assertEqual(t["constructed"],t["unique"])
            self.assertTrue(all(t["complete_layers_verified"].values()))
            prev=t["unique"]
        for cells in r["summary"].values():
            for t in cells.values():
                self.assertEqual(t["lost"],0)
                self.assertGreaterEqual(t["recall"],cells["2000"]["recall"])
