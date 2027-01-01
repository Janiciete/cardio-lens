# CardioLens

**ECG Acquisition Design Optimization through Machine Learning**

CardioLens is a biomedical engineering research platform investigating how ECG acquisition specifications influence waveform fidelity, classification performance, and data resource requirements.

The project aims to inform the development of more accessible, affordable, and resource-efficient medical devices through reproducible computational experimentation.

## Motivation

Growing up in Saipan, Northern Mariana Islands, I witnessed how geographical isolation and limited healthcare resources can affect access to reliable medical care.

CardioLens explores how engineering decisions behind medical devices can influence their resource requirements while preserving useful physiological information.

Rather than developing another standalone diagnostic AI application, this project investigates the relationship between medical device design, digital signal processing, and machine learning.

## Research Objectives

- Investigate the effects of reduced ECG lead configurations.
- Evaluate the relationship between sampling frequency, ADC resolution, and classification performance.
- Quantify waveform distortion and data transmission requirements.
- Identify trade-offs between acquisition specifications and classification performance through multi-objective optimization.
- Develop an interactive research platform for exploring ECG acquisition configurations.

## Research Methodology

### Acquisition Design Space

The planned experimental framework evaluates 27 acquisition configurations.

| Parameter | Experimental Values |
| --- | --- |
| ECG lead count | 1, 3, 12 |
| Sampling frequency | 100, 250, 500 Hz |
| ADC resolution | 8, 12, 16 bits |
| Common ADC limits | −10 to +10 mV (20 mV span) |

