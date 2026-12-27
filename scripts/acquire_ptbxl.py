"""CL-003. Acquire and verify the complete PhysioNet PTB-XL 1.0.3 release."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess
import sys
import time
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
VERSION = "1.0.3"
NAME = f"ptb-xl-{VERSION}"
SLUG = f"ptb-xl-a-large-publicly-available-electrocardiography-dataset-{VERSION}"
RELEASE = f"https://physionet.org/content/ptb-xl/{VERSION}/"
ZIP_URL = f"https://physionet.org/content/ptb-xl/get-zip/{VERSION}/"
ZIP_OBJECT = f"https://physionet-open.s3.amazonaws.com/ptb-xl/{NAME}.zip"
INDEX = "SHA256SUMS.txt"
INDEX_URL = f"https://physionet.org/files/ptb-xl/{VERSION}/{INDEX}"
ROOT_FILES = {"LICENSE.txt", "RECORDS", "example_physionet.py", "ptbxl_database.csv",
              "ptbxl_v102_changelog.txt", "ptbxl_v103_changelog.txt", "scp_statements.csv"}
COUNT = 21_799
GIB = 1 << 30
RESERVE = 10 * GIB
BUDGET = 6 * GIB
CHUNK = 1 << 20
MAX_MEMBER = 16 * CHUNK


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args],
                                   cwd=ROOT, text=True).strip()


def provenance():
    script = "scripts/acquire_ptbxl.py"
    status = git("status", "--porcelain=v1", "--untracked-files=normal")
    script_status = git("status", "--porcelain=v1", "--", script)
    return {
        "base_git_head": git("rev-parse", "HEAD"),
        "working_tree": "dirty" if status else "clean",
        "script_state": ("untracked" if script_status.startswith("??") else
                         "modified" if script_status else "clean"),
        "script_sha256": digest(Path(__file__)),
        "python": platform.python_version(), "os": platform.system(),
        "architecture": platform.machine(),
    }


def space(directory, needed):
    free = shutil.disk_usage(directory).free
    require(free >= RESERVE + needed,
            f"Insufficient space: {free/GIB:.2f} GiB free, "
            f"{(RESERVE+needed)/GIB:.2f} GiB required including reserve.")
    return free


def preflight(mode):
    require(sys.version_info[:2] in {(3, 11), (3, 12)} and
            Path(sys.prefix).resolve() == (ROOT / ".venv").resolve(),
            "Run with the project .venv/bin/python (3.11 or 3.12).")
    config = json.loads((ROOT / "configs/mvp.json").read_text())["dataset"]
    require((config["name"], config["version"], config["reference_sampling_hz"])
            == ("PTB-XL", VERSION, 500), "Dataset configuration mismatch.")
    require(DATA.is_dir() and not DATA.is_symlink(), "Expected a local data directory.")
    if "Desktop" in DATA.parts or "Documents" in DATA.parts:
        print("WARNING: Check Desktop & Documents sync and other backup clients before acquisition.")
    require(not {"Mobile Documents", "CloudStorage", "com~apple~CloudDocs"} & set(DATA.parts),
            "Detected a cloud storage path. Stop and confirm local-only storage.")
    targets = ("downloads", ".staging", "raw", "raw/ptb-xl", f"raw/ptb-xl/{VERSION}", "manifests")
    for name in targets:
        path = DATA / name
        require(not path.is_symlink() and (not path.exists() or
                (path.is_dir() and path.stat().st_dev == DATA.stat().st_dev)),
                f"Unsafe or separate filesystem at data/{name}.")
        git("check-ignore", "-q", "--", f"data/{name}/probe")
    require(git("ls-files", "--", "data") == "data/README.md", "Unexpected tracked data.")
    free = space(DATA, 0 if mode == "verify" else BUDGET)
    print(f"Python {platform.python_version()} | PTB-XL {VERSION} | free {free/GIB:.2f} GiB "
          "| initial 16 GiB | budget 6 GiB | reserve 10 GiB")
    if mode != "verify":
        require(not (DATA / "raw/ptb-xl" / VERSION).exists(),
                "Existing release. Use --verify-only.")
        require(not (DATA / ".staging" / NAME).exists(), "Inspect incomplete staging before retry.")
        require(not (DATA / "manifests" / f"{NAME}.json").exists(),
                "Acquisition evidence already exists. Inspect before retry.")
        for suffix in (".zip", ".zip.part", ".zip.etag"):
            path = DATA / "downloads" / (NAME + suffix)
            require(not path.is_symlink() and (not path.exists() or
                    (path.is_file() and path.stat().st_nlink == 1)), "Unsafe download path.")
            if path.exists():
                print(f"Existing {path.name}: {path.stat().st_size} bytes")
    return free


class ReleaseRedirect(HTTPRedirectHandler):
    """Allow only the versioned PhysioNet ZIP link's single verified hop."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not (req.full_url == ZIP_URL and code == 302 and
                headers.get_all("Location") == [ZIP_OBJECT] and newurl == ZIP_OBJECT):
            fp.close()
            raise ValueError(f"Rejected HTTP {code} redirect. Review the PhysioNet release link.")
        # Never forward credentials or cookies to a separate origin.
        forwarded = {k: v for k, v in req.header_items()
                     if k.lower() in {"range", "if-range", "accept-encoding"}}
        return Request(ZIP_OBJECT, headers=forwarded, method=req.get_method())


