"""Frozen CL-004 statement parsing and diagnostic mapping (D-032 through D-036)."""
import ast
import csv
from dataclasses import dataclass
import math
from typing import TextIO

CLASSES = ("NORM", "MI", "STTC", "CD", "HYP")
MAX_ANNOTATION_CHARS = 16_384
Catalog = dict[str, str | None]  # None denotes a known non-diagnostic statement.


class AnnotationError(ValueError):
    """Fixed reason codes only. Never put source rows into a public report."""


def read_catalog(stream: TextIO) -> Catalog:
    """Validate every statement, including codes absent from the recordings."""
    rows = csv.reader(stream, strict=True)
    header = next(rows, [])
    if (not header or header[0] != "" or len(set(header)) != len(header)
            or not {"diagnostic", "diagnostic_class"}.issubset(header)):
        raise ValueError("Invalid statement catalog schema.")
    flag, group = header.index("diagnostic"), header.index("diagnostic_class")
    catalog = {}
    for row in rows:
        if len(row) != len(header) or not row[0].strip() or row[0] in catalog:
            raise ValueError(f"Invalid or duplicate statement at catalog line {rows.line_num}.")
        if row[flag] in ("1", "1.0"):
            if row[group] not in CLASSES:
                raise ValueError(f"Missing or invalid diagnostic mapping at catalog line {rows.line_num}.")
            catalog[row[0]] = row[group]
        elif row[flag] in ("", "0", "0.0"):
            catalog[row[0]] = None
        else:
            raise ValueError(f"Invalid diagnostic flag at catalog line {rows.line_num}.")
    if not catalog:
        raise ValueError("Empty statement catalog.")
    return catalog


def parse_annotations(text: str) -> dict[str, int | float]:
    """Inspect a bounded flat dictionary literal before duplicate keys can collapse."""
    if not isinstance(text, str) or not text.strip():
        raise AnnotationError("missing_annotations")
    if len(text) > MAX_ANNOTATION_CHARS:
        raise AnnotationError("annotation_too_long")
    try:
        node = ast.parse(text.strip(), mode="eval").body
    except (SyntaxError, ValueError, RecursionError, OverflowError):
        raise AnnotationError("invalid_syntax") from None
    if not isinstance(node, ast.Dict):
        raise AnnotationError("not_dictionary")
    parsed = {}
    for key, value in zip(node.keys, node.values):
        if not isinstance(key, ast.Constant) or not isinstance(key.value, str) or not key.value.strip():
            raise AnnotationError("invalid_code")
        if key.value in parsed:
            raise AnnotationError("duplicate_code")
        # Only numeric literals with an optional sign. No calls, expressions or booleans.
        sign = 1
        if isinstance(value, ast.UnaryOp) and isinstance(value.op, (ast.USub, ast.UAdd)):
            sign = -1 if isinstance(value.op, ast.USub) else 1
            value = value.operand
        if not isinstance(value, ast.Constant) or type(value.value) not in (int, float):
            raise AnnotationError("invalid_likelihood")
        number = sign * value.value
        if not 0 <= number <= 100 or not math.isfinite(number):
            raise AnnotationError("invalid_likelihood")
        parsed[key.value] = number
    return parsed


@dataclass(frozen=True)
class Mapping:
    target: tuple[int, ...]
    unknown: tuple[str, ...]
    non_diagnostic: int

    @property
    def contradictory(self) -> bool:
        return bool(self.target[0] and any(self.target[1:]))


def map_codes(annotations: dict[str, int | float], catalog: Catalog) -> Mapping:
    """Map validated codes by presence, independent of likelihood and key order."""
    classes = set()
    unknown = []
    non_diagnostic = 0
    for code in annotations:
        if code not in catalog:
            unknown.append(code)
        elif catalog[code] is None:
            non_diagnostic += 1
        elif catalog[code] in CLASSES:
            classes.add(catalog[code])
        else:
            raise ValueError("Invalid diagnostic mapping.")
    target = tuple(int(group in classes) for group in CLASSES)
    return Mapping(target, tuple(sorted(unknown)), non_diagnostic)
