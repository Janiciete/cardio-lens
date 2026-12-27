"""CL-004 cohort reconciliation and training-only descriptive statistics."""
from collections import Counter
import csv
from dataclasses import dataclass
import json
import re
from typing import TextIO

from .labels import AnnotationError, Catalog, CLASSES, map_codes, parse_annotations

TRAIN = tuple(range(1, 9))
FIELDS = ("ecg_id", "strat_fold", "scp_codes")


def columns(rows):
    header = next(rows, [])
    if len(header) != len(set(header)) or not set(FIELDS).issubset(header):
        raise ValueError("Missing or duplicate recording columns.")
    return len(header), tuple(header.index(name) for name in FIELDS)


@dataclass(frozen=True)
class Record:
    line: int
    ecg_id: int | None
    fold: int | None
    annotations: str


def read_records(stream: TextIO) -> list[Record]:
    """Retain only the identifier, fold and SCP dictionary, never the clinical report."""
    rows = csv.reader(stream, strict=True)
    width, (identifier, fold, codes) = columns(rows)
    records = []
    for row in rows:
        if len(row) != width:
            records.append(Record(rows.line_num, None, None, ""))
            continue
        number = int(row[identifier]) if re.fullmatch(r"[1-9][0-9]{0,17}", row[identifier]) else None
        split = int(row[fold]) if re.fullmatch(r"[1-9]|10", row[fold]) else None
        records.append(Record(rows.line_num, number, split, row[codes]))
    return records


def statistics(vectors: list[tuple[int, ...]]) -> dict:
    """One vote per eligible training recording. Python integer counts cannot wrap."""
    counts = [sum(y[i] for y in vectors) for i in range(len(CLASSES))]
    matrix = [[sum(y[i] * y[j] for y in vectors) for j in range(len(CLASSES))]
              for i in range(len(CLASSES))]
    return {
        "eligible": len(vectors),
        "class_counts": counts,
        "prevalence": [n / len(vectors) if vectors else None for n in counts],
        "co_occurrence": matrix,
    }


def audit(records: list[Record], catalog: Catalog, labels: TextIO, issues: TextIO) -> dict:
    """Write local CSVs and return only aggregate evidence (D-037)."""
    targets = csv.writer(labels, lineterminator="\n")
    flags = csv.writer(issues, lineterminator="\n")
    targets.writerow(("ecg_id", *CLASSES))
    flags.writerow(("line", "ecg_id", "disposition", "reason", "unknown_codes",
                    "norm_with_abnormal"))
    ids = Counter(record.ecg_id for record in records)
    excluded, quarantined = Counter(), Counter()
    eligible = unknown_records = unknown_statements = 0
    training = []
    train_issues = Counter(non_diagnostic_statements=0, unknown_statements=0,
                           norm_with_abnormal_records=0)
    likelihoods = Counter(zero_unknown=0, intermediate=0, hundred=0)
    diagnostic_likelihoods = likelihoods.copy()

    for row in sorted(records, key=lambda r: (r.ecg_id or 0, r.line)):
        try:
            if row.ecg_id is None:
                raise AnnotationError("invalid_row_or_identifier")
            if ids[row.ecg_id] > 1:
                raise AnnotationError("duplicate_identifier")
            if row.fold is None:
                raise AnnotationError("invalid_fold")
            annotations = parse_annotations(row.annotations)
        except AnnotationError as error:
            reason = str(error)
            quarantined[reason] += 1
            flags.writerow((row.line, row.ecg_id, "quarantined", reason, "", ""))
            continue

        mapped = map_codes(annotations, catalog)
        if mapped.unknown:
            unknown_records += 1
            unknown_statements += len(mapped.unknown)
        reason = ""
        if any(mapped.target):
            targets.writerow((row.ecg_id, *mapped.target))
            eligible += 1
        else:
            reason = "no_eligible_diagnostic" if annotations else "empty_dictionary"
            excluded[reason] += 1
        if reason or mapped.unknown or mapped.contradictory:
            flags.writerow((row.line, row.ecg_id, "excluded" if reason else "eligible",
                            reason, json.dumps(mapped.unknown), int(mapped.contradictory)))

        # Held-out rows have no route to descriptive label or likelihood counters.
        if row.fold not in TRAIN:
            continue
        train_issues["non_diagnostic_statements"] += mapped.non_diagnostic
        train_issues["unknown_statements"] += len(mapped.unknown)
        train_issues["norm_with_abnormal_records"] += int(mapped.contradictory)
        for code, likelihood in annotations.items():
            bucket = "zero_unknown" if likelihood == 0 else (
                "hundred" if likelihood == 100 else "intermediate")
            likelihoods[bucket] += 1
            if catalog.get(code) is not None:
                diagnostic_likelihoods[bucket] += 1
        if not reason:
            training.append(mapped.target)

    if len(records) != eligible + excluded.total() + quarantined.total():
        raise ValueError("Cohort reconciliation failed.")
    return {
        "class_order": list(CLASSES),
        "cohort": {
            "original": len(records), "eligible": eligible, "excluded": excluded.total(),
            "quarantined": quarantined.total(), "exclusion_reasons": dict(excluded),
            "quarantine_reasons": dict(quarantined),
            "records_with_unknown_codes": unknown_records,
            "unknown_statements": unknown_statements,
        },
        "training": {
            "folds": list(TRAIN), **statistics(training), **train_issues,
            "statement_likelihoods": dict(likelihoods),
            "diagnostic_likelihoods": dict(diagnostic_likelihoods),
        },
    }
