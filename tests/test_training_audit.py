"""Synthetic roster, decoder and comparison invariants."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from cardiolens import training_audit as audit
from cardiolens.dataset import Source, reference
from cardiolens.waveforms import Waveform
from scripts.audit_clipping import invented

HEADER = "ecg_id,patient_id,strat_fold,partition,filename_hr,NORM,MI,STTC,CD,HYP\n"


def roster(*fields):
    content = HEADER + "".join(f"{i},{patient},{fold},{split},{reference(int(i))},1,0,0,0,0\n"
                               for i, patient, fold, split in fields)
    return content.encode()


def run(data, decode, n, patients, replay=False):
    rows = audit.training_roster(data, n, patients)
    return audit.compute(rows, decode, replay=replay, records=n, patients=patients)


class RosterTests(unittest.TestCase):
    def test_protected_partition(self):
        for fold in (9, 10):
            decode = Mock()
            with self.assertRaisesRegex(ValueError, "training_partition"):
                run(roster((1, 99, 1, "train"), (2, 100, fold, "train")), decode, 2, 2)
            decode.assert_not_called()

    def test_mixed_roster(self):
        data = roster((1, 42, 9, "validation"), (2, 53, 3, "train"), (3, 70, 10, "test"))
        decoder = Mock(side_effect=invented)
        result = run(data, decoder, 1, 1)
        decoder.assert_called_once_with(Source(2, 53, 3, reference(2)))
        self.assertEqual(result["workload"]["recordings"], 1)

    def test_untrusted_partition_field(self):
        with self.assertRaisesRegex(ValueError, "training_partition"):
            audit.training_roster(roster((1, 42, 1, "validation")), 1, 1)

    def test_roster_rejections(self):
        good = (1, 51, 1, "train")
        for row, reason in [
            ((1, 52, 1, "train"), "record_order"), ((2, 51, 2, "train"), "patient_conflict"),
            ((2, "51.1", 2, "train"), "patient_syntax"), ((2, 0, 1, "train"), "patient_syntax"),
            (("02", 64, 1, "train"), "record_order"), ((2, 64, 0, "train"), "training_partition"),
            ((2, 64, 1, "test"), "training_partition"),
        ]:
            decode = Mock()
            with self.assertRaisesRegex(ValueError, reason):
                run(roster(good, row), decode, 2, 2)
            decode.assert_not_called()

    def test_missing_or_unsafe(self):
        original = roster((1, 51, 1, "train"))
        for bad in (original.replace(b"records500", b"../records500"),
                    original.replace(b"ecg_id", b"id"), original[:-3]):
            with self.assertRaises(ValueError):
                audit.training_roster(bad, 1, 1)
        for n, patients in ((2, 1), (1, 2)):
            with self.assertRaisesRegex(ValueError, "roster_counts"):
                audit.training_roster(original, n, patients)

    def test_all_training_folds(self):
        data = roster(*[(i, i+50, i, "train") for i in range(1, 9)], (9, 51, 1, "train"))
        expected = tuple(Source(i, i+50, i, reference(i)) for i in range(1, 9))
        self.assertEqual(audit.training_roster(data, 9, 8), expected + (Source(9, 51, 1, reference(9)),))

    def test_decoder_gate(self):
        rows = [Source(i, i, i, reference(i)) for i in (1, 2)]
        for order in ((1,), (0, 0), (0,)):
            def wrong(records, decode, **kwargs):
                for pos in order:
                    decode(records[pos])
                return []
            decoder = Mock(side_effect=invented)
            with patch.object(audit, "compare_training", wrong), self.assertRaisesRegex(
                    ValueError, "decoder_order|incomplete_decoding"):
                audit.compute(rows, decoder, records=2, patients=2, replay=False)
            self.assertEqual(decoder.call_count, int(order[0] == 0), "unexpected decode count")

    def test_invalid_decodes(self):
        for bad in (None, Waveform(np.zeros((4999, 12))),
                    Waveform(np.full((5000, 12), np.nan))):
            with self.assertRaises(ValueError):
                run(roster((1, 42, 1, "train")), lambda _: bad, 1, 1, True)

    def test_workload(self):
        self.assertEqual(audit.workload(17084), dict(recordings=17084, grids=9,
            grid_evaluations=153756, populations=27, comparisons=81,
            record_populations=461268, record_comparisons=1383804,
            scalar_observations=6970272000, scalar_evaluations=20910816000))


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = roster((1, 77, 5, "train"), (2, 12, 2, "train"), (3, 77, 5, "train"))
        cls.decoder = Mock(side_effect=invented)
        cls.result = run(data, cls.decoder, 3, 2, True)

    def test_decodes_and_original_digest(self):
        import hashlib
        import json
        self.assertEqual([c.args[0] for c in self.decoder.call_args_list],
                         [Source(1, 77, 5, reference(1)), Source(2, 12, 2, reference(2)),
                          Source(3, 77, 5, reference(3))])
        raw = json.dumps(self.result["populations"], sort_keys=True).encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "06f3fb08196e58bbb26427e3e2a9e2a6cae5da31d04bb17edae60846f1fd3f69")

    def test_every_grid(self):
        pairs = set()
        for p in self.result["populations"]:
            for lead in p["leads"].values():
                self.assertEqual(lead["samples"], p["sampling_hz"] * 30)
            pairs.update((p["limit_mv"], key) for key in p["errors"])
        self.assertEqual(pairs, {(v, f"L{n:02d}-F{f}-B{b:02d}") for v in (5, 10, 20)
                                 for n in (1, 3, 12) for f in (100, 250, 500) for b in (8, 12, 16)})

    def test_aggregate_tampering(self):
        for key, reason in (("samples", "population_denominator"), ("low", "lead_totals"),
                            ("affected", "affected_recordings")):
            groups = copy.deepcopy(self.result["populations"])
            groups[0][key] += 100
            with self.assertRaisesRegex(ValueError, reason):
                audit.check_populations(groups, 3)

    def test_lead_denominator(self):
        groups = copy.deepcopy(self.result["populations"])
        groups[-1]["leads"]["II"]["samples"] += 1
        with self.assertRaisesRegex(ValueError, "lead_denominator"):
            audit.check_populations(groups, 3)

    def test_non_nested(self):
        groups = copy.deepcopy(self.result["populations"])
        for p in groups[:2]:
            p["affected"] = 1
            p["low"] = p["leads"]["II"]["low"] = 2 if p is groups[0] else 3
            p["clipped"] = p["low"] + p["high"]
            for errors in p["errors"].values():
                errors["in_range"]["samples"] = p["samples"] - p["clipped"]
        with self.assertRaisesRegex(ValueError, "non_nested_counts"):
            audit.check_populations(groups, 3)

    def test_replay_disagreement(self):
        groups = copy.deepcopy(self.result["populations"])
        groups[0]["errors"]["L01-F100-B08"]["total"]["bias_mv"] += 1e-6
        with patch.object(audit.IndependentReplay, "report", return_value=groups), \
                self.assertRaisesRegex(ValueError, "numeric_disagreement"):
            run(roster((1, 1, 1, "train"), (2, 2, 2, "train"), (3, 1, 1, "train")),
                invented, 3, 2, True)