def fetch(url, headers=None):
    require(url in (INDEX_URL, ZIP_URL), "Unknown PhysioNet endpoint.")
    request = Request(url, headers={**(headers or {}), "Accept-Encoding": "identity"})
    response = build_opener(ReleaseRedirect).open(request, timeout=60)
    expected = ZIP_OBJECT if url == ZIP_URL else INDEX_URL
    if response.geturl() != expected:
        response.close()
        raise ValueError("Unexpected final URL. Review the PhysioNet release link.")
    encodings = response.headers.get_all("Content-Encoding", [])
    if any(value.strip().lower() != "identity" for value in encodings):
        response.close()
        raise ValueError("Unexpected Content-Encoding. Unencoded transfer required.")
    if url == ZIP_URL and response.headers.get_content_type() not in {
            "binary/octet-stream", "application/octet-stream", "application/zip"}:
        response.close()
        raise ValueError("Unexpected ZIP Content-Type. Review the PhysioNet response.")
    return response


def publisher_index():
    with fetch(INDEX_URL) as response:
        require(response.status == 200, "Incomplete publisher checksum response.")
        return response.read(MAX_MEMBER + 1)


def transfer(archive):
    """Append only to bytes identified by the same strong HTTP entity tag."""
    part = archive.with_suffix(".zip.part")
    tag = archive.with_suffix(".zip.etag")
    offset = part.stat().st_size if part.exists() else 0
    headers = {}
    if offset:
        require(tag.is_file(), "Missing resume validator. Inspect the partial download.")
        previous = tag.read_text()
        require(re.fullmatch(r'"[!#-~]+"', previous), "No strong ETag. Inspect partial download.")
        headers = {"Range": f"bytes={offset}-", "If-Range": previous}
    with fetch(ZIP_URL, headers) as response:
        length = int(response.headers.get("Content-Length", "0"))
        total = offset + length
        require(length > 0 and total <= BUDGET, "Missing or implausible ZIP length.")
        space(archive.parent, length)
        etag = response.headers.get("ETag", "")
        if offset:
            require(response.status == 206 and etag == previous and
                    response.headers.get("Content-Range") == f"bytes {offset}-{total-1}/{total}",
                    "Unsafe resume response. Partial download left unchanged.")
        else:
            require(response.status == 200, "Expected a complete ZIP response.")
            tag.write_text(etag)
        with part.open("ab") as output:
            while chunk := response.read(CHUNK):
                require(output.tell() + len(chunk) <= total, "ZIP exceeds declared length.")
                space(archive.parent, len(chunk))
                output.write(chunk)
            if output.tell() != total:
                raise ConnectionError("Interrupted ZIP download.")
    require(zipfile.is_zipfile(part), "Invalid ZIP. Inspect the partial download.")
    part.rename(archive)


