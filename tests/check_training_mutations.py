"""Targeted CL-008B faults. Only explicit synthetic tests in disposable source trees."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
T = "src/cardiolens/training_audit.py"
V = "src/cardiolens/clipping_verification.py"
C = "scripts/audit_training_clipping.py"
ROSTER = "test_training_audit.RosterTests."
COMPARE = "test_training_audit.ComparisonTests."
MATH = "test_clipping_verification.OracleTests."
CLI = "test_audit_training_clipping.LocalTests."
MISSED = "ValueError not raised"
CASES = (
    ("B01", T, 're.fullmatch("[1-8]", fold)', 're.fullmatch("[1-9]|10", fold)',
     ROSTER + "test_protected_partition", "Invalid training roster or partition"),
    ("B02", T, "int(key) > last", "int(key) >= last",
     ROSTER + "test_roster_rejections", "Invalid training roster or partition"),
    ("B03", T, "and len(owners) == patients", "and True",
     ROSTER + "test_missing_or_unsafe", MISSED),
    ("B04", T, "and row == rows[position]", "and True",
     ROSTER + "test_decoder_gate", "1 != 0 : unexpected decode count"),
    ("B05", T, 'row["samples"] == n * hz * 10', "True",
     COMPARE + "test_lead_denominator", MISSED),
    ("B06", T, "if previous:", "if False:",
     COMPARE + "test_non_nested", MISSED),
    ("B07", T, "reconcile(populations, oracle.report())", "pass",
     COMPARE + "test_replay_disagreement", MISSED),
    ("B08", V, "2 * k + 1", "2 * k + 0",
     MATH + "test_exact_edges", "Arrays are not equal"),
    ("B09", V, "np.abs(x) <= r", "np.abs(x) < r",
     MATH + "test_asymmetry", "max_record_fraction"),
    ("B10", V, "math.sqrt(mse)", "mse",
     MATH + "test_unequal_batches", "rmse_mv"),
    ("B11", V, "abs_tol=1e-12", "abs_tol=1e-5",
     MATH + "test_strict_numeric", MISSED),
    ("B12", C, 'checked(local / "cl-005/index.csv", inputs["index.csv"])',
     'checked(local / "cl-005/index.csv")', CLI + "test_bad_index", MISSED),
    ("B13", C, 'checked(reports / name, digest)', 'checked(reports / name)',
     CLI + "test_bad_predecessor", MISSED),
    ("B14", C, "free >= RESERVE + BUDGET", "free >= RESERVE",
     CLI + "test_space", MISSED),
    ("B15", C, "os.link(temp.name, destination)", "shutil.copyfile(temp.name, destination)",
     CLI + "test_collision", "FileExistsError not raised"),
    ("B16", C, 'and encoded(aggregate) == encoded(original["aggregate"])', "and True",
     CLI + "test_forged_aggregate", MISSED),
    ("B17", C, "prepare(raw, reports)[0] == provenance", "True",
     CLI + "test_changed_during_execution", MISSED),
    ("B18", C, '== "data/README.md"', '!= ""',
     CLI + "test_git_gate", MISSED),
)

# The child verifies both module origins and failure attribution. Setup/import errors
# and skipped tests never qualify. A control must first run every unchanged detector.
CHILD = """
import sys, unittest
from pathlib import Path
root = Path.cwd()
sys.path[:0] = [str(root/'tests'), str(root/'src'), str(root)]
name, marker, *tests = sys.argv[1:]
suite = unittest.defaultTestLoader.loadTestsFromNames(tests)
result = unittest.TestResult()
suite.run(result)
for module in ('cardiolens.training_audit', 'cardiolens.clipping_verification',
               'scripts.audit_training_clipping'):
    if module in sys.modules:
        assert Path(sys.modules[module].__file__).resolve().is_relative_to(root)
if result.errors or result.skipped or result.expectedFailures or result.unexpectedSuccesses:
    print(result.errors, result.skipped)
    sys.exit(2)
if result.testsRun != len(tests):
    sys.exit(2)
if not result.failures:
    sys.exit(0)
if len(result.failures) == 1:
    test, detail = result.failures[0]
    if test.id() == tests[0] and marker in detail and "AssertionError" in detail:
        print("DETECTED", marker)
        sys.exit(1)
print(result.failures)
sys.exit(2)
"""


def isolated(case, names):
    key, name, before, after, _, marker = case
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        for pattern in ("src/cardiolens/*.py", "scripts/*.py", "configs/*.json",
                        "docs/tasks/*.json", "docs/research_protocol.md", "tests/test_*.py"):
            for path in ROOT.glob(pattern):
                if path.is_symlink():
                    raise ValueError("Unexpected symlink")
                dest = root / path.relative_to(ROOT)
                dest.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(path, dest)
        if name:
            target = root / name
            old = target.read_text()
            if old.count(before) != 1:
                raise ValueError(f"{key} replacement is not unique")
            target.write_text(old.replace(before, after))
        result = subprocess.run([sys.executable, "-I", "-B", "-c", CHILD, key, marker, *names],
                                cwd=root, capture_output=True, text=True)
        print(key, result.returncode, *names, result.stdout.strip(), flush=True)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        if result.returncode == 1 and not result.stdout.startswith("DETECTED "):
            return 2
        return result.returncode


if __name__ == "__main__":
    if shutil.disk_usage(ROOT).free < 10 * 2**30 + 10 * 2**20:
        raise SystemExit("Storage reserve")
    detectors = [case[4] for case in CASES]
    if isolated(("control", "", "", "", "", ""), detectors) != 0:
        raise SystemExit("Detector baseline failed")
    caught = sum(isolated(case, [case[4]]) == 1 for case in CASES)
    print(f"{caught}/{len(CASES)} targeted faults detected")
    sys.exit(0 if caught == len(CASES) else 1)
