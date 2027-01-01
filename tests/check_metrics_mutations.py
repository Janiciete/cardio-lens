"""CL-009D. Synthetic mutation checks, in disposable copies only.

Print the frozen plan as JSON, or run with --run PLAN_SHA256. The latter emits
one JSON line per case, then a summary. Redirect detailed logs to private storage.
"""
import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import difflib
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
A = "test_payload.PayloadTests.test_"
B = "test_fidelity.FidelityTests.test_"
C = "test_acquisition_metrics.AcquisitionMetricsTests.test_"
D = "test_metrics_verification.MetricGuardTests.test_"


@dataclass(frozen=True)
class Case:
    key: str
    module: str
    before: str
    after: str
    test: str
    defect: str
    signature: str
    # When a numerical assertion fails, require its actual AND expected operands.
    mismatch: tuple[float, float] | None = None


CASES = (
    Case("M01", "payload", "size, remainder = divmod(bits, 8)",
         "size, remainder = divmod(bits, 8)\n    if config.adc_bits == 12: size = 2 * scalar_count",
         A+"packed_12", "Charge uint16 storage for packed 12-bit codes",
         "(90000, 15000) != (90000, 11250)"),
    Case("M02", "payload", "bits = scalar_count * config.adc_bits", "bits = rate",
         A+"packed_12", "Omit duration in payload bits", "(9000, 1125) != (90000, 11250)"),
    Case("M03", "payload", "return tuple(_calculate(c, SECONDS) for c in grid)",
         "rows = (_calculate(c, SECONDS) for c in grid)\n"
         "    return tuple({r.data_rate_bits_per_second: r for r in rows}.values())",
         A+"equal_rate_distinct_designs", "Collapse the 4000 bit/s tie by rate",
         "Lists differ: [('L01-F500-B08', 5000)] != [('L01-F250-B16', 2500)"),
    Case("M04", "fidelity", "x = selected.signal_mv[:, columns]",
         "full = AcquisitionConfig(source.lead_names, 500, 16)\n"
         "    simulated = BenchmarkWaveform(resample_waveform(select_leads(source, full.leads), 500), full)\n"
         "    x = simulated.signal_mv[:, [full.leads.index(n) for n in names]]",
         B+"midrise_zero", "Use the simulated full design as common-grid reference",
         "Not equal to tolerance", (0, 10/65536)),
    Case("M05", "fidelity", "result[::factor] = samples",
         "result[::factor] = np.roll(samples, -1, axis=0)",
         B+"all_knots", "Shift retained knots one native sample early",
         "self.assertEqual(y[::step].tobytes(), x.tobytes())"),
    Case("M06", "fidelity", "samples[-2:-1]", "samples[-1:]",
         B+"ramp_250", "Hold the final knot", "Not equal to tolerance", (2.499, 2.4985)),
    Case("M07", "fidelity", '("full", 0, 10)', '("full", 0, 9)',
         B+"edge_denominators", "Discard the last second of the primary interval",
         "[2700, 300, 2400, 300] != [3000, 300, 2400, 300]"),
    Case("M08", "fidelity", "[retained.index(name) for name in names]",
         "list(range(len(names)))", B+"matched_ii", "Select columns by position",
         "Not equal to tolerance", (2.0390625, 0.0390625)),
    Case("M09", "fidelity", "error = estimate - reference", "error = reference - estimate",
         B+"signed_bias", "Reverse the signed residual", "Not equal to tolerance", (-1, 1)),
    Case("M10", "acquisition_metrics", "return Population(recordings, self.undefined, self.total.metrics(),",
         "from dataclasses import replace\n"
         "        pooled = replace(self.total.metrics(), rmse_mv=sum(self.values)/recordings)\n"
         "        return Population(recordings, self.undefined, pooled,",
         C+"equal_record_trap", "Average individual RMSEs", "Not equal to tolerance", (1, math.sqrt(2))),
    Case("M11", "fidelity", 'reason = "zero_reference_energy"',
         'relative = _root(10000 * self.error_energy / Fraction(1e-12), "relative RMS")',
         B+"zero_energy", "Substitute epsilon for zero energy", "0.0 is not None"),
    Case("M12", "fidelity", "return Fidelity(configuration, names, SECONDS, adc_details=details,\n"
         "                    **{name: _windows(*parts) for name, parts in stages.items()})",
         "from dataclasses import replace\n"
         "    scores = {name: _windows(*parts) for name, parts in stages.items()}\n"
         "    wrong = scores['sampling'].full.rmse_mv + scores['common_adc'].full.rmse_mv\n"
         "    c = scores['combined']\n"
         "    scores['combined'] = replace(c, full=replace(c.full, rmse_mv=wrong))\n"
         "    return Fidelity(configuration, names, SECONDS, adc_details=details, **scores)",
         D+"combined_cancellation", "Add stage RMSEs", "0.078125 != 0.0 : stage cancellation"),
    Case("M13", "fidelity", "return _metrics(reference[sample], error[sample])",
         "keep = np.all(np.abs(reference[sample]) <= 10, axis=1)\n"
         "        return _metrics(reference[sample][keep], error[sample][keep])",
         B+"clipping_endpoints", "Remove strictly overrange native observations", "2500 != 5000"),
    Case("M14", "fidelity", " or not np.isfinite(values).all()", "",
         D+"nonfinite_guard", "Allow nonfinite voltages through the input guard",
         "ValueError not raised : nonfinite voltage accepted"),
    Case("X1", "fidelity", "_energy(error, peak),", "Fraction(float(_energy(error, peak))),",
         C+"scaled_energy", "Narrow block error energy before merging",
         "Not equal to tolerance", (0, math.sqrt(3))),
    Case("X2", "fidelity", "self.reference_energy + other.reference_energy", "other.reference_energy",
         C+"reference_weight", "Keep only latest reference energy",
         "Not equal to tolerance", (100/3, 100/math.sqrt(10))),
    Case("X3", "fidelity", "self.error_energy + other.error_energy",
         "(self.error_energy if self.reference_energy else 0) + other.error_energy",
         C+"zero_mixed", "Lose preceding zero-reference error energy",
         "Not equal to tolerance", (0, 75)),
    Case("X4", "acquisition_metrics", "percentile(19, 20)",
         "float(ordered[(19*len(values)-1)//20])",
         C+"even_odd", "Use nearest rank for p95", "Not equal to tolerance", (6, 5.7)),
    Case("X5", "acquisition_metrics", " or ordinal != len(self.values)", "",
         C+"population_guards", "Admit ordinal 1 to an empty cell", "ValueError not raised"),
    Case("X6", "acquisition_metrics", "self.values.append(block.rmse())",
         "self.values.append((block if self.total is None else self.total.merge(block)).rmse())",
         C+"equal_record_trap", "Store running pooled RMSE instead of each recording",
         "0.7071067811865476 != 1"),
)

