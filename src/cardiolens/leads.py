"""CL-006. Copy canonical channels from a verified CL-005 waveform in physical mV."""
from dataclasses import dataclass, field

import numpy as np

from .acquisition import validate_leads
from .waveforms import HZ, LEADS, SECONDS, SHAPE, Waveform


def _check_signal(signal: np.ndarray, channels: int) -> None:
    if (type(signal) is not np.ndarray or signal.shape != (SHAPE[0], channels)
            or signal.dtype != np.float64):
        raise ValueError("Expected a samples-by-leads float64 array at the source duration.")
    if not np.isfinite(signal).all():
        raise ValueError("Non-finite voltage in waveform.")


@dataclass(frozen=True, slots=True, eq=False)
class SelectedWaveform:
    """A channel selection, still at the original rate and calibration."""

    signal_mv: np.ndarray = field(repr=False)
    lead_names: tuple[str, ...]
    sampling_hz: int = HZ
    duration_seconds: int = SECONDS

    def __post_init__(self):
        validate_leads(self.lead_names)
        _check_timing(self.sampling_hz, self.duration_seconds)
        _check_signal(self.signal_mv, len(self.lead_names))
        # Immutable bytes prevent restoring write access via setflags or a base view.
        data = np.frombuffer(self.signal_mv.tobytes(), dtype=np.float64)
        object.__setattr__(self, "signal_mv", data.reshape(self.signal_mv.shape))


def _check_timing(rate: int, duration: int) -> None:
    if type(rate) is not int or rate != HZ or type(duration) is not int or duration != SECONDS:
        raise ValueError("Expected original 500 Hz, 10-second waveform metadata.")


def select_leads(waveform: Waveform, leads: tuple[str, ...]) -> SelectedWaveform:
    """Select by name only after checking the complete CL-005 source contract."""
    if not isinstance(waveform, Waveform):
        raise ValueError("Expected an original CL-005 Waveform.")
    validate_leads(leads)
    validate_leads(waveform.lead_names)
    if waveform.lead_names != LEADS:
        raise ValueError("Expected all twelve canonical source leads in order.")
    _check_timing(waveform.sampling_hz, waveform.duration_seconds)
    _check_signal(waveform.signal_mv, len(LEADS))
    columns = [waveform.lead_names.index(name) for name in leads]
    samples = waveform.signal_mv if leads == LEADS else waveform.signal_mv[:, columns]
    return SelectedWaveform(samples, leads, waveform.sampling_hz, waveform.duration_seconds)
