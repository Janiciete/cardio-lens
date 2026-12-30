"""Offline CL-008B tests. Every dataset path points inside a fresh temporary root."""
from contextlib import redirect_stderr
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import audit_training_clipping as cli


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class InterfaceTests(unittest.TestCase):
    def test_arguments(self):
        both = ["--confirm-local-only", "--confirm-authorized"]
        for args in ([], ["--audit"], ["--audit", both[0]], ["--audit", both[1]],
                     ["--audit", "--preflight", *both], ["--a", *both],
                     ["--audit", "--partition", "test", *both]):
            with patch.object(sys, "argv", ["cli", *args]), patch.object(cli, "execute") as run, \
                    redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                cli.main()
            run.assert_not_called()

    def test_checkpoint(self):
        m1, pins = cli.checkpoint()
        self.assertEqual(m1["status"], "accepted")
        self.assertEqual(m1["integrity"]["index_sha256"],
                         "3e4842fad72ea6e9b6f6b6235195c14eccf82cd19ebac582990f3ade392a6e4a")
        for name in (cli.PHASE_A, cli.R1, "configs/mvp.json", "configs/quantizer.json",
                     "src/cardiolens/quantization.py", "src/cardiolens/resampling.py"):
            self.assertEqual(pins[name], digest(cli.ROOT / name))

    def test_changed_anchor(self):
        with patch.dict(cli.PINS, {cli.R1: "0"*64}), self.assertRaisesRegex(
                ValueError, "input_fingerprint"):
            cli.checkpoint()


class LocalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.root = root
        self.raw = root / "data/raw" / cli.predecessor.RELEASE
        self.local = root / "data/processed" / cli.predecessor.RELEASE
        self.reports = root / "data/manifests"
        self.baseline = self.reports / cli.BASELINE
        for path in (self.local / "cl-005", self.raw / "records500/00000", self.reports):
            path.mkdir(parents=True)
        for name in cli.CODE:
            (root / name).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(cli.ROOT / name, root / name)
        self.enterContext(patch.object(cli, "ROOT", root))
        self.enterContext(patch.object(cli, "git", return_value="data/README.md"))
        self.enterContext(patch.object(cli.predecessor, "implementation", return_value={}))
        self.enterContext(patch.object(cli.audit, "RECORDS", 1))
        self.enterContext(patch.object(cli.audit, "PATIENTS", 1))
        self.enterContext(patch.object(cli.predecessor.acquisition, "COUNT", 1))
        self.enterContext(patch.object(cli.shutil, "disk_usage",
                                       return_value=SimpleNamespace(free=20 * 2**30)))
        self.enterContext(patch("builtins.print"))
        self.fixture()
        self.enterContext(patch.object(cli, "checkpoint", return_value=(self.m1, {})))
        self.reader = cli.waveforms.load_waveform
        self.decode = self.enterContext(patch.object(cli.waveforms, "load_waveform",
                                                     wraps=self.reader))

    def fixture(self):
        base = self.raw / "records500/00000/00001_hr"
        self.binary = base.with_suffix(".dat")
        self.binary.write_bytes(bytes(120000))
        lines = ["00001_hr 12 500 5000"] + [
            f"00001_hr.dat 16 275(1)/mV 16 0 0 0 0 {lead}" for lead in cli.waveforms.LEADS]
        base.with_suffix(".hea").write_text("\n".join(lines) + "\n")
        for name in cli.predecessor.acquisition.ROOT_FILES:
            (self.raw / name).write_text("private_fixture")
        sums = self.raw / "SHA256SUMS.txt"
        sums.write_text("".join(f"{digest(p)}  {p.relative_to(self.raw)}\n"
                                for p in self.raw.rglob("*") if p.is_file())
                        + "".join("0"*64 + f"  records100/00000/00001_lr.{ext}\n"
                                  for ext in ("dat", "hea")))
        self.index = self.local / "cl-005/index.csv"
        self.index.write_text("ecg_id,patient_id,strat_fold,partition,filename_hr,NORM,MI,STTC,CD,HYP\n"
                              "1,759823,1,train,records500/00000/00001_hr,1,0,0,0,0\n")
        runs = {}
        for task, prefix, filename, folder in (
                ("CL-003", "ptb-xl-1.0.3", "ptb-xl-1.0.3.json", None),
                ("CL-004", "cl-004", "cl-004-label-audit.json", self.local),
                ("CL-005", "cl-005", "cl-005-dataset-audit.json", self.local / "cl-005")):
            original = self.reports / filename
            original.write_text(task)
            if folder:
                (folder / "audit.sha256").write_text(digest(original) + "\n")
            for key in ("a", "b"):
                (self.reports / f"{prefix}-verify-{key}.json").write_text(key)
            runs[task] = dict(original_manifest_sha256=digest(original),
                              accepted_verification_id="a", run_id="b",
                              accepted_verification_sha256=hashlib.sha256(b"a").hexdigest(),
                              manifest_sha256=hashlib.sha256(b"b").hexdigest())
        self.m1 = dict(designated_verifications=runs, source=dict(publisher_index_sha256=digest(sums)),
                       integrity=dict(index_sha256=digest(self.index), label_outputs_sha256={},
                                      metadata_sha256={}))

    def test_preflight(self):
        before = set(self.root.rglob("*"))
        result = cli.execute("preflight")
        self.assertEqual(result["status"], "preflight_passed")
        self.assertEqual(set(self.root.rglob("*")), before)
        self.decode.assert_not_called()

    def test_real_decoder_on_invented_pair_and_privacy(self):
        start = set(self.root.rglob("*"))
        summary = cli.execute("audit")
        fingerprint = digest(self.baseline)
        self.assertEqual(summary["report_sha256"], fingerprint)
        verified = cli.execute("verify-only", fingerprint)
        self.assertTrue(verified["independent_replay"])
        self.assertEqual(self.decode.call_count, 2)
        path = self.reports / verified["report"]
        self.assertEqual(set(self.root.rglob("*")) - start, {self.baseline, path})
        self.assertEqual(verified["report_sha256"], digest(path))
        self.assertEqual(digest(self.baseline), fingerprint)
        self.assertEqual(verified["audit_run_id"], summary["run_id"])
        self.assertNotEqual(verified["run_id"], summary["run_id"])
        report = json.loads(path.read_bytes())
        self.assertEqual(report["aggregate"], json.loads(self.baseline.read_bytes())["aggregate"])
        self.assertEqual(report["aggregate"]["workload"]["scalar_evaluations"], 1224000)
        self.assertEqual(report["status"], "verified")
        for name in cli.CODE:
            self.assertEqual(report["provenance"]["software"]["code_sha256"][name],
                             digest(self.root / name))
        for value in ("private_fixture", "759823", "00001_hr", "patient_id", "ecg_id",
                      str(self.root), "signal_mv", "target_vector"):
            self.assertNotIn(value, path.read_text() + self.baseline.read_text())

    def test_source_hash(self):
        self.binary.write_bytes(b"1" * 120000)
        with self.assertRaisesRegex(ValueError, "publisher_checksum"):
            cli.execute("audit")
        self.assertFalse(self.baseline.exists())

    def test_missing_pair(self):
        self.binary.unlink()
        with self.assertRaisesRegex(ValueError, "missing_training_pair"):
            cli.execute("audit")
        self.decode.assert_not_called()

    def test_bad_index(self):
        self.index.write_bytes(self.index.read_bytes().replace(b"759823", b"759822"))
        with self.assertRaisesRegex(ValueError, "input_fingerprint"):
            cli.execute("audit")
        self.decode.assert_not_called()

    def test_bad_predecessor(self):
        (self.reports / "cl-005-verify-b.json").write_text("changed")
        with self.assertRaisesRegex(ValueError, "input_fingerprint"):
            cli.execute("audit")
        self.decode.assert_not_called()

    def test_bad_link(self):
        (self.local / "cl-005/audit.sha256").write_text("bad")
        with self.assertRaisesRegex(ValueError, "manifest_link"):
            cli.execute("audit")
        self.decode.assert_not_called()

    def test_missing_pin(self):
        for mode, value in (("verify-only", None), ("audit", "0"*64), ("verify-only", "bad")):
            with self.assertRaisesRegex(ValueError, "audit_digest"):
                cli.execute(mode, value)
        self.decode.assert_not_called()

    def test_changed_digest(self):
        cli.execute("audit")
        self.decode.reset_mock()
        with self.assertRaisesRegex(ValueError, "input_fingerprint"):
            cli.execute("verify-only", "0"*64)
        self.decode.assert_not_called()

    def test_changed_implementation(self):
        cli.execute("audit")
        (self.root / cli.CODE[0]).write_text("changed")
        with self.assertRaisesRegex(ValueError, "invalid_audit"):
            cli.execute("verify-only", digest(self.baseline))
        self.assertEqual(self.decode.call_count, 1)

    def test_changed_during_execution(self):
        def mutate(*args):
            (self.root / cli.CODE[1]).write_text("different")
            return self.reader(*args)
        self.decode.side_effect = mutate
        with self.assertRaisesRegex(ValueError, "changed_inputs"):
            cli.execute("audit")
        self.assertFalse(self.baseline.exists())

    def test_forged_aggregate(self):
        cli.execute("audit")
        baseline = json.loads(self.baseline.read_text())
        baseline["aggregate"]["patients"] = 999
        baseline["aggregate_sha256"] = cli.sha(cli.encoded(baseline["aggregate"]))
        self.baseline.write_bytes(cli.encoded(baseline))
        with self.assertRaisesRegex(ValueError, "production_replay_mismatch"):
            cli.execute("verify-only", digest(self.baseline))
        self.assertFalse(list(self.reports.glob("cl-008b-verify-*")))

    def test_interruption(self):
        self.decode.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            cli.execute("audit")
        self.assertFalse(self.baseline.exists())
        self.decode.side_effect = None
        self.assertEqual(cli.execute("audit")["status"], "generated")

    def test_collision(self):
        self.baseline.write_bytes(b"prior")
        with self.assertRaisesRegex(ValueError, "prior_output"):
            cli.execute("audit")
        self.decode.assert_not_called()
        with self.assertRaises(FileExistsError):
            cli.publish(self.baseline, b"replacement")
        self.assertEqual(self.baseline.read_bytes(), b"prior")

    def test_write_interruption(self):
        before = set(self.reports.iterdir())
        with patch.object(cli.os, "link", side_effect=KeyboardInterrupt), self.assertRaises(
                KeyboardInterrupt):
            cli.publish(self.baseline, b"report")
        self.assertEqual(before, set(self.reports.iterdir()))

    def test_symlink(self):
        self.baseline.symlink_to(self.index)
        with self.assertRaisesRegex(ValueError, "unsafe_local_path"):
            cli.execute("audit")
        self.decode.assert_not_called()

    def test_git_gate(self):
        with patch.object(cli, "git", return_value="data/leak"), self.assertRaisesRegex(
                ValueError, "tracked_data"):
            cli.execute("preflight")

    def test_space(self):
        exact = 10 * 2**30 + 10 * 2**20
        with patch.object(cli.shutil, "disk_usage", return_value=SimpleNamespace(free=exact)):
            self.assertEqual(cli.storage(self.reports), exact)
        with patch.object(cli.shutil, "disk_usage", return_value=SimpleNamespace(free=exact - 1)):
            with self.assertRaisesRegex(ValueError, "insufficient_storage"):
                cli.storage(self.reports)

    def test_report_budget(self):
        with patch.object(cli, "REPORT_LIMIT", 0), self.assertRaisesRegex(ValueError, "report_budget"):
            cli.publish(self.baseline, b"x" * 8192)
        self.assertFalse(self.baseline.exists())