# A fresh isolated interpreter imports the intended copy. Only bounded numerical
# assertion operands are extracted. Errors, fixture failures and skips never count.
WORKER = r"""
import hashlib, importlib, json, os, sys, unittest
from pathlib import Path

root = Path.cwd()
test_id, target, expected_hash, forbidden = sys.argv[1:]
def guard(event, args):
    if event in ('open', 'os.listdir', 'os.scandir') and args and isinstance(args[0], (str, bytes)):
        if Path(os.fsdecode(args[0])).resolve().is_relative_to(forbidden):
            raise PermissionError("Research data excluded")
    if event in ('socket.connect', 'subprocess.Popen'):
        raise PermissionError("Unexpected external operation")
sys.addaudithook(guard)
sys.path[:0] = [str(root / 'tests'), str(root / 'src')]
module, cls, name = test_id.split('.')
tests = importlib.import_module(module)
assert Path(tests.__file__).resolve() == root/'tests'/(module+'.py')
tested = sys.modules['cardiolens.'+target]
path = Path(tested.__file__).resolve()
assert path == root/'src/cardiolens'/(target+'.py')
assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash
import numpy as np
class Result(unittest.TestResult):
    pair = None
    ordinal = None
    def addFailure(self, test, err):
        tb = err[2]
        while tb:
            frame = tb.tb_frame
            if frame.f_globals.get('__name__') == module:
                loc = frame.f_locals
                if frame.f_code.co_name == 'close':
                    a,b = (loc[k] for k in frame.f_code.co_varnames[1:3])
                    for actual, wanted in zip(np.ravel(a), np.ravel(b), strict=True):
                        if not np.isclose(actual, wanted, atol=1e-12, rtol=1e-12):
                            self.pair = [float(actual), float(wanted)]
                            break
                if name == 'test_population_guards' and frame.f_code.co_name == name:
                    self.ordinal = loc.get('i')
            tb = tb.tb_next
        super().addFailure(test, err)
test = getattr(tests, cls)(name)
result = Result()
unittest.TestSuite([test]).run(result)
assert all(Path(m.__file__).resolve().parent == root/'src/cardiolens'
           for k,m in sys.modules.items() if k=='cardiolens' or k.startswith('cardiolens.'))
valid = (test.id()==test_id and result.testsRun==1 and not result.errors and
         not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses)
failure = len(result.failures)==1 and result.failures[0][0] is test
print(json.dumps(dict(imported=str(path.relative_to(root)), sha256=expected_hash,
                      test=test.id(), pair=result.pair, ordinal=result.ordinal,
                      failures=[t for _,t in result.failures], errors=[t for _,t in result.errors])))
sys.exit(0 if valid and result.wasSuccessful() else 1 if valid and failure else 2)
"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inputs():
    names = [p for pattern in ("src/cardiolens/*.py", "configs/*.json")
             for p in ROOT.glob(pattern)]
    names.extend(ROOT/"tests"/(s.split(".")[0]+".py") for s in (A, B, C, D))
    if any(p.resolve() != p for p in names):
        raise ValueError("Unsafe input path")
    return {p.relative_to(ROOT): p.read_bytes() for p in sorted(names)}


def change(case, data):
    path = Path("src/cardiolens") / (case.module+".py")
    original = data[path].decode()
    if original.count(case.before) != 1 or case.before == case.after:
        raise ValueError(f"{case.key} requires one exact edit")
    changed = original.replace(case.before, case.after, 1)
    compile(changed, str(path), "exec")
    diff = "".join(difflib.unified_diff(original.splitlines(True), changed.splitlines(True),
                                        fromfile=str(path), tofile=str(path)))
    return path, changed.encode(), diff


def plan(data):
    edits = []
    for case in CASES:
        path, mutated, diff = change(case, data)
        edits.append(dict(**asdict(case), original_sha256=sha(data[path]),
                          mutant_sha256=sha(mutated), diff=diff, diff_sha256=sha(diff.encode())))
    return dict(runner_sha256=sha(Path(__file__).read_bytes()), cases=edits,
                files={str(k): sha(v) for k, v in data.items()})


def run_child(root, case, digest, timeout):
    started = time.perf_counter()
    cmd = [sys.executable, "-I", "-B", "-c", WORKER, case.test, case.module, digest, str(ROOT/"data")]
    try:
        p = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        return dict(exit_code=None, elapsed=time.perf_counter()-started,
                    stdout=(exc.stdout or b"").decode(), stderr=(exc.stderr or b"").decode())
    return dict(exit_code=p.returncode, elapsed=time.perf_counter()-started,
                stdout=p.stdout, stderr=p.stderr, output_sha256=sha(p.stdout.encode()))


def isolated(case, data, spec, mutate, timeout):
    with tempfile.TemporaryDirectory(prefix="cl009d-") as temp:
        root = Path(temp).resolve()
        for rel, content in data.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_bytes(content)
        path, changed, diff = change(case, data)
        if mutate:
            (root / path).write_bytes(changed)
        for rel, content in data.items():
            if (root / rel).read_bytes() != (changed if mutate and rel == path else content):
                raise ValueError("Unexpected copy difference")
        if (root / "data").exists() or sha(diff.encode()) != spec["diff_sha256"]:
            raise ValueError("Unexpected copy or mutation diff")
        digest = spec["mutant_sha256" if mutate else "original_sha256"]
        if sha((root / path).read_bytes()) != digest:
            raise ValueError("Implementation digest mismatch")
        allocated = sum(p.stat().st_blocks*512 for p in root.rglob("*") if p.is_file())
        if shutil.disk_usage(root).free < 10*2**30:
            raise OSError("Storage reserve breached")
        run = run_child(root, case, digest, timeout)
        run["temporary_bytes"] = allocated
        run["import_sha256"] = digest
        if any((root / rel).read_bytes() != (changed if mutate and rel == path else original)
               for rel, original in data.items()):
            raise ValueError("Unexpected change during detector")
    if root.exists():
        raise OSError("Temporary copy remains")
    return run


def classify(case, run):
    if run["exit_code"] is None:
        return "timeout"
    if run["exit_code"] not in (0, 1) or run["stderr"]:
        return "infrastructure"
    result = json.loads(run["stdout"])
    if (result["test"] != case.test or result["sha256"] != run["import_sha256"]
            or result["errors"]):
        return "infrastructure"
    if run["exit_code"] == 0:
        return "surviving"
    trace, = result["failures"]
    if "AssertionError" not in trace or case.signature not in trace:
        return "invalid"
    if case.mismatch:
        if not result["pair"] or not all(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
                                         for a, b in zip(result["pair"], case.mismatch, strict=True)):
            return "invalid"
    if case.key == "X5" and result["ordinal"] != 1:
        return "invalid"
    return "detected"


def run_case(case, data, spec):
    controls = []
    row = dict(case=case.key, detector=case.test, controls=controls, attempted=False)
    try:
        for _ in range(3):
            control = isolated(case, data, spec, False, 120)
            controls.append(control)
            if classify(case, control) != "surviving":
                return dict(row, outcome="infrastructure", reason="Unchanged control failed")
        timeout = max(30, 5*statistics.median(c["elapsed"] for c in controls))
        row.update(timeout=timeout, attempted=True)
        row["mutant"] = isolated(case, data, spec, True, timeout)
        row["outcome"] = classify(case, row["mutant"])
    except (ValueError, OSError, KeyError) as exc:
        row.update(outcome="infrastructure", reason=str(exc))
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", metavar="PLAN_SHA256")
    args = parser.parse_args()
    data = inputs()
    manifest = plan(data)
    frozen = (json.dumps(manifest, sort_keys=True, indent=2)+"\n").encode()
    if not args.run:
        sys.stdout.buffer.write(frozen)
        return 0
    if args.run != sha(frozen) or not __debug__:
        raise SystemExit("Plan or input drift")
    counts = Counter()
    attempted = 0
    for case, spec in zip(CASES, manifest["cases"], strict=True):
        if shutil.disk_usage(ROOT).free < 10*2**30 + 10*2**20 or data != inputs():
            raise SystemExit("Stop on storage or input drift")
        row = run_case(case, data, spec)
        counts[row["outcome"]] += 1
        attempted += row["attempted"]
        print(json.dumps(row, sort_keys=True), flush=True)
        if not row["attempted"]:
            break
    evaluable = counts["detected"] + counts["surviving"]
    peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * (1 if sys.platform=="darwin" else 1024)
    print(json.dumps(dict(plan_sha256=args.run, attempted=attempted, outcomes=counts,
                          rate=counts["detected"]/evaluable if evaluable else None, peak_bytes=peak)))
    return 0 if counts["detected"] == len(CASES) == 20 and peak < 512*2**20 and data==inputs() else 1


if __name__ == "__main__":
    sys.exit(main())
