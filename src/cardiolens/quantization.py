"""CL-008A. Ideal fixed-range ADC comparisons on calibrated, resampled mV."""
from dataclasses import dataclass, field
from functools import lru_cache
import hashlib
import json

import numpy as np

from .acquisition import BITS, MVP, AcquisitionConfig, validate_configuration
from .resampling import ResampledWaveform
from .waveforms import SECONDS

POLICY = MVP.with_name("quantizer.json")
# A changed policy needs a reviewed version. Pin bytes without copying the limits.
POLICY_SHA256 = "e0a88a9581995130a9d2302f3db04815effc4c438b17b598ef732c8fd195bf6e"


def _read_limits():
    raw = POLICY.read_bytes()
    if hashlib.sha256(raw).hexdigest() != POLICY_SHA256:
        raise ValueError("Unreviewed quantizer policy.")
    policy = json.loads(raw)
    baseline = policy["baseline"]
    original = MVP.read_bytes()
    if hashlib.sha256(original).hexdigest() != baseline["sha256"]:
        raise ValueError("Historical MVP configuration changed.")
    if (policy["version"] != 1 or policy["purpose"] != "candidate_comparison"
            or policy["final_range_approval"] is not None):
        raise ValueError("Expected comparison-only policy v1.")
    low, high = json.loads(original)["acquisition"]["input_range_mv"]
    others = policy["comparison_limits_mv"]
    limits = (("narrow", others["narrow"]), ("baseline", high), ("wide", others["wide"]))
    if low != -high or not 0 < others["narrow"] < high < others["wide"]:
        raise ValueError("Invalid symmetric candidate limits.")
    return limits


@lru_cache(maxsize=1)
def _limits():
    return _read_limits()


@dataclass(frozen=True, slots=True)
class QuantizerSpec:
    """Candidate identity is separate from the original acquisition identifier."""

    candidate: str
    adc_bits: int
    policy_version: int = field(default=1, init=False)

    def __post_init__(self):
        if type(self.candidate) is not str or self.candidate not in dict(_limits()):
            raise ValueError("Unauthorized candidate range.")
        if type(self.adc_bits) is not int or self.adc_bits not in BITS:
            raise ValueError("Invalid ADC resolution.")

    @property
    def limit_mv(self) -> float:
        return dict(_limits())[self.candidate]

    @property
    def levels(self) -> int:
        return 1 << self.adc_bits

    @property
    def step_mv(self) -> float:
        return 2 * self.limit_mv / self.levels

    @property
    def dtype(self):
        return np.uint8 if self.adc_bits == 8 else np.uint16


def load_specs(*, purpose: str) -> tuple[QuantizerSpec, ...]:
    """Recheck the pinned files at each run boundary. V1 authorizes no benchmark."""
    if purpose != "comparison":
        raise ValueError("No final ADC range approved for benchmark execution.")
    limits = _read_limits()
    if limits != _limits():
        raise ValueError("Candidate policy changed during execution.")
    return tuple(QuantizerSpec(name, bits) for name, _ in limits for bits in BITS)


def _immutable(array):
    return np.frombuffer(array.tobytes(), dtype=array.dtype).reshape(array.shape)


@lru_cache(maxsize=9)
def _thresholds(spec):
    # All v1 limits and steps are binary-exact. Do not shift the inputs before
    # searching: adding a large offset can erase the sign just below zero.
    edges = np.arange(1, spec.levels, dtype=np.float64) * spec.step_mv - spec.limit_mv
    return _immutable(edges)


def _check_design(config, spec):
    validate_configuration(config)
    if type(spec) is not QuantizerSpec or spec.policy_version != 1:
        raise ValueError("Expected a version 1 candidate specification.")
    if spec != QuantizerSpec(spec.candidate, config.adc_bits) or type(spec.adc_bits) is not int:
        raise ValueError("Configuration and quantizer disagree.")


@dataclass(frozen=True, slots=True, eq=False)
class QuantizedWaveform:
    """Logical ADC codes and their midpoint reconstruction, for comparison only."""

    codes: np.ndarray = field(repr=False)
    configuration: AcquisitionConfig
    policy: QuantizerSpec
    signal_mv: np.ndarray = field(init=False, repr=False)
    duration_seconds: int = field(default=SECONDS, init=False)

    def __post_init__(self):
        spec = self.policy
        _check_design(self.configuration, spec)
        if (type(self.codes) is not np.ndarray or self.codes.dtype != spec.dtype
                or self.codes.shape != (SECONDS * self.sampling_hz, len(self.lead_names))
                or int(self.codes.max()) >= spec.levels):
            raise ValueError("Invalid code shape, dtype or logical range.")
        codes = _immutable(self.codes)
        mv = (codes.astype(np.float64) + 0.5) * spec.step_mv - spec.limit_mv
        if not np.isfinite(mv).all():
            raise ValueError("Invalid midpoint reconstruction.")
        object.__setattr__(self, "codes", codes)
        object.__setattr__(self, "signal_mv", _immutable(mv))

    @property
    def lead_names(self):
        return self.configuration.leads

    @property
    def sampling_hz(self):
        return self.configuration.sampling_hz

    @property
    def adc_bits(self):
        return self.policy.adc_bits

    @property
    def config_id(self):
        return self.configuration.config_id


def validate_input(waveform: ResampledWaveform, configuration: AcquisitionConfig) -> None:
    if type(waveform) is not ResampledWaveform:
        raise ValueError("Expected a CL-007 resampled waveform.")
    x = waveform.signal_mv
    if (type(waveform.sampling_hz) is not int or waveform.sampling_hz != configuration.sampling_hz
            or type(waveform.duration_seconds) is not int or waveform.duration_seconds != SECONDS
            or waveform.lead_names != configuration.leads or type(x) is not np.ndarray
            or x.shape != (SECONDS * configuration.sampling_hz, configuration.lead_count)
            or x.dtype != np.float64 or not np.isfinite(x).all()):
        raise ValueError("Invalid physical samples or acquisition metadata mismatch.")


def quantize_waveform(waveform: ResampledWaveform, configuration: AcquisitionConfig,
                      policy: QuantizerSpec, *, purpose: str) -> QuantizedWaveform:
    """Assign exact internal ties upward. Both endpoints are in range."""
    if purpose != "comparison":
        raise ValueError("Policy v1 cannot be used for a benchmark.")
    _check_design(configuration, policy)
    validate_input(waveform, configuration)
    # Searching only internal thresholds saturates naturally to [0, levels - 1].
    codes = np.searchsorted(_thresholds(policy), waveform.signal_mv, side="right")
    return QuantizedWaveform(codes.astype(policy.dtype), configuration, policy)
