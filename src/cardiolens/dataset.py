"""CL-005. Join the frozen cohort and check patient separation without label summaries."""
import csv
from dataclasses import dataclass
from decimal import Decimal
import io
from itertools import combinations
from pathlib import Path
import re

from .labels import CLASSES

PARTITIONS = ("train", "validation", "test")
SOURCE_FIELDS = ("ecg_id", "patient_id", "strat_fold", "filename_hr")
INDEX_FIELDS = (*SOURCE_FIELDS[:3], "partition", "filename_hr", *CLASSES)


class AuditError(ValueError):
    """A fixed diagnostic code with optional private context for a local failure report."""

    def __init__(self, code, **details):
        super().__init__(code)
        self.details = details


def require(ok, code, **details):
    if not ok:
        raise AuditError(code, **details)


def patient_id(text: str) -> int:
    """Canonicalize by decimal syntax alone. Never round or pass through a float."""
    require(isinstance(text, str) and re.fullmatch(r"[0-9]{1,18}(?:\.0+)?", text),
            "invalid_patient_id")
    value = int(text.partition(".")[0])
    require(value > 0, "invalid_patient_id")
    return value


def reference(ecg_id: int) -> str:
    require(type(ecg_id) is int and 1 <= ecg_id <= 99999, "invalid_ecg_id")
    return f"records500/{ecg_id // 1000 * 1000:05d}/{ecg_id:05d}_hr"


@dataclass(frozen=True)
class Source:
    ecg_id: int
    patient_id: int
    fold: int
    filename_hr: str

    @property
    def partition(self):
        return "train" if self.fold <= 8 else ("validation" if self.fold == 9 else "test")


@dataclass(frozen=True)
class Recording(Source):
    target: tuple[int, ...]


@dataclass(frozen=True)
class Dataset:
    records: tuple[Recording, ...]
    audit: dict

    def iter_partition(self, name):
        require(name in PARTITIONS, "invalid_partition")
        return (row for row in self.records if row.partition == name)

    def index_bytes(self) -> bytes:
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(INDEX_FIELDS)
        for r in self.records:
            writer.writerow((r.ecg_id, r.patient_id, r.fold, r.partition, r.filename_hr, *r.target))
        return stream.getvalue().encode("ascii")