CL-006 enumerates the [27 planned designs](docs/tasks/CL-006-acquisition-design.json) and selects leads from a verified source. Run this example from the repository root after [local setup](#local-setup). It uses invented voltages.

```bash
PYTHONPATH=src .venv/bin/python -B - <<'PY'
import numpy as np
from cardiolens.benchmark_adc import BenchmarkWaveform, load_benchmark_configurations
from cardiolens.leads import select_leads
from cardiolens.resampling import resample_waveform
from cardiolens.waveforms import Waveform

designs = load_benchmark_configurations()
target = next(c for c in designs if c.config_id == "L03-F250-B12")
source = Waveform(np.zeros((5000, 12), dtype=np.float64))
selected = select_leads(source, target.leads)
print(len(designs), target.config_id, selected.lead_names)
print(selected.signal_mv.shape, selected.sampling_hz)
sampled = resample_waveform(selected, target.sampling_hz)
print(sampled.signal_mv.shape, sampled.sampling_hz)
output = BenchmarkWaveform(sampled, target)
print(output.input_range_mv, output.codes.dtype, output.signal_mv.shape)
PY
```

Selection copies I, II and V2 at **500 Hz** into a read-only `(5000, 3)` array. [CL-007](src/cardiolens/resampling.py) returns a separate read-only `(2500, 3)` array at **250 Hz**. Both contain ten seconds of float64 mV. The [benchmark ADC](src/cardiolens/benchmark_adc.py) then returns unsigned logical codes and immutable float64 midpoint voltages in mV. The 12-bit example stores codes in uint16.

Always start from the original 500 Hz selection. The 100 and 250 Hz paths apply [centered anti-alias filters](docs/research_record.md#cl-007-resampling). At 500 Hz the result is a byte-identical copy. Preserve the original [CL-005 waveform](src/cardiolens/waveforms.py) separately from the planned simulated reference `L12-F500-B16`.

These experiments use previously digitized ECG recordings to approximate acquisition-related effects rather than simulate or validate an entire physical ECG device.

### Synthetic ADC comparison

[CL-008A](src/cardiolens/quantization.py) maps resampled mV to unsigned codes and immutable float64 midpoint voltages. The [candidate policy](configs/quantizer.json) compares ±5, ±10 and ±20 mV. The historical MVP and v1 comparison policy retain the provisional status used for the audit. Its 27 clipping populations and 81 comparisons support [D-075](docs/decisions.md#d-075-common-benchmark-range). The [v2 benchmark policy](configs/quantizer-v2.json) applies the approved ±10 mV limits to all 27 designs. Use the benchmark entry point above. It authenticates all three configuration files and accepts no range overrides.

Run these synthetic checks from the repository root. They use invented inputs and print aggregate JSON. The last command measures local throughput.

```bash
.venv/bin/python -B scripts/audit_clipping.py --preflight
.venv/bin/python -B scripts/audit_clipping.py --synthetic
.venv/bin/python -B scripts/audit_clipping.py --throughput
```

**Replay with the revised tests.** Follow the [R1 replay procedure](docs/project_log.md#r1-replay-on-a-checkout) to authenticate the [Phase A archive](docs/tasks/CL-008-quantization.json), the [R1 inventory](docs/tasks/CL-008A-R1-test-hardening.json) and the current files before replaying the three-record result. The standalone `--verify-only` mode requires the original seven file hashes. R1 changed three test files, so that historical command will reject this checkout. Keep both archives intact. For the independent mathematical checks and both workload digests, use [V4](docs/project_log.md#v4-independent-numerical-verification).

There is no dataset input or benchmark mode in this CLI. The [training-only review rubric](docs/research_record.md#cl-008-clipping-review-rubric) governs the separate audit. Artificial overrange pulses stress the implementation and cannot establish an appropriate ECG range.

### Training audit software

The lead published the synthetic checkpoint at [9011233](docs/project_log.md#cl-008ar1-publication). The separate [training CLI](scripts/audit_training_clipping.py) is implemented. The lead subsequently executed production and independent replay at `19d6e97`. The following tests use invented arrays and temporary WFDB pairs. Run them from the repository root without any local dataset.

```bash
PYTHONPATH=tests .venv/bin/python -B -m unittest test_training_audit test_clipping_verification test_audit_training_clipping
```

The [independent synthetic review](docs/project_log.md#cl-008b-independent-evidence-review) satisfied all 13 software criteria. The lead [accepted the software](docs/project_log.md#cl-008b-software-acceptance) and published a separate checkpoint before experimentation. The [training evidence](docs/tasks/CL-008-training-audit.json) covers 17,084 recordings from folds 1–8. The [research record](docs/research_record.md#training-audit-and-range-decision) explains residual clipping and the range trade-off. The original reports require their original clean revision for replay. Do not rerun the audit to verify B5. Use the [synthetic verification commands](docs/project_log.md#cl-008-b5-verification).

### Machine Learning

CardioLens uses a multi-label classification framework covering five diagnostic superclasses.

| Class | Description |
| --- | --- |
| NORM | Normal ECG |
| MI | Myocardial infarction |
| STTC | ST/T changes |
| CD | Conduction disturbance |
| HYP | Hypertrophy |

The planned modeling approaches include:

- Random Forest classification
- Unweighted and class-weighted baselines
- Training-prevalence reference
- Lightweight 1D convolutional neural network, if feasible

Training, validation, and testing will follow patient-separated dataset partitions to minimize data leakage.

### Engineering Optimization

CardioLens evaluates acquisition configurations using classification performance and estimated raw waveform data rate as its primary optimization objectives.

The theoretical raw waveform data rate is calculated as:

```
Data Rate = Lead Count × Sampling Frequency × ADC Resolution
```

For example:

| Configuration | Raw Data Rate |
| --- | ---: |
| 12 leads, 500 Hz, 16 bits | 96 kbps |
| 3 leads, 250 Hz, 12 bits | 9 kbps |

The second configuration represents a theoretical 90.625% reduction in raw waveform payload.

This calculation does not establish equivalent diagnostic performance, actual energy savings, or manufacturing cost reductions.

Pareto frontier analysis will be used to identify non-dominated configurations that balance classification performance and data requirements.

## Planned System Architecture

```mermaid
flowchart TD
    A[PTB-XL ECG Dataset] --> B[Data Preprocessing]
    B --> C[Virtual ECG Acquisition]
    C --> D[Feature Extraction]
    D --> E[Machine Learning]
    E --> F[Performance Evaluation]
    C --> G[Waveform and Data Rate Analysis]
    F --> H[Pareto Optimization]
    G --> H
    H --> I[Interactive Research Platform]
```

## Dataset

CardioLens uses PTB-XL version 1.0.3. The table summarizes publisher specifications. Local acquisition checks confirmed the recording count.

| Dataset characteristic | Description |
| --- | --- |
| ECG recordings | 21,799 |
| Patients | 18,869 |
| Recording duration | 10 seconds |
| Source sampling frequency | 500 Hz |
| ECG leads | 12 |

The verified partitions preserve the publisher’s fold assignments.

- Training: Folds 1–8
- Validation: Fold 9
- Testing: Fold 10

Source: [PTB-XL — PhysioNet](https://physionet.org/content/ptb-xl/1.0.3/)

The dataset is distributed under CC BY 4.0 and is not bundled with this repository.

Follow the [local acquisition and verification guide](data/README.md) for storage checks, attribution, recovery and evidence review. The complete release includes both resolutions. CardioLens uses only the original 500 Hz source for research.

After acquisition, follow the [local diagnostic label audit](data/README.md#cl-004-diagnostic-label-audit). It produces five binary targets per eligible recording in the class order above. The [approved label policy](docs/research_protocol.md#diagnostic-label-policy) restricts descriptive label statistics to training folds 1–8. See the [training-only NORM overlap investigation](docs/research_record.md#cl-004-training-annotation-review) for the limits of these targets. Keep all recording-level outputs local.

The [local partition and waveform audit](data/README.md#cl-005-patient-partitions-and-waveforms) checks the original folds and streams the eligible 500 Hz records. The [CL-005 evidence review](docs/project_log.md#cl-005-evidence-review) found zero shared patient IDs across partitions and confirmed the structural waveform checks for all 21,388 eligible recordings. The lead accepted CL-005 on 2026-12-27.

## Technology Stack

| Category | Technologies |
| --- | --- |
| Programming | Python |
| Scientific computing | NumPy, SciPy, Pandas |
| Biomedical signal processing | WFDB, SciPy |
| Machine learning | Scikit-learn |
| Deep learning (optional) | PyTorch |
| Data visualization | Plotly |
| Interactive platform | Streamlit |
| Testing | unittest, pytest |
| Computing environments | Local machine, Google Colab |
| Version control | Git, GitHub |

## Repository Structure

```text
cardio-lens/
├── artifacts/       # Generated models and computational artifacts
├── configs/         # Experiment configurations
├── data/            # Local dataset storage
├── docs/            # Research and engineering documentation
├── notebooks/       # Computational experiment notebooks
├── results/         # Experimental results and evaluation records
├── scripts/         # Environment and experiment utilities
├── src/
│   └── cardiolens/  # Core research software
├── tests/           # Automated software verification
├── .gitignore
├── requirements.txt
├── requirements-local-macos-arm64.txt
├── requirements-colab.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11 or 3.12
- Git

### Local Setup

From a macOS or Linux shell, clone the repository and select an installed Python version explicitly. The example uses Python 3.11. For Python 3.12, use `python3.12 -m venv .venv` instead. If the versioned command is unavailable, use the full path to your chosen interpreter.

```bash
git clone https://github.com/Janiciete/cardio-lens.git
cd cardio-lens

python3.11 -m venv .venv
.venv/bin/python --version
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

These commands use the project interpreter directly, so shell activation is optional. In VS Code, select `.venv/bin/python` as the workspace interpreter.

Use [requirements.txt](requirements.txt) for general installation. The [local dependency snapshot](requirements-local-macos-arm64.txt) records the versions tested on macOS 15.6.1 (Apple Silicon, arm64) with Python 3.11.15. Avoid using it as a universal lockfile because other platforms may need different versions. See the [local verification record](docs/project_log.md#cl-001-local-verification) for results and limitations.

### Environment Verification

```bash
.venv/bin/python -m pip check
.venv/bin/python scripts/check_environment.py
```

### Unit Testing

```bash
.venv/bin/python -m unittest discover -s tests -v
```

### Google Colab

CL-002 checks the [published CL-001 source](https://github.com/Janiciete/cardio-lens/commit/03ca886cbeefa0534188b574e877b7cb787e59b3) in an isolated environment inside Colab. The notebook runs the project commands in that environment. Its interactive kernel keeps Colab's own packages. No dataset, Drive mount or accelerator is required.

1. Open [Google Colab](https://colab.research.google.com/), select **File → Upload notebook** and choose [notebooks/00_environment_setup.ipynb](notebooks/00_environment_setup.ipynb) from your local copy.
2. Under **Runtime → Change runtime type**, select Python 3 and CPU. Note the runtime version and connect to the hosted runtime.
3. Run the inspection cell first. Continue only on Python 3.11 or 3.12. Otherwise, stop and report the version and [available runtime options](https://research.google.com/colaboratory/runtime-version-faq.html) for review before changing the runtime.
4. Run the verification cell once. Each attempt uses a fresh checkout and virtual environment under `/content/`. To support runtimes missing `ensurepip`, the notebook creates the environment with `--without-pip` and uses [host pip's `--python` option](https://pip.pypa.io/en/stable/topics/python-option/) to install pip 26.3.1 there. Look for `Verified isolated pip` before the project installation. The new environment installs `requirements.txt`, checks dependencies, imports eight packages and runs the four configuration tests.
5. Save the ZIP matching the current run ID before disconnecting. If the download is blocked, locate the printed path in the **Files** pane. A successful run includes `cl-002-colab-verification.json` and `requirements-colab.txt` with the pip pin. Check that their run IDs match. Failed runs retain command stdout and stderr in the JSON. Review them for private details before sharing.

For a retry after an `ensurepip` error, upload the revised local notebook and confirm it says **Bootstrap without ensurepip**. Run both cells in order on a hosted CPU runtime. If the host pip lacks `--python`, stop and share the current report for review. Leave the host environment unchanged.

The [accepted Colab run](docs/project_log.md#accepted-hosted-run) used runtime 2026.07, Python 3.12.16 and CPU. The [verification report](docs/tasks/CL-002-colab-verification.json) records all 18 commands. The [Colab snapshot](requirements-colab.txt) captures the 63 installed versions in that isolated environment. Continue using `requirements.txt` for general installation.

## Research Documentation

CardioLens maintains a structured record of research methodology, engineering decisions, experimental observations, and limitations.

- [Research Protocol](docs/research_protocol.md)
- [Research Record](docs/research_record.md)
- [Engineering Decision Register](docs/decisions.md)
- [Development Roadmap](docs/roadmap.md)
- [Project Log](docs/project_log.md)

## Development Progress

- [x] Research scope and methodology
- [x] Preliminary literature review
- [x] Repository initialization
- [x] Local environment and configuration smoke tests
- [x] Colab environment verification
- [x] M0 foundation verification
- [x] PTB-XL acquisition and file integrity checks
- [x] Diagnostic label generation and audit review
- [x] Patient separation and waveform evidence review
- [x] CL-005 acceptance
- [x] Formal M1 verification
- [x] Implement CL-006 configuration enumeration and lead selection
- [x] CL-006 independent verification and evidence review
- [x] CL-006 formal feature acceptance
- [x] CL-007 implementation and synthetic checks
- [x] CL-007 independent verification and evidence review
- [x] CL-007 formal feature acceptance
- [x] CL-008A implementation and initial synthetic checks
- [x] CL-008A independent verification and evidence review
- [x] CL-008A-R1 independent verification and evidence review
- [x] CL-008A-R1 formal acceptance and approval of the combined synthetic checkpoint
- [x] [CL-008A/R1 publication confirmed](docs/project_log.md#cl-008ar1-publication)
- [x] CL-008B software implemented and tested on synthetic inputs
- [x] CL-008B project-lead synthetic verification and review
- [x] CL-008B formal software acceptance
- [x] CL-008B software publication confirmed
- [x] CL-008B training-only audit and independent replay
- [x] Common fixed ±10 mV range approved
- [x] [Independent B5 software verification and evidence review](docs/project_log.md#cl-008-independent-b5-review)
- [x] [Formal CL-008 acceptance by the project lead](docs/project_log.md#cl-008-formal-acceptance)
- [x] [CL-008 publication confirmed](docs/project_log.md#cl-008-publication)
- [x] [CL-009A theoretical payload accepted locally](docs/project_log.md#cl-009a-stage-acceptance)
- [x] [CL-009B single-record voltage fidelity accepted locally](docs/project_log.md#cl-009b-stage-acceptance)
- [x] [CL-009C pooled fidelity and recording RMSE distributions checked on invented signals](docs/project_log.md#cl-009c-synthetic-integration)
- [x] [CL-009C project-lead verification and local acceptance](docs/project_log.md#cl-009c-stage-acceptance)
- [x] [CL-009D local synthetic regression and mutation checks](docs/project_log.md#cl-009d-local-verification)
- [x] [Independent CL-009D verification and evidence review](docs/project_log.md#cl-009d-independent-review)
- [x] [Formal CL-009 acceptance across A–D](docs/project_log.md#cl-009-formal-acceptance) for theoretical payload and [synthetic waveform fidelity verification](docs/tasks/CL-009-metrics.json)
- [ ] ECG acquisition simulation
- [ ] Machine learning pipeline
- [ ] Experimental benchmarking
- [ ] Pareto optimization
- [ ] Interactive research dashboard
- [ ] UI/UX design and refinement
- [ ] Final verification and research documentation

**[M1 Data](docs/project_log.md#m1-data-verification) passed on 2026-12-27**, following [M0 Foundation](docs/project_log.md#m0-foundation-verification). The project lead accepted all 26 criteria. Verification covered 127 automated tests and 87,203 publisher checksums. The eligible cohort contains 21,388 ECGs from 18,617 patients with no shared patient IDs across partitions.

The [aggregate evidence](docs/tasks/M1-data-verification.json) links the verified inputs, labels and waveform checks. The [research record](docs/research_record.md#m1-data-review) explains what these checks establish. The range audit used simulated acquisition on training data. Predictive experiments and clinical validation remain outside this evidence.

**M2 Acquisition is open.** The lead published [CL-006](docs/project_log.md#cl-006-publication) and [CL-007](docs/project_log.md#cl-007-publication). After [Phase A](docs/project_log.md#cl-008a-evidence-review), both [R1 executions](docs/project_log.md#r1-independent-evidence-review) passed 120 targeted tests and 230 regression tests and detected all 38 selected mutations. On 2026-12-29 the lead [accepted R1 and approved the combined CL-008A/R1 checkpoint for publication](docs/project_log.md#cl-008a-r1-formal-acceptance). The lead [accepted CL-008B software](docs/project_log.md#cl-008b-software-acceptance) on 2026-12-30. The [range decision](docs/decisions.md#d-075-common-benchmark-range) is approved. The lead [accepted CL-008](docs/project_log.md#cl-008-formal-acceptance) on 2026-12-30 with 28/28 criteria satisfied. [CL-009](docs/project_log.md#cl-009-formal-acceptance) passed all 13 criteria on 2026-12-31. Empirical waveform fidelity measurements and integrated M2 verification require separate authorization.

## Limitations

CardioLens is a computational engineering research prototype intended for educational and research purposes.

It is not a clinically validated medical device or diagnostic system. Retrospective ECG simulations cannot independently establish clinical safety, physical hardware performance, manufacturing costs, or patient outcomes.

## Author

**Jedric Jizaiah Aniciete**

Cornell University | College of Engineering

Research interests: Biomedical Engineering, Electrical and Computer
Engineering, AI/ML in Healthcare, and Accessible Medical Technologies.

[GitHub](https://github.com/Janiciete)

AI-assisted research and development tools contributed to scaffolding,
implementation support, and documentation. Engineering decisions,
code review, and verification are directed by the project author.

## License

A software license has not yet been selected. Dataset licensing is separate.
