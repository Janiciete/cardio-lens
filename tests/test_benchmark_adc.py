"""B5. Synthetic signals and public evidence only."""
from dataclasses import FrozenInstanceError
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cardiolens import benchmark_adc as adc, quantization as audit
from cardiolens.acquisition import AcquisitionConfig
from cardiolens.leads import select_leads
from cardiolens.resampling import ResampledWaveform, resample_waveform
from cardiolens.waveforms import Waveform

SETS = (("II",), ("I", "II", "V2"), tuple("I II III aVR aVL aVF V1 V2 V3 V4 V5 V6".split()))
GRID = tuple(product(SETS, (100, 250, 500), (8, 12, 16)))


def expected(x, bits):
    """Exact floor on the binary input's integer ratio, with both rails included."""
    n, d = float(x).as_integer_ratio()
    levels = 2**bits
    code = max(0, min(levels - 1, ((n + 10*d) * levels) // (20*d)))
    return code, (20*code + 10 - 10*levels) / levels


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.design = AcquisitionConfig(("II",), 500, 8)
        self.source = ResampledWaveform(np.zeros((5000, 1)), ("II",), 500)

    def test_grid(self):
        designs = adc.load_benchmark_configurations()
        self.assertEqual(tuple((c.leads, c.sampling_hz, c.adc_bits) for c in designs), GRID)
        self.assertEqual(len({c.config_id for c in designs}), 27)

    def test_common_range(self):
        for leads, hz, bits in GRID:
            x = np.resize(np.array([-30., -10., -6., -0., 0., 6., 10., 30.]), (10*hz, len(leads)))
            w = ResampledWaveform(x, leads, hz)
            out = adc.BenchmarkWaveform(w, AcquisitionConfig(leads, hz, bits))
            self.assertEqual(out.input_range_mv, (-10., 10.))
            self.assertEqual(out.policy_version, 2)
            self.assertEqual(out.duration_seconds, 10)
            self.assertEqual(out.codes.dtype, np.uint8 if bits == 8 else np.uint16)
            self.assertEqual(out.signal_mv.dtype, np.float64)
            self.assertEqual(out.signal_mv.shape, x.shape)
            self.assertEqual(out.codes.shape, x.shape)
            codes, volts = zip(*(expected(v, bits) for v in x.flat[:8]))
            np.testing.assert_array_equal(out.codes, np.resize(codes, x.shape))
            np.testing.assert_array_equal(out.signal_mv, np.resize(volts, x.shape))

    def test_every_threshold_and_neighbor(self):
        for bits in (8, 12, 16):
            levels = 2**bits
            boundaries = np.array([(20*j-10*levels)/levels for j in range(levels+1)])
            values = np.concatenate([np.nextafter(boundaries, -np.inf), boundaries,
                                     np.nextafter(boundaries, np.inf)])
            self.assertEqual(len(values), 3*(levels+1))
            design = AcquisitionConfig(("II",), 500, bits)
            for start in range(0, len(values), 5000):
                part = values[start:start+5000]
                w = ResampledWaveform(np.resize(part, (5000, 1)), ("II",), 500)
                output = adc.BenchmarkWaveform(w, design)
                codes, volts = zip(*(expected(x, bits) for x in part))
                np.testing.assert_array_equal(output.codes[:len(part), 0], codes)
                np.testing.assert_array_equal(output.signal_mv[:len(part), 0], volts)

    def test_integration_with_audit_baseline(self):
        values = np.linspace(-25., 25., 60000).reshape(5000, 12)
        original = values.copy()
        for design in adc.load_benchmark_configurations():
            w = resample_waveform(select_leads(Waveform(values), design.leads), design.sampling_hz)
            before = w.signal_mv.tobytes()
            out = adc.BenchmarkWaveform(w, design)
            baseline = audit.quantize_waveform(w, design, audit.QuantizerSpec("baseline", design.adc_bits),
                                               purpose="comparison")
            self.assertEqual(out.configuration, design)
            self.assertEqual(out.codes.tobytes(), baseline.codes.tobytes())
            self.assertEqual(out.signal_mv.tobytes(), baseline.signal_mv.tobytes())
            self.assertEqual(w.signal_mv.tobytes(), before)
        np.testing.assert_array_equal(values, original)

    def test_immutable_and_independent(self):
        out = adc.BenchmarkWaveform(self.source, self.design)
        for array in (out.codes, out.signal_mv):
            self.assertFalse(np.shares_memory(array, self.source.signal_mv))
            with self.assertRaises(ValueError):
                array.setflags(write=True)
        with self.assertRaises(FrozenInstanceError):
            out.input_range_mv = (-5., 5.)

    def test_no_range_override(self):
        for key in ("input_range_mv", "policy_version", "candidate", "limit_mv"):
            with self.assertRaises(TypeError):
                adc.BenchmarkWaveform(self.source, self.design, **{key: 5})

    def test_no_adaptive_gain(self):
        for peak in (1., 10., 100.):
            x = np.full((5000, 1), peak)
            x[0, 0] = 1.
            out = adc.BenchmarkWaveform(ResampledWaveform(x, ("II",), 500), self.design)
            self.assertEqual(out.codes[0, 0], 140, "peak changed fixed code")
            self.assertEqual(out.codes[-1, 0], 140 if peak == 1. else 255, "peak changed fixed code")

    def test_invalid_design(self):
        class Other(AcquisitionConfig):
            pass
        with self.assertRaisesRegex(ValueError, "exact CL-006"):
            adc.BenchmarkWaveform(self.source, Other(("II",), 500, 8))
        object.__setattr__(self.design, "adc_bits", 9)
        with self.assertRaises(ValueError):
            adc.BenchmarkWaveform(self.source, self.design)

    def test_wrong_grid(self):
        for leads, hz in ((SETS[1], 500), (SETS[0], 250)):
            with self.assertRaisesRegex(ValueError, "metadata mismatch"):
                adc.BenchmarkWaveform(self.source, AcquisitionConfig(leads, hz, 8))

    def test_invalid_signal(self):
        object.__setattr__(self.source, "signal_mv", np.full((5000, 1), np.nan))
        with self.assertRaises(ValueError):
            adc.BenchmarkWaveform(self.source, self.design)

    def test_v1_still_rejects_benchmark(self):
        with self.assertRaises(ValueError):
            audit.load_specs(purpose="benchmark")
        with self.assertRaises(ValueError):
            audit.quantize_waveform(self.source, self.design, audit.QuantizerSpec("baseline", 8),
                                    purpose="benchmark")

    def test_missing_policy(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(adc, "POLICY", Path(temp)/"missing"):
            with self.assertRaisesRegex(ValueError, "Missing"):
                adc.BenchmarkWaveform(self.source, self.design)

    def test_drift_after_warmup(self):
        with tempfile.TemporaryDirectory() as temp:
            for key in ("POLICY", "MVP", "COMPARISON_POLICY"):
                path = Path(temp).resolve()/key
                path.write_bytes(getattr(adc, key).read_bytes())
                with patch.object(adc, key, path):
                    adc.BenchmarkWaveform(self.source, self.design)
                    path.write_bytes(path.read_bytes() + b" ")
                    with self.assertRaisesRegex(ValueError, "Unreviewed"):
                        adc.BenchmarkWaveform(self.source, self.design)

    def test_reject_unapproved_settings(self):
        policy = json.loads(adc.POLICY.read_bytes())
        for changes in ({"input_range_mv": [-5, 5]}, {"input_range_mv": [-20, 20]},
                        {"input_range_mv": [-10, 5]}, {"approval": None}, {"version": 1},
                        {"purpose": "candidate_comparison"}, {"per_design": {"L01-F500-B08": 5}},
                        {"input_range_mv": None}, {"input_range_mv": ["-10", "10"]}, {}):
            document = {**policy, **changes}
            if not changes:
                del document["input_range_mv"]
            with tempfile.TemporaryDirectory() as temp:
                path = Path(temp).resolve()/"policy.json"
                path.write_text(json.dumps(document))
                with patch.object(adc, "POLICY", path):
                    with self.assertRaisesRegex(ValueError, "Unreviewed"):
                        adc.load_benchmark_configurations()
                    with self.assertRaisesRegex(ValueError, "Unreviewed"):
                        adc.BenchmarkWaveform(self.source, self.design)

    def test_approval_independent_of_digest(self):
        policy = json.loads(adc.POLICY.read_bytes())
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp).resolve()/"policy.json"
            path.write_text(json.dumps({**policy, "approval": None}))
            with patch.object(adc, "POLICY", path), patch.object(
                    adc, "POLICY_SHA256", sha256(path.read_bytes()).hexdigest()):
                with self.assertRaisesRegex(ValueError, "approved common"):
                    adc.BenchmarkWaveform(self.source, self.design)

    def test_public_evidence_and_frozen_policy(self):
        archive = json.loads((ROOT/"docs/tasks/CL-008-training-audit.json").read_bytes())
        decision = archive["decision"]
        self.assertEqual(decision["input_range_mv"], [-10., 10.])
        self.assertEqual(decision["benchmark_designs"], 27)
        self.assertEqual(decision["policy_sha256"], sha256(adc.POLICY.read_bytes()).hexdigest())
        policy = json.loads(adc.POLICY.read_bytes())
        self.assertEqual(policy["input_range_mv"], [-10., 10.])
        self.assertEqual(policy["scope"], "all_27_configurations")
        self.assertEqual(policy["approval"], "D-075")
        expected_sha = "8298258ce05209bee9bbfafd59d63e1fdc2d2fc715438fa25df87e361d34ab85"
        agg = (json.dumps(archive["aggregate"], sort_keys=True, allow_nan=False,
                          separators=(",", ":")) + "\n").encode()
        self.assertEqual(sha256(agg).hexdigest(), expected_sha)
        self.assertEqual(policy["training_aggregate_sha256"], expected_sha)
        self.assertEqual(archive["aggregate_sha256"], expected_sha)
        self.assertEqual(archive["training_folds"], list(range(1, 9)))
        self.assertEqual(archive["aggregate"]["patients"], 14823)
        pins = archive["experiment"]["predecessor_sha256"]
        self.assertEqual(len(pins), 30)
        for name, digest in pins.items():
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(), digest)
        self.assertEqual(pins["configs/quantizer.json"], policy["comparison_policy_sha256"])
        self.assertEqual(pins["configs/mvp.json"], policy["mvp_sha256"])
        self.assertIsNone(json.loads(adc.COMPARISON_POLICY.read_bytes())["final_range_approval"])
