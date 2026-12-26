# Development log

## Status

Phase 1 — Research MVP. Current milestone: repository initialization and environment setup.

- [x] Product vision and constraints established.
- [x] Research scope approved: multi-label five-superclass classification, research reproducibility, local + Colab.
- [x] Focused literature review and protocol approved.
- [x] Initial repository scaffold prepared with AI assistance.
- [x] All 15 curriculum lessons approved.
- [x] Feature-driven development workflow and research records prepared.
- [x] Initial commits and public [GitHub starter](https://github.com/Janiciete/cardio-lens) published.
- [x] CL-001 local environment and starter checks passed.
- [ ] Project lead accepts CL-001.
- [ ] Colab environment tested.
- [ ] Dataset acquisition and preprocessing.
- [ ] Acquisition simulation.
- [ ] Baseline training and benchmarking.
- [ ] Design-space exploration and optimization.
- [ ] Functional Streamlit application.
- [ ] UI/UX refinement.
- [ ] Verification, documentation and demonstration.

## Working-hour budget

48 active working hours originally targeted. The project lead reported 6 active hours spent at the final curriculum checkpoint; **42 hours remain as a flexible target**, prioritizing research quality. Per-stage actuals have not been provided; the allocation below is the original plan, not a new breakdown of the remaining hours.

| Stage | Allocated hours | Actual hours |
| --- | ---: | --- |
| Research and protocol | 4 | TBD |
| Dataset pipeline | 5 | TBD |
| Acquisition engine | 7 | TBD |
| Machine learning | 7 | TBD |
| Experiments and optimization | 7 | TBD |
| Functional web app | 4 | TBD |
| UI/UX refinement | 3 | TBD |
| Testing, documentation, demo | 6 | TBD |
| Contingency | 5 | TBD |
| Total | 48 | 6 (reported; no stage breakdown) |

## Session entries

| Date | Work performed | Active hours | Evidence / commit |
| --- | --- | ---: | --- |
| Through final curriculum checkpoint | Discovery, protocol, curriculum and preparation | 6 total (lead-reported) | Approved scope, curriculum, research record |
| 2026-12-26 | Revised starter scaffold and workflow | Not reported | Shared instructions, decision register, roadmap |
| 2026-12-26 | CL-001 local setup and verification with Codex assistance | Not reported | [Local results](#cl-001-local-verification) on base commit `c580bb7` |

## Next task

Await lead acceptance of CL-001. CL-002 will require separate approval to verify Colab against a published commit. The software license remains open (D-024). Dataset work begins after the M0 foundation gate.

## Starter v2 verification (2026-12-26, preparation environment)
- `python -m unittest discover -s tests -v`: 4 passed, 0 failures. Tests cover configured fold sets, factorial grid/lead sets, reference raw rate, and ADC bounds. They do not test actual patients, signals, RF performance, or application behavior.
- A separate standard-library sanity check confirmed the class-weight choices and deferred synthetic data in the JSON.
- At preparation time, local VS Code, the scientific dependencies and Colab were unverified. No model, data or application tests ran.

## CL-001 local verification

On 2026-12-26 the lead confirmed that the GitHub repository and starter files were public. Local inspection found a clean working tree on `main`, three commits and matching local `HEAD` and cached `origin/main` at `c580bb7`. Publication status comes from the lead's independent verification.

The approved setup used Python 3.11.15 on macOS 15.6.1 (arm64). The default `python3` was 3.14.6, so the project used the installed 3.11 interpreter explicitly. The following setup commands use `python3.11` as shorthand for its full local path.

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

The first pip upgrade could not reach the package index from the sandbox. The network-enabled retry upgraded pip from 24.0 to 26.3.1. Installation succeeded inside `.venv`. The environment excludes system site packages. Local assistant files and the virtual environment remain ignored by Git.

| Verification command | Observed result |
|---|---|
| `.venv/bin/python --version` | Python 3.11.15 |
| `.venv/bin/python -c 'import sys; print(sys.prefix != sys.base_prefix)'` | `True` (virtual environment active for this command) |
| `.venv/bin/python -m pip --version` | pip 26.3.1 under `.venv` |
| `.venv/bin/python -m pip check` | No broken requirements found |
| `.venv/bin/python scripts/check_environment.py` | 8 imports passed, 0 failures |
| `.venv/bin/python -m unittest discover -s tests -v` | 4 passed, 0 failures, 0 errors |
| `.venv/bin/python -m pip freeze > requirements-local-macos-arm64.txt` | 62 exact version pins |
| `.venv/bin/python -m pip freeze \| diff -u requirements-local-macos-arm64.txt -` | No differences |
| `.venv/bin/python -m pip install --dry-run --no-index -r requirements-local-macos-arm64.txt` | All pins satisfied in the existing environment |

Direct dependencies imported successfully with NumPy 2.4.6, pandas 3.1.2, SciPy 1.17.1, scikit-learn 1.9.1, WFDB 4.3.1, Plotly 6.9.0, Streamlit 1.69.0 and pytest 9.2.0. The [macOS arm64 snapshot](../requirements-local-macos-arm64.txt) includes transitive dependencies. Its scope is this tested environment. A clean reinstall from the snapshot and compatibility with other platforms remain unverified.

The tests checked fold coverage and disjointness in the configuration, lead counts and grid size, the 96,000 bit/s reference payload and ADC bound ordering. They used no ECG data. VS Code interpreter selection, Python 3.12, Colab, milestone verification and scientific validation remain pending.
