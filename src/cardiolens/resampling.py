"""CL-007. Offline, centered sampling of selected 500 Hz channels in physical mV."""
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
from scipy.signal import firwin, resample_poly

from .acquisition import RATES, validate_leads
from .leads import SelectedWaveform
from .waveforms import HZ, SECONDS


def _check_rate(rate: int) -> None:
    if type(rate) is not int or rate not in RATES:
        raise ValueError("Expected an integer sampling rate of 100, 250 or 500 Hz.")


def _validate(signal: np.ndarray, names: tuple[str, ...], rate: int, duration: int) -> None:
    validate_leads(names)
    _check_rate(rate)
    if type(duration) is not int or duration != SECONDS:
        raise ValueError("Expected a ten-second waveform.")
    if (type(signal) is not np.ndarray or signal.dtype != np.float64
            or signal.shape != (rate * SECONDS, len(names))):
        raise ValueError("Expected float64 mV with one column per lead and ten seconds of samples.")
    if not np.isfinite(signal).all():
        raise ValueError("Non-finite waveform voltage.")


@dataclass(frozen=True, slots=True, eq=False)
class ResampledWaveform:
    """Actual sampling grid starting at t=0. ADC resolution belongs to the design."""

    signal_mv: np.ndarray = field(repr=False)
    lead_names: tuple[str, ...]
    sampling_hz: int
    duration_seconds: int = SECONDS

    def __post_init__(self):
        _validate(self.signal_mv, self.lead_names, self.sampling_hz, self.duration_seconds)
        # Independent immutable storage, including for the unfiltered identity branch.
        data = np.frombuffer(self.signal_mv.tobytes(), dtype=np.float64)
        object.__setattr__(self, "signal_mv", data.reshape(self.signal_mv.shape))


@lru_cache(maxsize=2, typed=True)
def _kernel(target_hz: int) -> np.ndarray:
    """Cache only the two fixed filters. Cutoffs are half-amplitude points in Hz."""
    _check_rate(target_hz)
    if target_hz == HZ:
        raise ValueError("The identity path has no filter.")
    taps, cutoff = (301, 45.0) if target_hz == 100 else (121, 112.5)
    h = firwin(taps, cutoff, window=("kaiser", 8.6), fs=HZ, scale=True)
    if (h.shape != (taps,) or h.dtype != np.float64 or not np.isfinite(h).all()
            or np.max(np.abs(h - h[::-1])) > 1e-14 or abs(h.sum() - 1) > 1e-12):
        raise ValueError("Invalid anti-alias FIR coefficients.")
    return np.frombuffer(h.tobytes(), dtype=np.float64)


def resample_waveform(waveform: SelectedWaveform, target_hz: int) -> ResampledWaveform:
    """Convert directly from the source grid along time, retaining [0, 10) seconds."""
    if not isinstance(waveform, SelectedWaveform):
        raise ValueError("Expected a CL-006 SelectedWaveform.")
    _check_rate(target_hz)
    if waveform.sampling_hz != HZ:
        raise ValueError("Expected an original 500 Hz selection.")
    _validate(waveform.signal_mv, waveform.lead_names, waveform.sampling_hz,
              waveform.duration_seconds)
    samples = waveform.signal_mv
    if target_hz != HZ:
        # resample_poly centers the odd symmetric FIR. No extra shift or trimming.
        samples = resample_poly(samples, up=1, down=HZ // target_hz, axis=0,
                                window=_kernel(target_hz), padtype="reflect")
    return ResampledWaveform(samples, waveform.lead_names, target_hz)
