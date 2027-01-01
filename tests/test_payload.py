"""CL-009A literal ten-second expectations, independent of the grid loader."""
from dataclasses import FrozenInstanceError
from fractions import Fraction
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cardiolens import benchmark_adc, payload
from cardiolens.acquisition import AcquisitionConfig

# Leads, Hz, scalars, bits/s and packed bytes for 8, 12, 16 logical bits.
EXPECTED = (
    (1, 100, 1000, (800, 1200, 1600), (1000, 1500, 2000)),
    (1, 250, 2500, (2000, 3000, 4000), (2500, 3750, 5000)),
    (1, 500, 5000, (4000, 6000, 8000), (5000, 7500, 10000)),
    (3, 100, 3000, (2400, 3600, 4800), (3000, 4500, 6000)),
    (3, 250, 7500, (6000, 9000, 12000), (7500, 11250, 15000)),
    (3, 500, 15000, (12000, 18000, 24000), (15000, 22500, 30000)),
    (12, 100, 12000, (9600, 14400, 19200), (12000, 18000, 24000)),
    (12, 250, 30000, (24000, 36000, 48000), (30000, 45000, 60000)),
    (12, 500, 60000, (48000, 72000, 96000), (60000, 90000, 120000)),
)


class PayloadTests(unittest.TestCase):
    def test_order_and_identity(self):
        ids = [f"L{c:02d}-F{hz}-B{bits:02d}" for c, hz, *_ in EXPECTED
               for bits in (8, 12, 16)]
        rows = payload.benchmark_payloads()
        self.assertEqual([row.config_id for row in rows], ids)
        self.assertEqual(len(set(ids)), 27)
        self.assertEqual(rows, payload.benchmark_payloads())

    def test_exact_integer_totals_and_reference_fractions(self):
        rows = {row.config_id: row for row in payload.benchmark_payloads()}
        for leads, hz, count, rates, sizes in EXPECTED:
            for depth, rate, size in zip((8, 12, 16), rates, sizes, strict=True):
                key = f"L{leads:02d}-F{hz}-B{depth:02d}"
                with self.subTest(key=key):
                    row = rows[key]
                    actual = (row.scalar_count, row.data_rate_bits_per_second,
                              row.payload_bits, row.payload_bytes)
                    self.assertTrue(all(type(x) is int for x in actual))
                    self.assertEqual(actual, (count, rate, size * 8, size))
                    for value, expected in (
                        (row.reference_ratio, Fraction(size, 120000)),
                        (row.payload_reduction_percent, Fraction(120000 - size, 1200)),
                    ):
                        self.assertAlmostEqual(value, float(expected),
                                               delta=1e-12 + 1e-12 * abs(float(expected)))

    def test_minimum_and_reference(self):
        low, *_, high = payload.benchmark_payloads()
        self.assertEqual((low.scalar_count, low.data_rate_bits_per_second,
                          low.payload_bits, low.payload_bytes), (1000, 800, 8000, 1000))
        self.assertEqual(low.reference_ratio, 1 / 120)
        self.assertAlmostEqual(low.payload_reduction_percent, 595 / 6, delta=1e-12)
        self.assertEqual((high.scalar_count, high.data_rate_bits_per_second,
                          high.payload_bits, high.payload_bytes), (60000, 96000, 960000, 120000))
        self.assertEqual((high.reference_ratio, high.payload_reduction_percent), (1, 0))

    def test_packed_12(self):
        row = payload.measure_payload(AcquisitionConfig(("I", "II", "V2"), 250, 12), 10)
        self.assertEqual(row.config_id, "L03-F250-B12")
        self.assertEqual((row.scalar_count, row.data_rate_bits_per_second), (7500, 9000))
        self.assertEqual((row.payload_bits, row.payload_bytes), (90000, 11250))
        self.assertEqual((row.reference_ratio, row.payload_reduction_percent), (3 / 32, 90.625))

    def test_equal_rate_distinct_designs(self):
        ties = [(r.config_id, r.scalar_count) for r in payload.benchmark_payloads()
                if r.data_rate_bits_per_second == 4000]
        self.assertEqual(ties, [("L01-F250-B16", 2500), ("L01-F500-B08", 5000)])

    def test_single_measurements_preserve_inputs(self):
        grid = benchmark_adc.load_benchmark_configurations()
        before = [(c.leads, c.sampling_hz, c.adc_bits) for c in grid]
        rows = tuple(payload.measure_payload(c) for c in grid)
        self.assertEqual(before, [(c.leads, c.sampling_hz, c.adc_bits) for c in grid])
        self.assertEqual(rows, payload.benchmark_payloads())
        with self.assertRaises(FrozenInstanceError):
            rows[0].payload_bytes = 1
        with self.assertRaises(TypeError):
            payload.benchmark_payloads()[0] = rows[1]

    def test_invalid_duration(self):
        c = AcquisitionConfig(("II",), 100, 8)
        for seconds in (0, -10, 1, 9, 11, 10.0, True, "10", None, float("nan")):
            with self.subTest(seconds=seconds), self.assertRaises(ValueError):
                payload.measure_payload(c, seconds)

    def test_invalid_identity(self):
        class WrongID(AcquisitionConfig):
            config_id = "L12-F500-B16"

        for bad in (None, "L01-F100-B08", {}, (1, 100, 8), WrongID(("II",), 100, 8)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                payload.measure_payload(bad)

    def test_revalidate_malformed_factors(self):
        for name, bad in (("sampling_hz", 125), ("sampling_hz", 100.0),
                          ("adc_bits", True), ("adc_bits", 8.0), ("adc_bits", 10),
                          ("leads", ("I",)), ("leads", ("II", "II")), ("leads", ["II"])):
            c = AcquisitionConfig(("II",), 100, 8)
            object.__setattr__(c, name, bad)  # Bypass constructor for this negative fixture.
            with self.subTest(name=name, bad=bad), self.assertRaises(ValueError):
                payload.measure_payload(c)

    def test_incomplete_or_duplicate_inventory(self):
        grid = benchmark_adc.load_benchmark_configurations()
        for bad in (grid[:-1], grid[:-1] + (grid[0],)):
            with patch.object(payload, "load_benchmark_configurations", return_value=bad):
                with self.assertRaisesRegex(ValueError, "27 distinct"):
                    payload.benchmark_payloads()
                with self.assertRaisesRegex(ValueError, "absent"):
                    payload.measure_payload(grid[-1])

    def test_policy_authentication_on_both_paths(self):
        c = AcquisitionConfig(("II",), 100, 8)
        with patch.object(benchmark_adc, "POLICY", ROOT / "configs/mvp.json"):
            with self.assertRaisesRegex(ValueError, "Unreviewed ADC policy"):
                payload.benchmark_payloads()
            with self.assertRaisesRegex(ValueError, "Unreviewed ADC policy"):
                payload.measure_payload(c)


if __name__ == "__main__":
    unittest.main()
