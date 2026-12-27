# Development log

## Status

Phase 1 — Research MVP. [M0 Foundation passed](#m0-foundation-verification) on 2026-12-26. CL-003 awaits scope approval.

- [x] Product vision and constraints established.
- [x] Research scope approved: multi-label five-superclass classification, research reproducibility, local + Colab.
- [x] Focused literature review and protocol approved.
- [x] Initial repository scaffold prepared with AI assistance.
- [x] All 15 curriculum lessons approved.
- [x] Feature-driven development workflow and research records prepared.
- [x] Initial commits and public [GitHub starter](https://github.com/Janiciete/cardio-lens) published.
- [x] CL-001 local environment and starter checks passed.
- [x] Project lead accepted and published CL-001.
- [x] CL-002 hosted execution and evidence review passed. Project lead accepted CL-002.
- [x] M0 foundation verification passed.
- [ ] Dataset acquisition and preprocessing.
- [ ] Acquisition simulation.
- [ ] Baseline training and benchmarking.
- [ ] Design-space exploration and optimization.
- [ ] Functional Streamlit application.
- [ ] UI/UX refinement.
- [ ] Verification, documentation and demonstration.

## Working-hour budget

The original target was 48 active hours. The lead reported 6 hours through the curriculum checkpoint, leaving a flexible estimate of 42 hours at that time. Additional CL-001 hours were unreported. Current hours spent and remaining are unknown. The table preserves the original allocation.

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
| 2026-12-26 | Lead accepted CL-001 and confirmed publication | Not reported | [Implementation commit](https://github.com/Janiciete/cardio-lens/commit/03ca886cbeefa0534188b574e877b7cb787e59b3) |
| 2026-12-26 | CL-002 notebook preparation and local checks with Codex assistance | Not reported | [Local notebook checks](#local-notebook-checks) |
| 2026-12-26 | Lead ran the revised notebook in Colab and accepted CL-002 after evidence review | Not reported | [Hosted run cl-002-dxyzo07y](#accepted-hosted-run) |
| 2026-12-26 | Lead authorized formal M0 verification. Codex ran the local suite and reviewed the archived Colab evidence. | Not reported | [M0 passed](#m0-foundation-verification) |
| 2026-12-26 | Lead approved M0 publication. Codex executed the Git operations under one-time authorization. | Not reported | [Release commit](https://github.com/Janiciete/cardio-lens/commit/b0ddcffed428eb3429e2b3ed2790801f96860fc5) and annotated tag `v0.1.0-m0` |
| 2026-12-26 | Lead confirmed sole Git write ownership and approved learning and service review practices. Codex updated the workflow. | Not reported | [D-027 and D-028](decisions.md) |

## Next task

CL-003 covers PTB-XL acquisition and provenance. Work has not started and requires the lead's approval of the scope. The software license remains open (D-024).

## Starter v2 verification (2026-12-26, preparation environment)
- `python -m unittest discover -s tests -v`: 4 passed, 0 failures. Tests cover configured fold sets, factorial grid/lead sets, reference raw rate, and ADC bounds. They do not test actual patients, signals, RF performance, or application behavior.
- A separate standard-library sanity check confirmed the class-weight choices and deferred synthetic data in the JSON.
- At preparation time, local VS Code, the scientific dependencies and Colab were unverified. No model, data or application tests ran.

## CL-001 local verification

The lead accepted CL-001 and published the implementation at `03ca886cbeefa0534188b574e877b7cb787e59b3`. The observations below describe the original local run on `c580bb7`.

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

The tests checked fold coverage and disjointness in the configuration, lead counts and grid size, the 96,000 bit/s reference payload and ADC bound ordering. They used no ECG data. CL-001 did not check VS Code interpreter selection or Colab.

## CL-002 Colab verification

**Accepted 2026-12-26.** The lead ran the revised notebook against the published source at `03ca886cbeefa0534188b574e877b7cb787e59b3`. This commit identifies the checkout under test. The notebook was uploaded separately.

### Local notebook checks

| Check | Observed locally |
|---|---|
| `nbformat.validate` and Python `compile` | Valid notebook and both code cells compiled. Unique cell IDs, cleared outputs, expected URL and full revision confirmed. |
| `.venv/bin/python -I -B -m pip check` | No broken requirements |
| `.venv/bin/python -I -B scripts/check_environment.py` | All eight imports passed |
| `.venv/bin/python -I -B -m unittest discover -s tests -v` | Four passed, zero errors or failures |
| Temporary local simulation with mocked commands and downloads | 19 attempts in a shared namespace produced distinct run IDs and the expected status in every case. Only the two simulated successful runs included snapshots. |

The simulations covered wrong source or revision, changed or missing files, environment and installation failures, dependency conflicts, missing imports, zero, skipped or failed tests, invalid or inconsistent pins, interruption, unsupported Python and GPU selection. They used local output fixtures.

### First hosted attempt and bootstrap correction

The lead reported Python 3.12.16 on a Colab CPU runtime and a checkout matching the expected commit. Virtual environment creation failed before project dependency installation. A separate diagnostic succeeded with `venv --without-pip` and returned `No module named ensurepip` when invoking `ensurepip`. No hosted dependency or test pass was established.

The revised verification cell checks the host pip for `--python` support, creates a fresh environment with `--without-pip` and uses the host to install only `pip==26.3.1` into that environment. It checks system package exclusion, Python prefix, pip location and version before installing the original requirements. The report records both pip versions. The snapshot uses `pip freeze --all` to include the verified pip pin. On unsuccessful runs, completed commands retain stdout and stderr in the JSON for diagnosis.

Local validation on Python 3.11.15 used a cached wheel and a temporary directory. The notebook's `python -I -m venv --without-pip` and `python -I -m pip --python <venv>/bin/python install --no-deps pip==26.3.1` commands succeeded offline. The target started without pip and loaded the pinned version from its own site-packages. Host pip was unchanged. In a temporary harness, all 26 scenarios matched expected outcomes, including a failed bootstrap with both streams captured, unsupported host pip, incorrect module path, system package access, wrong version and missing pip pin. The harness simulated Colab, checkout and project installation.

### Accepted hosted run

The lead and Codex reviewed run `cl-002-dxyzo07y`. The [verification report](tasks/CL-002-colab-verification.json) and [Colab snapshot](../requirements-colab.txt) share the run ID. Both were archived unchanged. The report records the full command arguments, working directories and exit codes.

| Acceptance check | Evidence |
|---|---|
| Runtime | Colab 2026.07, Linux x86_64, CPU, Python 3.12.16 in the kernel and virtual environment |
| Source | Expected and actual full commit IDs matched. The checkout and origin checks passed. |
| Isolation | Host pip 26.2.2 installed pip 26.3.1 into the run-specific virtual environment. Project installation used that environment and `requirements.txt`. |
| Commands | All 18 commands matched the notebook sequence and exited with code 0. `pip check` found no broken requirements. |
| Imports | All eight required packages imported. Every version matches its snapshot pin and satisfies the approved range. |
| Smoke tests | All four names match `tests/test_config.py`. Fold sets, lead counts and grid size, ADC bound ordering and the 96,000 bit/s reference passed. |
| Snapshot | 63 unique exact pins, matching the report count. The JSON lists versions for eight direct dependencies and pip. The snapshot supplies the remaining 54 versions. |

## M0 Foundation verification

**Passed 2026-12-26.** The lead accepted CL-001 and CL-002 and authorized this gate (D-021). All foundation criteria passed against source revision `03ca886cbeefa0534188b574e877b7cb787e59b3` with the CL-002 notebook and evidence in the working tree. No blocking issues remain.

### Local execution and evidence review

The local run used the project `.venv` on macOS 15.6.1 arm64 with Python 3.11.15 and pip 26.3.1. The interpreter prefix pointed to the project environment and system site packages were excluded.

| Command | Result |
|---|---|
| `.venv/bin/python -m unittest discover -s tests -v` | Complete suite passed, 4 tests, 0 failures, errors or skips |
| `.venv/bin/python -m pytest -q -p no:cacheprovider` | Same four tests passed under a second runner |
| `.venv/bin/python -m pip check` | No broken requirements |
| `.venv/bin/python scripts/check_environment.py` | All eight imports passed |
| `.venv/bin/python -m pip freeze \| diff -u requirements-local-macos-arm64.txt -` | Exact match to all 62 local pins |
| `.venv/bin/python -m pip install --dry-run --no-index -r requirements.txt -r requirements-local-macos-arm64.txt` | All requirements already satisfied, no installation |
| `git diff --check` and `git diff --cached --exit-code` | No whitespace errors or staged changes |

For Colab, the gate used [accepted run cl-002-dxyzo07y](#accepted-hosted-run) on Python 3.12.16. No new hosted run was needed. Both archived files matched the supplied originals byte for byte. Review confirmed all 18 command arguments, working directories and exit codes, the pinned checkout, import versions, four test names and the snapshot run ID. All eight direct dependencies satisfy the approved ranges on both platforms.

### Environment comparison

Both features are accepted. The local and hosted runs used identical verification inputs. `git diff --exit-code c580bb7 03ca886 -- requirements.txt configs/mvp.json scripts/check_environment.py tests src` showed no differences. Both environments passed dependency, import and configuration checks.

Of the 62 packages common to both snapshots, 57 versions matched. Colab also lists pip because it used `freeze --all`. Both environments used pip 26.3.1. The five differences below meet the CL-002 criteria. The smoke tests do not establish numerical equivalence across platforms.

| Package | Local macOS arm64 | Colab Linux x86_64 |
|---|---|---|
| NumPy | 2.4.6 | 2.5.5 |
| SciPy | 1.17.1 | 1.18.1 |
| scikit-learn | 1.9.1 | 1.10.0 |
| contourpy | 1.3.3 | 1.4.0 |
| rpds-py | 2026.9.1 | 2026.12.2 |

### Integrity, scope and limitations

The command `shasum -a 256 requirements-local-macos-arm64.txt requirements-colab.txt docs/tasks/CL-002-colab-verification.json notebooks/00_environment_setup.ipynb` recorded the following file fingerprints at review time.

| File | SHA-256 |
|---|---|
| [Local snapshot](../requirements-local-macos-arm64.txt) | `0ecd005daeb2005b9896c40c283640f2b4cdf70723641ecd369802a9de5b1139` |
| [Colab snapshot](../requirements-colab.txt) | `832ba2636b9bccb8e7e9ea1db3dc569aff254f3cd0539b89169b29a7ac898fb1` |
| [Hosted report](tasks/CL-002-colab-verification.json) | `bfadbe18deb98ce1587e5d6609420ed3bfba339551f22199e5372d78773637c5` |
| [Reviewed notebook](../notebooks/00_environment_setup.ipynb) | `21e472b4faf6203c6ebcb1b8fa4061cea76f4160699648a544ae948e0bda12ac` |

- The eight pending files comprise five documentation files, the notebook and two Colab artifacts. The notebook passed schema and syntax checks and had no saved outputs. Relative documentation links resolved. The review found no unintended changes, private assistant files, credentials, raw ECG files or model artifacts among the files intended for Git.
- Configuration review against protocol v1.1 confirmed the dataset version, fold assignments, class order, lead sets, sampling rates, bit depths, reference, objectives and model baselines. The ±10 mV range remains provisional pending training-only clipping assessment.
- M0 establishes environment compatibility for these checks. Neither snapshot was used for a clean rebuild at this gate. No ECG data were accessed. Patient separation, waveform fidelity, numerical agreement, model performance and experimental reproducibility remain untested. The open software license decision does not block M0.
