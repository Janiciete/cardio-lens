"""Smoke tests for the approved research design (not signal-processing validation)."""
import json
import unittest
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[1] / "configs" / "mvp.json"


class TestExperimentConfig(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    def test_folds_are_disjoint_and_complete(self):
        dataset = self.config["dataset"]
        groups = [
            set(dataset["training_folds"]),
            set(dataset["validation_folds"]),
            set(dataset["test_folds"]),
        ]
        self.assertEqual(set.union(*groups), set(range(1, 11)))
        self.assertEqual(sum(map(len, groups)), 10)

    def test_grid_size_and_lead_sets(self):
        acq = self.config["acquisition"]
        for count, leads in acq["lead_sets"].items():
            self.assertEqual(len(set(leads)), int(count))
        grid_size = (
            len(acq["lead_sets"])
            * len(acq["sampling_frequencies_hz"])
            * len(acq["adc_bits"])
        )
        self.assertEqual(grid_size, 27)
        self.assertEqual(grid_size, self.config["evaluation"]["target_core_configurations"])

    def test_reference_raw_data_rate(self):
        reference = self.config["acquisition"]["reference_configuration"]
        payload = reference["lead_count"] * reference["sampling_hz"] * reference["adc_bits"]
        self.assertEqual(payload, 96_000)

    def test_provisional_adc_range_is_valid(self):
        low, high = self.config["acquisition"]["input_range_mv"]
        self.assertLess(low, high)


if __name__ == "__main__":
    unittest.main()
