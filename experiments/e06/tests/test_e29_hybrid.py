import unittest
from run_e29_hybrid import select,run,sample,balanced_quotas
from noesis_synth import enumerate_programs
from run_e28_compositional import validate

class E29Tests(unittest.TestCase):
    def test_select(self):
        for t in (0x6996,0x1234,0xBEEF):
            ps,w,_,_=select(t,enumerate_programs(7))
            self.assertTrue(validate(ps[w],t))
            self.assertEqual(ps[w].cost,min(p.cost for p in ps.values() if p is not None))
    def test_exclusion(self):
        self.assertEqual(set(sample({2:[1,2,3]},1,2,{1})),{(2,2),(2,3)})
    def test_balanced_quotas_exhausted_degree(self):
        strata={2:list(range(360)),3:list(range(500,1500)),4:list(range(2000,3000))}
        excluded=set(range(120))
        quotas,available=balanced_quotas(strata,excluded,3,120)
        self.assertEqual(available,{2:240,3:1000,4:1000})
        self.assertEqual(quotas,{2:80,3:120,4:120})
        picked=set(excluded)
        for seed in range(3):
            selected=sample(strata,seed,quotas,picked)
            self.assertEqual(len(selected),320)
            self.assertFalse(any(t in picked for _,t in selected))
            picked.update(t for _,t in selected)
        self.assertEqual(len(picked)-len(excluded),960)

    def test_oversampling_is_explicit_error(self):
        with self.assertRaisesRegex(ValueError,"insufficient targets"):
            sample({2:[1,2]},1,3,set())

    def test_benchmark(self):
        r=run(seeds=(29000,29001),n_per_degree=2)
        self.assertEqual(len(r["rows"]),12)
        self.assertEqual(len({x["table"] for x in r["rows"]}),12)
        self.assertEqual(r["summary"]["hybrid"]["hits"],12)
        for row in r["rows"]:
            self.assertEqual(row["hybrid"],min(c for c in row["costs"].values() if c is not None))
    def test_invalid(self):
        with self.assertRaises(ValueError): run(seeds=(1,1))
