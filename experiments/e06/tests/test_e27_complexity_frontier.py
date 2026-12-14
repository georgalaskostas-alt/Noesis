import unittest
from run_e27_complexity_frontier import anf, metrics, AFFINE, run

class E27Tests(unittest.TestCase):
    def test_known_functions(self):
        self.assertEqual(anf(0),[])
        self.assertEqual(anf(65535),[0])
        self.assertEqual(anf(0xAAAA),[1])
        self.assertEqual(metrics(0x8000),dict(degree=4,nonlinearity=1,weight=1,anf_terms=1))
        self.assertEqual(metrics(0x6996),dict(degree=1,nonlinearity=0,weight=8,anf_terms=4))
    def test_affine(self):
        self.assertEqual(len(set(AFFINE)),32)
        self.assertTrue(all(metrics(t)["nonlinearity"]==0 for t in AFFINE))
    def test_census(self):
        r=run()
        self.assertEqual(r["total"],64594)
        self.assertEqual(r["covered"],16539)
        for bins in r["summary"].values():
            self.assertEqual(sum(c["total"] for c in bins.values()),64594)
            self.assertEqual(sum(c["covered"] for c in bins.values()),16539)
            self.assertEqual(sum(c["uncovered"] for c in bins.values()),48055)
