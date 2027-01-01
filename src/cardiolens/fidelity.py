"""Single-record voltage fidelity under D-077–D-085. No dataset or model access."""
from dataclasses import dataclass
from fractions import Fraction
import math

import numpy as np

from .acquisition import AcquisitionConfig, validate_configuration, validate_leads
from .benchmark_adc import BenchmarkWaveform, load_benchmark_configurations
from .leads import select_leads
from .resampling import ResampledWaveform, resample_waveform
from .waveforms import HZ, SECONDS, Waveform


@dataclass(frozen=True, slots=True)
class Metrics:
    scalar_count: int
    rmse_mv: float
    mae_mv: float
    bias_mv: float
    max_abs_mv: float
    relative_rms_percent: float | None
    undefined_reason: str | None


@dataclass(frozen=True, slots=True)
class Comparison:
    sampling_hz: int
    full: Metrics
    initial: Metrics
    interior: Metrics
    final: Metrics


@dataclass(frozen=True, slots=True)
class NativeADC:
    """Strict excursions and endpoints counted on A, before interpolation."""
    below: int
    above: int
    endpoints: int
    granular_rmse_mv: float
    overrange_rmse_mv: float


@dataclass(frozen=True, slots=True)
class Fidelity:
    """One complete recording. Configuration gives retained leads and native rate."""
    configuration: AcquisitionConfig
    compared_leads: tuple[str, ...]
    duration_seconds: int
    native_adc: Comparison
    sampling: Comparison
    combined: Comparison
    common_adc: Comparison
    adc_details: NativeADC


def _interpolate(samples: np.ndarray, rate: int) -> np.ndarray:
    """Interleave knots and straight segments. Reflect without repeating the last knot."""
    factor = HZ // rate
    if factor == 1:
        return samples.copy()
    result = np.empty((HZ * SECONDS, samples.shape[1]), dtype=np.float64)
    result[::factor] = samples
    following = np.concatenate((samples[1:], samples[-2:-1]))
    for r in range(1, factor):
        t = r / factor
        result[r::factor] = (1 - t) * samples + t * following
    if not np.isfinite(result).all():
        raise ValueError("Unrepresentable interpolation result.")
    return result


def align_to_500(waveform: ResampledWaveform) -> np.ndarray:
    """Independent immutable 500 Hz mV array for evaluation on [0, 10).

    Interpolation estimates intermediate voltages. It cannot restore discarded detail.
    """
    if type(waveform) is not ResampledWaveform:
        raise ValueError("Expected a native CL-007 waveform.")
    # Revalidate metadata and samples through the original immutable input contract.
    checked = ResampledWaveform(waveform.signal_mv, waveform.lead_names,
                                waveform.sampling_hz, waveform.duration_seconds)
    result = _interpolate(checked.signal_mv, checked.sampling_hz)
    return np.frombuffer(result.tobytes(), dtype=np.float64).reshape(result.shape)


def _voltage(values: np.ndarray) -> None:
    if (type(values) is not np.ndarray or values.ndim != 2 or values.size == 0
            or values.dtype != np.float64 or not np.isfinite(values).all()):
        raise ValueError("Expected nonempty finite float64 time-by-channel voltages.")


def _rms(values: np.ndarray) -> float:
    # Scale before squaring. A tiny nonzero input can have a zero float64 square.
    scale = float(np.max(np.abs(values)))
    if scale == 0:
        return 0.0
    result = scale * math.sqrt(float(np.mean(np.square(values / scale))))
    if result == 0 or not math.isfinite(result):
        raise ValueError("Unrepresentable RMS.")
    return result


def _root(value: Fraction, name: str) -> float:
    """Take the square root before narrowing the exponent range to binary64."""
    if not value:
        return 0.0
    exponent = (value.numerator.bit_length() - value.denominator.bit_length()) // 2
    scaled = value / (Fraction(2) ** (2 * exponent))
    try:
        result = math.ldexp(math.sqrt(float(scaled)), exponent)
    except OverflowError as exc:
        raise ValueError(f"Unrepresentable {name}.") from exc
    if not result:
        raise ValueError(f"Unrepresentable {name}.")
    return result


def _mean(total: Fraction, count: int) -> float:
    result = float(total / count)
    if total and not result:
        raise ValueError("Unrepresentable mean.")
    return result


@dataclass(frozen=True, slots=True)
class _Statistics:
    """Wide scalar totals. Only measured block reductions enter the rational sums."""
    count: int
    signed: Fraction
    absolute: Fraction
    error_energy: Fraction
    reference_energy: Fraction
    peak: float

    def merge(self, other: "_Statistics") -> "_Statistics":
        if type(other) is not _Statistics:
            raise ValueError("Expected voltage statistics.")
        return _Statistics(self.count + other.count, self.signed + other.signed,
                           self.absolute + other.absolute, self.error_energy + other.error_energy,
                           self.reference_energy + other.reference_energy, max(self.peak, other.peak))

    def rmse(self) -> float:
        return _root(self.error_energy / self.count, "RMS")

    def metrics(self) -> Metrics:
        relative = reason = None
        if self.reference_energy:
            relative = _root(10000 * self.error_energy / self.reference_energy, "relative RMS")
        else:
            reason = "zero_reference_energy"
        return Metrics(self.count, self.rmse(), _mean(self.absolute, self.count),
                       _mean(self.signed, self.count), self.peak, relative, reason)


