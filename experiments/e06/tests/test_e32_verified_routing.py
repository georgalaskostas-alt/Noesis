import unittest
from unittest.mock import patch

from run_e28_compositional import anf, enumerate_programs, factor, reuse, shannon, validate
from run_e30_adaptive import solve
import run_e32_verified_routing as e32


class VerifiedRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.library = enumerate_programs(7)

    def test_bit_parallel_anf(self):
        for t in range(65536):
            self.assertEqual(e32.anf_mask(t), sum(1 << m for m in anf(t)))

    def test_scalar_costs(self):
        for t in (0, 65535, 0xAAAA, 0xCCCC, 0x5555, 0xBEEF, 0x1234,
                  554, 1100, 4208, 5888, 6143, 8063, 14207, 22399):
            self.assertEqual(e32.factor_cost(e32.anf_mask(t)), factor(tuple(anf(t))).cost)
            self.assertEqual(e32.shannon_cost(t), shannon(t).cost)

    def test_reuse_pair_matches_original(self):
        for t in (0, 8, 554, 1100, 65535, 0x1234, 0xBEEF):
            cost, pair = e32.reuse_pair(t, self.library)
            witness = reuse(t, self.library)
            self.assertEqual(cost, witness.cost if witness else None)
            if witness is not None:
                self.assertEqual(pair, witness.args)
            else:
                self.assertIsNone(pair)

    def test_known_e31_regrets_repaired(self):
        targets = (0, 8, 11, 13, 32, 35, 47, 49, 59, 64,
                   554, 1100, 4208, 5888, 6143, 8063, 14207, 22399)
        for t in targets:
            actual, _, _ = e32.verified_solve(t, self.library)
            full, _ = solve(t, self.library, "full")
            old, _ = solve(t, self.library, "reuse_first")
            self.assertEqual(actual, full)
            self.assertTrue(validate(actual, t))
            self.assertGreater(old.cost, actual.cost)

    def test_no_reuse_hit(self):
        p, winner, costs = e32.verified_solve(0xBEEF, {})
        self.assertIsNone(costs["reuse"])
        self.assertIn(winner, ("factor", "shannon"))
        self.assertEqual(p, solve(0xBEEF, {}, "full")[0])

    def test_only_chosen_constructor_called(self):
        # Find examples of each winning method with a real library.
        found = {}
        for t in range(65536):
            _, winner, _ = e32.verified_solve(t, self.library)
            found.setdefault(winner, t)
            if len(found) == 3:
                break
        self.assertEqual(set(found), set(e32.METHODS))
        for winner, t in found.items():
            with patch.object(e32, "binary", wraps=e32.binary) as rb, \
                 patch.object(e32, "factor", wraps=e32.factor) as f, \
                 patch.object(e32, "shannon", wraps=e32.shannon) as s:
                e32.verified_solve(t, self.library)
                self.assertEqual([rb.call_count, f.call_count, s.call_count],
                                 [int(winner == m) for m in e32.METHODS])

    def test_wrong_cost_fails_closed(self):
        with patch.object(e32, "factor_cost", return_value=0):
            with self.assertRaises(AssertionError):
                e32.verified_solve(0, self.library)

    def test_invalid_table_denied(self):
        for t in (True, -1, 65536, 1.0, "0"):
            with self.assertRaises(ValueError):
                e32.verified_solve(t, self.library)

    def test_clear_caches(self):
        e32.verified_solve(0xBEEF, self.library)
        e32.clear_caches()
        for fn in (e32.factor, e32.shannon, e32.factor_cost, e32.shannon_cost):
            self.assertEqual(fn.cache_info().currsize, 0)

    def test_small_audit(self):
        result = e32.audit(self.library, [0, 8, 554, 0xBEEF])
        self.assertEqual(result["equal_full"], 4)
        self.assertEqual(result["certificate_mismatches"], 0)
        self.assertEqual(result["max_regret"], 0)
        self.assertGreaterEqual(result["legacy_worse"], 3)

    def test_balanced_timing(self):
        result = e32.timing(self.library, [0, 554, 0xBEEF], repeats=6)
        for mode in ("warm", "cold"):
            rows = [r for r in result["records"] if r["mode"] == mode]
            self.assertEqual(len({tuple(r["order"]) for r in rows}), 6)
            self.assertGreater(result["summary"][mode]["full_speedup"]["median"], 0)

    def test_unbalanced_timing_denied(self):
        with self.assertRaises(ValueError):
            e32.timing(self.library, [0], repeats=8)

    def test_full_control_matches(self):
        for t in (0, 8, 554, 0x1234, 0xBEEF, 65535):
            self.assertEqual(e32.full_select_only(t, self.library),
                             solve(t, self.library, "full")[0])


if __name__ == "__main__":
    unittest.main()
