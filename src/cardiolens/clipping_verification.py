"""Independent CL-008B replay arithmetic. Share only the upstream physical grids."""
import math

import numpy as np

from .dataset import require
from .leads import select_leads
from .resampling import resample_waveform
from .waveforms import LEADS

SUBSETS = (("II",), ("I", "II", "V2"), LEADS)
FREQUENCIES = (100, 250, 500)
CANDIDATES = (("narrow", 5.0), ("baseline", 10.0), ("wide", 20.0))
DEPTHS = (8, 12, 16)


def midpoint(x, limit, bits):
    """Estimate a zero-centered bin, then prove membership by exact dyadic edges."""
    require(limit in (5, 10, 20) and bits in DEPTHS and x.dtype == np.float64
            and np.isfinite(x).all(), "oracle_input")
    half = 1 << (bits - 1)
    step = limit / half
    bounded = np.minimum(np.maximum(x, -limit), limit)
    k = np.floor(bounded / step).astype(np.int64)
    # Division can round just below a threshold up to it (including negative zero).
    k -= bounded < k * step
    k += bounded >= (k + 1) * step
    k = np.minimum(k, half - 1)
    require(np.all((k >= -half) & (k < half) & (bounded >= k * step)
                   & ((bounded < (k + 1) * step) | (bounded == limit))), "bin_membership")
    return (2 * k + 1) * (step / 2)


class Moments:
    """Independent streaming reduction. No per-record RMSE or saved samples."""

    def __init__(self):
        self.n = 0
        self.sums = np.zeros(3)
        self.peak = 0.0

    def observe(self, values):
        if values.size:
            self.n += values.size
            v = values.ravel()
            self.sums += (np.sum(v), np.sum(abs(v)), np.sum(v * v))
            self.peak = max(self.peak, abs(float(v.min())), abs(float(v.max())))

    def metrics(self):
        require(np.isfinite(self.sums).all(), "nonfinite_error")
        bias, mae, mse = self.sums / self.n if self.n else (None,) * 3
        return dict(samples=self.n, bias_mv=float(bias) if self.n else None,
                    mae_mv=float(mae) if self.n else None,
                    rmse_mv=math.sqrt(mse) if self.n else None,
                    max_abs_mv=self.peak if self.n else None)


class Population:
    def __init__(self, leads, rate, candidate, limit):
        self.leads, self.rate = leads, rate
        self.candidate, self.limit = candidate, limit
        self.records = self.affected = self.worst = 0
        self.minimum = self.maximum = 0.0
        self.counts = np.zeros((len(leads), 4), dtype=np.int64)
        self.over = Moments()
        self.errors = {bits: {k: Moments() for k in ("granular", "total", "in_range")}
                       for bits in DEPTHS}

    def observe(self, x):
        r = self.limit
        require(x.shape == (10 * self.rate, len(self.leads)), "oracle_shape")
        self.records += 1
        self.minimum = min(self.minimum, float(x.min()))
        self.maximum = max(self.maximum, float(x.max()))
        inside = np.abs(x) <= r
        outside = x.size - int(np.count_nonzero(inside))
        self.worst = max(self.worst, outside)
        self.affected += int(outside > 0)
        for j, test in enumerate((x < -r, x > r, x == -r, x == r)):
            self.counts[:, j] += np.count_nonzero(test, axis=0)
        bound = np.where(inside, x, np.copysign(r, x))
        over = bound - x
        self.over.observe(over)
        for bits, group in self.errors.items():
            q = midpoint(x, r, bits)
            granular = q - bound
            total = q - x
            require(np.max(abs(granular)) <= r / (1 << bits) + 1e-12
                    and np.allclose(total, granular + over, rtol=1e-12, atol=1e-12),
                    "error_decomposition")
            group["granular"].observe(granular)
            group["total"].observe(total)
            group["in_range"].observe(total[inside])

    def report(self):
        n = self.records * self.rate * 10
        samples = n * len(self.leads)
        leads = {}
        for lead, counters in zip(self.leads, self.counts):
            lo, hi, left, right = map(int, counters)
            leads[lead] = dict(low=lo, high=hi, at_low=left, at_high=right,
                               samples=n, clipped_fraction=(lo + hi) / n)
        low, high, at_low, at_high = map(int, self.counts.sum(axis=0))
        prefix = f"L{len(leads):02d}-F{self.rate}-B"
        return dict(candidate=self.candidate, limit_mv=self.limit, sampling_hz=self.rate,
                    recordings=self.records, affected=self.affected, samples=samples,
                    low=low, high=high, at_low=at_low, at_high=at_high, leads=leads,
                    clipped=low + high, clipped_fraction=(low + high) / samples,
                    affected_fraction=self.affected / self.records,
                    max_record_fraction=self.worst / (samples // self.records),
                    max_below_mv=max(0.0, -self.minimum - self.limit),
                    max_above_mv=max(0.0, self.maximum - self.limit),
                    overrange=self.over.metrics(),
                    errors={prefix + f"{bits:02d}": {k: v.metrics() for k, v in items.items()}
                            for bits, items in self.errors.items()})


class IndependentReplay:
    """Rebuild the grids from each decoded source, independent of the production loop."""

    def __init__(self):
        self.groups = {(leads, hz): [Population(leads, hz, *c) for c in CANDIDATES]
                       for leads in SUBSETS for hz in FREQUENCIES}

    def observe(self, source):
        with np.errstate(over="raise", invalid="raise"):
            for subset in SUBSETS:
                selected = select_leads(source, subset)
                for hz in FREQUENCIES:
                    x = resample_waveform(selected, hz).signal_mv
                    for population in self.groups[subset, hz]:
                        population.observe(x)

    def report(self):
        return [p.report() for group in self.groups.values() for p in group]


def reconcile(actual, expected):
    """Compare every field. Integer counts, keys, array order and nulls are exact."""
    require(type(actual) is type(expected), "metric_type")
    if isinstance(expected, dict):
        require(actual.keys() == expected.keys(), "metric_keys")
        for key in expected:
            reconcile(actual[key], expected[key])
    elif isinstance(expected, list):
        require(len(actual) == len(expected), "metric_length")
        for a, b in zip(actual, expected):
            reconcile(a, b)
    elif isinstance(expected, float):
        require(math.isfinite(actual) and math.isfinite(expected)
                and math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12),
                "numeric_disagreement")
    else:
        require(actual == expected, "exact_disagreement")
