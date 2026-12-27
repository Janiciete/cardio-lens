"""Synthetic reconciliation and local CLI tests. All writes use temporary paths."""
from contextlib import redirect_stdout, redirect_stderr
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import audit_labels as cli
from cardiolens.label_audit import Record, audit, read_records, statistics

CATALOG = {"NORM": "NORM", "IMI": "MI", "LVH": "HYP", "SR": None}
ROWS = [
    (11, 8, "{'NORM':0,'IMI':100}"),
    (3, 1, "{'IMI':10,'SR':0,'UNLISTED':100}"),
    (6, 2, "{'SR':0}"),
    (7, 3, "{}"),
    (8, 1, "{'UNLISTED':100}"),
    (10, 9, "{'LVH':50}"),
    (20, 10, "{'LVH':0}"),
]


def summarize(rows):
    labels, issues = io.StringIO(), io.StringIO()
    summary = audit([Record(i, *row) for i, row in enumerate(rows, 2)], CATALOG, labels, issues)
    return summary, labels.getvalue(), issues.getvalue()


class AuditTests(unittest.TestCase):
    def test_record_accounting_and_primary_reasons(self):
        report, targets, issues = summarize(ROWS)
        self.assertEqual(report["cohort"], {
            "original": 7, "eligible": 4, "excluded": 3, "quarantined": 0,
            "exclusion_reasons": {"no_eligible_diagnostic": 2, "empty_dictionary": 1},
            "quarantine_reasons": {}, "records_with_unknown_codes": 2, "unknown_statements": 2,
        })
        self.assertEqual(targets, "ecg_id,NORM,MI,STTC,CD,HYP\n3,0,1,0,0,0\n10,0,0,0,0,1\n"
                                  "11,1,1,0,0,0\n20,0,0,0,0,1\n")
        self.assertIn("UNLISTED", issues)
        self.assertNotIn("UNLISTED", json.dumps(report))

    def test_training_statistics(self):
        training = summarize(ROWS)[0]["training"]
        self.assertEqual(training["folds"], list(range(1, 9)))
        self.assertEqual(training["eligible"], 2)
        self.assertEqual(training["class_counts"], [1, 2, 0, 0, 0])
        self.assertEqual(training["prevalence"], [0.5, 1.0, 0.0, 0.0, 0.0])
        self.assertEqual(training["norm_with_abnormal_records"], 1)
        self.assertEqual(training["non_diagnostic_statements"], 2)
        self.assertEqual(training["unknown_statements"], 2)
        self.assertEqual(training["diagnostic_likelihoods"],
                         {"zero_unknown": 1, "intermediate": 1, "hundred": 1})
        self.assertEqual(training["statement_likelihoods"],
                         {"zero_unknown": 3, "intermediate": 1, "hundred": 3})
        matrix = training["co_occurrence"]
        self.assertEqual(matrix[0][1], 1)
        self.assertEqual(matrix, list(map(list, zip(*matrix))))
        self.assertEqual([matrix[i][i] for i in range(5)], training["class_counts"])

    def test_held_out_changes_cannot_change_training_statistics(self):
        expected = summarize(ROWS)[0]
        for fold in (9, 10):
            for codes in ("{'NORM':0,'IMI':1,'SR':5}", "{}", "{'NEW':5}", "broken"):
                altered = [(i, f, codes if f == fold else a) for i, f, a in ROWS]
                report = summarize(altered)[0]
                self.assertEqual(report["training"], expected["training"])
                if "NORM" in codes:
                    self.assertEqual(report, expected)
        self.assertEqual(set(expected), {"class_order", "cohort", "training"})

    def test_quarantines_reconcile_without_partial_targets(self):
        rows = ROWS + [(30, 8, "{'IMI':100, 'BAD':-1}"), (31, 10, "malformed"),
                       (32, None, "{}"), (None, 5, "{}"), (3, 1, "{'IMI':0}")]
        summary, labels, issues = summarize(rows)
        cohort = summary["cohort"]
        self.assertEqual(cohort["quarantined"], 6)
        self.assertEqual(cohort["quarantine_reasons"]["duplicate_identifier"], 2)
        self.assertEqual(sum(cohort[k] for k in ("eligible", "excluded", "quarantined")), len(rows))
        self.assertNotIn("\n3,", labels)
        self.assertNotIn("\n30,", labels)
        self.assertNotIn("malformed", issues)

    def test_bad_schema_and_structural_fields(self):
        for header in ("ecg_id,strat_fold", "ecg_id,strat_fold,scp_codes,ecg_id"):
            with self.assertRaises(ValueError):
                read_records(io.StringIO(header))
        rows = read_records(io.StringIO("ecg_id,strat_fold,scp_codes\n1,11,{}\nX,8,{}\n2,9\n"))
        summary = audit(rows, CATALOG, io.StringIO(), io.StringIO())
        self.assertEqual(summary["cohort"]["quarantined"], 3)

    def test_empty_training_denominator(self):
        report = summarize([(1, 1, "{}"), (2, 9, "{'NORM':100}")])[0]
        self.assertEqual(report["training"]["prevalence"], [None] * 5)
        self.assertEqual(report["training"]["class_counts"], [0] * 5)

    def test_no_integer_overflow(self):
        self.assertEqual(statistics([(1, 1, 0, 0, 0)] * 21_799)["co_occurrence"][0][1], 21_799)

    def test_reference_size_synthetic_cohort(self):
        # Exercise all ten fold numbers without touching the project data directory.
        rows = [(i, (i % 10) + 1, "{}" if i % 7 == 0 else "{'IMI':0, 'LVH':50}")
                for i in range(1, 21_800)]
        result, targets, _ = summarize(rows)
        cohort = result["cohort"]
        self.assertEqual(cohort["original"], 21_799)
        self.assertEqual(cohort["quarantined"], 0)
        self.assertEqual(cohort["excluded"], len(rows) // 7)
        self.assertEqual(cohort["eligible"], len(targets.splitlines()) - 1)
        self.assertEqual(result["training"]["co_occurrence"][1][4],
                         sum(i % 7 != 0 and f <= 8 for i, f, _ in rows))

    def test_repeatable_bytes(self):
        self.assertEqual(summarize(ROWS), summarize(ROWS))
        self.assertEqual(summarize(ROWS)[1], summarize(list(reversed(ROWS)))[1])


class LocalExecutionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.raw = self.root / "data/raw/ptb-xl/1.0.3"
        self.output = self.root / "data/processed/ptb-xl/1.0.3"
        self.reports = self.root / "data/manifests"
        self.raw.mkdir(parents=True)
        self.config = self.root / cli.CONFIG
        self.config.parent.mkdir()
        self.config.write_bytes((cli.ROOT / cli.CONFIG).read_bytes())
        self.evidence = self.root / cli.EVIDENCE
        self.evidence.parent.mkdir(parents=True)
        self.enterContext(patch.object(cli, "ROOT", self.root))
        self.enterContext(patch.object(cli, "EXPECTED", len(ROWS)))
        replies = {"rev-parse": "a" * 40, "status": "?? script", "ls-files": "data/README.md",
                   "check-ignore": ""}
        self.git = self.enterContext(patch.object(cli, "git", side_effect=lambda *args: replies[args[0]]))
        self.usage = self.enterContext(patch.object(cli.shutil, "disk_usage"))
        self.usage.return_value.free = cli.RESERVE + cli.BUDGET
        self.stdout = self.enterContext(redirect_stdout(io.StringIO()))
        (self.raw / cli.CATALOG).write_text(
            ",diagnostic,diagnostic_class\nNORM,1.0,NORM\nIMI,1,MI\nLVH,1,HYP\nSR,,\n")
        self.inputs(ROWS)

    def inputs(self, rows):
        with (self.raw / cli.DATABASE).open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("ecg_id", "strat_fold", "scp_codes", "patient_id", "report"))
            for row in rows:
                writer.writerow((*row, "PRIVATE_PATIENT", "PRIVATE_REPORT"))
        index = self.raw / cli.INDEX
        index.write_text("".join(f"{cli.digest(self.raw / n)} {n}\n"
                                 for n in (cli.DATABASE, cli.CATALOG)))
        self.evidence.write_text(json.dumps({
            "task": "CL-003", "source": {"dataset": "PTB-XL", "version": "1.0.3"},
            "inventory": {"metadata_records": len(ROWS)},
            "acquisition": {"run_id": "synthetic", "manifest_sha256": "c"*64, "result": "passed"},
            "verification": {"acquisition_run_id": "synthetic",
                             "acquisition_manifest_sha256": "c"*64, "result": "passed"},
            "fingerprints": {"publisher_index_sha256": cli.digest(index)}}))

    def test_preflight_writes_nothing(self):
        before = {p: cli.digest(p) for p in self.root.rglob("*") if p.is_file()}
        cli.execute("preflight")
        self.assertEqual(before, {p: cli.digest(p) for p in self.root.rglob("*") if p.is_file()})

    def test_each_cli_mode_and_linked_repeat_check(self):
        for mode in ("--preflight", "--run", "--verify-only", "--verify-only"):
            with patch.object(sys, "argv", ["audit_labels.py", mode]), \
                    patch.object(sys, "prefix", str(self.root / ".venv")), patch.object(cli.os, "umask"):
                self.assertEqual(cli.main(), 0)
        reports = [json.loads(p.read_bytes()) for p in self.reports.glob("cl-004-verify-*.json")]
        self.assertEqual(len({r["run_id"] for r in reports}), 2)
        self.assertEqual(len({r["audit_run_id"] for r in reports}), 1)
        self.assertEqual(reports[0]["evidence"], reports[1]["evidence"])

    def test_run_and_independent_verification(self):
        before = {p.name: cli.digest(p) for p in self.raw.iterdir()}
        baseline = cli.execute("run")
        original = json.loads(baseline.read_bytes())
        check = json.loads(cli.execute("verify").read_bytes())
        self.assertEqual(check["result"], "verified")
        self.assertNotEqual(check["run_id"], original["run_id"])
        self.assertEqual(check["audit_run_id"], original["run_id"])
        self.assertEqual(check["audit_manifest_sha256"], cli.digest(baseline))
        self.assertEqual(check["evidence"], original["evidence"])
        self.assertEqual(before, {p.name: cli.digest(p) for p in self.raw.iterdir()})
        for marker in ("PRIVATE_PATIENT", "PRIVATE_REPORT", "UNLISTED", str(self.root),
                       "ecg_id", "strat_fold", "patient_id", "scp_codes"):
            self.assertNotIn(marker, baseline.read_text() + json.dumps(check) + self.stdout.getvalue())
        for marker in ("PRIVATE_PATIENT", "PRIVATE_REPORT"):
            self.assertNotIn(marker, (self.output / "label_issues.csv").read_text())
        with self.assertRaisesRegex(ValueError, "Prior outputs"):
            cli.execute("run")
        self.assertEqual(check["audit_manifest_sha256"], cli.digest(baseline))

    def test_reserve(self):
        self.usage.return_value.free -= 1
        with self.assertRaisesRegex(ValueError, "reserve"):
            cli.execute("run")
        self.assertFalse(self.output.exists())

    def test_tracked_data(self):
        self.git.side_effect = lambda *args: "data/README.md\ndata/processed/labels.csv"
        with self.assertRaisesRegex(ValueError, "tracked"):
            cli.execute("preflight")

    def test_unsafe_output_path(self):
        (self.root / "data/processed").symlink_to(self.raw)
        with self.assertRaisesRegex(ValueError, "Symlink"):
            cli.execute("run")

    def test_changed_config(self):
        original = json.loads(self.config.read_bytes())
        for key, value in (("diagnostic_classes", ["MI", "NORM", "STTC", "CD", "HYP"]),
                           ("training_folds", [1, 2, 9]), ("version", "1.0.2")):
            self.config.write_text(json.dumps({"dataset": {**original["dataset"], key: value}}))
            with self.assertRaisesRegex(ValueError, "configuration"):
                cli.execute("preflight")

    def test_changed_inputs_or_index(self):
        for name in (cli.DATABASE, cli.CATALOG, cli.INDEX):
            p = self.raw / name
            original = p.read_bytes()
            p.write_bytes(original + b" ")
            with self.assertRaisesRegex(ValueError, "mismatch|differs"):
                cli.execute("preflight")
            p.write_bytes(original)

    def test_broken_cl003_linkage(self):
        content = json.loads(self.evidence.read_bytes())
        content["verification"]["acquisition_run_id"] = "another-run"
        self.evidence.write_bytes(cli.encoded(content))
        with self.assertRaisesRegex(ValueError, "CL-003"):
            cli.execute("preflight")

    def test_changed_implementation_requires_new_evidence(self):
        cli.execute("run")
        current = cli.implementation()
        current["code_sha256"]["scripts/audit_labels.py"] = "0" * 64
        with patch.object(cli, "implementation", return_value=current):
            with self.assertRaisesRegex(ValueError, "inconsistent"):
                cli.execute("verify")
        self.assertFalse(list(self.reports.glob("cl-004-verify-*.json")))

    def test_unused_invalid_mapping_blocks_run(self):
        with (self.raw / cli.CATALOG).open("a") as stream:
            stream.write("BROKEN,1,\n")
        self.inputs(ROWS)
        with self.assertRaisesRegex(ValueError, "invalid diagnostic mapping"):
            cli.execute("run")
        self.assertFalse(self.output.exists())

    def test_bad_record_or_count_leaves_only_blocked_evidence(self):
        for rows in (ROWS[:-1], [*ROWS[:-1], (20, 10, "{'LVH': -1}")]):
            self.inputs(rows)
            with self.assertRaisesRegex(ValueError, "Blocked"):
                cli.execute("run")
            self.assertFalse(self.output.exists())
            self.assertFalse((self.reports / cli.MANIFEST).exists())
            self.assertFalse(list(self.root.rglob("labels.csv")))
        self.assertEqual(len(list(self.reports.glob("cl-004-blocked-*.json"))), 2)
        for path in self.reports.glob("cl-004-blocked-*.json"):
            report = json.loads(path.read_bytes())
            self.assertEqual(report["result"], "blocked")
            self.assertEqual(list(report["evidence"]["output_sha256"]), ["label_issues.csv"])

    def test_tampered_outputs_and_stale_success(self):
        baseline = cli.execute("run")
        cli.execute("verify")
        prior = set(self.reports.iterdir())
        for path in (self.output / "labels.csv", self.output / "label_issues.csv", baseline,
                     self.output / "audit.sha256", self.raw / cli.DATABASE):
            saved = path.read_bytes()
            path.write_bytes(saved[:-1] + b"x")
            with self.assertRaises(ValueError):
                cli.execute("verify")
            self.assertEqual(set(self.reports.iterdir()), prior)
            path.write_bytes(saved)

    def test_verification_recomputes_even_if_output_hash_is_updated(self):
        baseline = cli.execute("run")
        data = json.loads(baseline.read_bytes())
        path = self.output / "labels.csv"
        path.write_bytes(path.read_bytes().replace(b"3,0,1", b"3,1,0"))
        data["evidence"]["output_sha256"]["labels.csv"] = cli.digest(path)
        baseline.write_bytes(cli.encoded(data))
        (self.output / "audit.sha256").write_text(cli.digest(baseline))
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            cli.execute("verify")

    def test_no_valid_manifest_after_interrupted_write(self):
        original = cli.save_new

        def fail_after_labels(path, body):
            if path.name == "label_issues.csv":
                raise OSError("interrupted")
            original(path, body)

        with patch.object(cli, "save_new", side_effect=fail_after_labels):
            with self.assertRaises(OSError):
                cli.execute("run")
        self.assertFalse(self.output.exists())
        self.assertFalse(list(self.root.rglob("labels.csv")))
        self.assertFalse((self.reports / cli.MANIFEST).exists())
        with self.assertRaisesRegex(ValueError, "Missing"):
            cli.execute("verify")

    def test_cli_failure_exit(self):
        self.usage.return_value.free = 0
        with patch.object(sys, "argv", ["audit_labels.py", "--run"]), \
                patch.object(sys, "prefix", str(self.root / ".venv")), \
                patch.object(cli.os, "umask"), redirect_stderr(io.StringIO()) as error:
            self.assertEqual(cli.main(), 1)
        self.assertIn("FAILED", error.getvalue())


if __name__ == "__main__":
    unittest.main()
