"""CL-006. Enumerate planned designs under protocol v1.2 without processing signals."""
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path

from .waveforms import HZ, LEADS, SECONDS

MVP = Path(__file__).resolve().parents[2] / "configs" / "mvp.json"
LEAD_SETS = (("II",), ("I", "II", "V2"), LEADS)
RATES = (100, 250, 500)
BITS = (8, 12, 16)


def validate_leads(leads: tuple[str, ...]) -> None:
    if (type(leads) is not tuple or any(type(name) is not str for name in leads)
            or leads not in LEAD_SETS):
        raise ValueError("Expected an approved canonical lead tuple in protocol order.")


@dataclass(frozen=True, slots=True)
class AcquisitionConfig:
    """A target design. The original source is outside this grid."""

    leads: tuple[str, ...]
    sampling_hz: int
    adc_bits: int

    def __post_init__(self):
        validate_configuration(self)

    @property
    def lead_count(self) -> int:
        return len(self.leads)

    @property
    def config_id(self) -> str:
        return f"L{self.lead_count:02d}-F{self.sampling_hz:03d}-B{self.adc_bits:02d}"


def validate_configuration(config: AcquisitionConfig) -> None:
    if not isinstance(config, AcquisitionConfig):
        raise ValueError("Expected an AcquisitionConfig.")
    validate_leads(config.leads)
    if type(config.sampling_hz) is not int or config.sampling_hz not in RATES:
        raise ValueError("Unsupported target sampling frequency.")
    if type(config.adc_bits) is not int or config.adc_bits not in BITS:
        raise ValueError("Unsupported target ADC resolution.")


def _unique_object(pairs):
    # JSON's default last-key-wins behavior can hide a duplicated factor.
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _levels(values, approved, name):
    if type(values) is not list or any(type(x) is not int for x in values):
        raise ValueError(f"{name} must be a list of integers.")
    ordered = tuple(sorted(values))
    if ordered != approved:
        raise ValueError(f"Expected each approved {name} value exactly once.")
    return ordered


def _check_metadata(document):
    if type(document) is not dict:
        raise ValueError("Expected an MVP configuration object.")
    source = document.get("dataset")
    evaluation = document.get("evaluation")
    acq = document.get("acquisition")
    if (type(source) is not dict or source.get("name") != "PTB-XL"
            or source.get("version") != "1.0.3"
            or type(source.get("reference_sampling_hz")) is not int
            or source["reference_sampling_hz"] != HZ
            or type(source.get("duration_seconds")) is not int
            or source["duration_seconds"] != SECONDS):
        raise ValueError("Inconsistent source metadata.")
    if (type(evaluation) is not dict or type(evaluation.get("target_core_configurations")) is not int
            or evaluation["target_core_configurations"] != 27):
        raise ValueError("Expected a target of 27 configurations.")
    if type(acq) is not dict or set(acq) != {
        "lead_sets", "sampling_frequencies_hz", "adc_bits", "reference_configuration",
        "preserve_unmodified_source_reference", "input_range_mv", "input_range_status",
    }:
        raise ValueError("Missing or unexpected acquisition fields.")
    reference = acq["reference_configuration"]
    if (type(reference) is not dict or any(type(v) is not int for v in reference.values())
            or reference != {"lead_count": 12, "sampling_hz": 500, "adc_bits": 16}
            or acq["preserve_unmodified_source_reference"] is not True):
        raise ValueError("Inconsistent simulated or original reference.")
    # Guard the existing provisional settings without applying a voltage range.
    if (acq["input_range_mv"] != [-10.0, 10.0]
            or acq["input_range_status"] != "provisional; check clipping using training data only"):
        raise ValueError("Unexpected provisional range settings.")
    return acq


def enumerate_configurations(document: dict) -> tuple[AcquisitionConfig, ...]:
    """Validate the MVP design, then vary bits fastest, rate next and lead count last."""
    acq = _check_metadata(document)
    groups = acq["lead_sets"]
    if type(groups) is not dict or set(groups) != {"1", "3", "12"}:
        raise ValueError("Expected lead sets 1, 3 and 12.")
    subsets = []
    for count in sorted(groups, key=int):
        names = groups[count]
        if type(names) is not list or len(names) != int(count):
            raise ValueError("Lead count does not match the configured list.")
        leads = tuple(names)
        validate_leads(leads)
        subsets.append(leads)
    rates = _levels(acq["sampling_frequencies_hz"], RATES, "sampling frequency")
    bits = _levels(acq["adc_bits"], BITS, "ADC resolution")
    return tuple(AcquisitionConfig(*factors) for factors in product(subsets, rates, bits))


def load_configurations(path: Path | str = MVP) -> tuple[AcquisitionConfig, ...]:
    """Read the approved grid from JSON. Reject duplicate keys before enumeration."""
    document = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    return enumerate_configurations(document)
