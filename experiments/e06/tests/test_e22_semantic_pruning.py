import unittest
from noesis_synth import enumerate_programs
from noesis_constructive_search import ConstructiveStream,collect
from run_e22_semantic_pruning import frontier,POLICIES

class E22Tests(unittest.TestCase):
    def test_legacy_equivalence(self):
        programs={}
        collect(ConstructiveStream((),(),"boolean",7),8000,2000,programs)
        self.assertEqual(set(programs),frontier("plain",max_cost=7)[0])
    def test_same_charge(self):
        a,x=frontier("plain")
        b,y=frontier("precheck_same_charge")
        self.assertEqual(a,b)
        self.assertEqual(x["work"],y["work"])
        self.assertLess(y["constructed"],x["constructed"])
    def test_accounting(self):
        for p in POLICIES:
            f,t=frontier(p)
            self.assertLessEqual(t["work"],8000)
            self.assertLessEqual(t["attempts"],2000)
            self.assertEqual(t["attempts"],len(f)+t["duplicates"])
    def test_complete(self):
        f,t=frontier("precheck_discount",1000000,1000000,5)
        self.assertEqual(f,set(enumerate_programs(5)))
        self.assertEqual(t["completed_cost"],5)
    def test_small(self):
        for p in POLICIES:
            self.assertEqual(len(frontier(p,1,1)[0]),1)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            frontier("invalid")
