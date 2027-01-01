"""CL-009B. One invented recording at a time, with specification-derived oracles."""
from dataclasses import FrozenInstanceError
import hashlib
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cardiolens import benchmark_adc, fidelity as f, waveforms
from cardiolens.acquisition import AcquisitionConfig
from cardiolens.resampling import ResampledWaveform
from cardiolens.waveforms import Waveform

II = ("II",)
THREE = ("I", "II", "V2")
FULL = tuple("I II III aVR aVL aVF V1 V2 V3 V4 V5 V6".split())


def source(ii=0.0):
    data = np.zeros((5000, 12))
    data[:, 1] = ii
    return Waveform(data)


def design(leads=II, hz=500, bits=8):
    return AcquisitionConfig(leads, hz, bits)


def score(reference, estimate):
    x, y = (np.asarray(v, dtype=np.float64).reshape(-1, 1) for v in (reference, estimate))
    return f._metrics(x, f._residual(y, x))


class FidelityTests(unittest.TestCase):
    def close(self, actual, expected):
        np.testing.assert_allclose(actual, expected, rtol=1e-12, atol=1e-12, equal_nan=False)

    def check(self, metrics, n, rms, mae, bias, peak, relative):
        self.assertEqual(metrics.scalar_count, n)
        self.close([metrics.rmse_mv, metrics.mae_mv, metrics.bias_mv, metrics.max_abs_mv],
                   [rms, mae, bias, peak])
        if relative is None:
            self.assertIsNone(metrics.relative_rms_percent)
            self.assertEqual(metrics.undefined_reason, "zero_reference_energy")
        else:
            self.assertIsNone(metrics.undefined_reason)
            self.close(metrics.relative_rms_percent, relative)

    def test_identity_bytes(self):
        data = np.linspace(-1, 1, 5000)[:, None]
        data[345] = -0.0
        native = ResampledWaveform(data, II, 500)
        aligned = f.align_to_500(native)
        self.assertEqual(aligned.shape, (5000, 1))
        self.assertEqual(aligned.dtype, np.float64)
        self.assertEqual(aligned.tobytes(), data.tobytes())
        self.assertFalse(np.shares_memory(aligned, native.signal_mv))
        with self.assertRaises(ValueError):
            aligned.setflags(write=True)

    def test_ramp_100(self):
        x = np.arange(1000)[:, None] / 100
        y = f.align_to_500(ResampledWaveform(x, II, 100))
        self.close(y[:4996, 0], np.arange(4996) / 500)
        self.close(y[4996:, 0], [9.988, 9.986, 9.984, 9.982])

    def test_ramp_250(self):
        x = np.arange(2500)[:, None] / 1000
        y = f.align_to_500(ResampledWaveform(x, II, 250))
        self.close(y[:4999, 0], np.arange(4999) / 2000)
        self.close(y[4999, 0], 2.4985)

    def test_constant_channels(self):
        for hz in (100, 250):
            x = np.tile([-1.25, 0.0, 3.75], (hz * 10, 1))
            y = f.align_to_500(ResampledWaveform(x, THREE, hz))
            self.close(y, np.tile([-1.25, 0.0, 3.75], (5000, 1)))

    def test_impulses(self):
        j = np.arange(5000)
        for hz, width in [(100, 5), (250, 2)]:
            for k in (0, 5 * hz, 10 * hz - 1):
                x = np.zeros((10 * hz, 1))
                x[k] = 1
                y = f.align_to_500(ResampledWaveform(x, II, hz))
                self.close(y[:, 0], np.maximum(1 - abs(j - width * k) / width, 0))

    def test_all_knots(self):
        for hz, step in [(100, 5), (250, 2)]:
            x = np.sin(np.arange(hz * 120).reshape(-1, 12))
            x[117, 4] = -0.0
            native = ResampledWaveform(x, FULL, hz)
            y = f.align_to_500(native)
            self.assertEqual(y.shape, (5000, 12))
            self.assertEqual(y[::step].tobytes(), x.tobytes())
            self.assertEqual(native.signal_mv.tobytes(), x.tobytes())
            self.assertFalse(y.flags.writeable)

    def test_invalid_alignment(self):
        with self.assertRaises(ValueError):
            f.align_to_500(source())
        for field, value in (("sampling_hz", 125), ("sampling_hz", 100.0),
                             ("duration_seconds", 9), ("lead_names", ("II", "I", "V2")),
                             ("signal_mv", np.zeros((3, 1000))),
                             ("signal_mv", np.zeros((1000, 3), dtype=np.float32)),
                             ("signal_mv", np.full((1000, 3), np.nan))):
            w = ResampledWaveform(np.zeros((1000, 3)), THREE, 100)
            object.__setattr__(w, field, value)
            with self.subTest(field=field), self.assertRaises(ValueError):
                f.align_to_500(w)

    def test_hand_metrics(self):
        v = score([1, -1, 0, 0] * 1250, [2, -1, -1, 0] * 1250)
        self.check(v, 5000, math.sqrt(0.5), 0.5, 0, 1, 100)

    def test_signed_bias(self):
        for sign in (1, -1):
            v = score([sign, 2 * sign], [sign, 4 * sign])
            self.check(v, 2, math.sqrt(2), 1, sign, 2, 100 * math.sqrt(4 / 5))

    def test_zero_energy(self):
        for y in (0, 2):
            self.check(score([0, 0], [y, y]), 2, y, y, y, y, None)

    def test_perfect_dc(self):
        self.check(score([5] * 5000, [5] * 5000), 5000, 0, 0, 0, 0, 0)

    def test_tiny_energy(self):
        s = 1e-250
        v = score([s, 2*s], [s, 4*s])
        self.close([v.rmse_mv/s, v.mae_mv/s, v.bias_mv/s, v.max_abs_mv/s],
                   [math.sqrt(2), 1, 1, 2])
        self.close(v.relative_rms_percent, 100 * math.sqrt(4 / 5))

    def test_large_energy(self):
        s = 1e200
        self.check(score([s, s], [2*s, 2*s]), 2, s, s, s, s, 100)

    def test_unrepresentable(self):
        largest = np.finfo(float).max
        with self.assertRaisesRegex(ValueError, "difference"):
            score([-largest], [largest])
        with self.assertRaisesRegex(ValueError, "relative"):
            score([1e-310], [1])
        with self.assertRaisesRegex(ValueError, "mean"):
            score([0, 0], [math.ulp(0.0), 0])

    def test_invalid_metrics(self):
        valid = np.ones((2, 1))
        for bad in (None, np.ones(2), np.ones((1, 2)), np.empty((0, 1)),
                    valid.astype(complex), valid.astype(np.float32),
                    valid * np.nan, valid * np.inf):
            for args in ((valid, bad), (bad, valid)):
                with self.assertRaises(ValueError):
                    f._metrics(*args)

    def test_edge_denominators(self):
        for hz in (100, 250, 500):
            result = f.measure_fidelity(source(), design(THREE, hz, 12))
            self.assertEqual(result.duration_seconds, 10)
            for c, rate in [(result.native_adc, hz), (result.sampling, 500),
                            (result.combined, 500), (result.common_adc, 500)]:
                self.assertEqual(c.sampling_hz, rate)
                self.assertEqual([w.scalar_count for w in (c.full, c.initial, c.interior, c.final)],
                                 [30*rate, 3*rate, 24*rate, 3*rate])

    def test_window_boundaries(self):
        for i, segment in [(0, 0), (499, 0), (500, 1), (4499, 1), (4500, 2), (4999, 2)]:
            e = np.zeros((5000, 1))
            e[i] = 1
            c = f._windows(np.ones_like(e), e, 500)
            self.close(c.full.rmse_mv, 1 / math.sqrt(5000))
            for j, w in enumerate((c.initial, c.interior, c.final)):
                self.close(w.rmse_mv, 1 / math.sqrt([500, 4000, 500][j]) if j == segment else 0)

    def test_stage_cancellation(self):
        x = np.ones((5000, 1))
        s, c, q = f._decompose(x, 2*x, x)
        self.assertEqual([f._metrics(x, v).rmse_mv for v in (s, c, q)], [1, 0, 1])
        self.assertEqual(float(2*np.mean(s*q)), -2)

    def test_signed_decomposition(self):
        x, a, q = (np.array(v, dtype=float)[:, None] for v in
                   ([1, -2, 3, 4], [2, -4, 2, 8], [4, -5, 7, 6]))
        s, c, b = f._decompose(x, a, q)
        np.testing.assert_array_equal(s[:, 0], [1, -2, -1, 4])
        np.testing.assert_array_equal(c[:, 0], [3, -3, 4, 2])
        np.testing.assert_array_equal(b[:, 0], [2, -1, 5, -2])
        self.close(c, s+b)

    def test_four_stages(self):
        # Closed impulse response, no production FIR helper or benchmark bin search.
        x = np.full(5000, 0.125)
        x[2500] += 1
        k = np.arange(-60, 61)
        h = np.sinc(0.45*k) * np.i0(8.6 * np.sqrt(1 - (k / 60)**2))
        a = np.full(2500, 0.125)
        a[1220:1281] += h[::2] / sum(h)
        q = np.floor((a + 10) * 12.8) * (20/256) + 10/256 - 10

        def receiver(v):
            return np.interp(np.arange(5000), np.arange(0, 5002, 2), np.append(v, v[-2]))

        ua, uq = receiver(a), receiver(q)
        result = f.measure_fidelity(source(x), design(II, 250))
        for stage, ref, est, hz in [(result.native_adc, a, q, 250),
                                    (result.sampling, x, ua, 500),
                                    (result.combined, x, uq, 500),
                                    (result.common_adc, ua, uq, 500)]:
            for metrics, start, end in [(stage.full, 0, 10), (stage.initial, 0, 1),
                                        (stage.interior, 1, 9), (stage.final, 9, 10)]:
                span = slice(start * hz, end * hz)
                delta = est[span] - ref[span]
                squared = math.fsum(delta**2)
                n = (end - start) * hz
                self.check(metrics, n, math.sqrt(squared / n), math.fsum(abs(delta))/n,
                           math.fsum(delta)/n, max(abs(delta)),
                           100 * math.sqrt(squared / math.fsum(ref[span]**2)))

    def test_midrise_zero(self):
        result = f.measure_fidelity(source(), design(bits=16))
        step = 10 / 65536
        for stage in (result.native_adc, result.combined, result.common_adc):
            self.check(stage.full, 5000, step, step, step, step, None)
        self.check(result.sampling.full, 5000, 0, 0, 0, 0, None)

    def test_clipping_endpoints(self):
        result = f.measure_fidelity(source([10, -10, 12, -12] * 1250), design())
        d = result.adc_details
        self.assertEqual((d.below, d.above, d.endpoints), (1250, 1250, 2500))
        self.close(d.granular_rmse_mv, 0.0390625)
        self.close(d.overrange_rmse_mv, math.sqrt(2))
        rms = math.sqrt((0.0390625**2 + 2.0390625**2) / 2)
        for stage in (result.native_adc, result.combined):
            self.check(stage.full, 5000, rms, 1.0390625, 0, 2.0390625,
                       100*rms/math.sqrt(122))

    def test_matched_ii(self):
        w = source(0)
        w.signal_mv[:, 0] = 12
        w.signal_mv[:, 7] = -12
        for group in (II, THREE, FULL):
            r = f.measure_fidelity(w, design(group), matched_leads=II)
            self.assertEqual(r.configuration.leads, group)
            self.assertEqual(r.compared_leads, II)
            self.check(r.combined.full, 5000, *([0.0390625]*4), None)

    def test_matched_three(self):
        w = source(0)
        w.signal_mv[:, 0] = 10
        w.signal_mv[:, 7] = -12
        for group in (THREE, FULL):
            r = f.measure_fidelity(w, design(group), matched_leads=THREE)
            self.assertEqual(r.compared_leads, THREE)
            self.assertEqual(r.native_adc.full.scalar_count, 15000)
            self.close(r.native_adc.full.bias_mv, 2.0390625 / 3)
            self.assertEqual((r.adc_details.endpoints, r.adc_details.below), (5000, 5000))
        all_leads = f.measure_fidelity(w, design(FULL))
        self.assertEqual(all_leads.compared_leads, FULL)
        self.assertEqual(all_leads.combined.full.scalar_count, 60000)

    def test_invalid_matches(self):
        for names in ((), ("I",), ("II", "I", "V2"), ("II", "II"), FULL, ["II"]):
            with self.assertRaises(ValueError):
                f.measure_fidelity(source(), design(THREE), matched_leads=names)

    def test_invalid_source(self):
        data = source().signal_mv
        for bad in (None, data, Waveform(data[:, :3]), Waveform(data, sampling_hz=250),
                    Waveform(data, duration_seconds=9), Waveform(data.astype(np.float32)),
                    Waveform(np.full_like(data, np.inf)), Waveform(np.full_like(data, np.nan))):
            with self.assertRaises(ValueError):
                f.measure_fidelity(bad, design())
        for unit in ("V", "µV", "mv", "", None):
            with self.assertRaises(ValueError):
                f.measure_fidelity(source(), design(), unit=unit)

    def test_invalid_leads(self):
        for names in (FULL[::-1], FULL[:-1]+("V7",), FULL[:-1]+("V5",)):
            with self.assertRaises(ValueError):
                f.measure_fidelity(Waveform(source().signal_mv, lead_names=names), design())
        bad = design()
        object.__setattr__(bad, "leads", ("I",))
        with self.assertRaises(ValueError):
            f.measure_fidelity(source(), bad)

    def test_invalid_design(self):
        class Impostor(AcquisitionConfig):
            config_id = "L12-F500-B16"
        for field, value in (("adc_bits", 10), ("sampling_hz", 500.0), ("sampling_hz", 125)):
            bad = design()
            object.__setattr__(bad, field, value)
            with self.assertRaises(ValueError):
                f.measure_fidelity(source(), bad)
        with self.assertRaises(ValueError):
            f.measure_fidelity(source(), Impostor(II, 500, 8))
        with patch.object(benchmark_adc, "POLICY", ROOT / "configs/missing-policy.json"):
            with self.assertRaisesRegex(ValueError, "Missing"):
                f.measure_fidelity(source(), design())

    def test_lineage(self):
        # A valid second source (even an identical shape) is not a valid second operand.
        w = source()
        other = source(3)
        a = ResampledWaveform(other.signal_mv[:, 1:2], II, 500)
        q = benchmark_adc.BenchmarkWaveform(a, design())
        for unrelated in (other, a, q):
            with self.assertRaises(ValueError):
                f.measure_fidelity(w, unrelated)
            with self.assertRaises(TypeError):
                f.measure_fidelity(w, design(), unrelated)
        with patch.object(f, "resample_waveform", return_value=a) as wrong_rate:
            with self.assertRaisesRegex(ValueError, "mismatch"):
                f.measure_fidelity(w, design(hz=250))
            wrong_rate.assert_called_once()

    def test_preservation(self):
        w = source(np.linspace(-1, 1, 5000))
        w.signal_mv[77, 1] = -0.
        w.signal_mv.setflags(write=False)
        before = w.signal_mv.tobytes()
        cfg = design(THREE, 100, 12)
        r = f.measure_fidelity(w, cfg)
        with self.assertRaises(FrozenInstanceError):
            r.combined.full.rmse_mv = 0
        with self.assertRaises(ValueError):
            f.measure_fidelity(w, cfg, matched_leads=FULL)
        self.assertEqual(before, w.signal_mv.tobytes())
        self.assertFalse(w.signal_mv.flags.writeable)
        self.assertEqual(cfg, design(THREE, 100, 12))

    def test_payload_pins(self):
        for file, expected in [
            ("src/cardiolens/payload.py",
             "084ba481fbe3c4b3d8eb2591ffe72dd101cb1f271046c2ef752e39daf8f7b8e9"),
            ("tests/test_payload.py",
             "6cc36f20d0d38958843353fa7b44400d43809ff789bbfa057a1d90c139351445"),
        ]:
            self.assertEqual(hashlib.sha256((ROOT / file).read_bytes()).hexdigest(), expected)

    def test_synthetic_only(self):
        with patch.object(waveforms, "load_waveform", side_effect=AssertionError) as decoder:
            f.measure_fidelity(source(), design())
            with self.assertRaises(ValueError):
                f.measure_fidelity("untrusted", design())
            decoder.assert_not_called()


if __name__ == "__main__":
    unittest.main()
