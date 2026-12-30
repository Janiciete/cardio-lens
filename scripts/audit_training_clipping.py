"""CL-008B local training comparison. Every mode requires separate lead authorization."""
import argparse
import json
import os
from pathlib import Path
import re
import resource
import shutil
import sys
from tempfile import NamedTemporaryFile
from time import perf_counter
from uuid import uuid4

import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from cardiolens import training_audit as audit, waveforms
from cardiolens.dataset import AuditError, require
from cardiolens.quantization import load_specs
from scripts import verify_dataset as predecessor
from scripts.verify_dataset import checked, git, now, safe_path, sha

RESERVE = 10 * 2**30
BUDGET = 10 * 2**20
REPORT_LIMIT = BUDGET - 2**20  # Leave 1 MiB for software, tests, docs and public evidence.
BASELINE = "cl-008b-audit.json"
CODE = ("scripts/audit_training_clipping.py", "src/cardiolens/training_audit.py",
        "src/cardiolens/clipping_verification.py")
M1 = "docs/tasks/M1-data-verification.json"
SIX = "docs/tasks/CL-006-acquisition-design.json"
SEVEN = "docs/tasks/CL-007-resampling.json"
PHASE_A = "docs/tasks/CL-008-quantization.json"
R1 = "docs/tasks/CL-008A-R1-test-hardening.json"
PINS = {
    M1: "3bc93e8e48f808764492d170d99982b8be29909d544ac1b75d2bee9c3059d3c4",
    SIX: "7d3d786a455843eafe2175cf5fa11bd66f96ac021f2e5dbb02dd1253f937bd9c",
    SEVEN: "69118212b844907ea67d3075711f259dd2b00f617a1d7132d7d5e6ede92af88a",
    R1: "51cb061f4b9013d357622b40262d9fdc3501f67e571ef369b3201bd697730526",
}


