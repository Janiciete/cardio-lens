"""Run only synthetic B5 detectors in disposable source trees."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
# Exact substitutions, intended detectors and failure signatures.
CASES = (
    ("M01", "if hashlib.sha256(data).hexdigest() != expected:", "if False:",
     "drift_after_warmup", "ValueError not raised"),
    ("M02", 'policy["approval"] != "D-075"', "False",
     "approval_independent_of_digest", "ValueError not raised"),
    ("M03", "_checked(COMPARISON_POLICY, policy[\"comparison_policy_sha256\"])", "pass",
     "drift_after_warmup", "ValueError not raised"),
    ("M04", "return enumerate_configurations(mvp)", "return enumerate_configurations(mvp)[:-1]",
     "grid", "Tuples differ"),
    ("M05", "low, high = limits\n        bits", "if design.adc_bits == 16: limits = (-20., 20.)\n        low, high = limits\n        bits",
     "common_range", "Tuples differ"),
    ("M06", 'side="right"', 'side="left"',
     "every_threshold_and_neighbor", "Arrays are not equal"),
    ("M07", "indices + 0.5", "indices + 0.0",
     "every_threshold_and_neighbor", "Arrays are not equal"),
    ("M08", "validate_input(waveform, design)", "pass",
     "wrong_grid", "ValueError not raised"),
    ("M09", 'waveform.signal_mv, side=', 'waveform.signal_mv / np.abs(waveform.signal_mv).max(), side=',
     "no_adaptive_gain", "peak changed fixed code"),
    ("M10", "np.frombuffer(codes.tobytes(), dtype).reshape(codes.shape)", "codes",
     "immutable_and_independent", "ValueError not raised"),
)
CHILD = """
import sys, unittest
from pathlib import Path
root = Path.cwd()
sys.path.insert(0, str(root / 'tests'))
from test_benchmark_adc import BenchmarkTests, adc
assert Path(adc.__file__).resolve() == root / 'src/cardiolens/benchmark_adc.py'
test = BenchmarkTests("test_" + sys.argv[1])
result = unittest.TestResult()
test.run(result)
if result.testsRun != 1 or result.errors or result.skipped or result.expectedFailures or result.unexpectedSuccesses:
    print(result.errors, result.skipped)
    sys.exit(2)
if not result.failures:
    sys.exit(0)
failed, trace = result.failures[0]
if len(result.failures) == 1 and failed is test and 'AssertionError' in trace and sys.argv[2] in trace:
    print("DETECTED", sys.argv[2])
    sys.exit(1)
print(trace)
sys.exit(2)
"""


def run(root, detector, marker):
    return subprocess.run([sys.executable, "-I", "-B", "-c", CHILD, detector, marker],
                          cwd=root, text=True, capture_output=True)


def main():
    if shutil.disk_usage(ROOT).free < 10 * 2**30 + 10 * 2**20:
        raise SystemExit("Insufficient storage")
    caught = 0
    for key, before, after, detector, marker in CASES:
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for pattern in ("src/cardiolens/*.py", "configs/*.json", "tests/test_benchmark_adc.py"):
                for file in ROOT.glob(pattern):
                    if file.is_symlink():
                        raise ValueError("Unexpected symlink")
                    dest = root / file.relative_to(ROOT)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(file, dest)
            module = root / "src/cardiolens/benchmark_adc.py"
            original = module.read_text()
            if original.count(before) != 1:
                raise ValueError(f"{key} replacement must be unique")
            control = run(root, detector, marker)
            if control.returncode != 0:
                raise SystemExit(f"{key} invalid control: {control.stdout} {control.stderr}")
            module.write_text(original.replace(before, after))
            mutant = run(root, detector, marker)
            print(key, "test_" + detector, "control=0", "mutant=", mutant.returncode,
                  mutant.stdout.strip(), mutant.stderr.strip(), flush=True)
            caught += mutant.returncode == 1 and mutant.stdout.strip() == "DETECTED " + marker
    print(f"{caught}/{len(CASES)} targeted faults detected")
    return int(caught != len(CASES))


if __name__ == "__main__":
    sys.exit(main())
