"""Phase A CLI is restricted to internally invented sources and stdout."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_clipping as cli


def independent_fingerprints():
    files = ("configs/quantizer.json", "scripts/audit_clipping.py",
             "src/cardiolens/quantization.py", "src/cardiolens/clipping_audit.py",
             "tests/test_quantization.py", "tests/test_clipping_audit.py",
             "tests/test_audit_clipping.py")
    hashes = {}
    for name in files:
        with (ROOT / name).open("rb") as stream:
            hashes[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    return hashes


def invoke(mode):
    output = io.StringIO()
    with patch.object(sys, "argv", ["cli", "--" + mode]), contextlib.redirect_stdout(output):
        cli.main()
    return json.loads(output.getvalue())


class CliTests(unittest.TestCase):
    def test_unsupported_modes_fail_before_access(self):
        for args in ([], ["--run"], ["--audit"], ["--data", "anything"], ["--partition", "test"],
                     ["--benchmark"], ["--synthetic", "--throughput"], ["--syn"]):
            with patch.object(sys, "argv", ["cli", *args]), patch.object(cli, "execute") as run, \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                cli.main()
            run.assert_not_called()

    def test_preflight_no_waveform_access(self):
        with patch.object(cli, "invented") as decode:
            result = cli.execute("preflight")
        decode.assert_not_called()
        self.assertFalse(result["benchmark_approved"])
        self.assertEqual(result["scope"], "synthetic_only")
        self.assertEqual(len(result["implementation_sha256"]), 7)
        self.assertEqual(result["implementation_sha256"], independent_fingerprints())

    def test_insufficient_storage(self):
        with patch.object(cli.shutil, "disk_usage") as usage, patch.object(cli, "synthetic") as run:
            reserve = 10 * 1024**3
            required = reserve + 10 * 1024**2
            for free in (reserve, reserve + 1, required - 1):
                with self.subTest(free=free):
                    usage.return_value.free = free
                    with self.assertRaisesRegex(ValueError, "Insufficient reserve"):
                        cli.execute("throughput")
            for free in (required, required + 1):
                usage.return_value.free = free
                self.assertEqual(cli.execute("preflight")["free_bytes"], free)
            run.assert_not_called()

    def test_no_partial_success_on_interruption(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["cli", "--synthetic"]), \
                patch.object(cli, "invented", side_effect=KeyboardInterrupt), \
                contextlib.redirect_stdout(output), self.assertRaises(KeyboardInterrupt):
            cli.main()
        self.assertEqual(output.getvalue(), "")

    def test_repeatable_aggregate_only(self):
        result = cli.synthetic(2)
        self.assertEqual(result, cli.synthetic(2))
        self.assertEqual(set(result), {"records", "populations", "comparisons",
                                      "scalar_evaluations", "aggregate_sha256",
                                      "invented_12_lead_500_hz"})
        example = result["invented_12_lead_500_hz"]
        self.assertEqual(set(example), {"narrow", "baseline", "wide"})
        for entry in example.values():
            self.assertEqual(entry["samples"], 120000)
            self.assertEqual(len(entry["total_rmse_mv"]), 3)
        self.assertEqual(result["scalar_evaluations"], 2448000)

    def test_synthetic_cli_workload_and_aggregate_digest(self):
        # Observe the full input to the digest without replacing the calculation.
        compare = cli.compare_training
        populations = []

        def observe(*args, **kwargs):
            result = compare(*args, **kwargs)
            populations.extend(result)
            return result

        with patch.object(cli, "compare_training", observe):
            result = invoke("synthetic")
        self.assertEqual((result["mode"], result["result"]), ("synthetic", "PASS"))
        self.assertEqual((result["records"], result["populations"], result["comparisons"]),
                         (3, 27, 81))
        self.assertEqual(len(populations), 27)
        self.assertEqual(sum(len(p["errors"]) for p in populations), 81)
        self.assertEqual([p["recordings"] for p in populations], [3] * 27)
        self.assertEqual(result["scalar_evaluations"], 3 * 16 * 8500 * 3 * 3)
        digest = hashlib.sha256()
        for chunk in json.JSONEncoder(sort_keys=True, allow_nan=False).iterencode(populations):
            digest.update(chunk.encode("utf-8"))
        self.assertEqual(result["aggregate_sha256"], digest.hexdigest())

    def test_throughput_dispatch_and_projection(self):
        # Isolate CLI workload selection and timing arithmetic from machine speed.
        count = 32 * 16 * 8500 * 3 * 3
        with patch.object(cli, "synthetic", return_value={"scalar_evaluations": count}) as run, \
                patch.object(cli.time, "perf_counter", side_effect=[2., 6.]):
            result = invoke("throughput")
        run.assert_called_once_with(32)
        self.assertEqual(result["mode"], "throughput")
        self.assertEqual(result["evaluations_per_second"], 39168000 / 4)
        self.assertEqual(result["estimated_compute_seconds_per_pass"], 4 * 17084 / 32)

    def test_real_synthetic_replay_with_current_test_inventory(self):
        # The historical report pins the original tests. Bind a temporary fixture
        # to today's files and keep the reviewed three-record result unchanged.
        archive = ROOT / "docs/tasks/CL-008-quantization.json"
        original = archive.read_bytes()
        expected = json.loads(original)["synthetic"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "replay.json"
            report = {"phase": "CL-008A", "implementation_sha256": independent_fingerprints(),
                      "synthetic": expected}
            before = json.dumps(report).encode()
            path.write_bytes(before)
            with patch.object(cli, "EVIDENCE", path):
                result = invoke("verify-only")
            self.assertEqual(result["mode"], "verify-only")
            self.assertEqual(result["records"], 3)
            self.assertEqual({k: result[k] for k in expected}, expected)
            self.assertEqual(path.read_bytes(), before)
        self.assertEqual(archive.read_bytes(), original)

    def test_replay_requires_matching_evidence_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(cli, "synthetic") as run:
            run.return_value = {"aggregate_sha256": "fixture"}
            path = Path(folder) / "report.json"
            with patch.object(cli, "EVIDENCE", path):
                with self.assertRaises(FileNotFoundError):
                    cli.execute("verify-only")
                report = {"phase": "CL-008A", "synthetic": {"aggregate_sha256": "fixture"},
                          "implementation_sha256": independent_fingerprints()}
                path.write_text(json.dumps(report))
                before = path.read_bytes()
                self.assertEqual(cli.execute("verify-only")["aggregate_sha256"], "fixture")
                self.assertEqual(path.read_bytes(), before)
                for key in ("phase", "synthetic", "implementation_sha256"):
                    path.write_text(json.dumps({**report, key: "stale"}))
                    before = path.read_bytes()
                    with self.assertRaises(ValueError):
                        cli.execute("verify-only")
                    self.assertEqual(path.read_bytes(), before)