def download(archive):
    if archive.exists():
        require(not archive.with_suffix(".zip.part").exists(), "Conflicting ZIP and partial file.")
        return
    for attempt in range(3):
        try:
            transfer(archive)
            return
        except (OSError, http.client.HTTPException):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def inventory(actual, expected, label):
    missing, extra = expected - actual, actual - expected
    require(not missing and not extra,
            f"{label}: {len(missing)} missing, {len(extra)} unexpected. "
            f"Local examples: {sorted(missing)[:2]}, {sorted(extra)[:2]}")


def parse_index(content):
    require(0 < len(content) <= MAX_MEMBER, "Invalid checksum inventory size.")
    entries = {}
    for line in content.decode("ascii").splitlines():
        match = re.fullmatch(r"([0-9a-fA-F]{64})[ \t]+\*?(?:\./)?(\S+)", line)
        require(match, "Malformed publisher checksum entry.")
        value, name = match.groups()
        require(name in ROOT_FILES or re.fullmatch(
            r"records(100/\d{5}/\d{5}_lr|500/\d{5}/\d{5}_hr)\.(dat|hea)", name),
            f"Unexpected checksum path: {name!r}")
        require(name not in entries, f"Duplicate checksum: {name}")
        entries[name] = value.lower()
    inventory(set(entries) & ROOT_FILES, ROOT_FILES, "Publisher root checksums")
    expected = len(ROOT_FILES) + COUNT * 4
    require(len(entries) == expected,
            f"Unexpected publisher checksum coverage: expected {expected}, found {len(entries)}.")
    return entries