def _energy(values, peak):
    if not peak:
        return Fraction()
    return Fraction(peak)**2 * Fraction(float(np.sum(np.square(values / peak))))


def _statistics(reference: np.ndarray, error: np.ndarray) -> _Statistics:
    """Scale before squaring. Keep large sums and tiny energies out of float64."""
    _voltage(reference)
    _voltage(error)
    if reference.shape != error.shape:
        raise ValueError("Incompatible reference and error dimensions.")
    peak = float(np.max(np.abs(error)))
    ref_peak = float(np.max(np.abs(reference)))
    absolute = Fraction(peak) * Fraction(float(np.sum(np.abs(error) / peak))) if peak else Fraction()
    try:
        signed = Fraction(math.fsum(error.flat))
    except OverflowError:
        # Even a representable signed mean can overflow fsum before division.
        signed = sum((Fraction(float(v)) for v in error.flat), Fraction())
    return _Statistics(error.size, signed, absolute, _energy(error, peak),
                       _energy(reference, ref_peak), peak)


def _metrics(reference: np.ndarray, error: np.ndarray) -> Metrics:
    return _statistics(reference, error).metrics()


_WINDOWS = (("full", 0, 10), ("initial", 0, 1), ("interior", 1, 9), ("final", 9, 10))


def _windows(reference, error, rate):
    def interval(start, stop):
        sample = slice(start * rate, stop * rate)
        return _metrics(reference[sample], error[sample])

    return Comparison(rate, *(interval(start, stop) for _, start, stop in _WINDOWS))


def _residual(estimate, reference):
    with np.errstate(over="ignore", invalid="ignore"):
        error = estimate - reference
    if not np.isfinite(error).all():
        raise ValueError("Unrepresentable voltage difference.")
    return error


def _decompose(x, ua, uq):
    sampling = _residual(ua, x)
    common_adc = _residual(uq, ua)
    combined = _residual(uq, x)
    if not np.allclose(combined, sampling + common_adc, rtol=1e-12, atol=1e-12):
        raise ValueError("Signed acquisition residuals do not reconcile.")
    return sampling, combined, common_adc


def _stage_arrays(x, a, q, rate):
    """Pair each reference with its signed residual and actual evaluation rate."""
    ua = _interpolate(a, rate)
    uq = _interpolate(q, rate)
    sampling, combined, common_adc = _decompose(x, ua, uq)
    return {
        "native_adc": (a, _residual(q, a), rate),
        "sampling": (x, sampling, HZ),
        "combined": (x, combined, HZ),
        "common_adc": (ua, common_adc, HZ),
    }


def measure_fidelity(source: Waveform, configuration: AcquisitionConfig, *,
                     matched_leads: tuple[str, ...] | None = None,
                     unit: str = "mV") -> Fidelity:
    """Score one design from one source. No external A or Q can be substituted.

    CL-005 supplies calibrated signal_mv without a recording ID. Derive X, A and Q
    in this call so unrelated arrays cannot be paired by shape. The caller remains
    responsible for the original calibration and identity of the source.
    """
    if type(source) is not Waveform or type(unit) is not str or unit != "mV":
        raise ValueError("Expected one CL-005 source in mV.")
    if type(configuration) is not AcquisitionConfig:
        raise ValueError("Expected an exact acquisition design.")
    validate_configuration(configuration)
    if configuration not in load_benchmark_configurations():
        raise ValueError("Unauthenticated benchmark design.")
    retained = configuration.leads
    names = retained if matched_leads is None else matched_leads
    validate_leads(names)
    if not set(names).issubset(retained):
        raise ValueError("Cannot score unmeasured channels.")
    columns = [retained.index(name) for name in names]

    selected = select_leads(source, retained)
    rate = configuration.sampling_hz
    native = resample_waveform(selected, rate)
    # The authenticated ADC also validates native rate, shape and ordered leads.
    adc = BenchmarkWaveform(native, configuration)
    x = selected.signal_mv[:, columns]
    a = native.signal_mv[:, columns]
    q = adc.signal_mv[:, columns]
    stages = _stage_arrays(x, a, q, rate)

    # Only the decomposition uses the limited voltage. Total error retains both tails.
    low, high = adc.input_range_mv
    limited = np.clip(a, low, high)
    details = NativeADC(int(np.count_nonzero(a < low)), int(np.count_nonzero(a > high)),
                        int(np.count_nonzero((a == low) | (a == high))),
                        _rms(q - limited), _rms(limited - a))
    return Fidelity(configuration, names, SECONDS, adc_details=details,
                    **{name: _windows(*parts) for name, parts in stages.items()})
