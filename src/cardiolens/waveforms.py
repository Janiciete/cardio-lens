"""Strict, local PTB-XL 500 Hz reader. No lead selection or signal processing."""
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import re

import numpy as np
import wfdb

from .dataset import AuditError, Recording, reference, require

LEADS = ("I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6")
ALIASES = {"AVR": "aVR", "AVL": "aVL", "AVF": "aVF"}
HZ = 500
SECONDS = 10
SHAPE = (HZ * SECONDS, len(LEADS))
CALIBRATION = re.compile(r"([0-9]+(?:\.[0-9]+)?(?:e[+-]?[0-9]+)?)\((-?[0-9]+)\)/mV")


@dataclass(frozen=True)
class Waveform:
    signal_mv: np.ndarray
    sampling_hz: int = HZ
    lead_names: tuple[str, ...] = LEADS
    duration_seconds: int = SECONDS


def safe_path(path: Path):
    """Call with an absolute path under a trusted, resolved project root."""
    require(path.is_absolute() and not path.is_symlink() and path.resolve() == path,
            "unsafe_local_path")


def _checked_pair(raw, row, checksums):
    base = reference(row.ecg_id)
    require(row.filename_hr == base, "unsafe_reference")
    for suffix in (".hea", ".dat"):
        key = base + suffix
        path = raw / key
        safe_path(path)
        require(path.is_file(), "missing_waveform_file")
        if suffix == ".dat":
            # Original single-file WFDB format 16, no offsets or padding.
            require(path.stat().st_size == SHAPE[0] * SHAPE[1] * 2, "data_length")
        with path.open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == checksums.get(key),
                    "publisher_checksum")
    return raw / base


def _header(base):
    """Require explicit fields before WFDB can supply defaults or follow file references."""
    lines = base.with_suffix(".hea").read_text(encoding="ascii").splitlines()
    rows = [line.split() for line in lines if line.strip() and not line.lstrip().startswith("#")]
    require(len(rows) == 1 + len(LEADS) and len(rows[0]) >= 4, "header_dimensions")
    name, count, rate, samples = rows[0][:4]
    require(name == base.name and count == str(len(LEADS)) and samples == str(SHAPE[0])
            and re.fullmatch(r"500(?:\.0+)?", rate), "header_identity_or_dimensions")
    gains, baselines, names = [], [], []
    for fields in rows[1:]:
        require(len(fields) == 9 and fields[0] == name + ".dat", "header_data_reference")
        require(fields[1] == "16", "unsupported_format_skew_or_offset")
        match = CALIBRATION.fullmatch(fields[2])
        require(match, "missing_or_invalid_calibration")
        gain, baseline = float(match[1]), int(match[2])
        require(math.isfinite(gain) and gain > 0 and -32768 <= baseline <= 32767,
                "invalid_gain_or_baseline")
        gains.append(gain)
        baselines.append(baseline)
        names.append(fields[-1])
    require(tuple(ALIASES.get(n, n) for n in names) == LEADS, "lead_order")
    return gains, baselines, names


def load_waveform(raw: Path, row: Recording, checksums: dict[str, str]) -> Waveform:
    """Read one approved pair using the authenticated publisher inventory."""
    base = _checked_pair(raw, row, checksums)
    gains, baselines, names = _header(base)
    try:
        decoded = wfdb.rdrecord(str(base), physical=True, return_res=64, pn_dir=None)
    except Exception as error:
        raise AuditError("wfdb_decode", exception=type(error).__name__) from error

    require(decoded.record_name == base.name and decoded.file_name == [base.name + ".dat"] * 12,
            "decoded_identity")
    require(decoded.fs == HZ and decoded.n_sig == len(LEADS) and decoded.sig_len == SHAPE[0]
            and decoded.sig_len / decoded.fs == SECONDS, "decoded_dimensions")
    require(decoded.sig_name == names and decoded.units == ["mV"] * len(LEADS)
            and decoded.adc_gain == gains and decoded.baseline == baselines,
            "decoded_calibration_or_leads")
    signal = decoded.p_signal
    require(isinstance(signal, np.ndarray) and signal.shape == SHAPE
            and signal.dtype == np.float64, "decoded_array")
    require(np.isfinite(signal).all(), "nonfinite_signal")
    return Waveform(signal)
