import unittest
from noesis_synth import var,const,binary,enumerate_programs
from run_e21_target_audit import features,cluster_interval,summarize,run

class E21Tests(unittest.TestCase):
    def test_features(self):
        oracle=enumerate_programs(3)
        p=binary("xor",var(0),var(1))
        self.assertEqual(features(p,oracle),{"source_cost":3,"support":2,"ones":8,"min_cost_le7":3})
        self.assertEqual(features(const(0),oracle)["support"],0)
    def test_censored(self):
        self.assertIsNone(features(var(0),{})["min_cost_le7"])
    def test_bootstrap(self):
        rows=[{"seed":i,"hits":{"plain":False,"portfolio_random":True}} for i in range(3)]
        self.assertEqual(cluster_interval(rows,"portfolio_random",100),[1,1])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            run(seeds=(1,1))
    def test_smoke(self):
        r=run(seeds=(22000,),n_target=3,budget=300,attempt_cap=100)
        self.assertEqual(len(r["rows"]),6)
        self.assertEqual(r["summary"]["shifted"]["overall"]["plain"]["n"],3)
