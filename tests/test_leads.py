"""CL-006 synthetic channel identities and an invented, local WFDB integration."""
from dataclasses import FrozenInstanceError, replace
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cardiolens import dataset, waveforms
from cardiolens.acquisition import load_configurations
from cardiolens.leads import SelectedWaveform, select_leads

FULL = ("I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6")
COLUMNS = {("II",): [1], ("I", "II", "V2"): [0, 1, 7], FULL: list(range(12))}


class LeadTests(unittest.TestCase):
    def setUp(self):
        # Distinct values along both axes. Include negative zero for bitwise checks.
        signal = np.arange(60000, dtype=np.float64).reshape(5000, 12) - 30000
        signal[0, 1] = -0.0
        self.source = waveforms.Waveform(signal)

    def test_exact_values_order_shape_and_units(self):
        for names, columns in COLUMNS.items():
            with self.subTest(names=names):
                result = select_leads(self.source, names)
                self.assertIsInstance(result, SelectedWaveform)
                self.assertEqual(result.lead_names, names)
                self.assertEqual(result.signal_mv.shape, (5000, len(names)))
                self.assertEqual(result.signal_mv.dtype, np.float64)
                for position, column in enumerate(columns):
                    self.assertEqual(result.signal_mv[:, position].tobytes(),
                                     self.source.signal_mv[:, column].tobytes())

    def test_all_targets_preserve_actual_metadata_and_values(self):
        for design in load_configurations():
            with self.subTest(config_id=design.config_id):
                result = select_leads(self.source, design.leads)
                self.assertEqual((result.sampling_hz, result.duration_seconds), (500, 10))
                self.assertFalse(hasattr(result, "adc_bits"))
                self.assertFalse(hasattr(result, "config_id"))
                self.assertEqual(result.signal_mv.tobytes(),
                                 self.source.signal_mv[:, COLUMNS[design.leads]].tobytes())

    def test_outputs_are_read_only_and_independent(self):
        original = self.source.signal_mv.tobytes()
        for names in COLUMNS:
            with self.subTest(names=names):
                result = select_leads(self.source, names)
                other = select_leads(self.source, names)
                self.assertFalse(np.shares_memory(result.signal_mv, self.source.signal_mv))
                self.assertFalse(np.shares_memory(result.signal_mv, other.signal_mv))
                self.assertEqual(result.signal_mv.tobytes(), other.signal_mv.tobytes())
                self.assertFalse(result.signal_mv.flags.writeable)
                with self.assertRaises(ValueError):
                    result.signal_mv[0, 0] = 1
                with self.assertRaises(ValueError):
                    result.signal_mv.setflags(write=True)
                with self.assertRaises(FrozenInstanceError):
                    result.sampling_hz = 100
                self.assertTrue(self.source.signal_mv.flags.writeable)
                self.assertEqual(self.source.signal_mv.tobytes(), original)

    def test_source_mutation_cannot_change_selection(self):
        for names in COLUMNS:
            result = select_leads(self.source, names)
            before = result.signal_mv.tobytes()
            self.source.signal_mv[0] += 1
            self.assertEqual(result.signal_mv.tobytes(), before)

    def test_read_only_noncontiguous_source(self):
        data = np.asfortranarray(self.source.signal_mv)
        data.setflags(write=False)
        result = select_leads(waveforms.Waveform(data), ("II",))
        np.testing.assert_array_equal(result.signal_mv[:, 0], data[:, 1])
        self.assertFalse(data.flags.writeable)

    def test_selected_waveform_cannot_impersonate_original(self):
        selection = select_leads(self.source, FULL)
        self.assertNotIsInstance(selection, waveforms.Waveform)
        for bad in (selection, self.source.signal_mv, None):
            with self.assertRaises(ValueError):
                select_leads(bad, ("II",))

    def test_invalid_selection_fails_without_source_changes(self):
        original = self.source.signal_mv.tobytes()
        for names in (None, (), "II", ["II"], ("I",), ("ii",), ("AVR",), ("II", "II"),
                      ("I", "II", "V1"), ("II", "I", "V2"), ("I", "II", None), FULL[::-1]):
            with self.subTest(names=names), self.assertRaises(ValueError):
                select_leads(self.source, names)
        self.assertEqual(self.source.signal_mv.tobytes(), original)

    def test_invalid_source_names_even_for_single_lead(self):
        for names in (None, list(FULL), ("II",), FULL[:-1], FULL[:-1] + ("V5",), FULL[::-1],
                      FULL[:3] + ("AVR",) + FULL[4:], FULL[:-1] + ("unknown",)):
            with self.subTest(names=names), self.assertRaises(ValueError):
                select_leads(replace(self.source, lead_names=names), ("II",))

    def test_invalid_timing(self):
        for field, value in (("sampling_hz", 250), ("sampling_hz", 500.0),
                             ("duration_seconds", 9), ("duration_seconds", "10")):
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                select_leads(replace(self.source, **{field: value}), FULL)

    def test_invalid_shapes(self):
        for shape in ((5000,), (5000, 1), (5000, 11), (4999, 12), (12, 5000), (5000, 12, 1)):
            with self.subTest(shape=shape), self.assertRaises(ValueError):
                select_leads(waveforms.Waveform(np.zeros(shape)), FULL)

    def test_invalid_array_or_dtype(self):
        for data in [None, [], np.ma.array(self.source.signal_mv, mask=True),
                     np.zeros((5000, 12), dtype=np.float32), np.zeros((5000, 12), dtype=int)]:
            with self.assertRaises(ValueError):
                select_leads(waveforms.Waveform(data), ("II",))

    def test_nonfinite_even_in_unselected_channel(self):
        for invalid in (np.nan, np.inf, -np.inf):
            self.source.signal_mv[-1, -1] = invalid
            with self.subTest(value=invalid), self.assertRaises(ValueError):
                select_leads(self.source, ("II",))

    def test_direct_selected_waveform_construction(self):
        data = self.source.signal_mv[:, 1:2]
        result = SelectedWaveform(data, ("II",))
        self.assertFalse(np.shares_memory(result.signal_mv, data))
        self.assertFalse(result.signal_mv.flags.writeable)
        with self.assertRaises(ValueError):
            SelectedWaveform(data, FULL)
        with self.assertRaises(ValueError):
            SelectedWaveform(data, ("II",), sampling_hz=100)

    def test_summary_omits_voltage_samples(self):
        result = select_leads(self.source, FULL)
        self.assertNotIn("signal_mv", repr(result))
        self.assertNotIn("array(", repr(result))

    def test_real_wfdb_decoder_with_invented_calibration(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            row = dataset.Recording(101, 23, 1, dataset.reference(101), (1, 0, 0, 0, 0))
            base = root / row.filename_hr
            base.parent.mkdir(parents=True)
            header, data = base.with_suffix(".hea"), base.with_suffix(".dat")
            lines = [f"{base.name} 12 500 5000"]
            raw = np.empty((5000, 12), dtype="<i2")
            expected = np.empty((5000, 12), dtype=np.float64)
            for j, name in enumerate(FULL):
                gain, baseline = 100 + j, -10 - j
                expected[:, j] = (np.arange(5000) % 3 - 1) * (j + 1)
                raw[:, j] = expected[:, j] * gain + baseline
                lines.append(f"{data.name} 16 {gain}({baseline})/mV 16 0 0 0 0 {name.upper()}")
            header.write_text("\n".join(lines) + "\n", encoding="ascii")
            raw.tofile(data)

            def hashes():
                return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (header, data)}

            before = hashes()
            original = waveforms.load_waveform(root, row, before)
            for names, columns in COLUMNS.items():
                result = select_leads(original, names)
                np.testing.assert_array_equal(result.signal_mv, expected[:, columns])
            np.testing.assert_array_equal(original.signal_mv, expected)
            self.assertEqual(hashes(), before)
