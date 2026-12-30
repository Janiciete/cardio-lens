"""Manually countable, synthetic clipping and pooled-error fixtures."""
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, call, patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cardiolens import clipping_audit as audit, dataset
from cardiolens.acquisition import AcquisitionConfig
from cardiolens.quantization import QuantizerSpec
from cardiolens.resampling import ResampledWaveform
from cardiolens.waveforms import Waveform

THREE = ("I", "II", "V2")


def group(name="baseline"):
    configs = tuple(AcquisitionConfig(THREE, 100, b) for b in (8, 12, 16))
    specs = tuple(QuantizerSpec(name, c.adc_bits) for c in configs)
    return audit.ClippingAccumulator(configs, specs)


def row(i, fold=1, patient=1):
    return dataset.Source(i, patient, fold, dataset.reference(i))


class AccountingTests(unittest.TestCase):
    def test_strict_endpoints_and_neighbors(self):
        for name, r in (("narrow", 5.), ("baseline", 10.), ("wide", 20.)):
            x = np.zeros((1000, 3))
            x[0] = -r, np.nextafter(-r, -np.inf), np.nextafter(-r, 0)
            x[1] = r, np.nextafter(r, np.inf), np.nextafter(r, 0)
            a = group(name)
            a.add(ResampledWaveform(x, THREE, 100))
            p = a.report()
            self.assertEqual([p[k] for k in ("low", "high", "at_low", "at_high")], [1]*4)
            self.assertEqual(p["clipped"], 2)
            self.assertEqual(p["leads"]["II"]["clipped_fraction"], 2 / 1000)
            self.assertEqual(p["leads"]["I"]["clipped_fraction"], 0)
            self.assertEqual(p["leads"]["V2"]["clipped_fraction"], 0)

    def test_asymmetric_endpoints_and_tails_by_lead(self):
        for name, r in (("narrow", 5.), ("baseline", 10.), ("wide", 20.)):
            with self.subTest(candidate=name):
                x = np.zeros((1000, 3))
                x[0] = -r, r, -r
                x[1] = -r - 1, r + 2, -r - 3
                x[2, 0] = -r
                a = group(name)
                a.add(ResampledWaveform(x, THREE, 100))
                p = a.report()
                fields = ("low", "high", "at_low", "at_high")
                self.assertEqual(tuple(p[k] for k in fields), (2, 1, 3, 1))
                expected = {"I": (1, 0, 2, 0), "II": (0, 1, 0, 1), "V2": (1, 0, 1, 0)}
                for lead, counts in expected.items():
                    self.assertEqual(tuple(p["leads"][lead][k] for k in fields), counts)
                self.assertEqual(p["clipped"], 3)
                for errors in p["errors"].values():
                    self.assertEqual(errors["in_range"]["samples"], 2997)

    def test_maximum_survives_reordering_and_clean_records(self):
        for order in ((9, 2, 0), (0, 9, 2), (2, 0, 9)):
            with self.subTest(order=order):
                a = group()
                for i, count in enumerate(order):
                    x = np.zeros((1000, 3))
                    x[:count, 0] = 11
                    a.add(ResampledWaveform(x, THREE, 100))
                    self.assertEqual(a.report()["max_record_fraction"], max(order[:i+1]) / 3000)
                self.assertEqual(a.report()["affected_fraction"], 2/3)

    def test_concentration_and_denominators(self):
        a = group()
        x = np.zeros((1000, 3))
        for i in (0, 1, 2):
            x[0, 0], x[1, 2] = (0, 0) if i == 0 else (-11, 10 + i)
            a.add(ResampledWaveform(x, THREE, 100))
        p = a.report()
        self.assertEqual((p["samples"], p["clipped"], p["affected"]), (9000, 4, 2))
        self.assertEqual(p["clipped_fraction"], 4/9000)
        self.assertEqual(p["affected_fraction"], 2/3)
        self.assertEqual(p["max_record_fraction"], 2/3000)
        self.assertEqual(p["max_above_mv"], 2)
        self.assertEqual(p["max_below_mv"], 1)
        self.assertEqual(p["leads"]["I"]["low"], 2)
        self.assertEqual(p["leads"]["V2"]["high"], 2)
        self.assertEqual(p["overrange"]["bias_mv"], -1/9000)
        self.assertEqual(p["overrange"]["mae_mv"], 5/9000)
        self.assertEqual(p["overrange"]["rmse_mv"], math.sqrt(7/9000))
        for metrics in p["errors"].values():
            self.assertEqual(metrics["in_range"]["samples"], 8996)

    def test_all_clipped_and_distinct_components(self):
        a = group()
        a.add(ResampledWaveform(np.full((1000, 3), 12.), THREE, 100))
        p = a.report()
        self.assertEqual(p["clipped_fraction"], 1.)
        self.assertEqual(p["overrange"]["bias_mv"], -2)
        for bits in (8, 12, 16):
            e = p["errors"][f"L03-F100-B{bits:02d}"]
            self.assertEqual(e["in_range"], dict(samples=0, bias_mv=None, mae_mv=None,
                                                  rmse_mv=None, max_abs_mv=None))
            half = 10 / 2**bits
            for metric in ("mae_mv", "rmse_mv", "max_abs_mv"):
                self.assertEqual(e["granular"][metric], half)
                self.assertEqual(e["total"][metric], 2 + half)
            self.assertEqual(e["total"]["bias_mv"], -2 - half)

    def test_zero_clipping(self):
        a = group()
        a.add(ResampledWaveform(np.zeros((1000, 3)), THREE, 100))
        p = a.report()
        self.assertEqual((p["clipped"], p["affected"], p["overrange"]["max_abs_mv"]), (0, 0, 0.))
        for e in p["errors"].values():
            self.assertEqual(e["total"], e["in_range"])
            self.assertEqual(e["total"], e["granular"])

    def test_unequal_batches_pool_squares(self):
        for batches in (([0., 0., 0.], [4.]), ([4., 0.], [0., 0.])):
            t = audit.ErrorTotals()
            for batch in batches:
                t.add(np.array(batch))
            self.assertEqual(t.report(), dict(samples=4, bias_mv=1., mae_mv=1.,
                                               rmse_mv=2., max_abs_mv=4.))

    def test_full_stream_compared_with_pooled_errors(self):
        a = group()
        x = np.zeros((2, 1000, 3))
        x[0, :500] = -15.
        x[1, 5] = 0.25
        x[1, 6] = 12., -10., 10.
        for record in x:
            a.add(ResampledWaveform(record, THREE, 100))
        e = a.report()["errors"]["L03-F100-B08"]
        expected = np.full_like(x, 10 / 256)
        expected[0, :500] = -10 + 10 / 256
        expected[1, 5] = 3.5 * 20 / 256
        expected[1, 6] = 9.9609375, -9.9609375, 9.9609375
        total = expected - x
        inside = (x >= -10) & (x <= 10)
        self.assertEqual(inside.sum(), 4499)
        for name, error in (("total", total), ("in_range", total[inside]),
                            ("granular", expected - np.clip(x, -10, 10))):
            measured = e[name]
            self.assertEqual(measured["samples"], error.size)
            np.testing.assert_allclose(
                [measured[k] for k in ("bias_mv", "mae_mv", "rmse_mv", "max_abs_mv")],
                [error.mean(), abs(error).mean(), np.sqrt((error**2).mean()), abs(error).max()],
                rtol=1e-12, atol=1e-12)

    def test_empty_and_overflow_rejected(self):
        with self.assertRaises(ValueError):
            group().report()
        for x in (np.nan, np.inf, 1e300):
            with self.assertRaises((ValueError, FloatingPointError)):
                audit.ErrorTotals().add(np.array([x]))

    def test_incomplete_or_inconsistent_grid(self):
        pairs = group().pairs
        configs, specs = zip(*pairs)
        for bad in ((), specs[:-1], specs[::-1], specs[:2] + (QuantizerSpec("wide", 16),)):
            with self.assertRaises(ValueError):
                audit.ClippingAccumulator(configs, bad)

    def test_single_tail_events_and_failed_update(self):
        a = group()
        with self.assertRaises(ValueError):
            a.add(np.zeros((1000, 3)))
        for i in (-1, 1):
            x = np.zeros((1000, 3))
            x[0, 0] = 11 * i
            a.add(ResampledWaveform(x, THREE, 100))
            p = a.report()
            self.assertEqual(p["low"], 1)
            self.assertEqual(p["high"], int(i == 1))
            self.assertEqual(p["recordings"], p["clipped"])


