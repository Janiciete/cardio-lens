# CardioLens

An open research prototype for exploring how ECG acquisition parameters affect multi-label classification performance and waveform data requirements.

## Status

**Research protocol and learning curriculum approved; first implementation milestone is local environment setup.** No models have been trained, no experiments have been run, and no device or clinical validation has been performed.

## Motivation

CardioLens investigates engineering design trade-offs that may inform future development of resource-efficient medical devices, particularly for resource-constrained communities. It is an engineering research prototype, not a diagnostic tool.

## Getting started

Use Python 3.11 or 3.12, Git, and VS Code. Open this repository folder in VS Code. Read [AGENTS.md](AGENTS.md) before using a coding assistant. See the [development workflow](docs/development_workflow.md) and [roadmap](docs/roadmap.md); start with CL-001. The project lead reviews and performs all Git writes.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/check_environment.py
python -m unittest discover -s tests -v
```

For Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1` (or select that interpreter in VS Code). If needed, use `py -3.12 -m venv .venv` instead of the first command.

The requirements file is a starting set of dependency ranges; after successful installation, record the exact environment with:

```bash
python -m pip freeze > requirements-local.txt
```

The optional CNN and PyTorch dependencies will be added only after the baseline works. Use the setup notebook in Google Colab after publishing, and record the Colab environment separately.

## Repository map

| Path | Purpose |
| --- | --- |
| `src/cardiolens/` | Future reusable Python research modules |
| `configs/mvp.json` | Proposed parameter values and experiment settings |
| `scripts/` | Setup checks and future command-line workflows |
| `tests/` | Automated verification |
| `notebooks/` | Colab environment setup and future experiment notebooks |
| `AGENTS.md`, `CLAUDE.md` | Shared assistant instructions and Claude entry point |
| `docs/decisions.md`, `docs/research_record.md` | Research/engineering decision register and chronological record |
| `docs/development_workflow.md`, `docs/roadmap.md`, `docs/tasks/` | Feature approval process, planned tasks, acceptance and verification |
| `docs/project_log.md`, `docs/ai_assistance.md` | Progress, reported hours, actual checks and substantial assistance disclosure |
| `data/` | Local ECG data; excluded from Git |
| `artifacts/` | Local trained models and caches; excluded from Git for now |
| `results/` | Compact, attributable experimental results to be committed once produced |

## Dataset

The planned dataset is PTB-XL v1.0.3 ([PhysioNet](https://physionet.org/content/ptb-xl/1.0.3/), DOI 10.13026/kfzx-aw45), licensed CC BY 4.0. Follow its attribution requirements. The dataset is not bundled in this repository. Download and preprocessing scripts will be added in the next milestone.

## Intended MVP

- Reproducible patient-separated ECG data preprocessing
- Configurable reduced-lead, resampling, and quantization simulation
- Random Forest classification baseline, with a lightweight 1D CNN if feasible
- Validated design-space comparison and Pareto analysis
- Functional Streamlit research dashboard, followed by visual design refinement

The required baseline compares unweighted and class-weighted Random Forest models; synthetic training data is deferred. See [the research protocol](docs/research_protocol.md) for planned evaluation and limitations. The planned acquisition simulation uses previously digitized waveforms and does not simulate or validate a complete physical analog device.

## Authorship and assistance

Project lead: Jedric Aniciete. This initial repository scaffold and documentation were prepared with AI assistance. The [contribution log](docs/ai_assistance.md) records development and verification contributions; update it as work progresses.

## Public repository and licensing

Public release is planned from the first commit, but a software license has not yet been selected. The project lead must decide before publication; the PTB-XL dataset license is separate. Keep private AI transcripts outside the repository or in ignored `.ai-local/`.
