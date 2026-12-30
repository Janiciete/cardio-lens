"""Independent synthetic specifications for the CL-008B arithmetic path."""
from fractions import Fraction
import math
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cardiolens.clipping_verification import Moments, Population, midpoint, reconcile


class OracleTests(unittest.TestCase):
    def test_exact_edges(self):
        checked = 0
        for limit in (5, 10, 20):
            for bits in (8, 12, 16):
                levels = 2**bits
                edges = np.linspace(-limit, limit, levels + 1)
                x = np.stack([np.nextafter(edges, -np.inf), edges,
                              np.nextafter(edges, np.inf)]).ravel()

                def exact(v):
                    a, b = v.as_integer_ratio()
                    index = ((a + limit * b) * levels) // (2 * limit * b)
                    code = min(levels - 1, max(0, index))
                    return float(Fraction(limit * (2 * code + 1 - levels), levels))

                expected = np.fromiter(map(exact, x), dtype=float)
                np.testing.assert_array_equal(midpoint(x, limit, bits), expected)
                checked += x.size
        self.assertEqual(checked, 629019)

    def test_signed_underflow(self):
        x = np.array([-1e-320, -0., 0., 1e-320, -20., 20., -21., 21.])
        np.testing.assert_array_equal(midpoint(x, 20, 8),
                                      np.array([-1, 1, 1, 1, -255, 255, -255, 255]) * 20/256)

    def test_invalid_oracle(self):
        for x, limit, bits in ((np.array([np.inf]), 5, 8), (np.array([0]), 5, 8),
                               (np.zeros(1), 4, 8), (np.zeros(1), 5, 9)):
            with self.assertRaisesRegex(ValueError, "oracle_input"):
                midpoint(x, limit, bits)

    def test_unequal_batches(self):
        agg = Moments()
        self.assertEqual(agg.metrics(), dict(samples=0, bias_mv=None, mae_mv=None,
                                             rmse_mv=None, max_abs_mv=None))
        agg.observe(np.array([-6.]))
        agg.observe(np.array([0., 1., 3.]))
        self.assertEqual(agg.metrics(), dict(samples=4, bias_mv=-0.5, mae_mv=2.5,
                                             rmse_mv=math.sqrt(46/4), max_abs_mv=6.0))

    def test_asymmetry(self):
        p = Population(("I", "II", "V2"), 100, "narrow", 5.)
        x = np.zeros((1000, 3))
        x[:2] = [[-7, 6, -5], [-11, 5, 0]]
        p.observe(x)
        p.observe(np.zeros_like(x))
        report = p.report()
        for k, v in dict(samples=6000, low=2, high=1, at_low=1, at_high=1, clipped=3,
                         affected=1, max_record_fraction=3/3000, max_below_mv=6,
                         max_above_mv=1, affected_fraction=0.5).items():
            self.assertEqual(report[k], v, k)
        self.assertEqual(report["leads"]["I"]["clipped_fraction"], 2/2000)
        self.assertEqual(report["leads"]["V2"]["at_low"], 1)
        self.assertEqual(report["overrange"], dict(samples=6000, bias_mv=7/6000, mae_mv=9/6000,
                                                  rmse_mv=math.sqrt(41/6000), max_abs_mv=6.))
        for group in report["errors"].values():
            self.assertEqual(group["in_range"]["samples"], 5997)

    def test_empty_in_range(self):
        p = Population(("II",), 100, "narrow", 5.)
        p.observe(np.full((1000, 1), 8.))
        row = p.report()["errors"]["L01-F100-B08"]
        self.assertEqual(row["in_range"]["samples"], 0)
        self.assertIsNone(row["in_range"]["rmse_mv"])
        self.assertEqual(row["granular"]["max_abs_mv"], 5/256)
        self.assertEqual(row["total"]["bias_mv"], -3-5/256)

    def test_exact_counts(self):
        with self.assertRaisesRegex(ValueError, "exact_disagreement"):
            reconcile({"k": [10**13 + 1]}, {"k": [10**13]})

    def test_strict_numeric(self):
        reconcile(1e-13, 0.)
        with self.assertRaisesRegex(ValueError, "numeric_disagreement"):
            reconcile(1.1e-12, 0.)

    def test_schema_and_finiteness(self):
        for a, b in ((None, 0), (True, 1), (1., 1), (float("inf"), float("inf")),
                     (float("nan"), 0.), ({"v": 1}, {}), ([1, 2], [1])):
            with self.assertRaises(ValueError):
                reconcile(a, b)