class PartitionTests(unittest.TestCase):
    def rejected(self, rows, n=2, patients=1):
        decoder = Mock(side_effect=AssertionError("Decode attempted before roster validation"))
        with self.assertRaises(ValueError):
            audit.compare_training(rows, decoder, expected_records=n, expected_patients=patients)
        decoder.assert_not_called()

    def test_nontraining_never_decoded(self):
        for fold in (0, 9, 10, 11, True, 1.0):
            with self.subTest(fold=fold):
                self.rejected([row(1), row(2, fold)])

    def test_protected_folds_alone_and_with_distinct_patients(self):
        for fold in (9, 10):
            protected = row(2, fold, patient=2)
            for rows in ([protected], [row(1), protected], [protected, row(1)]):
                with self.subTest(fold=fold, rows=rows):
                    self.rejected(rows, n=len(rows), patients=len(rows))

    def test_training_partition_cannot_override_protected_fold(self):
        class Misclassified(dataset.Source):
            partition = "train"
        for fold in (9, 10):
            with self.subTest(fold=fold):
                self.rejected([Misclassified(1, 1, fold, dataset.reference(1))], n=1)

    def test_each_training_fold_is_accepted(self):
        # Check each permitted fold in isolation before exercising all eight together.
        rows = [row(i, fold=i, patient=i) for i in range(1, 9)]
        for source in rows:
            with self.subTest(fold=source.fold):
                self.assertEqual(audit._training_roster([source], 1, 1), (source,))
        decode = Mock(return_value=Waveform(np.zeros((5000, 12))))
        reports = audit.compare_training(rows, decode, expected_records=8, expected_patients=8)
        self.assertEqual(decode.call_args_list, [call(source) for source in rows])
        self.assertEqual([p["recordings"] for p in reports], [8] * 27)

    def test_patient_identifiers_must_be_positive_integers(self):
        for patient in (True, False, 1.0, np.int64(1), "1", None, 0, -1):
            with self.subTest(patient=patient):
                self.rejected([row(1, patient=patient)], n=1)

    def test_patient_count_and_fold_consistency_are_separate(self):
        self.rejected([row(1), row(2, 2)], patients=1)
        self.rejected([row(1), row(2, patient=2)], patients=1)
        self.rejected([row(1), row(2)], patients=2)

    def test_decoder_order_and_individual_contributions(self):
        rows = [row(3), row(1), row(2)]

        def fixture(source):
            x = np.zeros((5000, 12))
            # Distinct counts and polarities in lead II on the untouched 500 Hz grid.
            x[:2 ** source.ecg_id, 1] = -12 if source.ecg_id == 1 else 12
            return Waveform(x)

        decode = Mock(side_effect=fixture)
        reports = audit.compare_training(rows, decode, expected_records=3, expected_patients=1)
        self.assertEqual(decode.call_args_list, [call(source) for source in rows])
        p, = [p for p in reports if p["candidate"] == "baseline"
              and p["sampling_hz"] == 500 and list(p["leads"]) == ["II"]]
        self.assertEqual((p["low"], p["high"], p["clipped"], p["affected"]), (2, 12, 14, 3))
        self.assertEqual(p["max_record_fraction"], 8/5000)
        self.assertEqual(p["overrange"]["bias_mv"], (2 * 2 - 12 * 2) / 15000)

    def test_per_lead_denominators_on_every_grid(self):
        leads = ("I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6")
        expected = {(candidate, rate, subset)
                    for candidate in ("narrow", "baseline", "wide")
                    for rate in (100, 250, 500) for subset in (("II",), THREE, leads)}
        # Constant levels stay well outside all ranges, including after filtering.
        def fixture(source):
            return Waveform(np.full((5000, 12), -25. if source.ecg_id == 1 else 0.))

        reports = audit.compare_training([row(1), row(2)], fixture,
                                         expected_records=2, expected_patients=1)
        for p in reports:
            key = (p["candidate"], p["sampling_hz"], tuple(p["leads"]))
            self.assertIn(key, expected)
            expected.remove(key)
            n = 2 * 10 * key[1]
            self.assertEqual(p["samples"], n * len(key[2]))
            self.assertEqual(sum(v["samples"] for v in p["leads"].values()), p["samples"])
            for lead in key[2]:
                v = p["leads"][lead]
                self.assertEqual(v["samples"], n)
                self.assertEqual((v["low"], v["high"]), (n // 2, 0))
                self.assertEqual(v["clipped_fraction"], (v["low"] + v["high"]) / n)
        self.assertFalse(expected)

    def test_mismatched_partition_even_for_training_fold(self):
        class Wrong(dataset.Source):
            partition = "validation"
        self.rejected([row(1), Wrong(2, 1, 1, dataset.reference(2))])

    def test_missing_duplicate_conflicting_or_invalid_roster(self):
        for rows in ([], [row(1)], [row(1), row(1)], [row(1), row(2, 2)],
                     [row(1), row(2, patient=2)], [row(1), row(2, patient=0)],
                     [row(1), dataset.Source(2, 1, 1, "../bad")]):
            self.rejected(rows)

    def test_streaming_grid_reuse_and_counts(self):
        decoder = Mock(return_value=Waveform(np.zeros((5000, 12))))
        with patch.object(audit, "select_leads", wraps=audit.select_leads) as select, \
                patch.object(audit, "resample_waveform", wraps=audit.resample_waveform) as sample:
            reports = audit.compare_training([row(1), row(2)], decoder, expected_records=2,
                                             expected_patients=1)
        self.assertEqual((decoder.call_count, select.call_count, sample.call_count), (2, 6, 18))
        self.assertEqual(len(reports), 27)
        self.assertEqual(len({(p["candidate"], k) for p in reports for k in p["errors"]}), 81)
        for p in reports:
            self.assertEqual(p["samples"], 20 * p["sampling_hz"] * len(p["leads"]))
            self.assertEqual(p["affected"], 0)
            self.assertEqual(len(p["errors"]), 3)
        self.assertEqual(sum(p["samples"] for p in reports), 816000)

    def test_decode_failure_aborts(self):
        with self.assertRaisesRegex(ValueError, "invented failure"):
            audit.compare_training([row(1)], Mock(side_effect=ValueError("invented failure")),
                                   expected_records=1, expected_patients=1)
