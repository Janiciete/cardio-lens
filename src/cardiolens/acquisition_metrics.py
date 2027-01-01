"""CL-009C. Streaming synthetic comparison across the authenticated benchmark grid.

Each input is one invented recording. Scope labels overlap and must never be
summed as independent observations. No cohort reader or persistence layer.
"""
from array import array
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from itertools import groupby, product
from operator import attrgetter
import sys
from types import MappingProxyType

import numpy as np

from .acquisition import AcquisitionConfig, BITS, LEAD_SETS, RATES, validate_configuration
from .benchmark_adc import BenchmarkWaveform, load_benchmark_configurations
from .fidelity import Metrics, _WINDOWS, _stage_arrays, _statistics
from .leads import select_leads
from .payload import Payload, benchmark_payloads
from .resampling import resample_waveform
from .waveforms import HZ, Waveform


@dataclass(frozen=True, slots=True)
class PopulationKey:
    config_id: str
    stage: str
    window: str
    scope: str
    leads: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RecordingRMSE:
    median_mv: float
    p95_mv: float
    maximum_mv: float


@dataclass(frozen=True, slots=True)
class Population:
    recordings: int
    undefined_relative_records: int
    pooled: Metrics
    recording_rmse: RecordingRMSE


@dataclass(frozen=True, slots=True)
class SyntheticReport:
    recordings: int
    payloads: tuple[Payload, ...]
    populations: Mapping[PopulationKey, Population]
    rmse_series: int
    rmse_bytes: int
    rmse_buffer_bytes: int  # Includes array headers and spare capacity before finalization.


def _distribution(values: array) -> RecordingRMSE:
    if not values:
        raise ValueError("No recording RMSE observations.")
    ordered = np.sort(np.frombuffer(values, dtype=np.float64))

    def percentile(numerator, denominator):
        left, remainder = divmod((len(values) - 1) * numerator, denominator)
        lower = float(ordered[left])
        if not remainder:
            return lower
        return lower + (float(ordered[left + 1]) - lower) * (remainder / denominator)

    return RecordingRMSE(percentile(1, 2), percentile(19, 20), float(ordered[-1]))


class _Accumulator:
    """One physical series. Only identical channels in the same cell can share it."""

    def __init__(self, key, samples):
        self.key = key
        self.shape = (samples, len(key.leads))
        self.total = None
        self.undefined = 0
        self.values = array("d")

    def add(self, key, ordinal, reference, residual):
        if key != self.key or type(ordinal) is not int or ordinal != len(self.values):
            raise ValueError("Wrong population or unexpected recording sequence.")
        if type(reference) is not np.ndarray or reference.shape != self.shape:
            raise ValueError("Incompatible population dimensions.")
        block = _statistics(reference, residual)
        self.values.append(block.rmse())
        self.total = block if self.total is None else self.total.merge(block)
        self.undefined += int(not block.reference_energy)

    def finish(self, recordings):
        if (self.total is None or len(self.values) != recordings
                or self.total.count != recordings * self.shape[0] * self.shape[1]
                or (self.undefined == recordings) != (self.total.reference_energy == 0)):
            raise ValueError("Incomplete population.")
        return Population(recordings, self.undefined, self.total.metrics(), _distribution(self.values))


def _designs():
    grid = load_benchmark_configurations()
    if len(grid) != 27:
        raise ValueError("Incomplete design grid.")
    for design, factors in zip(grid, product(LEAD_SETS, RATES, BITS), strict=True):
        validate_configuration(design)
        if type(design) is not AcquisitionConfig or design != AcquisitionConfig(*factors):
            raise ValueError("Unexpected design or grid ordering.")
    payloads = benchmark_payloads()
    if tuple(p.config_id for p in payloads) != tuple(c.config_id for c in grid):
        raise ValueError("Payload inventory disagrees with acquisition grid.")
    return grid, payloads


def _scopes(leads):
    yield "retained", leads
    for name in leads:
        yield "lead", (name,)
    for subset in LEAD_SETS[:2]:
        if set(subset).issubset(leads):
            yield "matched", subset


def _plan(grid):
    # Aliases are local to one design, stage and window. For example, the
    # matched II series is already measured by that design's individual II.
    labels = {}
    cells = {}
    for design in grid:
        for stage in ("native_adc", "sampling", "combined", "common_adc"):
            rate = design.sampling_hz if stage == "native_adc" else HZ
            for window, start, stop in _WINDOWS:
                channels = {}
                for scope, names in _scopes(design.leads):
                    key = PopulationKey(design.config_id, stage, window, scope, names)
                    if names not in channels:
                        channels[names] = key
                        cells[key] = _Accumulator(key, (stop - start) * rate)
                    labels[key] = channels[names]
    return labels, cells


def _contribute(source, ordinal, grid, cells):
    if type(source) is not Waveform:
        raise ValueError("Expected an invented CL-005 Waveform.")
    for leads, designs in groupby(grid, attrgetter("leads")):
        selected = select_leads(source, leads)
        for rate, variants in groupby(designs, attrgetter("sampling_hz")):
            native = resample_waveform(selected, rate)
            for design in variants:
                adc = BenchmarkWaveform(native, design)
                stages = _stage_arrays(selected.signal_mv, native.signal_mv, adc.signal_mv, rate)
                for stage, (ref, residual, hz) in stages.items():
                    for window, start, stop in _WINDOWS:
                        rows = slice(start * hz, stop * hz)
                        for scope, names in _scopes(leads):
                            key = PopulationKey(design.config_id, stage, window, scope, names)
                            if key in cells:
                                columns = [leads.index(name) for name in names]
                                cells[key].add(key, ordinal, ref[rows, columns], residual[rows, columns])


def aggregate_synthetic(sources: Iterable[Waveform]) -> SyntheticReport:
    """Consume invented sources once. Any invalid or incomplete input aborts the report.

    Keep one double per recording per distinct cell until computing the exact
    order statistics. The returned report retains neither inputs nor histories.
    """
    grid, payloads = _designs()
    labels, cells = _plan(grid)
    count = 0
    for source in sources:
        _contribute(source, count, grid, cells)
        del source
        count += 1
    if not count:
        raise ValueError("At least one invented recording is required.")
    distinct = {key: cell.finish(count) for key, cell in cells.items()}
    results = {key: distinct[canonical] for key, canonical in labels.items()}
    used = sum(len(c.values) * c.values.itemsize for c in cells.values())
    allocated = sum(sys.getsizeof(c.values) for c in cells.values())
    return SyntheticReport(count, payloads, MappingProxyType(results), len(cells), used, allocated)
