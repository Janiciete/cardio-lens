"""CL-005. Offline cohort and original-waveform integrity audit."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

CODE_ROOT = Path(__file__).resolve().parents[1]
ROOT = CODE_ROOT
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from cardiolens import dataset, waveforms
from cardiolens.dataset import AuditError, require
from cardiolens.waveforms import safe_path
from scripts import acquire_ptbxl as acquisition

RELEASE = Path("ptb-xl/1.0.3")
BASELINE = "cl-005-dataset-audit.json"
CL3 = "docs/tasks/CL-003-ptb-xl-provenance.json"
CL4 = "docs/tasks/CL-004-label-audit.json"
CL4_SHA = "5fd9d97d57d38356bdb11029e2201d486ec763bda9b412a19c627321f5d85519"
CONFIG = "configs/mvp.json"
EXPECTED = (21799, 21388, 411, 17084)
RESERVE = 10 * 2**30
BUDGET = 50 * 2**20
CODE = (Path(__file__), Path(dataset.__file__), Path(waveforms.__file__))


def now():
    return datetime.now(timezone.utc).isoformat()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def sha(content):
    return hashlib.sha256(content).hexdigest()


def checked(path, expected=None):
    safe_path(path)
    require(path.is_file(), "missing_input", file=path.name)
    content = path.read_bytes()
    require(expected is None or sha(content) == expected, "input_fingerprint", file=path.name)
    return content


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT,
                                   text=True, stderr=subprocess.PIPE).strip()


def implementation():
    return {"base_git_head": git("rev-parse", "HEAD"),
            "working_tree": "dirty" if git("status", "--porcelain") else "clean",
            "python": platform.python_version(), "os": platform.system(),
            "architecture": platform.machine(), "wfdb": waveforms.wfdb.__version__,
            "numpy": waveforms.np.__version__,
            "code_sha256": {str(p.resolve().relative_to(CODE_ROOT)): sha(checked(p.resolve()))
                            for p in CODE}}


def space():
    free = shutil.disk_usage(ROOT / "data").free
    require(free >= RESERVE + BUDGET, "insufficient_storage")
    return free


def storage(raw, local, reports, output, destination):
    for path in (raw, raw / "records500", local, reports):
        safe_path(path)
        require(path.is_dir(), "missing_directory")
    for path in (output, reports / BASELINE, destination):
        safe_path(path)
    require(git("ls-files", "--", "data") == "data/README.md", "unexpected_tracked_data")
    for path in (raw, local / "labels.csv", output / "index.csv", output / "audit.sha256",
                 reports / BASELINE, destination):
        git("check-ignore", "-q", "--", str(path.relative_to(ROOT)))
    return space()


def sources(raw, local, reports):
    """The accepted archive anchors the exact metadata, label files and predecessor runs."""
    four = json.loads(checked(ROOT / CL4, CL4_SHA))
    e = four["evidence"]
    inputs = e["input_sha256"]
    three = json.loads(checked(ROOT / CL3, inputs[CL3]))
    require(three["source"]["version"] == e["version"] == "1.0.3"
            and three["source"]["dataset"] == e["dataset"] == "PTB-XL"
            and three["fingerprints"]["publisher_index_sha256"] == inputs["SHA256SUMS.txt"],
            "release_mismatch")
    for name, fingerprint in e["code_sha256"].items():
        checked(CODE_ROOT / name, fingerprint)
    checked(CODE_ROOT / "scripts/acquire_ptbxl.py", three["implementation"]["script_sha256"])
    for name in ("labels.csv", "label_issues.csv"):
        checked(local / name, e["output_sha256"][name])
    require(checked(local / "audit.sha256").decode().strip() == four["generation"]["manifest_sha256"],
            "label_manifest_link")
    for event, filename in (
        (three["acquisition"], "ptb-xl-1.0.3.json"),
        (three["verification"], f"ptb-xl-1.0.3-verify-{three['verification']['run_id']}.json"),
        (four["generation"], "cl-004-label-audit.json"),
        (four["verification"], f"cl-004-verify-{four['verification']['run_id']}.json"),
    ):
        report = json.loads(checked(reports / filename, event["manifest_sha256"]))
        require(report["run_id"] == event["run_id"] and report["result"] == event["result"],
                "predecessor_run")

    config = json.loads(checked(ROOT / CONFIG, inputs[CONFIG]))
    d = config["dataset"]
    require(d["name"] == "PTB-XL" and d["version"] == "1.0.3"
            and d["training_folds"] == list(range(1, 9))
            and d["validation_folds"] == [9] and d["test_folds"] == [10]
            and d["reference_sampling_hz"] == waveforms.HZ
            and d["duration_seconds"] == waveforms.SECONDS
            and tuple(config["acquisition"]["lead_sets"]["12"]) == waveforms.LEADS
            and tuple(d["diagnostic_classes"]) == dataset.CLASSES, "configuration_mismatch")
    entries = acquisition.parse_index(checked(raw / "SHA256SUMS.txt", inputs["SHA256SUMS.txt"]))
    for name in ("ptbxl_database.csv", "scp_statements.csv"):
        require(entries[name] == inputs[name], "publisher_metadata_link")
        checked(raw / name, entries[name])
    provenance = {"dataset": d["name"], "version": d["version"], "cl004_archive_sha256": CL4_SHA,
                  "input_sha256": {**inputs, **e["output_sha256"]},
                  "acquisition_verification": three["verification"]["run_id"],
                  "label_generation": four["generation"]["run_id"],
                  "label_manifest_sha256": four["generation"]["manifest_sha256"],
                  "label_verification": four["verification"]["run_id"]}
    return provenance, entries


def scan(raw, records, entries):
    completed = 0
    for row in records:
        try:
            waveforms.load_waveform(raw, row, entries)
        except AuditError as error:
            error.details.update(ecg_id=row.ecg_id, completed=completed)
            raise
        except Exception as error:
            raise AuditError("waveform_read", ecg_id=row.ecg_id, completed=completed,
                             exception=type(error).__name__) from error
        completed += 1
        if completed % 1000 == 0:
            space()
            print(f"Validated {completed}/{len(records)}", flush=True)
    require(completed == EXPECTED[1], "waveform_coverage")
    return {"validated": completed, "publisher_hashes_matched": 2 * completed,
            "shape": list(waveforms.SHAPE), "lead_names": list(waveforms.LEADS),
            "units": "mV", "dtype": "float64", "sampling_hz": waveforms.HZ,
            "duration_seconds": waveforms.SECONDS, "all_finite": True}


def compare_original(baseline, output, index, evidence):
    report_bytes = checked(baseline)
    fingerprint = sha(report_bytes)
    require(checked(output / "audit.sha256") == (fingerprint + "\n").encode(),
            "generation_digest")
    original = json.loads(report_bytes)
    require(original["task"] == "CL-005" and original["mode"] == "run"
            and original["result"] == "generated" and original["evidence"] == evidence,
            "generation_evidence_mismatch")
    disk_index = checked(output / "index.csv")
    require(disk_index == index, "index_mismatch")
    dataset.verify_index(disk_index, ROOT / "data/raw" / RELEASE / "ptbxl_database.csv",
                         output.parent / "labels.csv")
    return {"audit_run_id": original["run_id"], "audit_manifest_sha256": fingerprint}


def publish(destination, report, output=None, index=b""):
    """Exclusive creation. The final manifest is the completion marker."""
    content = encoded(report)
    prior = list(destination.parent.glob("cl-005-*.json"))
    directory = ROOT / "data/processed" / RELEASE / "cl-005"
    if directory.exists():
        safe_path(directory)
        prior.extend(directory.iterdir())
    used = sum(p.lstat().st_blocks * 512 for p in prior)
    require(used + len(content) + len(index) + 65536 <= BUDGET, "storage_budget")
    space()
    safe_path(destination)
    with TemporaryDirectory(dir=destination.parent, prefix=".cl-005-") as tmp:
        stage = Path(tmp)
        manifest = stage / "manifest"
        manifest.write_bytes(content)
        if output is not None:
            safe_path(output)
            require(not output.exists() and not destination.exists(), "prior_outputs")
            # Reserve the directory exclusively. Incomplete files cannot pass verification.
            output.mkdir(mode=0o700)
            with (output / "index.csv").open("xb") as stream:
                stream.write(index)
            with (output / "audit.sha256").open("xb") as stream:
                stream.write((sha(content) + "\n").encode())
        os.link(manifest, destination)


def execute(mode):
    require(mode in ("run", "verify", "preflight"), "invalid_mode")
    run_id = uuid4().hex
    start = now()
    print(f"CL-005 {mode} run {run_id}", flush=True)
    raw = ROOT / "data/raw" / RELEASE
    local = ROOT / "data/processed" / RELEASE
    reports = ROOT / "data/manifests"
    output = local / "cl-005"
    baseline = reports / BASELINE
    destination = reports / f"cl-005-verify-{run_id}.json" if mode == "verify" else baseline
    free = storage(raw, local, reports, output, destination)
    if mode == "run":
        require(not output.exists() and not baseline.exists(), "prior_outputs")
    if mode == "verify":
        require(output.is_dir() and baseline.is_file(), "missing_generation")
    provenance, entries = sources(raw, local, reports)
    code = implementation()
    if mode == "preflight":
        state = "prior outputs exist, do not regenerate" if baseline.exists() or output.exists() else "no prior outputs"
        print(f"PASS preflight | {free / 2**30:.2f} GiB free | {state}")
        return
    info = {"task": "CL-005", "run_id": run_id, "mode": mode, "started_utc": start}
    try:
        joined = dataset.build_dataset(raw / "ptbxl_database.csv", local / "labels.csv",
                                       local / "label_issues.csv")
        audit = joined.audit
        counts = (audit["original"], audit["eligible"], audit["excluded"],
                  audit["cohorts"]["eligible"]["recordings"]["train"])
        require(counts == EXPECTED, "cohort_counts", observed=counts)
        index = joined.index_bytes()
        require(len(index) < BUDGET, "index_budget")
        if mode == "run":
            dataset.verify_index(index, raw / "ptbxl_database.csv", local / "labels.csv")
        evidence = {"sources": provenance, "code_sha256": code["code_sha256"],
                    "policies": [f"D-0{i}" for i in range(38, 46)],
                    "partitions": audit, "index_sha256": sha(index)}
        evidence["waveforms"] = scan(raw, joined.records, entries)
        require(implementation() == code and sources(raw, local, reports)[0] == provenance,
                "inputs_changed")
        storage(raw, local, reports, output, destination)
        if mode == "verify":
            info.update(compare_original(baseline, output, index, evidence))
        result = "verified" if mode == "verify" else "generated"
        report = dict(info, result=result, implementation=code, evidence=evidence,
                      index_bytes=len(index), free_start_bytes=free, free_before_write_bytes=space(),
                      peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                      (1 if sys.platform == "darwin" else 1024), finished_utc=now())
        publish(destination, report, output if mode == "run" else None,
                index if mode == "run" else b"")
    except (Exception, KeyboardInterrupt) as error:
        failure = reports / f"cl-005-failed-{run_id}.json"
        reason = str(error) if isinstance(error, AuditError) else type(error).__name__
        try:
            safe_path(failure)
            git("check-ignore", "-q", "--", str(failure.relative_to(ROOT)))
            publish(failure, dict(info, result="failed", reason=reason, finished_utc=now(),
                                  private_details=getattr(error, "details", {})))
            print(f"Private diagnostic: data/manifests/{failure.name}", file=sys.stderr)
        except (OSError, ValueError, subprocess.SubprocessError):
            print("Could not safely save diagnostic.", file=sys.stderr)
        raise
    print(f"{result.upper()} {run_id} | {audit['eligible']} waveforms | data/manifests/{destination.name}")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for flag, mode in (("--preflight", "preflight"), ("--run", "run"), ("--verify-only", "verify")):
        group.add_argument(flag, dest="mode", action="store_const", const=mode)
    args = parser.parse_args()
    try:
        require(sys.version_info[:2] in ((3, 11), (3, 12))
                and Path(sys.prefix).resolve() == ROOT / ".venv", "use_project_venv")
        os.umask(0o077)
        execute(args.mode)
    except (Exception, KeyboardInterrupt) as error:
        reason = str(error) if isinstance(error, AuditError) else type(error).__name__
        print(f"FAILED {reason}. No success for this run.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
