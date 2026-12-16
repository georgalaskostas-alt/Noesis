import unittest

from run_e31_routing_audit import audit, timing
from noesis_synth import enumerate_programs


class E31Tests(unittest.TestCase):

    def test_audit(self):
        r = audit(
            enumerate_programs(7),
            [0, 1, 0x6996, 0x1234, 65535]
        )

        self.assertEqual(r["n"], 5)

        self.assertEqual(
            r["equal"] + len(r["counterexamples"]),
            5
        )

        self.assertTrue(all(
            x["regret"] > 0
            for x in r["counterexamples"]
        ))

    def test_timing(self):
        r = timing(
            enumerate_programs(7),
            [0, 0x1234],
            2
        )

        self.assertEqual(len(r["rows"]), 4)

        self.assertEqual(
            r["rows"][0]["order"],
            ("full", "reuse_first")
        )

        self.assertEqual(
            r["rows"][1]["order"],
            ("reuse_first", "full")
        )

    def test_invalid_repeats(self):
        with self.assertRaises(ValueError):
            timing({}, [0], 3)
