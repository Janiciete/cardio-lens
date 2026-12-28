"""CL-006 protocol examples independent of the production grid constants."""
from copy import deepcopy
from dataclasses import FrozenInstanceError
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cardiolens.acquisition import AcquisitionConfig, enumerate_configurations, load_configurations

MVP = ROOT / "configs/mvp.json"
FULL = ("I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6")
SUBSETS = (("II",), ("I", "II", "V2"), FULL)


class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads(MVP.read_text(encoding="utf-8"))
        self.acq = self.document["acquisition"]

    def test_all_expected_combinations_in_numeric_order(self):
        expected = []
        for leads in SUBSETS:
            for rate in (100, 250, 500):
                for bits in (8, 12, 16):
                    expected.append((leads, rate, bits))
        actual = load_configurations(MVP)
        self.assertEqual([(c.leads, c.sampling_hz, c.adc_bits) for c in actual], expected)
        self.assertEqual(len(actual), 27)
        self.assertEqual(len(set(actual)), 27)

    def test_identifiers_and_simulated_reference(self):
        configs = load_configurations()
        ids = [c.config_id for c in configs]
        self.assertEqual(len(set(ids)), 27)
        self.assertEqual(ids[0], "L01-F100-B08")
        self.assertEqual(ids[13], "L03-F250-B12")
        self.assertEqual(ids[-1], "L12-F500-B16")
        for c in configs:
            self.assertEqual(c.lead_count, len(c.leads))
            self.assertEqual(c.config_id, "L%02d-F%03d-B%02d" % (
                len(c.leads), c.sampling_hz, c.adc_bits))
        self.assertEqual(configs[-1], AcquisitionConfig(FULL, 500, 16))
        self.assertTrue(self.acq["preserve_unmodified_source_reference"])

    def test_repeatable_without_mutating_input(self):
        original = deepcopy(self.document)
        self.assertEqual(enumerate_configurations(self.document), load_configurations())
        self.assertEqual(enumerate_configurations(self.document), load_configurations())
        self.assertEqual(self.document, original)
        self.assertEqual(json.loads(MVP.read_text(encoding="utf-8")), original)

    def test_equivalent_json_order(self):
        self.acq["lead_sets"] = dict(reversed(self.acq["lead_sets"].items()))
        self.acq["sampling_frequencies_hz"].reverse()
        self.acq["adc_bits"] = [12, 16, 8]
        self.document["acquisition"] = dict(reversed(self.acq.items()))
        self.assertEqual(enumerate_configurations(self.document), load_configurations())

    def test_immutable_configuration_and_grid(self):
        grid = load_configurations()
        self.assertIsInstance(grid, tuple)
        with self.assertRaises(FrozenInstanceError):
            grid[0].adc_bits = 16
        with self.assertRaises(TypeError):
            grid[0].leads[0] = "I"

    def test_direct_constructor_rejects_unsupported_values(self):
        for args in [(["II"], 100, 8), (("I",), 100, 8), (("II",), 100.0, 8),
                     (("II",), 125, 8), (FULL, 500, 10), (FULL, 500, 16.0),
                     (FULL, True, 16), (FULL, 500, "16")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                AcquisitionConfig(*args)

    def test_duplicate_json_keys_even_with_same_value(self):
        original = MVP.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.json"
            for name, value in [("acquisition", "{}"), ("1", '["II"]'), ("adc_bits", "16")]:
                key = json.dumps(name) + ":"
                path.write_text(original.replace(key, f"{key}{value}, {key}", 1), encoding="utf-8")
                with self.subTest(key=name), self.assertRaisesRegex(ValueError, "Duplicate JSON"):
                    load_configurations(path)

    def test_malformed_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_configurations(path)

    def test_missing_or_unexpected_acquisition_field(self):
        for name in self.acq:
            malformed = deepcopy(self.document)
            del malformed["acquisition"][name]
            with self.subTest(name=name), self.assertRaises(ValueError):
                enumerate_configurations(malformed)
        self.acq["other_design"] = True
        with self.assertRaises(ValueError):
            enumerate_configurations(self.document)

    def test_invalid_root_or_sections(self):
        for bad in [None, [], {}, *({**self.document, k: []} for k in
                                    ("dataset", "evaluation", "acquisition"))]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                enumerate_configurations(bad)

    def test_duplicate_missing_extra_or_wrong_factor_levels(self):
        for field, cases in (
            ("sampling_frequencies_hz", [[100, 100, 500], [250, 500], [100, 250, 500, 750],
                                         [125, 250, 500], [100.0, 250, 500], ["100", 250, 500]]),
            ("adc_bits", [[8, 12, 12], [8, 12], [8, 12, 16, 16], [8, 10, 16],
                          [8, 12.5, 16], [True, 12, 16], [8, 12, "16"], None, {}]),
        ):
            for value in cases:
                bad = deepcopy(self.document)
                bad["acquisition"][field] = value
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    enumerate_configurations(bad)

    def test_invalid_lead_sets(self):
        sets = self.acq["lead_sets"]
        for value in [None, [], {"1": ["II"]}, {**sets, "2": ["I", "II"]},
                      {**sets, "1": "II"}, {**sets, "1": ["I"]}, {**sets, "3": ["II"]},
                      {**sets, "3": ["I", "I", "V2"]}, {**sets, "3": ["I", "II", "V1"]},
                      {**sets, "3": ["II", "I", "V2"]}, {**sets, "12": list(reversed(FULL))}]:
            self.acq["lead_sets"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                enumerate_configurations(self.document)

    def test_wrong_reference_or_preservation_policy(self):
        field = "reference_configuration"
        ref = self.acq[field]
        for value in [None, {}, {**ref, "lead_count": 3}, {**ref, "sampling_hz": 250},
                      {**ref, "adc_bits": 16.0}, {**ref, "extra": 1}]:
            self.acq[field] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                enumerate_configurations(self.document)
        self.acq[field] = ref
        for value in (False, 1):
            self.acq["preserve_unmodified_source_reference"] = value
            with self.assertRaises(ValueError):
                enumerate_configurations(self.document)

    def test_inconsistent_source_grid_size_or_range_metadata(self):
        for section, key, bad in [
            ("dataset", "name", "other"), ("dataset", "version", "1.0.2"),
            ("dataset", "reference_sampling_hz", 100), ("dataset", "duration_seconds", 10.0),
            ("evaluation", "target_core_configurations", 26),
            ("evaluation", "target_core_configurations", 27.0),
            ("acquisition", "input_range_mv", [-9, 9]),
            ("acquisition", "input_range_status", "final"),
        ]:
            doc = deepcopy(self.document)
            doc[section][key] = bad
            with self.subTest(field=key, value=bad), self.assertRaises(ValueError):
                enumerate_configurations(doc)