def encoded(value):
    return (json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def checkpoint():
    """Resolve the public chain without accessing the cohort."""
    docs = {p: json.loads(checked(ROOT / p, h)) for p, h in PINS.items()}
    m1, r1 = docs[M1], docs[R1]
    integrity = m1["integrity"]
    expected = {**PINS, PHASE_A: r1["phase_a_archive_sha256"],
                "docs/research_protocol.md": integrity["protocol_sha256"],
                "configs/mvp.json": integrity["configuration_sha256"],
                **integrity["implementation_sha256"], **docs[SIX]["implementation_sha256"],
                **docs[SEVEN]["implementation_sha256"], **r1["unchanged_implementation_sha256"],
                **r1["revised_test_sha256"]}
    for event in m1["designated_verifications"].values():
        expected[event["archive"]] = event["archive_sha256"]
    for path, digest in expected.items():
        checked(ROOT / path, digest)
    require(len(load_specs(purpose="comparison")) == 9, "policy_inventory")
    return m1, expected


def local_inputs(m1, raw, local, reports):
    """Check accepted and milestone manifests, input bytes and the index linkage."""
    inputs = {}
    originals = {"CL-003": "ptb-xl-1.0.3.json", "CL-004": "cl-004-label-audit.json",
                 "CL-005": predecessor.BASELINE}
    for task, event in m1["designated_verifications"].items():
        prefix = "ptb-xl-1.0.3" if task == "CL-003" else task.lower()
        for name, digest in (
            (originals[task], event["original_manifest_sha256"]),
            (f"{prefix}-verify-{event['accepted_verification_id']}.json",
             event["accepted_verification_sha256"]),
            (f"{prefix}-verify-{event['run_id']}.json", event["manifest_sha256"]),
        ):
            checked(reports / name, digest)
            inputs[name] = digest
    for task, folder in (("CL-004", local), ("CL-005", local / "cl-005")):
        digest = m1["designated_verifications"][task]["original_manifest_sha256"]
        require(checked(folder / "audit.sha256") == (digest + "\n").encode(), "manifest_link")
    integrity = m1["integrity"]
    for directory, hashes in ((local, integrity["label_outputs_sha256"]),
                              (raw, integrity["metadata_sha256"])):
        for name, digest in hashes.items():
            checked(directory / name, digest)
            inputs[name] = digest
    inputs["SHA256SUMS.txt"] = m1["source"]["publisher_index_sha256"]
    entries = predecessor.acquisition.parse_index(checked(raw / "SHA256SUMS.txt",
                                                         inputs["SHA256SUMS.txt"]))
    inputs["index.csv"] = integrity["index_sha256"]
    content = checked(local / "cl-005/index.csv", inputs["index.csv"])
    rows = audit.training_roster(content, audit.RECORDS, audit.PATIENTS)
    for row in rows:
        for suffix in (".hea", ".dat"):
            key = row.filename_hr + suffix
            safe_path(raw / key)
            require(key in entries and (raw / key).is_file(), "missing_training_pair")
    return inputs, rows, entries


def prepare(raw, reports):
    m1, history = checkpoint()
    inputs, rows, entries = local_inputs(m1, raw, ROOT / "data/processed" / predecessor.RELEASE,
                                         reports)
    software = dict(predecessor.implementation())
    software["code_sha256"] = {p: sha(checked(ROOT / p)) for p in CODE}
    software["scipy"] = scipy.__version__
    roster = [[r.ecg_id, r.patient_id, r.fold, r.filename_hr] for r in rows]
    provenance = dict(software=software, predecessor_sha256=history, input_sha256=inputs,
                      training_roster_sha256=sha(encoded(roster)))
    return provenance, rows, entries


def storage(reports):
    safe_path(reports)
    require(reports.is_dir(), "missing_reports")
    require(git("ls-files", "--", "data") == "data/README.md", "tracked_data")
    for folder in ("data/manifests/", "data/processed/", "data/raw/"):
        git("check-ignore", "-q", "--", folder)
    free = shutil.disk_usage(reports).free
    require(free >= RESERVE + BUDGET, "insufficient_storage")
    used = 0
    for path in reports.glob("cl-008b-*"):
        safe_path(path)
        require(path.is_file(), "invalid_report_path")
        used += path.stat().st_blocks * 512
    require(used <= REPORT_LIMIT, "report_budget")
    return free


def publish(destination, content):
    """A same-directory hard link creates a complete final name or fails on collision."""
    safe_path(destination)
    with NamedTemporaryFile(dir=destination.parent, prefix="cl-008b-", suffix=".tmp") as temp:
        temp.write(content)
        temp.flush()
        os.fsync(temp.fileno())
        storage(destination.parent)
        os.link(temp.name, destination)


def previous(path, digest, provenance):
    content = checked(path, digest)
    baseline = json.loads(content)
    require(content == encoded(baseline) and baseline["schema"] == "CL-008B-v1"
            and baseline["status"] == "generated" and baseline["mode"] == "audit"
            and re.fullmatch("[0-9a-f]{32}", baseline["run_id"])
            and encoded(baseline["provenance"]) == encoded(provenance)
            and sha(encoded(baseline["aggregate"])) == baseline["aggregate_sha256"],
            "invalid_audit")
    return baseline


def execute(mode, digest=None):
    require(mode in ("preflight", "audit", "verify-only"), "invalid_mode")
    verify = mode == "verify-only"
    require((verify and digest and re.fullmatch("[a-f0-9]{64}", digest))
            or (not verify and digest is None), "audit_digest_required_for_replay_only")
    run_id = uuid4().hex
    start = perf_counter()
    print(f"START {mode} {run_id}", flush=True)
    raw = ROOT / "data/raw" / predecessor.RELEASE
    reports = ROOT / "data/manifests"
    free = storage(reports)
    baseline = reports / BASELINE
    destination = reports / f"cl-008b-verify-{run_id}.json" if verify else baseline
    safe_path(destination)
    if mode != "preflight":
        require(not destination.exists(), "prior_output")
    info = dict(schema="CL-008B-v1", run_id=run_id, mode=mode, started_utc=now(),
                free_start_bytes=free)
    provenance, rows, entries = prepare(raw, reports)
    if mode == "preflight":
        return dict(info, status="preflight_passed", planned=audit.workload(len(rows)),
                    audit_exists=baseline.exists(), provenance=provenance)
    if verify:
        original = previous(baseline, digest, provenance)
        require(original["run_id"] != run_id, "duplicate_run")
        info.update(audit_run_id=original["run_id"], audit_sha256=digest)

    def decode(row):
        return waveforms.load_waveform(raw, row, entries)

    aggregate = audit.compute(rows, decode, replay=verify,
                              records=audit.RECORDS, patients=audit.PATIENTS)
    require(prepare(raw, reports)[0] == provenance, "changed_inputs")
    if verify:
        require(checked(baseline, digest) and encoded(aggregate) == encoded(original["aggregate"]),
                "production_replay_mismatch")
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    summary = dict(info, status="verified" if verify else "generated",
                   aggregate_sha256=sha(encoded(aggregate)), independent_replay=verify,
                   free_before_write_bytes=storage(reports), finished_utc=now(),
                   elapsed_seconds=perf_counter() - start,
                   peak_rss_bytes=rss if sys.platform == "darwin" else rss * 1024)
    content = encoded(dict(summary, provenance=provenance, aggregate=aggregate))
    publish(destination, content)
    return dict(summary, report_sha256=sha(content), report=destination.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    choice = parser.add_mutually_exclusive_group(required=True)
    for mode in ("preflight", "audit", "verify-only"):
        choice.add_argument("--" + mode, dest="mode", action="store_const", const=mode)
    parser.add_argument("--audit-sha256")
    parser.add_argument("--confirm-local-only", action="store_true", required=True)
    parser.add_argument("--confirm-authorized", action="store_true", required=True)
    args = parser.parse_args()
    try:
        result = execute(args.mode, args.audit_sha256)
    except (Exception, KeyboardInterrupt) as error:
        reason = str(error) if isinstance(error, AuditError) else type(error).__name__
        raise SystemExit(f"STOP {reason}. No successful return. Check final files before restart.") from None
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