def _rows(path, fields):
    """Project immediately. Ignore reports, annotations and other unused source fields."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        header = next(rows, [])
        require(len(header) == len(set(header)) and set(fields) <= set(header), "invalid_schema")
        if fields == ("ecg_id", *CLASSES):
            require(tuple(header) == fields, "label_order")
        positions = [header.index(name) for name in fields]
        seen = set()
        for row in rows:
            require(len(row) == len(header), "row_width", line=rows.line_num)
            key, *values = (row[i] for i in positions)
            require(re.fullmatch(r"[1-9][0-9]{0,4}", key), "invalid_ecg_id", line=rows.line_num)
            number = int(key)
            require(number not in seen, "duplicate_ecg_id", ecg_id=number)
            seen.add(number)
            yield number, *values


def _join(database, labels, issues):
    source = {}
    for number, patient, fold, path in _rows(database, SOURCE_FIELDS):
        require(re.fullmatch(r"[1-9]|10", fold), "invalid_fold", ecg_id=number)
        require(path == reference(number), "unsafe_reference", ecg_id=number)
        source[number] = Source(number, patient_id(patient), int(fold), path)

    targets = {}
    for number, *bits in _rows(labels, ("ecg_id", *CLASSES)):
        require(set(bits) <= {"0", "1"} and "1" in bits, "invalid_target", ecg_id=number)
        targets[number] = tuple(map(int, bits))

    excluded = set()
    for number, disposition in _rows(issues, ("ecg_id", "disposition")):
        if disposition == "excluded":
            excluded.add(number)
        else:
            # CL-004 issues also include eligible NORM overlaps. Never subtract those.
            require(disposition == "eligible" and number in targets, "invalid_disposition")
    require(not excluded.intersection(targets) and source.keys() == targets.keys() | excluded,
            "cohort_identity_mismatch")
    eligible = []
    for number in sorted(targets):
        s = source[number]
        eligible.append(Recording(number, s.patient_id, s.fold, s.filename_hr, targets[number]))
    return source, tuple(eligible)


def _partition_audit(records):
    """Method A. Compute pairwise intersections from the joined rows."""
    patients = {name: set() for name in PARTITIONS}
    counts = dict.fromkeys(PARTITIONS, 0)
    for row in records:
        patients[row.partition].add(row.patient_id)
        counts[row.partition] += 1
    overlaps = {f"{a}_{b}": len(patients[a] & patients[b])
                for a, b in combinations(PARTITIONS, 2)}
    return {"recordings": counts, "patients": {k: len(v) for k, v in patients.items()},
            "overlaps": overlaps, "unique_patients": len(set.union(*patients.values()))}


def _check_assignments(database, source, eligible, audits):
    """Method B. Re-read the publisher rows and assign each patient one original fold."""
    owners = {}
    conflicts = set()
    indexed = {row.ecg_id: row for row in eligible}
    groups = {name: {} for name in audits}
    fold_names = {**dict.fromkeys(range(1, 9), "train"), 9: "validation", 10: "test"}
    with database.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream, strict=True):
            number = int(row["ecg_id"])
            patient = patient_id(row["patient_id"])
            fold = int(row["strat_fold"])
            if owners.setdefault(patient, fold) != fold:
                conflicts.add(patient)
            for cohort, lookup in (("source", source), ("eligible", indexed)):
                if number not in lookup:
                    continue
                item = lookup[number]
                require((item.patient_id, item.fold, item.partition, item.filename_hr) ==
                        (patient, fold, fold_names[fold], row["filename_hr"]), "assignment_mismatch")
                groups[cohort][patient] = fold_names[fold]

    require(not conflicts and not any(any(a["overlaps"].values()) for a in audits.values()),
            "patient_fold_conflict", conflicting_patients=len(conflicts), cohorts=audits)
    for name, audit in audits.items():
        require(all(audit["recordings"].values()), "empty_partition")
        for partition in PARTITIONS:
            require(sum(v == partition for v in groups[name].values()) ==
                    audit["patients"][partition], "patient_count_mismatch")


def build_dataset(database: Path, labels: Path, issues: Path) -> Dataset:
    source, eligible = _join(database, labels, issues)
    audits = {"source": _partition_audit(source.values()), "eligible": _partition_audit(eligible)}
    _check_assignments(database, source, eligible, audits)
    return Dataset(eligible, {"cohorts": audits, "one_fold_per_patient": True,
                              "assignments_matched": True, "original": len(source),
                              "eligible": len(eligible), "excluded": len(source) - len(eligible)})


def verify_index(content: bytes, database: Path, labels: Path):
    """Cross-check the saved rows directly, independent of the join and CSV writer."""
    with labels.open(encoding="utf-8-sig", newline="") as stream:
        expected = {r["ecg_id"]: tuple(r[k] for k in CLASSES)
                    for r in csv.DictReader(stream, strict=True)}
    rows = csv.DictReader(io.StringIO(content.decode("ascii")), strict=True)
    require(rows.fieldnames == list(INDEX_FIELDS), "index_schema")
    indexed = {}
    previous = 0
    for row in rows:
        key = row["ecg_id"]
        require(key in expected and int(key) > previous and None not in row, "index_identity")
        require(tuple(row[k] for k in CLASSES) == expected[key], "index_target")
        previous = int(key)
        indexed[key] = row
    require(indexed.keys() == expected.keys(), "index_coverage")
    with database.open(encoding="utf-8-sig", newline="") as stream:
        for source in csv.DictReader(stream, strict=True):
            row = indexed.pop(source["ecg_id"], None)
            if row is None:
                continue
            split = {"9": "validation", "10": "test"}.get(source["strat_fold"], "train")
            require(row["partition"] == split and row["strat_fold"] == source["strat_fold"]
                    and Decimal(source["patient_id"]) == Decimal(row["patient_id"])
                    and row["filename_hr"] == source["filename_hr"], "index_metadata")
    require(not indexed, "index_source_coverage")
