import unittest
from run_e30_adaptive import solve,run,POLICIES
from noesis_synth import enumerate_programs
from run_e28_compositional import validate

class E30Tests(unittest.TestCase):
    def test_routing(self):
        lib=enumerate_programs(7)
        for t in (0x6996,0x1234,0xBEEF):
            base,_=solve(t,lib,"full")
            for policy in POLICIES:
                p,calls=solve(t,lib,policy)
                self.assertTrue(validate(p,t))
                self.assertGreaterEqual(p.cost,base.cost)
                self.assertEqual(calls[0],"reuse")
                self.assertEqual(len(calls),len(set(calls)))
    def test_reuse_short_circuit(self):
        p,calls=solve(0x6996,enumerate_programs(7),"adaptive")
        self.assertEqual(calls,["reuse"])
    def test_benchmark(self):
        r=run(seeds=(30000,),n=2)
        self.assertEqual(len(r["rows"]),4)
        self.assertEqual(len({x["table"] for x in r["rows"]}),4)
        self.assertEqual(r["summary"]["full"]["mean_regret"],0)
    def test_invalid(self):
        with self.assertRaises(ValueError): solve(0,{},"bad")