def archive_plan(zipped, entries, block):
    """Accept only inventory paths, optionally under the official wrapper."""
    allowed = set(entries) | {INDEX}
    directories = {str(p) for name in allowed for p in Path(name).parents if str(p) != "."}
    names = set(zipped.namelist())
    wrapper = next((w + "/" for w in (SLUG, NAME) if w + "/LICENSE.txt" in names), "")
    files, seen = {}, set()
    allocated = 0
    for member in zipped.infolist():
        path = member.filename
        require(path == member.orig_filename and path.startswith(wrapper) and path not in seen,
                "Invalid, duplicate or mixed ZIP path.")
        seen.add(path)
        name = path[len(wrapper):]
        kind = stat.S_IFMT(member.external_attr >> 16)
        if member.is_dir():
            require(kind in (0, stat.S_IFDIR) and
                    (not name or name[:-1] in directories), "Unexpected ZIP directory.")
            continue
        require(kind in (0, stat.S_IFREG) and name in allowed and not member.flag_bits & 1,
                f"Unsafe or unexpected ZIP member: {name!r}")
        require(0 < member.file_size <= MAX_MEMBER, "Unexpected release member size.")
        allocated += ((member.file_size + block - 1) // block) * block
        files[name] = member
    inventory(set(files) - {INDEX}, set(entries), "ZIP vs publisher")
    return files, allocated + (len(directories) + 1) * block


def extract(archive, stage, entries, content):
    block = os.statvfs(stage.parent).f_frsize
    with zipfile.ZipFile(archive) as zipped:
        files, allocated = archive_plan(zipped, entries, block)
        if INDEX in files:
            require(zipped.read(files[INDEX]) == content, "Embedded and publisher indexes differ.")
        else:
            allocated += len(content) + block
        peak = archive.stat().st_blocks * 512 + allocated
        print(f"Measured ZIP + estimated allocated extraction: {peak/GIB:.2f} GiB")
        require(peak <= BUDGET, "Measured release exceeds the 6 GiB budget. Review before retry.")
        remaining = allocated
        space(stage.parent, remaining)
        stage.mkdir()
        for name, member in files.items():
            space(stage, remaining)
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with zipped.open(member) as source, target.open("xb") as output:
                shutil.copyfileobj(source, output, CHUNK)
                require(output.tell() == member.file_size, "Truncated ZIP member.")
            remaining -= ((member.file_size + block - 1) // block) * block
        if INDEX not in files:
            space(stage, remaining)
            (stage / INDEX).write_bytes(content)
        space(stage, 0)
        return {"estimated_peak_bytes": peak, "filesystem_block_bytes": block,
                "zip_allocated_bytes": archive.stat().st_blocks * 512,
                "zip_members": len(files), "zip_includes_index": INDEX in files}


def metadata_paths(directory, entries):
    ids, expected = set(), ROOT_FILES.copy()
    with (directory / "ptbxl_database.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            number = int(row["ecg_id"])
            require(number > 0 and number not in ids, "Invalid or duplicate ECG identifier.")
            ids.add(number)
            for rate, suffix in ((500, "hr"), (100, "lr")):
                base = row[f"filename_{suffix}"]
                require(base == f"records{rate}/{number//1000*1000:05d}/{number:05d}_{suffix}",
                        f"Unexpected {rate} Hz metadata reference.")
                expected.update((base + ".hea", base + ".dat"))
    require(len(ids) == COUNT, f"Expected {COUNT} recording rows, found {len(ids)}.")
    inventory(set(entries), expected, "Publisher vs metadata")
    return len(ids)


def verify(directory, entries, content):
    require((directory / INDEX).is_file() and not (directory / INDEX).is_symlink()
            and (directory / INDEX).read_bytes() == content, "Checksum index changed.")
    paths = set()
    directories = {str(parent) for name in entries for parent in Path(name).parents}
    logical = allocated = 0
    for path in directory.rglob("*"):
        require(not path.is_symlink(), "Symlink in source tree.")
        if path.is_dir():
            require(path.relative_to(directory).as_posix() in directories,
                    "Unexpected directory in source tree.")
            continue
        require(path.is_file(), "Unexpected special file.")
        paths.add(path.relative_to(directory).as_posix())
        info = path.stat()
        logical += info.st_size
        allocated += info.st_blocks * 512
    inventory(paths, set(entries) | {INDEX}, "Local tree vs publisher")
    mismatches = [name for name, expected in entries.items() if digest(directory / name) != expected]
    require(not mismatches, f"{len(mismatches)} SHA-256 mismatches. Local examples: {mismatches[:2]}")
    count = metadata_paths(directory, entries)
    return {"expected_records": COUNT, "metadata_records": count, "files": len(paths),
            "pairs_500_hz": sum(name.endswith("_hr.dat") for name in paths),
            "pairs_100_hz": sum(name.endswith("_lr.dat") for name in paths),
            "verified_sha256": len(entries),
            "checksum_mismatches": 0, "missing_files": 0, "unexpected_files": 0,
            "raw_file_bytes": logical, "raw_allocated_file_bytes": allocated}


def run(mode, confirmed=False):
    run_id = uuid4().hex
    start = datetime.now(timezone.utc).isoformat()
    print(f"CL-003 {mode} run {run_id}", flush=True)
    free = preflight(mode)
    implementation = provenance()
    print(json.dumps(implementation, indent=2))
    if mode == "preflight":
        print("Offline preflight passed. Confirm local-only storage before --acquire.")
        return
    downloads, reports = DATA / "downloads", DATA / "manifests"
    archive = downloads / f"{NAME}.zip"
    baseline = reports / f"{NAME}.json"
    final = DATA / "raw/ptb-xl" / VERSION
    stage = DATA / ".staging" / NAME
    report = {
        "run_id": run_id, "mode": mode, "started_utc": start,
        "dataset": "PTB-XL", "version": VERSION, "research_source_hz": 500,
        "doi": "10.13026/kfzx-aw45", "license": "CC-BY-4.0",
        "release_url": RELEASE, "zip_url": ZIP_URL, "allowed_zip_object_url": ZIP_OBJECT,
        "publisher_index_url": INDEX_URL,
        "implementation": implementation, "free_start_bytes": free,
    }
    if mode == "acquire":
        require(confirmed, "Confirm local-only storage first. See data/README.md.")
        print("Fetching independent publisher checksum index...", flush=True)
        content = publisher_index()
        entries = parse_index(content)
        downloads.mkdir(exist_ok=True)
        stage.parent.mkdir(exist_ok=True)
        reports.mkdir(exist_ok=True)
        final.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading or reusing ZIP...", flush=True)
        download(archive)
        report["local_zip_sha256"] = digest(archive)
        report["zip_bytes"] = archive.stat().st_size
        report["archive"] = extract(archive, stage, entries, content)
        target, destination = stage, baseline
    else:
        require(final.is_dir() and baseline.is_file() and not baseline.is_symlink(),
                "Missing release or original acquisition manifest.")
        original = json.loads(baseline.read_text())
        require(original["mode"] == "acquire" and original["result"] == "passed" and
                original["version"] == VERSION and original["zip_url"] == ZIP_URL and
                original["publisher_index_url"] == INDEX_URL, "Wrong acquisition record.")
        index = final / INDEX
        require(index.is_file() and not index.is_symlink() and index.stat().st_size <= MAX_MEMBER,
                "Missing or invalid local index.")
        content = index.read_bytes()
        require(hashlib.sha256(content).hexdigest() == original["publisher_index_sha256"],
                "Local publisher index differs from acquisition.")
        entries = parse_index(content)
        report["acquisition_run_id"] = original["run_id"]
        report["acquisition_manifest_sha256"] = digest(baseline)
        require(not archive.is_symlink(), "Unsafe archive path.")
        if archive.exists():
            require(archive.is_file(), "Invalid archive path.")
            report["local_zip_sha256"] = digest(archive)
            report["zip_bytes"] = archive.stat().st_size
            require(report["local_zip_sha256"] == original["local_zip_sha256"],
                    "Local ZIP fingerprint changed.")
        else:
            report["local_zip_sha256"] = None
        target, destination = final, reports / f"{NAME}-verify-{run_id}.json"

    print(f"Rechecking {len(entries)} publisher hashes and both resolutions...", flush=True)
    report["publisher_index_sha256"] = hashlib.sha256(content).hexdigest()
    report["inventory"] = verify(target, entries, content)
    require(provenance() == implementation, "Implementation or Git state changed during execution.")
    report.update(finished_utc=datetime.now(timezone.utc).isoformat(),
                  free_end_bytes=space(DATA, CHUNK), result="passed")
    temp = reports / f".{run_id}.tmp"
    with temp.open("x") as output:
        json.dump(report, output, indent=2)
        output.write("\n")
    require(not destination.exists(), "Refusing to replace existing evidence.")
    if mode == "acquire":
        require(not final.exists(), "Refusing to replace an existing release.")
        stage.rename(final)
    temp.rename(destination)
    print(json.dumps(report["inventory"], indent=2))
    print(f"PASS {run_id} | data/{destination.relative_to(DATA)}")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    for option, mode in (("--preflight", "preflight"), ("--acquire", "acquire"),
                         ("--verify-only", "verify")):
        modes.add_argument(option, dest="mode", action="store_const", const=mode)
    parser.add_argument("--confirm-local-only", action="store_true",
                        help="I checked this directory is outside cloud synchronization.")
    args = parser.parse_args()
    try:
        run(args.mode, args.confirm_local_only)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, csv.Error, EOFError,
            http.client.HTTPException, subprocess.CalledProcessError, zipfile.BadZipFile,
            KeyboardInterrupt) as error:
        print(f"FAILED {type(error).__name__}: {error}. No pass for this run.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
