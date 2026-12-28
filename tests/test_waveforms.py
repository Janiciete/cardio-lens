"""Decode invented WFDB format-16 fixtures with the installed WFDB library."""
from dataclasses import replace
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cardiolens import dataset as ds, waveforms as wf


class WaveformTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raw = Path(temp.name).resolve()
        self.row = ds.Recording(101, 23, 1, ds.reference(101), (1, 0, 0, 0, 0))
        self.base = self.raw / self.row.filename_hr
        self.base.parent.mkdir(parents=True)
        self.header = self.base.with_suffix(".hea")
        self.data = self.base.with_suffix(".dat")
        self.names = [name.upper() for name in wf.LEADS]
        self.lines = [f"{self.base.name} 12 500 5000"]
        self.values = np.zeros(wf.SHAPE, dtype="<i2")
        for j, name in enumerate(self.names):
            self.lines.append(f"{self.data.name} 16 {200+j}.0(-10)/mV 16 0 0 0 0 {name}")
            self.values[9, j] = 200 + j - 10
        self.values.tofile(self.data)
        self.write_header()

    def write_header(self):
        self.header.write_text("\n".join(self.lines) + "\n", encoding="ascii")

    def hashes(self):
        return {str(p.relative_to(self.raw)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (self.header, self.data)}

    def load(self):
        return wf.load_waveform(self.raw, self.row, self.hashes())

    def test_real_decoder_uses_per_channel_gain_and_baseline_once(self):
        record = self.load()
        self.assertEqual(record.lead_names, wf.LEADS)
        self.assertEqual(record.signal_mv.shape, (5000, 12))
        self.assertEqual(record.signal_mv.dtype, np.float64)
        np.testing.assert_array_equal(record.signal_mv[9], np.ones(12))
        self.assertEqual(record.signal_mv[0, 0], 0.05)
        self.assertEqual(record.sampling_hz, 500)
        self.assertEqual(record.duration_seconds, 10)

    def test_canonical_lead_names(self):
        for old, new in wf.ALIASES.items():
            self.header.write_text(self.header.read_text().replace(old, new))
        self.assertEqual(self.load().lead_names, wf.LEADS)

    def test_missing_value_sentinel(self):
        self.values[5, 7] = -32768
        self.values.tofile(self.data)
        with self.assertRaisesRegex(ds.AuditError, "nonfinite"):
            self.load()

    def test_paths_rejected_before_decode(self):
        for fake in ("../a", str(self.base), self.row.filename_hr.replace("500", "100"),
                     ds.reference(102), "https://invalid.example/x", self.row.filename_hr + ".dat"):
            with self.subTest(fake=fake), self.assertRaises(ds.AuditError):
                wf.load_waveform(self.raw, replace(self.row, filename_hr=fake), self.hashes())

    def test_symlinked_file_and_parent(self):
        checks = self.hashes()
        for p in (self.data, self.header, self.base.parent):
            original = p.with_name("moved")
            p.rename(original)
            p.symlink_to(original)
            with self.assertRaisesRegex(ds.AuditError, "unsafe_local_path"):
                wf.load_waveform(self.raw, self.row, checks)
            p.unlink()
            original.rename(p)

    def test_unsafe_or_unsupported_headers_before_decode(self):
        original = self.header.read_text()
        for old, new in ((self.data.name, "../other.dat"), (self.data.name, "/other.dat"),
                         (self.data.name, "wrong.dat"), (" 16 ", " 16:2 "), (" 16 ", " 16x2 "),
                         (" 16 ", " 16+4 "), (" 12 500", " 11 500"), (" 500 ", " 100 "),
                         (" 5000", " 4999"), ("_hr 12", "_hr/2 12"), (" AVR", " avr"),
                         (" V2", " V1"), (" V2", ""), ("_hr 12", "_wrong 12")):
            self.header.write_text(original.replace(old, new, 1))
            with self.subTest(new=new), patch.object(wf.wfdb, "rdrecord") as decode:
                with self.assertRaises(ds.AuditError):
                    self.load()
                decode.assert_not_called()

    def test_no_channel_reordering(self):
        self.lines[1], self.lines[2] = self.lines[2], self.lines[1]
        self.write_header()
        with self.assertRaisesRegex(ds.AuditError, "lead_order"):
            self.load()

    def test_missing_channel(self):
        self.lines.pop()
        self.write_header()
        with self.assertRaisesRegex(ds.AuditError, "dimensions"):
            self.load()

    def test_no_wfdb_defaults(self):
        original = self.header.read_text()
        for bad in ("200/mV", "200(-10)", "0(0)/mV", "(-10)/mV", "200(0)/V", "200(0)/uV",
                    "nan(0)/mV", "-200(0)/mV", "200(0.2)/mV", "200(99999)/mV", "1e400(0)/mV"):
            self.header.write_text(original.replace("200.0(-10)/mV", bad, 1))
            with self.subTest(bad=bad), patch.object(wf.wfdb, "rdrecord") as decode:
                with self.assertRaises(ds.AuditError):
                    self.load()
                decode.assert_not_called()

    def test_truncated_data_even_with_matching_hash(self):
        self.data.write_bytes(b"")
        with self.assertRaisesRegex(ds.AuditError, "data_length"):
            self.load()

    def test_missing_pair_member(self):
        checks = self.hashes()
        self.data.unlink()
        with self.assertRaisesRegex(ds.AuditError, "missing_waveform_file"):
            wf.load_waveform(self.raw, self.row, checks)

    def test_checksum_before_decoder(self):
        for key in self.hashes():
            checks = self.hashes()
            checks[key] = "0" * 64
            with patch.object(wf.wfdb, "rdrecord") as decode:
                with self.assertRaisesRegex(ds.AuditError, "publisher_checksum"):
                    wf.load_waveform(self.raw, self.row, checks)
                decode.assert_not_called()

    def test_independent_decoded_contract(self):
        for name, bad in (("fs", 100), ("n_sig", 11), ("sig_len", 4999), ("units", ["V"] * 12),
                          ("adc_gain", [1] * 12), ("baseline", [0] * 12), ("sig_name", []),
                          ("p_signal", np.zeros((12, 5000))),
                          ("p_signal", np.zeros(wf.SHAPE, dtype=np.float32)),
                          ("p_signal", np.full(wf.SHAPE, np.inf))):
            decoded = wf.wfdb.rdrecord(str(self.base))
            setattr(decoded, name, bad)
            with self.subTest(field=name), patch.object(wf.wfdb, "rdrecord", return_value=decoded):
                with self.assertRaises(ds.AuditError):
                    self.load()
