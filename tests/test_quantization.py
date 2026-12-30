"""Exact scalar oracle, exhaustive ADC thresholds and invented WFDB integration."""
from dataclasses import FrozenInstanceError, replace
from fractions import Fraction
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cardiolens import dataset, quantization as q, waveforms
from cardiolens.acquisition import AcquisitionConfig, load_configurations
from cardiolens.leads import select_leads
from cardiolens.resampling import ResampledWaveform, resample_waveform

# Independent expectations from the approved design, never read from the encoder.
LIMITS = {"narrow": 5, "baseline": 10, "wide": 20}
BITS = (8, 12, 16)
ONE = ("II",)


def rational_code(x, limit, bits):
    """Exact integer floor of the affine rational, with explicit endpoint saturation."""
    numerator, denominator = float(x).as_integer_ratio()
    levels = 2 ** bits
    span = limit * denominator
    return min(levels - 1, max(0, ((numerator + span) * levels) // (2 * span)))


def rational_centers(limit, bits):
    levels = 2 ** bits
    return np.array([float(Fraction(limit * (2*k + 1 - levels), levels))
                     for k in range(levels)])


def encode(x, spec):
    """Batch a scalar test sequence into valid ten-second, one-channel inputs."""
    design = AcquisitionConfig(ONE, 500, spec.adc_bits)
    batches = np.pad(x, (0, -len(x) % 5000)).reshape(-1, 5000, 1)
    results = [q.quantize_waveform(ResampledWaveform(batch, ONE, 500), design,
                                  spec, purpose="comparison") for batch in batches]
    return tuple(np.concatenate([getattr(out, attr)[:, 0] for out in results])[:len(x)]
                 for attr in ("codes", "signal_mv"))


class QuantizationTests(unittest.TestCase):
    def setUp(self):
        self.specs = q.load_specs(purpose="comparison")
        self.spec = q.QuantizerSpec("baseline", 12)
        self.design = AcquisitionConfig(ONE, 500, 12)
        self.wave = ResampledWaveform(np.zeros((5000, 1)), ONE, 500)

    def apply(self, **kw):
        return q.quantize_waveform(kw.get("wave", self.wave), kw.get("design", self.design),
                                   kw.get("spec", self.spec), purpose="comparison")

    def test_version_and_candidate_domain(self):
        self.assertEqual([(s.candidate, s.adc_bits) for s in self.specs],
                         [(name, bits) for name in LIMITS for bits in BITS])
        for spec in self.specs:
            self.assertEqual(spec.policy_version, 1)
            self.assertEqual(spec.limit_mv, LIMITS[spec.candidate])
            self.assertEqual(spec.step_mv, 2 * LIMITS[spec.candidate] / 2**spec.adc_bits)

    def test_exhaustive_internal_thresholds_and_endpoints(self):
        for spec in self.specs:
            with self.subTest(spec=spec):
                limit, bits = LIMITS[spec.candidate], spec.adc_bits
                edges = np.linspace(-limit, limit, 2**bits + 1)
                x = np.column_stack([np.nextafter(edges, -np.inf), edges,
                                     np.nextafter(edges, np.inf)]).ravel()
                expected = np.fromiter((rational_code(v, limit, bits) for v in x), dtype=int)
                codes, mv = encode(x, spec)
                self.assertEqual(codes.dtype, np.uint8 if bits == 8 else np.uint16)
                np.testing.assert_array_equal(codes, expected)
                np.testing.assert_array_equal(mv, rational_centers(limit, bits)[expected])
                self.assertTrue(np.all(codes[1:] >= codes[:-1]))

    def test_every_midpoint_and_idempotence(self):
        for spec in self.specs:
            centers = rational_centers(LIMITS[spec.candidate], spec.adc_bits)
            codes, mv = encode(centers, spec)
            np.testing.assert_array_equal(codes, np.arange(2**spec.adc_bits))
            np.testing.assert_array_equal(mv, centers)

    def test_signed_zero_and_saturation(self):
        for spec in self.specs:
            limit, step = spec.limit_mv, spec.step_mv
            codes, mv = encode(np.array([-99., -limit, -0., 0., limit, 99.]), spec)
            mid, last = spec.levels // 2, spec.levels - 1
            np.testing.assert_array_equal(codes, [0, 0, mid, mid, last, last])
            np.testing.assert_array_equal(mv, [-limit + step/2]*2 + [step/2]*2 +
                                          [limit - step/2]*2)

    def test_random_rational_and_half_step(self):
        x = np.random.default_rng(8).uniform(-33, 33, 5000)
        for spec in self.specs:
            limit = LIMITS[spec.candidate]
            codes, mv = encode(x, spec)
            expected = [rational_code(v, limit, spec.adc_bits) for v in x]
            np.testing.assert_array_equal(codes, expected)
            clipped = np.clip(x, -limit, limit)
            self.assertLessEqual(np.abs(mv - clipped).max(), spec.step_mv / 2)
            np.testing.assert_allclose(mv-x, (mv-clipped)+(clipped-x), rtol=1e-12, atol=1e-12)

    def test_immutable_independent_outputs(self):
        before = self.wave.signal_mv.tobytes()
        out, other = self.apply(), self.apply()
        for name in ("codes", "signal_mv"):
            x = getattr(out, name)
            self.assertFalse(np.shares_memory(x, self.wave.signal_mv))
            self.assertFalse(np.shares_memory(x, getattr(other, name)))
            for view in (x, x.base):
                with self.assertRaises(ValueError):
                    view.setflags(write=True)
            with self.assertRaises(ValueError):
                x[0] = 0
        self.assertEqual(before, self.wave.signal_mv.tobytes())
        with self.assertRaises(FrozenInstanceError):
            out.policy = self.spec
        with self.assertRaises(FrozenInstanceError):
            self.spec.adc_bits = 8
        self.assertNotIn("array(", repr(out))

    def test_benchmark_rejected(self):
        for purpose in ("benchmark", "approved", None):
            with self.assertRaises(ValueError):
                q.load_specs(purpose=purpose)
            with self.assertRaises(ValueError):
                q.quantize_waveform(self.wave, self.design, self.spec, purpose=purpose)

    def test_reject_policy_or_mvp_drift(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "policy.json"
            for original, key in ((q.POLICY, "POLICY"), (q.MVP, "MVP")):
                for text in ('{}', original.read_text().replace('null', '"baseline"') + ' '):
                    path.write_text(text)
                    with patch.object(q, key, path), self.assertRaises(ValueError):
                        q.load_specs(purpose="comparison")

    def test_reject_unauthorized_specs(self):
        for bad in (True, 12., 0, 9, -1, "12", None, np.int64(16)):
            with self.assertRaises(ValueError):
                q.QuantizerSpec("baseline", bad)
        for bad in (None, "approved", "", -10., 0, np.inf, np.nan, (-5, 5)):
            with self.assertRaises(ValueError):
                q.QuantizerSpec(bad, 12)

    def test_mismatched_design(self):
        for change in (dict(leads=("I", "II", "V2")), dict(sampling_hz=250), dict(adc_bits=8)):
            with self.assertRaises(ValueError):
                self.apply(design=replace(self.design, **change))
        for spec in (None, {}, "narrow"):
            with self.assertRaises(ValueError):
                self.apply(spec=spec)

    def test_invalid_waveforms(self):
        for bad in (None, self.wave.signal_mv, self.apply()):
            with self.assertRaises(ValueError):
                self.apply(wave=bad)
        for bad in (np.zeros((5000, 1), np.float32), np.zeros((1, 5000)),
                    np.full((5000, 1), np.nan), np.full((5000, 1), np.inf)):
            object.__setattr__(self.wave, "signal_mv", bad)
            with self.assertRaises(ValueError):
                self.apply()

    def test_duration_checked_independently_of_sample_count(self):
        # Simulate corrupted metadata after CL-007 construction. The grid stays valid.
        for duration in (9, 11, 10.0, True, None):
            with self.subTest(duration=duration):
                wave = replace(self.wave)
                object.__setattr__(wave, "duration_seconds", duration)
                with self.assertRaisesRegex(ValueError, "metadata mismatch"):
                    self.apply(wave=wave)

    def test_invalid_codes(self):
        for codes in (np.zeros((5000, 1)), np.full((5000, 1), 4096, np.uint16),
                      np.zeros((5000, 1), np.uint8), np.zeros((1, 5000), np.uint16)):
            with self.assertRaises(ValueError):
                q.QuantizedWaveform(codes, self.design, self.spec)

    def test_invented_wfdb_all_81_comparisons(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            row = dataset.Recording(123, 42, 1, dataset.reference(123), (1, 0, 0, 0, 0))
            base = root / row.filename_hr
            base.parent.mkdir(parents=True)
            header, data = base.with_suffix(".hea"), base.with_suffix(".dat")
            lines = [f"{base.name} 12 500 5000"]
            digital = np.empty((5000, 12), dtype="<i2")
            for j, lead in enumerate(waveforms.LEADS):
                gain, offset = 100 + j, j - 8
                digital[:, j] = (np.arange(5000) * (j+1) % 5000) - 2500 + offset
                lines.append(f"{data.name} 16 {gain}({offset})/mV 16 0 0 0 0 {lead.upper()}")
            header.write_text("\n".join(lines) + "\n", encoding="ascii")
            digital.tofile(data)
            hashes = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in (header, data)}
            source = waveforms.load_waveform(root, row, hashes)
            original = source.signal_mv.tobytes()
            compared = set()
            for design in load_configurations():
                selected = select_leads(source, design.leads)
                wave = resample_waveform(selected, design.sampling_hz)
                before = wave.signal_mv.tobytes()
                for spec in self.specs:
                    if spec.adc_bits != design.adc_bits:
                        continue
                    out = self.apply(wave=wave, design=design, spec=spec)
                    compared.add((out.config_id, spec.candidate))
                    self.assertEqual((out.lead_names, out.sampling_hz, out.duration_seconds),
                                     (design.leads, design.sampling_hz, 10))
                    self.assertEqual(out.adc_bits, design.adc_bits)
                    self.assertEqual(out.signal_mv.dtype, np.float64)
                    self.assertEqual(out.signal_mv.shape, wave.signal_mv.shape)
                    self.assertFalse(np.shares_memory(out.signal_mv, source.signal_mv))
                    for i in (0, 1, 31, len(out.codes)//2, -1):
                        for x, code in zip(wave.signal_mv[i], out.codes[i]):
                            self.assertEqual(code, rational_code(x, LIMITS[spec.candidate],
                                                                  design.adc_bits))
                self.assertEqual(before, wave.signal_mv.tobytes())
            self.assertEqual(len(compared), 81)
            self.assertEqual(original, source.signal_mv.tobytes())
