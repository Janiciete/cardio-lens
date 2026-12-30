"""CL-008B structural projection, ordered decoding and workload reconciliation."""
import csv
import io
import re

from .clipping_audit import compare_training
from .clipping_verification import (
    CANDIDATES, DEPTHS, FREQUENCIES, SUBSETS, IndependentReplay, reconcile,
)
from .dataset import INDEX_FIELDS, Source, reference, require

RECORDS = 17084
PATIENTS = 14823


def training_roster(content, records=RECORDS, patients=PATIENTS):
    """Only call on a fingerprinted index. Do not interpret any diagnostic columns."""
    reader = csv.reader(io.StringIO(content.decode("ascii")), strict=True)
    require(tuple(next(reader, ())) == INDEX_FIELDS, "index_header")
    rows = []
    owners = {}
    last = 0
    for fields in reader:
        require(len(fields) == len(INDEX_FIELDS), "index_width")
        key, patient, fold, partition, path = fields[:5]
        if (fold, partition) in (("9", "validation"), ("10", "test")):
            continue
        require(partition == "train" and re.fullmatch("[1-8]", fold), "training_partition")
        require(re.fullmatch("[1-9][0-9]{0,4}", key) and int(key) > last, "record_order")
        require(re.fullmatch("[1-9][0-9]{0,17}", patient), "patient_syntax")
        last = int(key)
        require(reference(last) == path, "source_reference")
        require(owners.setdefault(int(patient), int(fold)) == int(fold), "patient_conflict")
        rows.append(Source(last, int(patient), int(fold), path))
    require(len(rows) == records and len(owners) == patients and records > 0, "roster_counts")
    return tuple(rows)


def workload(n):
    return {"recordings": n, "grids": 9, "populations": 27, "comparisons": 81,
            "grid_evaluations": n * 9, "record_populations": n * 27,
            "record_comparisons": n * 81, "scalar_observations": n * 408000,
            "scalar_evaluations": n * 1224000}


def check_populations(groups, n):
    """Enforce design, per-lead denominators and nested clipping before publication."""
    require(len(groups) == 27, "population_count")
    observations = evaluations = 0
    iterator = iter(groups)
    for leads in SUBSETS:
        for hz in FREQUENCIES:
            previous = None
            samples = n * hz * 10 * len(leads)
            ids = {f"L{len(leads):02d}-F{hz}-B{bits:02d}" for bits in DEPTHS}
            for candidate, limit in CANDIDATES:
                p = next(iterator)
                require((p["candidate"], p["limit_mv"], p["sampling_hz"]) ==
                        (candidate, limit, hz) and set(p["errors"]) == ids
                        and set(p["leads"]) == set(leads), "population_identity")
                require(p["recordings"] == n and p["samples"] == samples
                        and p["overrange"]["samples"] == samples, "population_denominator")
                for name in ("low", "high", "at_low", "at_high"):
                    require(sum(row[name] for row in p["leads"].values()) == p[name],
                            "lead_totals")
                for lead, row in p["leads"].items():
                    counts = [row[key] for key in ("low", "high", "at_low", "at_high")]
                    require(row["samples"] == n * hz * 10 and sum(counts) <= row["samples"]
                            and all(type(v) is int and v >= 0 for v in counts), "lead_denominator")
                    if previous:
                        require(all(row[k] <= previous["leads"][lead][k] for k in ("low", "high")),
                                "non_nested_counts")
                require(p["clipped"] == p["low"] + p["high"]
                        and 0 <= p["affected"] <= min(n, p["clipped"])
                        and p["clipped"] <= p["affected"] * (samples // n)
                        and (not previous or p["affected"] <= previous["affected"]),
                        "affected_recordings")
                previous = p
                observations += p["samples"]
                for metrics in p["errors"].values():
                    require(metrics["total"]["samples"] == metrics["granular"]["samples"] == samples
                            and metrics["in_range"]["samples"] == samples - p["clipped"],
                            "error_denominator")
                    evaluations += metrics["total"]["samples"]
    expected = workload(n)
    require(observations == expected["scalar_observations"]
            and evaluations == expected["scalar_evaluations"], "scalar_workload")
    return expected


def compute(rows, decode, *, replay, records=RECORDS, patients=PATIENTS):
    """Phase A validates the entire roster before entering the decoder callback."""
    oracle = IndependentReplay() if replay else None
    position = 0

    def ordered(row):
        nonlocal position
        require(position < records and row == rows[position], "decoder_order")
        source = decode(row)
        position += 1
        if oracle:
            oracle.observe(source)
        return source

    populations = compare_training(rows, ordered, expected_records=records,
                                   expected_patients=patients)
    require(position == records, "incomplete_decoding")
    counts = check_populations(populations, records)
    if oracle:
        reconcile(populations, oracle.report())
    return {"workload": counts, "patients": patients, "populations": populations}
