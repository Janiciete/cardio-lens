"""CL-008A synthetic-only CLI. No dataset argument, real decoder or output file."""
import argparse
import hashlib
import json
from pathlib import Path
import resource
import shutil
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cardiolens.acquisition import load_configurations
from cardiolens.clipping_audit import compare_training
from cardiolens.dataset import Source, reference
from cardiolens.quantization import load_specs
from cardiolens.waveforms import Waveform

TRAINING_COUNT = 17084
BENCHMARK_RECORDS = 32
FEATURE = ("configs/quantizer.json", "scripts/audit_clipping.py",
           "src/cardiolens/quantization.py", "src/cardiolens/clipping_audit.py",
           "tests/test_quantization.py", "tests/test_clipping_audit.py",
           "tests/test_audit_clipping.py")
EVIDENCE = ROOT / "docs/tasks/CL-008-quantization.json"


def preflight():
    free = shutil.disk_usage(ROOT).free
    if free < 10 * 2**30 + 10 * 2**20:
        raise ValueError("Insufficient reserve and feature budget.")
    if len(load_configurations()) != 27 or len(load_specs(purpose="comparison")) != 9:
        raise ValueError("Unexpected comparison policy.")
    return {"scope": "synthetic_only", "free_bytes": free, "benchmark_approved": False,
            "implementation_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                                      for p in FEATURE}}


def invented(row):
    """Deterministic workload with distinct leads, broadband noise and overrange events."""
    rng = np.random.default_rng(row.ecg_id)
    t = np.arange(5000)[:, None] / 500
    x = np.sin(2 * np.pi * t * np.arange(1, 13)) * (1 + row.ecg_id % 4)
    x += rng.normal(0, 0.25, x.shape)
    x[::499, ::2] += 24
    x[125::373, 1::2] -= 24
    return Waveform(x)


def synthetic(n):
    records = tuple(Source(i, (i - 1) % 8 + 1, (i - 1) % 8 + 1, reference(i))
                    for i in range(1, n + 1))
    populations = compare_training(records, invented, expected_records=n,
                                   expected_patients=min(n, 8))
    count = sum(p["samples"] * len(p["errors"]) for p in populations)
    if count != n * 1224000:
        raise ValueError("Synthetic workload mismatch.")
    # Show one fixed stress-test grid. The digest covers every population and metric.
    example = {p["candidate"]: {"samples": p["samples"], "low": p["low"], "high": p["high"],
                               "total_rmse_mv": {k: e["total"]["rmse_mv"]
                                                 for k, e in p["errors"].items()}}
               for p in populations if len(p["leads"]) == 12 and p["sampling_hz"] == 500}
    digest = hashlib.sha256(json.dumps(populations, sort_keys=True, allow_nan=False).encode())
    return {"records": n, "populations": len(populations),
            "comparisons": sum(len(p["errors"]) for p in populations),
            "scalar_evaluations": count, "aggregate_sha256": digest.hexdigest(),
            "invented_12_lead_500_hz": example}


def execute(mode):
    result = preflight()
    if mode == "preflight":
        return result
    if mode == "throughput":
        start = time.perf_counter()
        stats = synthetic(BENCHMARK_RECORDS)
        elapsed = time.perf_counter() - start
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return {**result, **stats, "measured_seconds": elapsed,
                "peak_rss_bytes": rss if sys.platform == "darwin" else rss * 1024,
                "evaluations_per_second": stats["scalar_evaluations"] / elapsed,
                "estimated_compute_seconds_per_pass": elapsed * TRAINING_COUNT / BENCHMARK_RECORDS}
    if mode not in ("synthetic", "verify-only"):
        raise ValueError("Only synthetic execution is authorized.")
    stats = synthetic(3)
    if mode == "verify-only":
        archive = json.loads(EVIDENCE.read_text(encoding="utf-8"))
        if (archive["implementation_sha256"] != result["implementation_sha256"]
                or archive["synthetic"] != stats or archive["phase"] != "CL-008A"):
            raise ValueError("Synthetic replay or implementation fingerprint mismatch.")
    return {**result, **stats}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    for mode in ("preflight", "synthetic", "throughput", "verify-only"):
        modes.add_argument("--" + mode, dest="mode", action="store_const", const=mode)
    mode = parser.parse_args().mode
    result = execute(mode)
    print(json.dumps({"mode": mode, "result": "PASS", **result}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
