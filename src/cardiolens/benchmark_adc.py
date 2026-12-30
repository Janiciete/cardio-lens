"""D-075. One fixed ADC for the CL-006 grid. No dataset or model access."""
from dataclasses import InitVar, dataclass, field
from functools import lru_cache
import hashlib
import json

import numpy as np

from .acquisition import MVP, AcquisitionConfig, enumerate_configurations, validate_configuration
from .quantization import POLICY as COMPARISON_POLICY, validate_input
from .resampling import ResampledWaveform

POLICY = MVP.with_name("quantizer-v2.json")
POLICY_SHA256 = "ac0eacb45ef1356434976297dfe83b8d39186757cf6cf8b65b0504ae72fa36a7"


def _checked(path, expected):
    if path.resolve() != path or not path.is_file():
        raise ValueError("Missing or unsafe ADC policy input.")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Unreviewed ADC policy input.")
    return data


def _approved_inputs():
    # Authenticate the exact documents again on each entry, even with warm FIR/ADC caches.
    policy = json.loads(_checked(POLICY, POLICY_SHA256))
    _checked(COMPARISON_POLICY, policy["comparison_policy_sha256"])
    mvp = json.loads(_checked(MVP, policy["mvp_sha256"]))
    if (policy["version"] != 2 or policy["purpose"] != "benchmark"
            or policy["approval"] != "D-075" or policy["input_range_mv"] != [-10.0, 10.0]):
        raise ValueError("Expected the approved common benchmark range.")
    return mvp, tuple(policy["input_range_mv"])


def load_benchmark_configurations() -> tuple[AcquisitionConfig, ...]:
    """Enumerate only the approved designs. Voltage is never a fourth factor."""
    mvp, _ = _approved_inputs()
    return enumerate_configurations(mvp)


@lru_cache(maxsize=3)
def _edges(bits, limits):
    low, high = limits
    step = (high - low) / (1 << bits)
    edges = low + np.arange(1, 1 << bits, dtype=np.float64) * step
    return np.frombuffer(edges.tobytes(), dtype=np.float64)


@dataclass(frozen=True, slots=True, eq=False)
class BenchmarkWaveform:
    """Quantize one CL-007 signal. Only the approved v2 policy supplies limits."""

    waveform: InitVar[ResampledWaveform]
    configuration: AcquisitionConfig
    input_range_mv: tuple[float, float] = field(init=False)
    policy_version: int = field(init=False, default=2)
    duration_seconds: int = field(init=False, default=10)
    codes: np.ndarray = field(init=False, repr=False)
    signal_mv: np.ndarray = field(init=False, repr=False)

    def __post_init__(self, waveform):
        _, limits = _approved_inputs()
        design = self.configuration
        if type(design) is not AcquisitionConfig:
            raise ValueError("Expected an exact CL-006 design.")
        validate_configuration(design)
        validate_input(waveform, design)
        # Internal ties go up. Searching internal edges also saturates both tails.
        # V1's comparison-only output type and purpose guard remain separate.
        low, high = limits
        bits = design.adc_bits
        indices = np.searchsorted(_edges(bits, limits), waveform.signal_mv, side="right")
        dtype = np.uint8 if bits == 8 else np.uint16
        codes = indices.astype(dtype)
        mv = low + (indices + 0.5) * ((high - low) / (1 << bits))
        object.__setattr__(self, "input_range_mv", limits)
        object.__setattr__(self, "codes", np.frombuffer(codes.tobytes(), dtype).reshape(codes.shape))
        object.__setattr__(self, "signal_mv", np.frombuffer(mv.tobytes(), np.float64).reshape(mv.shape))
