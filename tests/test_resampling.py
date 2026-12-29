"""CL-007 synthetic checks. No dataset, network or saved resampled signals."""
from dataclasses import FrozenInstanceError
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.signal import freqz

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cardiolens import dataset, resampling, waveforms
from cardiolens.acquisition import load_configurations
from cardiolens.leads import SelectedWaveform, select_leads
from cardiolens.resampling import ResampledWaveform, resample_waveform

FULL = ("I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6")
THREE = ("I", "II", "V2")
SUBSETS = (("II",), THREE, FULL)
RATES = (100, 250, 500)
# Independently specified length, half-amplitude frequency, pass edge, stop edge.
FILTERS = {100: (301, 45, 40, 50), 250: (121, 112.5, 100, 125)}
TIME = np.arange(5000) / 500


def reference_kernel(rate):
    """Window the ideal low-pass impulse response without SciPy filter design."""
    length, cutoff, _, _ = FILTERS[rate]
    n = np.arange(length) - length // 2
    h = np.sinc(2 * cutoff * n / 500) * np.kaiser(length, 8.6)
    return h / h.sum()


def direct(x, rate):
    """Explicit reflection, full-rate direct convolution, then retain grid samples."""
    h = reference_kernel(rate)
    half = len(h) // 2
    padded = np.pad(x, ((half, half), (0, 0)), mode="reflect")
    filtered = [np.convolve(column, h, mode="valid") for column in padded.T]
    return np.column_stack(filtered)[::500 // rate]


def response_measurements(rate):
    h = resampling._kernel(rate)
    _, _, passed, stopped = FILTERS[rate]
    # Exactly 400 intervals per Hz including both band edges and source Nyquist.
    f, response = freqz(h, worN=100001, fs=500, include_nyquist=True)
    np.testing.assert_allclose(f[[0, passed * 400, stopped * 400, -1]],
                               [0, passed, stopped, 250], rtol=0, atol=1e-12)
    gain = np.abs(response)
    stop = gain[stopped * 400:].max()
    return {
        "positions": len(f),
        "coefficient_sha256": hashlib.sha256(h.astype("<f8").tobytes()).hexdigest(),
        "symmetry_error": float(np.max(np.abs(h - h[::-1]))),
        "dc_gain": float(h.sum()),
        "max_passband_error": float(np.abs(gain[:passed * 400 + 1] - 1).max()),
        "max_stopband_gain": float(stop),
        "attenuation_db": float(-20 * np.log10(stop)),
    }


def single(x, rate):
    return resample_waveform(SelectedWaveform(x[:, None], ("II",)), rate).signal_mv[:, 0]


def amplitude(y, rate, hz):
    # Integer cycles over [1, 9) s. Project onto both quadratures.
    t = np.arange(rate, 9 * rate) / rate
    return float(2 * abs(y[rate:9 * rate] @ np.exp(-2j * np.pi * hz * t)) / len(t))


def tone_measurements(rate):
    edge, high, alias = {100: (40, 70, 30), 250: (100, 180, 70)}[rate]
    low = np.sin(2 * np.pi * 10 * TIME)
    unwanted = np.sin(2 * np.pi * high * TIME)
    mixed = single(low + unwanted, rate)
    return {
        "gain_10hz": amplitude(single(low, rate), rate, 10),
        "gain_pass_edge": amplitude(single(np.sin(2 * np.pi * edge * TIME), rate), rate, edge),
        "alias_mv": amplitude(single(unwanted, rate), rate, alias),
        "mixed_gain_10hz": amplitude(mixed, rate, 10),
        "mixed_alias_mv": amplitude(mixed, rate, alias),
    }


def reference_measurements(rate):
    noise = np.random.default_rng(7).uniform(-1, 1, (5000, 3))
    impulse = np.zeros_like(noise)
    impulse[0, 0], impulse[-1, 1], impulse[2501, 2] = 1, -1, 1
    result = {}
    for name, x in (("noise", noise), ("boundary_and_offgrid", impulse)):
        y = resample_waveform(SelectedWaveform(x, THREE), rate).signal_mv
        expected = direct(x, rate)
        np.testing.assert_allclose(y, expected, rtol=1e-12, atol=1e-12, equal_nan=False)
        result[name + "_max_abs_mv"] = float(np.max(np.abs(y - expected)))
    return result


class FilterTests(unittest.TestCase):
    def test_filter_design(self):
        for rate, (n, *_) in FILTERS.items():
            h = resampling._kernel(rate)
            self.assertEqual(h.shape, (n,))
            self.assertTrue(np.isfinite(h).all())
            self.assertFalse(h.flags.writeable)
            np.testing.assert_allclose(h, reference_kernel(rate), rtol=1e-12, atol=1e-14)

    def test_repeatable_coefficients(self):
        for rate in FILTERS:
            before = resampling._kernel(rate).tobytes()
            resampling._kernel.cache_clear()
            self.assertEqual(resampling._kernel(rate).tobytes(), before)

    def test_frequency_response_including_edges(self):
        for rate in FILTERS:
            with self.subTest(rate=rate):
                r = response_measurements(rate)
                self.assertGreaterEqual(r["positions"], 65536)
                self.assertLessEqual(r["symmetry_error"], 1e-14)
                self.assertLessEqual(abs(r["dc_gain"] - 1), 1e-12)
                self.assertLessEqual(r["max_passband_error"], 1e-3)
                self.assertLessEqual(r["max_stopband_gain"], 1e-3)
                self.assertGreaterEqual(r["attenuation_db"], 60)

    def test_bad_coefficients(self):
        for bad in (np.ones(121), np.zeros(301), np.full(301, np.nan), np.eye(1, 301)[0]):
            resampling._kernel.cache_clear()
            with patch.object(resampling, "firwin", return_value=bad), self.assertRaises(ValueError):
                resampling._kernel(100)

    def test_no_identity_or_unsupported_filter(self):
        for rate in (500, 99, 100.0, True):
            with self.assertRaises(ValueError):
                resampling._kernel(rate)


class SignalTests(unittest.TestCase):
    def test_zeros(self):
        for rate in RATES:
            np.testing.assert_array_equal(single(np.zeros(5000), rate), np.zeros(10 * rate))

    def test_dc_including_endpoints(self):
        for rate in RATES:
            for level in (1., -1., -0.25):
                y = single(np.full(5000, level), rate)
                np.testing.assert_allclose(y, level, rtol=0, atol=1e-12)

    def test_passband_and_alias_rejection(self):
        for rate in FILTERS:
            with self.subTest(rate=rate):
                m = tone_measurements(rate)
                for key in ("gain_10hz", "gain_pass_edge", "mixed_gain_10hz"):
                    self.assertLessEqual(abs(m[key] - 1), 1e-3, key)
                for key in ("alias_mv", "mixed_alias_mv"):
                    self.assertLessEqual(m[key], 1e-3, key)

    def test_alias_fixture_detects_unfiltered_decimation(self):
        for rate, high, alias in ((100, 70, 30), (250, 180, 70)):
            raw = np.sin(2 * np.pi * high * TIME)[::500 // rate]
            self.assertAlmostEqual(amplitude(raw, rate, alias), 1, delta=1e-12)

    def test_impulse_alignment(self):
        x = np.zeros(5000)
        x[2500] = 1
        for rate in RATES:
            self.assertEqual(np.argmax(np.abs(single(x, rate))), 5 * rate)

    def test_direct_noise_endpoints_and_offgrid_impulses(self):
        for rate in FILTERS:
            with self.subTest(rate=rate):
                reference_measurements(rate)

    def test_boundary_reflection_for_asymmetric_ramp(self):
        x = np.linspace(-1., 0.3, 5000)
        for rate in FILTERS:
            y = single(x, rate)
            np.testing.assert_allclose(y, direct(x[:, None], rate)[:, 0], rtol=1e-12, atol=1e-12)

    def test_channel_isolation(self):
        x = np.zeros((5000, 12))
        x[:, 7] = np.sin(2 * np.pi * 20 * TIME)
        for rate in RATES:
            y = resample_waveform(SelectedWaveform(x, FULL), rate).signal_mv
            self.assertFalse(np.any(np.delete(y, 7, axis=1)))
            self.assertGreater(np.max(np.abs(y[:, 7])), 0.8)


class WaveformTests(unittest.TestCase):
    def setUp(self):
        x = np.random.default_rng(42).uniform(-1, 1, (5000, 12))
        x[0] = -0.0
        self.source = waveforms.Waveform(x)
        self.selection = select_leads(self.source, THREE)

    def test_nine_grids_and_all_27_targets(self):
        original = self.source.signal_mv.copy()
        grids = {}
        for config in load_configurations():
            with self.subTest(design=config.config_id):
                rate = config.sampling_hz
                names = config.leads
                selected = select_leads(self.source, names)
                out = resample_waveform(selected, rate)
                self.assertIsInstance(out, ResampledWaveform)
                self.assertEqual(out.lead_names, names)
                self.assertEqual((out.sampling_hz, out.duration_seconds), (rate, 10))
                self.assertEqual(out.signal_mv.shape, (10 * rate, len(names)))
                self.assertEqual(out.signal_mv.dtype, np.float64)
                self.assertTrue(np.isfinite(out.signal_mv).all())
                self.assertFalse(hasattr(out, "adc_bits"))
                self.assertFalse(hasattr(out, "config_id"))
                self.assertFalse(out.signal_mv.flags.writeable)
                self.assertFalse(np.shares_memory(out.signal_mv, selected.signal_mv))
                self.assertFalse(np.shares_memory(out.signal_mv, self.source.signal_mv))
                columns = [FULL.index(name) for name in names]
                x = original[:, columns]
                self.assertEqual(x.tobytes(), selected.signal_mv.tobytes())
                grid = grids.setdefault((names, rate), {})
                if not grid:
                    if rate == 500:
                        self.assertEqual(out.signal_mv.tobytes(), x.tobytes())
                    else:
                        np.testing.assert_allclose(out.signal_mv, direct(x, rate),
                                                   rtol=1e-12, atol=1e-12)
                grid[config.adc_bits] = hashlib.sha256(out.signal_mv.tobytes()).digest()
        self.assertEqual(set(grids), {(names, rate) for names in SUBSETS for rate in RATES})
        for grid in grids.values():
            self.assertEqual(set(grid), {8, 12, 16})
            self.assertEqual(len(set(grid.values())), 1)
        self.assertEqual(original.tobytes(), self.source.signal_mv.tobytes())

    def test_identity_signed_zero_and_no_filtering(self):
        with patch.object(resampling, "resample_poly") as poly, \
                patch.object(resampling, "_kernel") as kernel:
            y = resample_waveform(self.selection, 500).signal_mv
            poly.assert_not_called()
            kernel.assert_not_called()
        self.assertTrue(np.signbit(y[0]).all())
        self.assertEqual(y.tobytes(), self.selection.signal_mv.tobytes())

    def test_immutable_and_repeatable(self):
        for rate in RATES:
            out = resample_waveform(self.selection, rate)
            again = resample_waveform(self.selection, rate)
            self.assertFalse(np.shares_memory(out.signal_mv, again.signal_mv))
            self.assertEqual(out.signal_mv.tobytes(), again.signal_mv.tobytes())
            with self.assertRaises(FrozenInstanceError):
                out.sampling_hz = 500
            with self.assertRaises(ValueError):
                out.signal_mv[0] = 0
            for array in (out.signal_mv, out.signal_mv.base):
                with self.assertRaises(ValueError):
                    array.setflags(write=True)

    def test_direct_construction_copies(self):
        x = np.ones((1000, 1))
        out = ResampledWaveform(x, ("II",), 100)
        x[:] = 0
        self.assertTrue(np.all(out.signal_mv == 1))

    def test_no_signal_in_repr(self):
        self.assertNotIn("signal_mv", repr(resample_waveform(self.selection, 100)))

    def test_no_cascade_or_bare_input(self):
        for bad in (self.source, self.selection.signal_mv, None,
                    resample_waveform(self.selection, 250), resample_waveform(self.selection, 500)):
            with self.assertRaises(ValueError):
                resample_waveform(bad, 100)

    def test_invalid_target(self):
        for bad in (0, -1, 50, 125, 1000, 100., "500", True, None, np.int64(250)):
            with self.subTest(rate=bad), self.assertRaises(ValueError):
                resample_waveform(self.selection, bad)

    def check_invalid_selection(self, field, values):
        # Simulate a damaged upstream object, bypassing its normal constructor.
        for value in values:
            selected = select_leads(self.source, THREE)
            object.__setattr__(selected, field, value)
            for rate in RATES:
                with self.assertRaises(ValueError):
                    resample_waveform(selected, rate)

    def test_invalid_source_timing(self):
        self.check_invalid_selection("sampling_hz", [250, 500., True, None])
        self.check_invalid_selection("duration_seconds", [9, 10., False, None])

    def test_invalid_channels(self):
        self.check_invalid_selection("lead_names", [THREE[::-1], ("II",), list(THREE),
                                                    ("I", "II", "V1"), ("II",) * 3])

    def test_invalid_source_dimensions(self):
        self.check_invalid_selection("signal_mv", [np.zeros(shape) for shape in
                                     ((5000,), (3, 5000), (4999, 3), (5000, 3, 1))])

    def test_invalid_source_type(self):
        self.check_invalid_selection("signal_mv", [None, [], np.zeros((5000, 3), np.float32),
                                                    np.zeros((5000, 3), int)])

    def test_nonfinite_source(self):
        for value in (np.nan, np.inf, -np.inf):
            x = self.selection.signal_mv.copy()
            x[-1, -1] = value
            self.check_invalid_selection("signal_mv", [x])

    def test_unexpected_numerical_output(self):
        for x in (np.full((1000, 3), np.inf), np.full((1000, 3), np.nan),
                  np.zeros((999, 3)), np.zeros((1000, 3), np.float32)):
            with patch.object(resampling, "resample_poly", return_value=x), \
                    self.assertRaises(ValueError):
                resample_waveform(self.selection, 100)

    def test_invalid_output_metadata(self):
        for names, rate, seconds in ((THREE, 250, 10), (THREE, 100, 10.),
                                     (THREE[::-1], 100, 10), (THREE, 100., 10)):
            with self.assertRaises(ValueError):
                ResampledWaveform(np.zeros((1000, 3)), names, rate, seconds)


class DecoderTests(unittest.TestCase):
    def test_invented_wfdb_pair_to_physical_samples(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            row = dataset.Recording(123, 42, 1, dataset.reference(123), (1, 0, 0, 0, 0))
            base = root / row.filename_hr
            base.parent.mkdir(parents=True)
            header, data = base.with_suffix(".hea"), base.with_suffix(".dat")
            lines = [f"{base.name} 12 500 5000"]
            raw = np.empty((5000, 12), dtype="<i2")
            expected = np.empty_like(raw, dtype=np.float64)
            for j, name in enumerate(FULL):
                gain, baseline = 200 + j, -7 - j
                raw[:, j] = baseline + (np.arange(5000) % (30 + j)) - 10
                expected[:, j] = (raw[:, j].astype(float) - baseline) / gain
                lines.append(f"{data.name} 16 {gain}({baseline})/mV 16 0 0 0 0 {name.upper()}")
            header.write_text("\n".join(lines) + "\n", encoding="ascii")
            raw.tofile(data)

            def hashes():
                return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (header, data)}

            before = hashes()
            source = waveforms.load_waveform(root, row, before)
            selected = select_leads(source, THREE)
            x = expected[:, [0, 1, 7]]
            for rate in RATES:
                y = resample_waveform(selected, rate).signal_mv
                ref = x if rate == 500 else direct(x, rate)
                np.testing.assert_allclose(y, ref, rtol=1e-12, atol=1e-12)
            np.testing.assert_array_equal(source.signal_mv, expected)
            self.assertEqual(hashes(), before)
