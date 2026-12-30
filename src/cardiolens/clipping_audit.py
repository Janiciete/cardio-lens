"""Streaming candidate comparisons. No waveform storage, I/O or range selection."""
from dataclasses import dataclass
import math

import numpy as np

from .acquisition import BITS, LEAD_SETS, RATES, load_configurations
from .dataset import Source, reference
from .leads import select_leads
from .quantization import load_specs, quantize_waveform, validate_input
from .resampling import resample_waveform
from .waveforms import SECONDS


@dataclass
class ErrorTotals:
    """Pool sample errors before division and square root, including for unequal batches."""

    count: int = 0
    signed: float = 0.0
    absolute: float = 0.0
    squared: float = 0.0
    maximum: float = 0.0

    def add(self, error):
        if not error.size:
            return
        with np.errstate(over="raise", invalid="raise"):
            magnitude = np.abs(error)
            signed = self.signed + float(error.sum(dtype=np.float64))
            absolute = self.absolute + float(magnitude.sum(dtype=np.float64))
            squared = self.squared + float(np.square(error, dtype=np.float64).sum())
        if not all(map(math.isfinite, (signed, absolute, squared))):
            raise ValueError("Non-finite error accumulator.")
        self.count += error.size
        self.signed, self.absolute, self.squared = signed, absolute, squared
        self.maximum = max(self.maximum, float(magnitude.max()))

    def report(self):
        n = self.count
        return {"samples": n, "bias_mv": self.signed / n if n else None,
                "mae_mv": self.absolute / n if n else None,
                "rmse_mv": math.sqrt(self.squared / n) if n else None,
                "max_abs_mv": self.maximum if n else None}


class ClippingAccumulator:
    """One candidate and lead/rate grid. Overrange is shared by all three depths."""

    def __init__(self, configs, specs):
        if len(configs) != len(BITS) or len(specs) != len(BITS):
            raise ValueError("Missing or extra grid members.")
        first = configs[0]
        self.leads, self.rate = first.leads, first.sampling_hz
        self.limit, self.candidate = specs[0].limit_mv, specs[0].candidate
        if (tuple(c.adc_bits for c in configs) != BITS or tuple(s.adc_bits for s in specs) != BITS
                or any((c.leads, c.sampling_hz) != (self.leads, self.rate) for c in configs)
                or any(s.candidate != self.candidate for s in specs)):
            raise ValueError("Expected a complete single grid and candidate.")
        self.pairs = tuple(zip(configs, specs))
        self.records = self.affected = 0
        self.max_fraction = self.max_low = self.max_high = 0.0
        self.counts = {key: np.zeros(len(self.leads), dtype=np.int64)
                       for key in ("low", "high", "at_low", "at_high")}
        self.overrange = ErrorTotals()
        self.errors = {c.config_id: {k: ErrorTotals() for k in ("total", "granular", "in_range")}
                       for c in configs}

    def add(self, waveform):
        validate_input(waveform, self.pairs[0][0])
        x = waveform.signal_mv
        limit = self.limit
        low, high = x < -limit, x > limit
        outside = low | high
        inside = ~outside
        clipped = np.clip(x, -limit, limit)
        for config, spec in self.pairs:
            out = quantize_waveform(waveform, config, spec, purpose="comparison")
            total = out.signal_mv - x
            granular = out.signal_mv - clipped
            if np.abs(granular).max() > spec.step_mv / 2 + 1e-12:
                raise ValueError("Granular half-step bound exceeded.")
            metrics = self.errors[config.config_id]
            metrics["total"].add(total)
            metrics["granular"].add(granular)
            metrics["in_range"].add(total[inside])
        self.overrange.add(clipped - x)
        for name, mask in (("low", low), ("high", high), ("at_low", x == -limit),
                           ("at_high", x == limit)):
            self.counts[name] += mask.sum(axis=0)
        self.records += 1
        self.affected += int(outside.any())
        self.max_fraction = max(self.max_fraction, float(outside.mean()))
        self.max_low = max(self.max_low, -limit - float(x.min()))
        self.max_high = max(self.max_high, float(x.max()) - limit)

    def report(self):
        if not self.records:
            raise ValueError("Empty clipping population.")
        n = self.records * self.rate * SECONDS
        samples = n * len(self.leads)
        totals = {k: int(v.sum()) for k, v in self.counts.items()}
        clipped = totals["low"] + totals["high"]
        per_lead = {}
        for j, name in enumerate(self.leads):
            counts = {k: int(v[j]) for k, v in self.counts.items()}
            per_lead[name] = {**counts, "samples": n,
                              "clipped_fraction": (counts["low"] + counts["high"]) / n}
        if self.overrange.count != samples or any(
                e["total"].count != samples or e["granular"].count != samples
                or e["in_range"].count != samples - clipped for e in self.errors.values()):
            raise ValueError("Inconsistent error denominators.")
        return {"candidate": self.candidate, "limit_mv": self.limit, "sampling_hz": self.rate,
                "recordings": self.records, "affected": self.affected,
                "affected_fraction": self.affected / self.records, "samples": samples,
                **totals, "clipped": clipped, "clipped_fraction": clipped / samples,
                "max_record_fraction": self.max_fraction, "max_below_mv": self.max_low,
                "max_above_mv": self.max_high, "leads": per_lead,
                "overrange": self.overrange.report(),
                "errors": {cid: {key: value.report() for key, value in metrics.items()}
                           for cid, metrics in self.errors.items()}}


def _training_roster(records, expected_records, expected_patients):
    """Validate the entire structural roster before allowing even the first decode."""
    rows = tuple(records)
    if not rows or len(rows) != expected_records:
        raise ValueError("Missing or unexpected training records.")
    seen, patients = set(), {}
    for row in rows:
        if (not isinstance(row, Source) or type(row.fold) is not int or not 1 <= row.fold <= 8
                or row.partition != "train" or type(row.patient_id) is not int or row.patient_id <= 0
                or type(row.ecg_id) is not int or row.ecg_id in seen
                or row.filename_hr != reference(row.ecg_id)
                or patients.setdefault(row.patient_id, row.fold) != row.fold):
            raise ValueError("Invalid training roster or partition.")
        seen.add(row.ecg_id)
    if len(patients) != expected_patients:
        raise ValueError("Unexpected training patient count.")
    return rows


def compare_training(records, decode, *, expected_records, expected_patients):
    """Stream one verified source at a time. Phase A supplies only invented fixtures."""
    rows = _training_roster(records, expected_records, expected_patients)
    configs = load_configurations()
    specs = load_specs(purpose="comparison")
    groups = {}
    for leads in LEAD_SETS:
        for rate in RATES:
            grid = tuple(c for c in configs if (c.leads, c.sampling_hz) == (leads, rate))
            groups[leads, rate] = [
                ClippingAccumulator(grid, tuple(s for s in specs if s.candidate == candidate))
                for candidate in dict.fromkeys(s.candidate for s in specs)
            ]
    for row in rows:
        original = decode(row)
        for leads in LEAD_SETS:
            selection = select_leads(original, leads)
            for rate in RATES:
                waveform = resample_waveform(selection, rate)
                for accumulator in groups[leads, rate]:
                    accumulator.add(waveform)
    reports = [a.report() for group in groups.values() for a in group]
    if len(reports) != 27 or any(p["recordings"] != len(rows) for p in reports):
        raise ValueError("Incomplete candidate comparison.")
    return reports
