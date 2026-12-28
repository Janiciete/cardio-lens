"""CL-005 CLI integration. Build a tiny local release and provenance chain in a tempdir."""
from contextlib import redirect_stdout, redirect_stderr
import hashlib
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import weakref

from scripts import verify_dataset as cli


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class VerifyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.raw = self.root / "data/raw" / cli.RELEASE
        self.local = self.root / "data/processed" / cli.RELEASE
        self.reports = self.root / "data/manifests"
        self.baseline = self.reports / cli.BASELINE
        self.output = self.local / "cl-005"
        self.index = self.output / "index.csv"
        self.labels = self.local / "labels.csv"
        for directory in (self.raw, self.local, self.reports, self.root / "docs/tasks",
                          self.root / "configs"):
            directory.mkdir(parents=True)
        self.stdout = io.StringIO()
        self.stderr = io.StringIO()
        self.enterContext(redirect_stdout(self.stdout))
        self.enterContext(redirect_stderr(self.stderr))
        self.enterContext(patch.object(cli, "ROOT", self.root))
        self.enterContext(patch.object(cli, "EXPECTED", (4, 3, 1, 1)))
        self.enterContext(patch.object(cli.acquisition, "COUNT", 4))
        self.enterContext(patch.object(cli, "git", side_effect=self.git))
        self.enterContext(patch.object(cli.shutil, "disk_usage",
                                       return_value=SimpleNamespace(free=20 * 2**30)))
        self.fixture()

    @staticmethod
    def git(cmd, *args):
        return {"ls-files": "data/README.md", "rev-parse": "a"*40,
                "check-ignore": "", "status": " M docs/roadmap.md"}[cmd]

    def fixture(self):
        database = self.raw / "ptbxl_database.csv"
        for name in cli.acquisition.ROOT_FILES:
            (self.raw / name).write_text("fixture")
        source = ["ecg_id,patient_id,strat_fold,filename_hr,report"]
        for i, fold in enumerate((1, 9, 10, 2), 1):
            base = self.raw / cli.dataset.reference(i)
            source.append(f"{i},{712300+i}.0,{fold},{cli.dataset.reference(i)},private_text")
            base.parent.mkdir(exist_ok=True, parents=True)
            lines = [f"{base.name} 12 500 5000"] + [
                f"{base.name}.dat 16 275(1)/mV 16 0 0 0 0 {name}"
                for name in cli.waveforms.LEADS]
            base.with_suffix(".hea").write_text("\n".join(lines) + "\n")
            base.with_suffix(".dat").write_bytes(bytes(120000))
            for suffix in (".hea", ".dat"):
                low = self.raw / f"records100/00000/{i:05d}_lr{suffix}"
                low.parent.mkdir(exist_ok=True, parents=True)
                low.write_bytes(b"unused")
        database.write_text("\n".join(source) + "\n")
        sums = self.raw / "SHA256SUMS.txt"
        sums.write_text("".join(f"{digest(p)}  {p.relative_to(self.raw)}\n"
                                for p in sorted(self.raw.rglob("*")) if p.is_file()))
        self.labels.write_text("ecg_id,NORM,MI,STTC,CD,HYP\n1,1,0,0,0,0\n"
                               "2,0,1,1,0,0\n3,0,1,0,0,0\n")
        (self.local / "label_issues.csv").write_text("ecg_id,disposition\n4,excluded\n")
        (self.root / cli.CONFIG).write_bytes((cli.CODE_ROOT / cli.CONFIG).read_bytes())

        def event(name, run_id, result):
            path = self.reports / name
            content = {"run_id": run_id, "result": result}
            path.write_bytes(cli.encoded(content))
            return dict(content, manifest_sha256=digest(path))

        three = {"acquisition": event("ptb-xl-1.0.3.json", "a", "passed"),
                 "verification": event("ptb-xl-1.0.3-verify-b.json", "b", "passed"),
                 "source": {"dataset": "PTB-XL", "version": "1.0.3"},
                 "implementation": {"script_sha256": digest(cli.CODE_ROOT / "scripts/acquire_ptbxl.py")},
                 "fingerprints": {"publisher_index_sha256": digest(sums)}}
        (self.root / cli.CL3).write_bytes(cli.encoded(three))
        inputs = {name: digest(self.raw / name)
                  for name in ("ptbxl_database.csv", "scp_statements.csv", "SHA256SUMS.txt")}
        inputs.update({name: digest(self.root / name) for name in (cli.CL3, cli.CONFIG)})
        outputs = {name: digest(self.local / name) for name in ("labels.csv", "label_issues.csv")}
        four = {"generation": event("cl-004-label-audit.json", "c", "generated"),
                "verification": event("cl-004-verify-d.json", "d", "verified"),
                "evidence": {"dataset": "PTB-XL", "version": "1.0.3", "input_sha256": inputs,
                             "output_sha256": outputs,
                             "code_sha256": {"scripts/audit_labels.py":
                                             digest(cli.CODE_ROOT / "scripts/audit_labels.py")}}}
        (self.local / "audit.sha256").write_text(four["generation"]["manifest_sha256"] + "\n")
        (self.root / cli.CL4).write_bytes(cli.encoded(four))
        self.enterContext(patch.object(cli, "CL4_SHA", digest(self.root / cli.CL4)))

    def test_preflight_writes_nothing_and_decodes_nothing(self):
        before = set(self.root.rglob("*"))
        with patch.object(cli.waveforms, "load_waveform") as read:
            cli.execute("preflight")
            read.assert_not_called()
        self.assertEqual(before, set(self.root.rglob("*")))

    def test_full_stream_both_modes_and_repeat_verification(self):
        previous = None
        original = cli.waveforms.load_waveform

        def observe(*args):
            nonlocal previous
            if previous is not None:
                self.assertIsNone(previous())
            signal = original(*args)
            previous = weakref.ref(signal.signal_mv)
            return signal

        with patch.object(cli.waveforms, "load_waveform", side_effect=observe) as reader:
            generation = cli.execute("run")
            verified = cli.execute("verify")
            again = cli.execute("verify")
            self.assertEqual(reader.call_count, 9)
        self.assertNotEqual(verified, again)
        first, second = [json.loads(p.read_text()) for p in (generation, verified)]
        self.assertEqual(first["evidence"], second["evidence"])
        self.assertEqual(first["run_id"], second["audit_run_id"])
        self.assertEqual(digest(generation), second["audit_manifest_sha256"])
        self.assertEqual(digest(self.index), second["evidence"]["index_sha256"])
        self.assertEqual(second["evidence"]["waveforms"]["validated"], 3)
        self.assertEqual(second["evidence"]["waveforms"]["publisher_hashes_matched"], 6)
        self.assertIn("2,712302,9,validation,records500/00000/00002_hr,0,1,1,0,0",
                      self.index.read_text())
        for private in ("712302", "private_text", "00002_hr", "patient_id", "ecg_id",
                        "label_vector", "class_counts", "prevalence", str(self.root)):
            self.assertNotIn(private, verified.read_text() + self.stdout.getvalue())

    def test_prior_outputs_are_preserved(self):
        cli.execute("run")
        before = digest(self.index), digest(self.baseline)
        cli.execute("preflight")
        with self.assertRaisesRegex(cli.AuditError, "prior_outputs"):
            cli.execute("run")
        self.assertEqual(before, (digest(self.index), digest(self.baseline)))

    def test_missing_generation(self):
        with self.assertRaisesRegex(cli.AuditError, "missing_generation"):
            cli.execute("verify")

    def test_space_reserve(self):
        with patch.object(cli.shutil, "disk_usage", return_value=SimpleNamespace(
                free=cli.RESERVE + cli.BUDGET - 1)):
            with self.assertRaisesRegex(cli.AuditError, "insufficient_storage"):
                cli.execute("run")
        self.assertFalse(self.output.exists())

    def test_cumulative_output_budget(self):
        cli.execute("run")
        with patch.object(cli, "BUDGET", 65536):
            with self.assertRaisesRegex(cli.AuditError, "storage_budget"):
                cli.execute("verify")
        self.assertFalse(list(self.reports.glob("cl-005-verify-*")))

    def test_changed_inputs_during_scan(self):
        original = cli.scan

        def change(*args):
            report = original(*args)
            self.labels.write_bytes(b"changed")
            return report

        with patch.object(cli, "scan", side_effect=change):
            with self.assertRaisesRegex(cli.AuditError, "input_fingerprint"):
                cli.execute("run")
        self.assertFalse(self.baseline.exists())

    def test_altered_label_bit(self):
        self.labels.write_text(self.labels.read_text().replace("2,0,1,1", "2,1,1,1"))
        with self.assertRaisesRegex(cli.AuditError, "input_fingerprint"):
            cli.execute("run")

    def test_source_and_provenance_tampering(self):
        for path in (self.raw / "SHA256SUMS.txt", self.raw / "ptbxl_database.csv",
                     self.root / cli.CONFIG, self.root / cli.CL3, self.root / cli.CL4,
                     self.local / "audit.sha256", self.reports / "cl-004-verify-d.json",
                     self.reports / "ptb-xl-1.0.3.json", self.local / "label_issues.csv"):
            content = path.read_bytes()
            path.write_bytes(b"changed")
            with self.subTest(path=path.name), self.assertRaises(cli.AuditError):
                cli.execute("preflight")
            path.write_bytes(content)

    def test_incorrect_totals_block_decoding(self):
        with patch.object(cli, "EXPECTED", (4, 3, 1, 2)):
            with self.assertRaisesRegex(cli.AuditError, "cohort_counts"):
                cli.execute("run")
        self.assertFalse(self.output.exists())

    def test_no_stale_success_with_damaged_index_or_report(self):
        cli.execute("run")
        cli.execute("verify")
        for p in (self.index, self.baseline, self.output / "audit.sha256"):
            value = p.read_bytes()
            p.write_bytes(value + b"x")
            with self.assertRaises(cli.AuditError):
                cli.execute("verify")
            p.write_bytes(value)
        self.assertEqual(len(list(self.reports.glob("cl-005-verify-*"))), 1)

    def test_changed_implementation_rejected(self):
        cli.execute("run")
        code = cli.implementation()
        code["code_sha256"] = {"changed": "00"}
        with patch.object(cli, "implementation", return_value=code):
            with self.assertRaisesRegex(cli.AuditError, "generation_evidence_mismatch"):
                cli.execute("verify")

    def test_failure_detail_only_in_private_diagnostic(self):
        (self.raw / cli.dataset.reference(2)).with_suffix(".dat").write_bytes(b"x")
        with self.assertRaisesRegex(cli.AuditError, "data_length"):
            cli.execute("run")
        failure, = self.reports.glob("cl-005-failed-*")
        record = json.loads(failure.read_text())
        self.assertEqual(record["result"], "failed")
        self.assertEqual(record["private_details"], {"ecg_id": 2, "completed": 1})
        self.assertNotIn("00002_hr", self.stderr.getvalue())
        self.assertFalse(self.baseline.exists())
        self.assertFalse(self.output.exists())

    def test_interrupted_scan(self):
        with patch.object(cli.waveforms, "load_waveform", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                cli.execute("run")
        self.assertFalse(self.baseline.exists())
        self.assertFalse(self.output.exists())

    def test_interrupted_publication(self):
        with patch.object(cli.os, "link", side_effect=OSError):
            with self.assertRaises(OSError):
                cli.execute("run")
        self.assertFalse(self.baseline.exists())
        with self.assertRaisesRegex(cli.AuditError, "missing_generation"):
            cli.execute("verify")
        with self.assertRaisesRegex(cli.AuditError, "prior_outputs"):
            cli.execute("run")

    def test_symlink_output(self):
        self.output.symlink_to(self.root)
        with self.assertRaisesRegex(cli.AuditError, "unsafe_local_path"):
            cli.execute("run")

    def test_tracked_data(self):
        with patch.object(cli, "git", return_value="data/raw/unexpected"):
            with self.assertRaisesRegex(cli.AuditError, "unexpected_tracked_data"):
                cli.execute("run")
