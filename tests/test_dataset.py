"""Small invented cohorts only."""
import csv
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cardiolens import dataset as ds


class DatasetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        self.source = [[101, "5.0", 1], [2, "5", 1], [3, "6.0", 9],
                       [4, "7.0", 10], [5, "8.0", 8]]
        self.labels = [[101, 1, 0, 0, 1, 0], [2, 0, 1, 0, 0, 0],
                       [3, 1, 0, 0, 0, 0], [4, 0, 0, 1, 0, 0]]
        self.issues = [[5, "excluded"], [101, "eligible"]]
        self.fields = ["ecg_id", *ds.CLASSES]

    def build(self, path=None):
        rows = [[n, patient, fold, path or ds.reference(n)] for n, patient, fold in self.source]
        paths = []
        for name, header, data in (("source", ds.SOURCE_FIELDS, rows),
                                   ("labels", self.fields, self.labels),
                                   ("issues", ["ecg_id", "disposition"], self.issues)):
            paths.append(self.path / name)
            with paths[-1].open("w", newline="") as stream:
                csv.writer(stream).writerows([header, *data])
        return ds.build_dataset(*paths)

    def test_exact_patient_identity(self):
        for value in ("23", "23.0", "023.000"):
            self.assertEqual(ds.patient_id(value), 23)
        self.assertEqual(ds.patient_id("9007199254740993.0"), 9007199254740993)

    def test_invalid_patient_identity(self):
        for value in ("", "0", "00.0", None, "-1", "+1", "5.", "1e2", " 1", "nan",
                      "inf", "2.00000000000000001", "1/2", "1\n"):
            with self.subTest(value=value), self.assertRaises(ds.AuditError):
                ds.patient_id(value)

    def test_numeric_order_repeated_patient_and_flagged_target(self):
        cohort = self.build()
        self.assertEqual([r.ecg_id for r in cohort.records], [2, 3, 4, 101])
        self.assertEqual(cohort.records[-1].target, (1, 0, 0, 1, 0))
        self.assertEqual([r.ecg_id for r in cohort.iter_partition("train")], [2, 101])
        self.assertEqual(cohort.audit["cohorts"]["eligible"]["unique_patients"], 3)
        self.assertEqual(cohort.audit["cohorts"]["source"]["unique_patients"], 4)
        self.assertEqual(cohort.audit["excluded"], 1)
        self.assertTrue(all(not any(group["overlaps"].values())
                            for group in cohort.audit["cohorts"].values()))
        with self.assertRaises(ds.AuditError):
            cohort.iter_partition("all")

    def test_input_order_has_no_effect(self):
        expected = self.build().index_bytes()
        self.source.reverse()
        self.labels.reverse()
        self.issues.reverse()
        self.assertEqual(self.build().index_bytes(), expected)

    def test_held_out_labels_do_not_enter_summaries(self):
        first = self.build()
        for i in (2, 3):
            self.labels[i][1:] = [1] * 5
        second = self.build()
        self.assertEqual(first.audit, second.audit)
        self.assertNotEqual(first.index_bytes(), second.index_bytes())

    def test_duplicate_keys(self):
        for table in (self.source, self.labels, self.issues):
            table.append(table[0])
            with self.assertRaisesRegex(ds.AuditError, "duplicate"):
                self.build()
            table.pop()

    def test_unmatched_or_swapped_exclusion(self):
        for unexpected in (6, 2):
            self.issues[0][0] = unexpected
            with self.assertRaisesRegex(ds.AuditError, "cohort_identity"):
                self.build()

    def test_missing_label(self):
        self.labels.pop()
        with self.assertRaises(ds.AuditError):
            self.build()

    def test_unexpected_label(self):
        self.labels.append([999, 1, 0, 0, 0, 0])
        with self.assertRaises(ds.AuditError):
            self.build()

    def test_quarantine(self):
        self.issues[0][1] = "quarantined"
        with self.assertRaises(ds.AuditError):
            self.build()

    def test_invalid_target(self):
        for bits in ([0]*5, [1, 2, 0, 0, 1], [1]*4, ["1.0"]*5):
            self.labels[0][1:] = bits
            with self.assertRaises(ds.AuditError):
                self.build()

    def test_incorrect_class_order(self):
        self.fields[1:3] = ["MI", "NORM"]
        with self.assertRaisesRegex(ds.AuditError, "label_order"):
            self.build()

    def test_all_pairwise_overlap_types(self):
        for i, other, pair in ((2, "5.00", "train_validation"), (3, "5", "train_test"),
                               (3, "6", "validation_test")):
            old = self.source[i][1]
            self.source[i][1] = other
            with self.assertRaisesRegex(ds.AuditError, "patient_fold_conflict") as caught:
                self.build()
            for report in caught.exception.details["cohorts"].values():
                self.assertEqual(report["overlaps"][pair], 1)
            self.source[i][1] = old

    def test_within_training_fold_conflict(self):
        self.source[0][2] = 2
        with self.assertRaisesRegex(ds.AuditError, "patient_fold_conflict"):
            self.build()

    def test_excluded_row_can_reveal_leakage(self):
        self.source[-1][1] = "7"
        with self.assertRaises(ds.AuditError) as caught:
            self.build()
        cohorts = caught.exception.details["cohorts"]
        self.assertEqual(cohorts["source"]["overlaps"]["train_test"], 1)
        self.assertEqual(cohorts["eligible"]["overlaps"]["train_test"], 0)

    def test_independent_pass_catches_partition_bug(self):
        with patch.object(ds.Source, "partition", "train"):
            with self.assertRaisesRegex(ds.AuditError, "assignment_mismatch"):
                self.build()

    def test_invalid_fold_or_empty_partition(self):
        for fold in (0, 11, "1.0", 8):
            self.source[3][2] = fold
            with self.assertRaises(ds.AuditError):
                self.build()

    def test_wrong_waveform(self):
        with self.assertRaisesRegex(ds.AuditError, "unsafe_reference"):
            self.build("records100/00000/00101_lr")

    def test_independent_csv_check(self):
        content = self.build().index_bytes()
        inputs = self.path / "source", self.path / "labels"
        ds.verify_index(content, *inputs)
        for wrong in (content.replace(b",train,", b",test,"),
                      content.replace(b",1,0,0,1,0", b",1,0,0,0,0"),
                      content.replace(b",5,1,", b",7,1,"),
                      content.replace(b"00101_hr", b"00101_lr"),
                      b"\n".join(content.splitlines()[:-1])):
            with self.assertRaises(ds.AuditError):
                ds.verify_index(wrong, *inputs)
