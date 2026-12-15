import unittest
from run_e28_compositional import factor,shannon,reuse,validate,run,evaluate
from run_e27_complexity_frontier import anf
from noesis_synth import enumerate_programs,var,binary

class E28Tests(unittest.TestCase):
    def test_xor_not_parsed_as_variable(self):
        p=binary("xor",var(0),var(1))
        self.assertEqual([evaluate(p,x) for x in range(4)],[0,1,1,0])
        self.assertTrue(validate(p,p.table))
    def test_witnesses(self):
        for t in (0,65535,0xAAAA,0x6996,0x8000,0x1234,0xBEEF):
            self.assertTrue(validate(factor(tuple(anf(t))),t))
            self.assertTrue(validate(shannon(t),t))
    def test_reuse(self):
        lib=enumerate_programs(7)
        self.assertTrue(validate(reuse(0x6996,lib),0x6996))
    def test_benchmark(self):
        r=run(n_per_degree=3)
        self.assertEqual(len(r["rows"]),9)
        self.assertEqual(len({x["table"] for x in r["rows"]}),9)
        for name in ("factor","shannon"):
            self.assertEqual(r["summary"][name]["hits"],9)
        for row in r["rows"]:
            for name in ("factor","shannon","reuse"):
                c=row[name]["cost"]
                self.assertTrue(c is None or c>11)
