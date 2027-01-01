"""CL-009C. Independent arithmetic and invented streams only."""
from array import array
from collections import Counter
from dataclasses import fields
import hashlib
from itertools import product
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import weakref

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cardiolens import acquisition_metrics as m, fidelity as f, waveforms
from cardiolens.waveforms import Waveform

II = ("II",)
THREE = ("I", "II", "V2")
FULL = tuple("I II III aVR aVL aVF V1 V2 V3 V4 V5 V6".split())
STAGES = ("native_adc", "sampling", "combined", "common_adc")
SECONDS = {"full": 10, "initial": 1, "interior": 8, "final": 1}
GRID = {f"L{len(names):02}-F{hz}-B{bits:02}": (names, hz, bits)
        for names, hz, bits in product((II, THREE, FULL), (100, 250, 500), (8, 12, 16))}
KEY = m.PopulationKey("L01-F500-B08", "combined", "full", "retained", II)


def col(seq):
    return np.asarray(seq, dtype=np.float64).reshape(-1, 1)


def block(x, error):
    return f._statistics(col(x), col(error))


def small_population(pairs):
    cell = m._Accumulator(KEY, 1)
    for i, (x, error) in enumerate(pairs):
        cell.add(KEY, i, col(x), col(error))
    return cell.finish(len(pairs))


def invented():
    for sign in (0, 1, -1):
        x = np.zeros((5000, 12))
        x[:, 1] = 12 * sign
        x[:, 0] = np.linspace(-1, 2, 5000) * sign
        x[[0, 1500, 4999], 7] = [3*sign, -4*sign, 6*sign]  # V2
        x[500:4500, 2] = 0.25 * sign
        yield Waveform(x)


class AcquisitionMetricsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = m.aggregate_synthetic(invented())
        src = next(invented())
        src.signal_mv[0, 1] = -0.
        before = src.signal_mv.tobytes()
        with (patch.object(m, "select_leads", wraps=m.select_leads) as select,
              patch.object(m, "resample_waveform", wraps=m.resample_waveform) as resample,
              patch.object(m, "BenchmarkWaveform", wraps=m.BenchmarkWaveform) as adc):
            cls.zero = m.aggregate_synthetic([src])
            cls.calls = [select.call_count, resample.call_count, adc.call_count]
            cls.adc_order = [call.args[1].config_id for call in adc.call_args_list]
        cls.zero_unchanged = src.signal_mv.tobytes() == before

    def close(self, got, want):
        np.testing.assert_allclose(got, want, rtol=1e-12, atol=1e-12, equal_nan=False)

    def test_unequal_denominators(self):
        v = block([1], [0]).merge(block([1]*3, [2]*3)).metrics()
        self.assertEqual(v.scalar_count, 4)
        self.close([v.bias_mv, v.mae_mv, v.rmse_mv, v.max_abs_mv], [1.5, 1.5, math.sqrt(3), 2])

    def test_equal_record_trap(self):
        v = small_population([(1, 0), (1, 2)])
        self.close(v.pooled.rmse_mv, math.sqrt(2))
        self.assertEqual(v.recording_rmse.median_mv, 1)

    def test_reference_weight(self):
        v = small_population([(1, 1), (3, 0)])
        self.close(v.pooled.relative_rms_percent, 100 / math.sqrt(10))

    def test_zero_mixed(self):
        v = small_population([(0, 3), (4, 0)])
        self.assertEqual((v.undefined_relative_records, v.pooled.scalar_count), (1, 2))
        self.assertIsNone(v.pooled.undefined_reason)
        self.close([v.pooled.relative_rms_percent, v.pooled.mae_mv], [75, 1.5])

    def test_all_zero_reference(self):
        v = small_population([(0, 1), (0, -1)])
        self.assertEqual(v.undefined_relative_records, 2)
        self.assertEqual(v.pooled, f.Metrics(2, 1, 1, 0, 1, None, "zero_reference_energy"))

    def test_scaled_energy(self):
        for s in (1e-250, 1e200):
            v = block([s], [0]).merge(block([s]*3, [2*s]*3)).metrics()
            self.close([v.rmse_mv/s, v.mae_mv/s, v.relative_rms_percent],
                       [math.sqrt(3), 1.5, 100*math.sqrt(3)])

    def test_large_sums(self):
        s = 1e308
        for v in (block([s, s], [s, s]), block([s], [s]).merge(block([s], [s]))):
            self.close([v.metrics().bias_mv/s, v.metrics().mae_mv/s, v.rmse()/s,
                        v.metrics().relative_rms_percent], [1, 1, 1, 100])

    def test_chunk_merging(self):
        a, b = block([3], [4]), block([0, -1, 2], [-4, 2, -1])
        self.assertEqual(a.merge(b), b.merge(a))
        for v in (a.merge(b), block([3, 0, -1, 2], [4, -4, 2, -1])):
            p = v.metrics()
            self.close([p.rmse_mv, p.bias_mv, p.mae_mv, p.max_abs_mv, p.relative_rms_percent],
                       [math.sqrt(37/4), 0.25, 2.75, 4, 100*math.sqrt(37/14)])
        self.close(block([1], [1e200]).merge(block([1], [3])).merge(
            block([1], [-1e200])).metrics().bias_mv, 1)

    def test_extreme_ratios(self):
        self.close(block([1e200], [1]).metrics().relative_rms_percent / 1e-198, 1)
        for x, e in ((1e-310, 1), (1e200, 1e-200)):
            with self.assertRaisesRegex(ValueError, "relative"):
                block([x], [e]).metrics()

    def test_invalid_blocks(self):
        for bad in (col([]), col(np.nan), col(np.inf), np.zeros((1, 1), np.float32),
                    np.ones(1), col([0, 0]), None):
            for args in ((bad, col(0)), (col(0), bad)):
                with self.assertRaises(ValueError):
                    f._statistics(*args)
        with self.assertRaises(ValueError):
            block([1], [2]).merge(2)

    def test_empty(self):
        for action in (lambda: m.aggregate_synthetic([]), lambda: m._distribution(array("d")),
                       lambda: m._Accumulator(KEY, 1).finish(0)):
            with self.assertRaises(ValueError):
                action()

    def check_distribution(self, values, want):
        compact = array("d", values)
        got = m._distribution(compact)
        self.assertEqual(list(compact), values)
        self.close([got.median_mv, got.p95_mv, got.maximum_mv], want)

    def test_singleton(self):
        self.check_distribution([0.125], [0.125]*3)

    def test_repeated(self):
        self.check_distribution([3]*4, [3]*3)
        self.assertEqual(small_population([(1, 3)]*4).recordings, 4)

    def test_even_odd(self):
        self.check_distribution([6, 0, 4, 2], [3, 5.7, 6])
        self.check_distribution([8, 0, 1], [1, 7.3, 8])

    def test_percentile_rank(self):
        self.check_distribution(list(range(21)), [10, 19, 20])
        self.check_distribution([0, 2], [1, 1.9, 2])

    def test_population_guards(self):
        cell = m._Accumulator(KEY, 1)
        wrong = m.PopulationKey("L01-F500-B12", "combined", "full", "retained", II)
        for key, i, x, e in ((wrong, 0, 0, 0), (KEY, 1, 0, 0), (KEY, 0, [1, 2], [1, 2]),
                              (KEY, 0, 1, np.inf), (KEY, False, 0, 0)):
            with self.assertRaises(ValueError):
                cell.add(key, i, col(x), col(e))
        cell.add(KEY, 0, col(1), col(0))
        with self.assertRaises(ValueError):
            cell.add(KEY, 0, col(2), col(0))
        with self.assertRaises(ValueError):
            cell.finish(2)
        self.assertEqual(cell.finish(1).pooled.scalar_count, 1)

    def test_grid_order_payload(self):
        rows = self.report.payloads
        self.assertEqual([v.config_id for v in rows], list(GRID))
        self.assertEqual(len(set(v.data_rate_bits_per_second for v in rows)), 22)
        for v, (names, hz, bits) in zip(rows, GRID.values(), strict=True):
            rate = len(names)*hz*bits
            self.assertEqual((v.scalar_count, v.data_rate_bits_per_second, v.payload_bits, v.payload_bytes),
                             (len(names)*hz*10, rate, 10*rate, 10*rate//8))
            self.close([v.reference_ratio, v.payload_reduction_percent],
                       [rate/96000, (96000-rate)/960])

    def test_missing_duplicate(self):
        grid = m.load_benchmark_configurations()

        def forbidden():
            self.fail("Invalid grid consumed the source stream")
            yield

        for bad in (grid[:-1], grid[:-1]+grid[:1], grid[::-1], grid[:-1]+(None,)):
            with patch.object(m, "load_benchmark_configurations", return_value=bad):
                with self.assertRaises(ValueError):
                    m.aggregate_synthetic(forbidden())
        with patch.object(m, "benchmark_payloads", return_value=self.report.payloads[::-1]):
            with self.assertRaisesRegex(ValueError, "Payload"):
                m.aggregate_synthetic(forbidden())

    def test_scope_inventory(self):
        expected = set()
        for name, (names, _, _) in GRID.items():
            roles = [("retained", names), ("matched", II)] + [("lead", (v,)) for v in names]
            if len(names) > 1:
                roles.append(("matched", THREE))
            for stage, window, (role, leads) in product(STAGES, SECONDS, roles):
                expected.add(m.PopulationKey(name, stage, window, role, leads))
        self.assertEqual(set(self.report.populations), expected)
        self.assertEqual(len(expected), 3456)
        self.assertEqual(Counter(k.scope for k in expected),
                         {"matched": 45*16, "retained": 27*16, "lead": 144*16})

    def test_denominators(self):
        totals = Counter()
        for k, v in self.report.populations.items():
            rate = GRID[k.config_id][1] if k.stage == "native_adc" else 500
            self.assertEqual(v.recordings, 3)
            self.assertEqual(v.pooled.scalar_count, 3*len(k.leads)*SECONDS[k.window]*rate)
            if k.scope == "retained" and k.window == "full":
                totals[k.stage] += v.pooled.scalar_count
        self.assertEqual(totals, {"native_adc": 1224000, "sampling": 2160000,
                                  "combined": 2160000, "common_adc": 2160000})

    def test_integrated_clipping(self):
        h = 10/256
        y = 2+h
        for stage in ("combined", "native_adc", "common_adc"):
            k = m.PopulationKey(KEY.config_id, stage, "full", "retained", II)
            v = self.report.populations[k]
            p = v.pooled
            self.assertEqual((p.scalar_count, v.undefined_relative_records), (15000, 1))
            self.close([p.rmse_mv, p.mae_mv, p.bias_mv, p.max_abs_mv, p.relative_rms_percent],
                       [math.sqrt((h*h+2*y*y)/3), (h+2*y)/3, h/3, y, 100*math.sqrt((h*h+2*y*y)/288)])
            self.assertEqual(v.recording_rmse, m.RecordingRMSE(y, y, y))

    def test_all_depths(self):
        for bits in (8, 12, 16):
            h = 10/2**bits
            key = m.PopulationKey(f"L01-F500-B{bits:02}", "combined", "full", "retained", II)
            self.close(self.report.populations[key].pooled.rmse_mv, math.sqrt((h*h+2*(2+h)**2)/3))
        for k, v in self.zero.populations.items():
            self.assertEqual(v.undefined_relative_records, 1)
            self.assertIsNone(v.pooled.relative_rms_percent)
            self.close(v.pooled.rmse_mv, 0 if k.stage == "sampling" else 10/2**GRID[k.config_id][2])

    def reconcile(self, whole, parts):
        n = whole.scalar_count
        self.assertEqual(sum(p.scalar_count for p in parts), n)
        self.close(whole.max_abs_mv, max(p.max_abs_mv for p in parts))
        self.close(whole.bias_mv, math.fsum(p.scalar_count*p.bias_mv for p in parts)/n)
        self.close(whole.mae_mv, math.fsum(p.scalar_count*p.mae_mv for p in parts)/n)
        self.close(whole.rmse_mv, math.sqrt(math.fsum(p.scalar_count*p.rmse_mv**2 for p in parts)/n))

    def test_window_reconciliation(self):
        cells = self.report.populations
        for k, v in cells.items():
            if k.window == "full":
                parts = [cells[m.PopulationKey(k.config_id, k.stage, w, k.scope, k.leads)].pooled
                         for w in ("initial", "interior", "final")]
                self.reconcile(v.pooled, parts)

    def test_per_lead(self):
        cells = self.report.populations
        for k, v in cells.items():
            if k.scope != "lead":
                parts = [cells[m.PopulationKey(k.config_id, k.stage, k.window, "lead", (name,))].pooled
                         for name in k.leads]
                self.reconcile(v.pooled, parts)
        # Hand-derived V2 native 500 Hz, 8-bit. Six nonzero impulses over 3 records.
        k = m.PopulationKey("L12-F500-B08", "combined", "full", "lead", ("V2",))
        self.close(cells[k].pooled.relative_rms_percent,
                   100*math.sqrt((14994*10**2+2*(2**2+6**2+6**2))/(256**2*122)))

    def test_matched_isolation(self):
        cells = self.report.populations
        for k, v in cells.items():
            self.assertTrue(set(k.leads) <= set(GRID[k.config_id][0]))
            if k.scope == "matched":
                name = f"L{len(k.leads):02}" + k.config_id[3:]
                peer = cells[m.PopulationKey(name, k.stage, k.window, "retained", k.leads)]
                self.assertEqual(v, peer)

    def test_reuse(self):
        self.assertEqual(self.calls, [3, 9, 27])
        self.assertEqual(self.adc_order, list(GRID))

    def test_determinism(self):
        self.assertEqual(self.report, m.aggregate_synthetic(invented()))
        self.assertEqual(len({id(p) for p in self.report.populations.values()}), 2736)
        with self.assertRaises(TypeError):
            self.report.populations[KEY] = None

    def test_stream_release(self):
        def stream():
            for _ in range(2):
                record = Waveform(np.zeros((5000, 12)))
                ref = weakref.ref(record.signal_mv)
                yield record
                del record
                self.assertIsNone(ref())
        self.assertEqual(m.aggregate_synthetic(stream()).recordings, 2)

    def test_storage(self):
        for report, n in ((self.zero, 1), (self.report, 3)):
            self.assertEqual(report.rmse_series, 2736)
            self.assertEqual(report.rmse_bytes, 2736*8*n)
            self.assertEqual(report.rmse_buffer_bytes, 2736*sys.getsizeof(array("d", (0. for _ in range(n)))))

    def test_source_protection(self):
        src = next(invented())
        src.signal_mv[0, 1] = -0.
        before = src.signal_mv.tobytes()
        with patch.object(waveforms, "load_waveform", side_effect=AssertionError("Decoder accessed")):
            with self.assertRaises(ValueError):
                m.aggregate_synthetic([src, Waveform(np.zeros((5000, 11)))])
        self.assertEqual(src.signal_mv.tobytes(), before)
        self.assertEqual(self.zero_unchanged, True)

    def test_stage_b_agreement(self):
        for config in m.load_benchmark_configurations()[::13]:
            for leads, scope in ((config.leads, "retained"), (II, "matched")):
                previous = f.measure_fidelity(Waveform(np.zeros((5000, 12))), config, matched_leads=leads)
                for stage, window in product(STAGES, SECONDS):
                    key = m.PopulationKey(config.config_id, stage, window, scope, leads)
                    self.assertEqual(self.zero.populations[key].pooled, getattr(getattr(previous, stage), window))
        for config in m.load_benchmark_configurations()[1::10]:
            records = [f.measure_fidelity(src, config) for src in invented()]
            for stage, window in product(STAGES, SECONDS):
                key = m.PopulationKey(config.config_id, stage, window, "retained", config.leads)
                self.reconcile(self.report.populations[key].pooled,
                               [getattr(getattr(v, stage), window) for v in records])

    def test_predecessors(self):
        for name, digest in (
            ("src/cardiolens/payload.py", "084ba481fbe3c4b3d8eb2591ffe72dd101cb1f271046c2ef752e39daf8f7b8e9"),
            ("tests/test_payload.py", "6cc36f20d0d38958843353fa7b44400d43809ff789bbfa057a1d90c139351445"),
            ("tests/test_fidelity.py", "ae8b694a237b226f0a39e9023172bfca1d52d0933686a2bfc7937e457dc46987"),
            ("configs/quantizer-v2.json", "ac0eacb45ef1356434976297dfe83b8d39186757cf6cf8b65b0504ae72fa36a7"),
        ):
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(), digest)
        self.assertEqual([a.name for a in fields(f.Fidelity)],
                         "configuration compared_leads duration_seconds native_adc sampling combined common_adc adc_details".split())
        self.assertEqual([a.name for a in fields(f.Metrics)],
                         "scalar_count rmse_mv mae_mv bias_mv max_abs_mv relative_rms_percent undefined_reason".split())
