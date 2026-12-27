"""CL-004. Audit local PTB-XL metadata without reading waveforms or using a network."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

CODE_ROOT = Path(__file__).resolve().parents[1]
ROOT = CODE_ROOT
sys.path.insert(0, str(ROOT / "src"))
from cardiolens import label_audit, labels

VERSION = "1.0.3"
EXPECTED = 21_799
RESERVE = 10 * 2**30
BUDGET = 25 * 2**20
EVIDENCE = "docs/tasks/CL-003-ptb-xl-provenance.json"
CONFIG = "configs/mvp.json"
DATABASE, CATALOG = "ptbxl_database.csv", "scp_statements.csv"
INDEX = "SHA256SUMS.txt"
POLICIES = ["D-032", "D-033", "D-034", "D-035", "D-036", "D-037"]
MANIFEST = "cl-004-label-audit.json"
CODE = (Path(__file__).resolve(), Path(labels.__file__), Path(label_audit.__file__))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encoded(report):
    return (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args],
                                   cwd=ROOT, text=True).strip()


def space(directory, needed=BUDGET):
    free = shutil.disk_usage(directory).free
    require(free >= RESERVE + needed, "Insufficient space above the 10 GiB reserve.")
    return free


def safe_path(path):
    require(not path.is_symlink() and path.resolve() == path, "Symlink in an audit path.")


def check_storage():
    data = ROOT / "data"
    for relative in ("", "manifests", "processed", "processed/ptb-xl",
                     f"processed/ptb-xl/{VERSION}"):
        path = data / relative
        safe_path(path)
        if path.exists():
            require(path.is_dir() and path.stat().st_dev == data.stat().st_dev,
                    "Expected local directories on the data filesystem.")
    require(git("ls-files", "--", "data") == "data/README.md", "Unexpected tracked data.")
    for path in ("data/processed", "data/manifests", f"data/manifests/{MANIFEST}",
                 f"data/processed/ptb-xl/{VERSION}/labels.csv",
                 f"data/processed/ptb-xl/{VERSION}/label_issues.csv",
                 f"data/raw/ptb-xl/{VERSION}/{DATABASE}", f"data/raw/ptb-xl/{VERSION}/{CATALOG}"):
        git("check-ignore", "-q", "--", path)
    return space(data)


def source_fingerprints(raw):
    """Bind both CSVs to the publisher list fingerprint archived during CL-003."""
    config = json.loads((ROOT / CONFIG).read_bytes())["dataset"]
    expected = {
        "name": "PTB-XL", "version": VERSION, "diagnostic_classes": list(labels.CLASSES),
        "training_folds": list(label_audit.TRAIN), "validation_folds": [9], "test_folds": [10],
    }
    require(all(config[key] == value for key, value in expected.items()),
            "Dataset, class order or fold configuration changed.")
    evidence = json.loads((ROOT / EVIDENCE).read_bytes())
    require(evidence["task"] == "CL-003" and evidence["source"]["dataset"] == "PTB-XL"
            and evidence["source"]["version"] == VERSION
            and evidence["inventory"]["metadata_records"] == EXPECTED
            and evidence["acquisition"]["result"] == evidence["verification"]["result"] == "passed"
            and evidence["acquisition"]["run_id"] == evidence["verification"]["acquisition_run_id"]
            and evidence["acquisition"]["manifest_sha256"]
            == evidence["verification"]["acquisition_manifest_sha256"], "Invalid CL-003 evidence.")
    for name in (INDEX, DATABASE, CATALOG):
        safe_path(raw / name)
        require((raw / name).is_file(), f"Missing source {name}.")
    fingerprint = digest(raw / INDEX)
    require(fingerprint == evidence["fingerprints"]["publisher_index_sha256"],
            "Publisher index differs from CL-003.")
    published = {}
    with (raw / INDEX).open(encoding="ascii") as index:
        for line in index:
            value, name = line.split()
            if name in (DATABASE, CATALOG):
                require(name not in published, "Duplicate input checksum.")
                published[name] = value
    for name in (DATABASE, CATALOG):
        require(published.get(name) == digest(raw / name), f"Publisher hash mismatch for {name}.")
    return {**published, INDEX: fingerprint, EVIDENCE: digest(ROOT / EVIDENCE),
            CONFIG: digest(ROOT / CONFIG)}


def implementation():
    return {
        "base_git_head": git("rev-parse", "HEAD"),
        "working_tree": "dirty" if git("status", "--porcelain=v1") else "clean",
        "python": platform.python_version(), "os": platform.system(),
        "architecture": platform.machine(),
        "code_sha256": {str(path.relative_to(CODE_ROOT)): digest(path) for path in CODE},
    }


def compute(raw, catalog):
    with (raw / DATABASE).open(encoding="utf-8-sig", newline="") as stream:
        records = label_audit.read_records(stream)
    targets, issues = io.StringIO(), io.StringIO()
    summary = label_audit.audit(records, catalog, targets, issues)
    files = {"labels.csv": targets.getvalue().encode(), "label_issues.csv": issues.getvalue().encode()}
    require(sum(map(len, files.values())) < BUDGET - 2**20, "Derived outputs exceed the audit budget.")
    return summary, files


def save_new(path, content):
    """Exclusive creation. Never replace a prior run or follow an existing output."""
    safe_path(path)
    space(path.parent, len(content) + 2**20)
    with path.open("xb") as output:
        output.write(content)


def stage_outputs(directory, files, content):
    """Publish a complete local directory, then let the caller write the run report last."""
    directory.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory.parent, prefix=".cl-004-") as temp:
        staged = Path(temp) / "outputs"
        staged.mkdir()
        for name, body in files.items():
            save_new(staged / name, body)
        save_new(staged / "audit.sha256", (hashlib.sha256(content).hexdigest() + "\n").encode())
        require(not directory.exists() and not directory.is_symlink(), "Output path already exists.")
        staged.rename(directory)


def verify(baseline, directory, evidence, files):
    for path in (baseline, directory / "audit.sha256"):
        safe_path(path)
        require(path.is_file(), "Missing original audit evidence.")
    content = baseline.read_bytes()
    fingerprint = hashlib.sha256(content).hexdigest()
    require((directory / "audit.sha256").read_text().strip() == fingerprint,
            "Audit manifest fingerprint changed.")
    original = json.loads(content)
    require(original["task"] == "CL-004" and original["mode"] == "run"
            and original["result"] == "generated"
            and original["implementation"]["code_sha256"] == evidence["code_sha256"]
            and original["evidence"] == evidence, "Stale or inconsistent audit evidence.")
    for name, expected in files.items():
        path = directory / name
        safe_path(path)
        require(path.is_file() and path.stat().st_size == len(expected)
                and path.read_bytes() == expected, f"Derived file mismatch: {name}.")
    return {"audit_run_id": original["run_id"], "audit_manifest_sha256": fingerprint}


def execute(mode):
    require(mode in ("preflight", "run", "verify"), "Unknown audit mode.")
    run_id = uuid4().hex
    started = datetime.now(timezone.utc).isoformat()
    print(f"CL-004 {mode} run {run_id}", flush=True)
    raw = ROOT / "data/raw/ptb-xl" / VERSION
    directory = ROOT / "data/processed/ptb-xl" / VERSION
    reports = ROOT / "data/manifests"
    baseline = reports / MANIFEST
    free = check_storage()
    sources = source_fingerprints(raw)
    code = implementation()
    with (raw / CATALOG).open(encoding="utf-8-sig", newline="") as stream:
        catalog = labels.read_catalog(stream)
    with (raw / DATABASE).open(encoding="utf-8-sig", newline="") as stream:
        label_audit.columns(csv.reader(stream, strict=True))
    print(f"PTB-XL {VERSION} | Python {code['python']} | {free/2**30:.2f} GiB free")
    if mode == "preflight":
        print("PASS preflight: source hashes, catalog, schema, config, Git exclusions and space.")
        return
    if mode == "run":
        require(not directory.exists() and not baseline.exists() and not baseline.is_symlink(),
                "Prior outputs exist. Preserve them and use --verify-only or investigate.")
    summary, files = compute(raw, catalog)
    require(sources == source_fingerprints(raw) and code == implementation(),
            "Sources, implementation or Git state changed during the audit.")
    cohort = summary["cohort"]
    blocked = cohort["original"] != EXPECTED or cohort["quarantined"] > 0
    if blocked:
        del files["labels.csv"]
    evidence = {
        "dataset": "PTB-XL", "version": VERSION, "policies": POLICIES,
        "input_sha256": sources, "code_sha256": code["code_sha256"],
        "output_sha256": {name: hashlib.sha256(body).hexdigest() for name, body in files.items()},
        "audit": summary,
    }
    report = {"task": "CL-004", "run_id": run_id, "mode": mode, "started_utc": started,
              "implementation": code, "evidence": evidence}
    if mode == "verify":
        require(not blocked, "Unresolved quarantine or incorrect recording count.")
        report.update(verify(baseline, directory, evidence, files))
        report["result"] = "verified"
        destination = reports / f"cl-004-verify-{run_id}.json"
    else:
        report["result"] = "blocked" if blocked else "generated"
        destination = reports / f"cl-004-blocked-{run_id}.json" if blocked else baseline
        if blocked:
            directory = directory.parent / f"cl-004-blocked-{run_id}"
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    content = encoded(report)
    check_storage()
    reports.mkdir(exist_ok=True)
    if mode == "run":
        stage_outputs(directory, files, content)
    save_new(destination, content)
    print(json.dumps(cohort, sort_keys=True))
    print(f"Evidence: {destination.relative_to(ROOT)}")
    if blocked:
        raise ValueError("Blocked: resolve quarantines or count mismatch. No targets released.")
    if cohort["unknown_statements"]:
        print("Unknown statements require investigation before acceptance.")
    if summary["training"]["norm_with_abnormal_records"]:
        print("Review the training contradiction count. All mapped labels were retained.")
    print(f"{report['result'].upper()} {run_id}. Technical evidence only. Lead review required.")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    for flag, mode, description in (
        ("--preflight", "preflight", "Check prerequisites without generating labels or writing files."),
        ("--run", "run", "Generate a new local target set and audit without overwriting earlier outputs."),
        ("--verify-only", "verify", "Rebuild in memory and compare against the original audit."),
    ):
        modes.add_argument(flag, dest="mode", action="store_const", const=mode, help=description)
    args = parser.parse_args()
    try:
        require(sys.version_info[:2] in ((3, 11), (3, 12)) and
                Path(sys.prefix).resolve() == (ROOT / ".venv").resolve(),
                "Use the project .venv/bin/python (3.11 or 3.12).")
        os.umask(0o077)
        execute(args.mode)
    except (OSError, ValueError, KeyError, TypeError, csv.Error,
            subprocess.CalledProcessError, KeyboardInterrupt) as error:
        print(f"FAILED {type(error).__name__}: {error}. No success for this run.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
