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

The acquisition simulation will incorporate lead selection, anti-alias filtering, resampling, fixed-range quantization, and waveform fidelity analysis.

These experiments use previously digitized ECG recordings to approximate acquisition-related effects rather than simulate or validate an entire physical ECG device.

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

CardioLens will use the PTB-XL Electrocardiography Dataset, version 1.0.3.

| Dataset characteristic | Description |
| --- | --- |
| ECG recordings | 21,799 |
| Patients | 18,869 |
| Recording duration | 10 seconds |
| Source sampling frequency | 500 Hz |
| ECG leads | 12 |

The proposed dataset partition follows the recommended PTB-XL folds:

- Training: Folds 1–8
- Validation: Fold 9
- Testing: Fold 10

Source: [PTB-XL — PhysioNet](https://physionet.org/content/ptb-xl/1.0.3/)

The dataset is distributed under CC BY 4.0 and is not bundled with this repository.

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

An environment setup notebook is available in the `notebooks/` directory. Remote computing will be used for computationally intensive experiments when necessary.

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
- [ ] Colab environment verification
- [ ] Dataset acquisition and preprocessing
- [ ] ECG acquisition simulation
- [ ] Machine learning pipeline
- [ ] Experimental benchmarking
- [ ] Pareto optimization
- [ ] Interactive research dashboard
- [ ] UI/UX design and refinement
- [ ] Final verification and research documentation

**Current status:** The public starter passed all eight dependency imports and four configuration smoke tests locally. Colab verification, ECG data checks, model training, scientific experiments and deployment remain pending.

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
