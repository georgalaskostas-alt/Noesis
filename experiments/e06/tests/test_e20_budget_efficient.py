import unittest
from run_e20_budget_efficient import frontier,POLICIES

class E20Tests(unittest.TestCase):
    def test_accounting(self):
        for p in POLICIES:
            f,t=frontier(p,42,300,100)
            self.assertLessEqual(t["work"],300)
            self.assertLessEqual(t["attempts"],100)
            self.assertEqual(t["unique"],len(f))
            self.assertEqual(t["duplicates"]+len(f),t["attempts"])
    def test_reproducibility(self):
        for p in POLICIES:
            a,x=frontier(p,42,300,100)
            b,y=frontier(p,42,300,100)
            self.assertEqual(a,b)
            x.pop("seconds");y.pop("seconds")
            self.assertEqual(x,y)
    def test_small_budget(self):
        for p in POLICIES:
            f,t=frontier(p,42,1,1)
            self.assertEqual(len(f),1)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            frontier("oracle",42)
    def test_base_preserved(self):
        base,_=frontier("plain",42,240,100)
        for p in POLICIES[1:]:
            f,t=frontier(p,42,300,100)
            self.assertTrue(base<=f)
            self.assertLessEqual(t["base_work"],240)
