"""CL-009A. Ideal packed waveform payload, excluding storage and transport overhead."""
from dataclasses import dataclass

from .acquisition import AcquisitionConfig, validate_configuration
from .benchmark_adc import load_benchmark_configurations
from .waveforms import SECONDS

REFERENCE_BITS_PER_SECOND = 96_000  # L12-F500-B16, the simulated payload reference.


@dataclass(frozen=True, slots=True)
class Payload:
    config_id: str
    scalar_count: int
    data_rate_bits_per_second: int
    payload_bits: int
    payload_bytes: int
    reference_ratio: float
    payload_reduction_percent: float


def _calculate(config: AcquisitionConfig, duration_seconds: int) -> Payload:
    scalars_per_second = config.lead_count * config.sampling_hz
    scalar_count = scalars_per_second * duration_seconds
    rate = scalars_per_second * config.adc_bits
    bits = scalar_count * config.adc_bits
    # Pack across the entire recording. A 12-bit code uses 12 logical bits.
    size, remainder = divmod(bits, 8)
    if remainder:
        raise ValueError("Expected a whole number of packed bytes.")
    ratio = rate / REFERENCE_BITS_PER_SECOND
    return Payload(config.config_id, scalar_count, rate, bits, size, ratio, 100 * (1 - ratio))


def measure_payload(config: AcquisitionConfig, duration_seconds: int = SECONDS) -> Payload:
    """Measure one authenticated ten-second benchmark design without reading signals."""
    if type(duration_seconds) is not int or duration_seconds != SECONDS:
        raise ValueError("Expected an integer duration of ten seconds.")
    if type(config) is not AcquisitionConfig:
        raise ValueError("Expected an exact AcquisitionConfig.")
    validate_configuration(config)
    if config not in load_benchmark_configurations():
        raise ValueError("Design absent from the authenticated benchmark.")
    return _calculate(config, duration_seconds)


def benchmark_payloads() -> tuple[Payload, ...]:
    """Authenticate once and retain CL-006 order, including equal-rate designs."""
    grid = load_benchmark_configurations()
    if len(grid) != 27 or len({c.config_id for c in grid}) != 27:
        raise ValueError("Expected 27 distinct benchmark designs.")
    return tuple(_calculate(c, SECONDS) for c in grid)
