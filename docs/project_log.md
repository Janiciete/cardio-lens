# Development log

## Status

Phase 1 — Research MVP. [M0 Foundation passed](#m0-foundation-verification) on 2026-12-26. The lead accepted [CL-003 dataset acquisition and provenance](#cl-003-evidence-review) on 2026-12-26 and both [CL-004 diagnostic label mapping and audit](#cl-004-evidence-review) and [CL-005 patient-disjoint partitions and waveform ingestion](#cl-005-evidence-review) on 2026-12-27. The lead formally accepted [M1 Data](#m1-data-verification) on 2026-12-27.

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
- [x] CL-003 accepted after PTB-XL acquisition, integrity checks and evidence review.
- [x] CL-004 accepted after diagnostic label verification and training annotation review.
- [x] CL-005 accepted after patient separation and waveform evidence review.
- [x] Formal M1 verification and acceptance.
- [x] CL-006 implementation and targeted software checks.
- [x] CL-006 independent execution and evidence review.
- [x] CL-006 formal feature acceptance.
- [x] CL-007 implementation and initial synthetic checks.
- [x] CL-007 independent verification and evidence review.
- [x] CL-007 formal feature acceptance.
- [x] CL-007 publication confirmed.
- [x] CL-008A implementation and initial synthetic verification.
- [x] CL-008A lead verification and evidence review.
- [x] CL-008A-R1 synthetic hardening and targeted mutation checks.
- [x] CL-008A-R1 independent execution and review.
- [x] CL-008A-R1 formal acceptance.
- [x] Combined CL-008A/R1 publication confirmed by the lead.
- [x] CL-008B software and initial synthetic checks.
- [x] CL-008B lead verification and evidence review.
- [x] CL-008B formal software acceptance.
- [x] CL-008B checkpoint publication confirmed by the lead.
- [x] Separately authorized training-only audit and replay.
- [x] Common range decision and [formal CL-008 acceptance](#cl-008-formal-acceptance).
- [x] [Final CL-008 publication independently confirmed](#cl-008-publication).
- [x] [CL-009A payload independent verification and review](#cl-009a-independent-review).
- [x] [CL-009A stage accepted locally](#cl-009a-stage-acceptance).
- [x] [CL-009B independent execution and evidence review](#cl-009b-independent-review).
- [x] [CL-009B formally accepted locally](#cl-009b-stage-acceptance).
- [x] [CL-009C local integration on invented signals](#cl-009c-synthetic-integration).
- [x] [CL-009C independent verification and review](#cl-009c-independent-review).
- [x] [CL-009C formal stage acceptance](#cl-009c-stage-acceptance).
- [x] [CL-009D local synthetic verification](#cl-009d-local-verification).
- [x] [Independent D execution and final evidence review](#cl-009d-independent-review).
- [x] [Formal CL-009 acceptance](#cl-009-formal-acceptance) and [combined publication](#cl-009-publication).
- [x] [M2 acquisition verification and acceptance](#m2-acquisition-verification).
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
| 2026-12-26 | Lead approved CL-003. Codex implemented local acquisition tooling and ran offline fixture checks. | Not reported | [Feature checks](#cl-003-acquisition-tooling) |
| 2026-12-26 | Lead acquired PTB-XL and ran independent verification after the ZIP redirect fix. Codex reviewed the local artifacts. | Not reported | [CL-003 evidence](#cl-003-evidence-review) |
| 2026-12-26 | Lead formally accepted CL-003 and approved separate learning assessments after publication. | Not reported | [AC-17](#cl-003-evidence-review) and [D-031](decisions.md) |
| 2026-12-27 | Lead confirmed CL-003 publication and approved CL-004. Codex recorded the six policies and implemented the label audit and fixtures. | Not reported | [CL-004 checks](#cl-004-diagnostic-label-audit) |
| 2026-12-27 | Lead executed CL-004 preflight, generation, verification and privacy checks. Codex independently checked evidence and training annotations. | Not reported | [CL-004 review](#cl-004-evidence-review) |
| 2026-12-27 | Lead formally accepted CL-004, including the 353 training flags, aggregate archive and documented limitations. All eligibility decisions stand. | Not reported | [AC-20 passed](#cl-004-evidence-review) |
| 2026-12-27 | Lead confirmed CL-004 publication and approved CL-005. Codex implemented indexing, waveform ingestion and fixture checks. | Not reported | [CL-005 checks](#cl-005-partitions-and-waveforms) |
| 2026-12-27 | Lead completed both full CL-005 runs and independent artifact checks. Codex reconciled the index, assignments and reports. | Not reported | [CL-005 review](#cl-005-evidence-review) |
| 2026-12-27 | Lead formally accepted CL-005 after reviewing both scans, the independent checks and the documented scientific limitations. | Not reported | [AC-24 passed](#cl-005-evidence-review) |
| 2026-12-27 | Lead published CL-005 and ran the nine approved M1 verification phases. Codex reconciled the reports and reviewed the safeguards. | Not reported | [M1 execution](#m1-data-verification) |
| 2026-12-27 | Lead formally accepted M1, satisfying M1-26. | Not reported | [D-046](decisions.md#m1-data-acceptance) and [aggregate evidence](tasks/M1-data-verification.json) |
| 2026-12-28 | Lead confirmed M1 publication and approved CL-006. Codex implemented the design grid and selector and ran synthetic and regression checks. | Not reported | [CL-006 checks](#cl-006-lead-selection-and-configuration-enumeration) |
| 2026-12-28 | Lead completed V1–V6. Codex reconciled the two executions, fingerprints and design inventory. | Not reported | [CL-006 technical review](#cl-006-evidence-review) |
| 2026-12-28 | Lead formally accepted CL-006 and its scientific limitations. | Not reported | [AC-22 and final archive](#cl-006-formal-acceptance) |
| 2026-12-28 | Lead reported independent GitHub verification of CL-006. Codex reconciled the local commit with the reviewed files. | Not reported | [CL-006 publication](#cl-006-publication) |
| 2026-12-28 | Lead approved CL-007. Codex implemented resampling and ran synthetic and regression checks. | Not reported | [CL-007 checks](#cl-007-anti-aliased-resampling) |
| 2026-12-28 | Lead completed V1–V6. Codex compared the reported results with the original execution, code, tests and protected files. | Not reported | [CL-007 evidence review](#cl-007-evidence-review) |
| 2026-12-28 | Lead formally accepted CL-007 based on both executions and the documented scientific limitations. | Not reported | [AC-24 and final archive](#cl-007-formal-acceptance) |
| 2026-12-29 | Lead reported independent verification of the CL-007 publication. Codex checked the local revision and fingerprints. | Not reported | [Publication](#cl-007-publication) |
| 2026-12-29 | Lead approved CL-008A, including three comparison ranges. Codex implemented and measured the synthetic path. | Not reported | [Synthetic checks](#cl-008a-synthetic-verification) |
| 2026-12-29 | Lead completed V1–V6. Codex reconciled both executions and reviewed AC-01 through AC-19. | Not reported | [Phase A review](#cl-008a-evidence-review) |
| 2026-12-29 | The lead authorized test hardening. Codex revised three test modules and repeated the mutation campaign. | Not reported | [R1 evidence](#cl-008a-r1-synthetic-test-hardening) |
| 2026-12-29 | The lead completed R1 V1–V6. Codex reviewed the results and documented replay with the revised inventory. | Not reported | [R1 review](#r1-independent-evidence-review) |
| 2026-12-29 | The lead formally accepted R1 and approved the combined synthetic checkpoint for publication. | Not reported | [R1 acceptance](#cl-008a-r1-formal-acceptance) |
| 2026-12-29 | Lead confirmed combined publication. Codex implemented and tested CL-008B with invented inputs. | Not reported | [Synthetic verification](#cl-008b-synthetic-verification) |
| 2026-12-30 | Lead completed CL-008B V1–V6. Codex reconciled the independent results and reviewed the mutation evidence. | Not reported | [Software review](#cl-008b-independent-evidence-review) |
| 2026-12-30 | The lead accepted the software and approved separate publication before experimentation. | Not reported | [CL-008B software acceptance](#cl-008b-software-acceptance) |

## Current status

The lead published [CL-004](#cl-004-evidence-review) at [46e6273](https://github.com/Janiciete/cardio-lens/commit/46e62736588d9395c71b50790c6438fd674e0a67) and [CL-005](#cl-005-evidence-review) at [78e1e9d](https://github.com/Janiciete/cardio-lens/commit/78e1e9d4051e63ec5a5c11c23ebb734ffc0ac515). All 26 M1 criteria passed. The lead confirmed publication of the [M1 acceptance record](https://github.com/Janiciete/cardio-lens/commit/d27bd909e4cd4a25275b92f2d954fa2f84b90650) with annotated tag `v0.2.0-m1`. M2 is open. The lead [accepted CL-006](#cl-006-formal-acceptance) and confirmed [publication](#cl-006-publication) on 2026-12-28. The lead also [accepted CL-007](#cl-007-formal-acceptance) that day. The lead confirmed [CL-007 publication](#cl-007-publication) on 2026-12-29. [CL-008A synthetic verification](#cl-008a-evidence-review) passed. [R1 independent verification](#r1-independent-evidence-review) passed. The lead [accepted R1](#cl-008a-r1-formal-acceptance) and approved combined publication. The lead confirmed [publication](#cl-008ar1-publication). The [CL-008B synthetic review](#cl-008b-independent-evidence-review) satisfied 13/13 software criteria. The lead [accepted the software](#cl-008b-software-acceptance). Publication confirmation is pending. The software license remains open (D-024).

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

## CL-003 acquisition tooling

**2026-12-26 · Initial implementation · D-029 and D-030.** The lead approved the scope and reserved real execution, review and Git writes. Codex prepared the [script](../scripts/acquire_ptbxl.py), [fixtures](../tests/test_acquire_ptbxl.py) and [runbook](../data/README.md) using the standard library. The implementation was uncommitted on base `710f77d99815823081709deffca2cacd36f5e8ce` during these checks. The base revision does not contain this script.

| Local check on macOS arm64, Python 3.11.15 | Observation |
|---|---|
| `.venv/bin/python scripts/acquire_ptbxl.py --help` | All three modes and the local-only confirmation option displayed. |
| `.venv/bin/python -m unittest discover -s tests -p 'test_acquire_ptbxl.py' -v` | Initial 23-test run had seven errors from temporary report path formatting and the ZIP link fixture. Both corrected. Expanded suite passed 27 tests, zero failures, errors or skips. |
| `shasum -a 256 scripts/acquire_ptbxl.py` | Local script SHA-256 `ceffd277d8a52298666266a617d79afdee3c0b6137bafb6ae4273b7cfa924c46`. Record the actual run fingerprint separately. |
| `git diff --check`, `git status --short`, `git ls-files -- data` and representative `git check-ignore -v` paths | No tracked whitespace issues. Only the data README tracked under data. Representative archive, temporary, waveform, metadata and manifest paths ignored. |

The tests simulate network responses and filesystem capacity in temporary directories. They check interrupted transfers, extraction safety, inventory coverage, per-file integrity, metadata paths, provenance and fresh offline verification. A generated 87,203-entry index matches the published index size. This arithmetic does not confirm the contents of the publisher's index.

The repository is under Desktop. Directory checks cannot establish whether synchronization is disabled. The lead must confirm local-only storage before acquisition. No actual dataset, checksum list or archive was downloaded. At that stage, lead execution and evidence review were pending. Active time unreported.

### CL-003 first acquisition attempt and ZIP redirect fix

**2026-12-26 · Failed run `608a71e71fa040a581b16bfa76f4326d` · Resolved on retry.** The lead ran `.venv/bin/python scripts/acquire_ptbxl.py --acquire --confirm-local-only`. Preflight passed on Python 3.11.15 with 20.34 GiB free. The checksum index passed parsing before ZIP transfer failed with “Unexpected redirect or content encoding.” No successful manifest was produced. Inspection found empty download and staging directories, no ZIP, partial bytes or ETag, and no extracted files. No cleanup or resume was attempted.

Codex checked the bounded [release HTML](https://physionet.org/content/ptb-xl/1.0.3/) and inspected each endpoint separately with `curl --head --max-redirs 0` requesting identity encoding. The previous static ZIP URL returned HTTP 301 to the [current release link](https://physionet.org/content/ptb-xl/get-zip/1.0.3/). That link returned HTTP 302 to `https://physionet-open.s3.amazonaws.com/ptb-xl/ptb-xl-1.0.3.zip`. The object returned HTTP 200, binary/octet-stream, 1,839,504,686 bytes, an ETag and byte-range support. No Content-Encoding was present. The checksum URL returned 200 directly (text/plain, 8,284,204 bytes). The original client followed redirects automatically and rejected the different final URL. Earlier fixtures mocked the entire fetch function, leaving this behavior untested.

The updated client starts at the published link and checks the status, source and exact destination before allowing that single hop. The checksum request remains direct. HTTPS validation, identity encoding, resume validators, storage limits and per-file SHA-256 checks remain in force.

| Check | Result |
|---|---|
| `.venv/bin/python -m unittest discover -s tests -p 'test_acquire_ptbxl.py' -v` | 35 passed including eight offline HTTP regressions. Zero failures, errors or skips. |
| Patched handler with HTTPS HEAD and `fetch(ZIP_URL, {"Range": "bytes=0-29"})` | Both HEAD checks returned 200. ZIP range returned 206 and `Content-Range: bytes 0-29/1839504686`. Closed after headers without reading or saving the ZIP body. |
| `.venv/bin/python scripts/acquire_ptbxl.py --preflight` | Offline check passed with 20.34 GiB free. Desktop sync confirmation still applies. |
| `shasum -a 256 scripts/acquire_ptbxl.py` | Updated SHA-256 `e90ade12c1912f3c2905af0cca6a03c2af76081b2a196f8bd91eda24d8f83b2d`. Untracked script on dirty base `710f77d99815823081709deffca2cacd36f5e8ce`. |

The fix was ready for the lead to retry acquisition and run verification. Active time unreported.

### CL-003 evidence review

**2026-12-26 Pacific time · 2026-12-27 UTC · Accepted by the project lead.** The lead ran the [documented procedure](../data/README.md) with the corrected script and reported a separate ChatGPT review. Codex checked both original local reports and the dataset read-only. The [sanitized evidence](tasks/CL-003-ptb-xl-provenance.json) includes aggregate counts, source and implementation identifiers, timestamps and fingerprints. Its SHA-256 is `46193efd3f4d95a8be74f87746331a4d88c4deb1b42627659ad74eb0da9646f4`. Original reports remain local. Active working time was unreported.

| Lead command | Run ID | Result |
|---|---|---|
| `.venv/bin/python scripts/acquire_ptbxl.py --acquire --confirm-local-only` | `35e43591ab1e42f399bcbd9d5af75022` | Passed in 158.76 s elapsed |
| `.venv/bin/python scripts/acquire_ptbxl.py --verify-only` | `a0d9daefa073497e962eff51ab2ba9ad` | Passed in 16.47 s elapsed |

Both runs used Python 3.11.15 on macOS arm64. The script fingerprint matched the redirect fix above. The working tree was dirty and the script untracked. The recorded base commit alone cannot reproduce the script.

| Criterion | Evidence and disposition |
|---|---|
| AC-01 Source | Passed. Both runs identify PhysioNet PTB-XL 1.0.3, DOI `10.13026/kfzx-aw45`, and matching source URLs. |
| AC-02 Acquisition | Passed. The lead completed the documented acquisition and offline rerun. A second full download was unnecessary. |
| AC-03 Storage | Passed. 20.34 GiB free initially and 15.45 GiB after acquisition. Estimated peak allocation 4.89 GiB within 6 GiB. The 10 GiB reserve and insufficient-space checks passed. |
| AC-04 Structure | Passed. Both waveform directories, seven supporting files and the checksum index matched the ZIP inventory. |
| AC-05 Metadata | Passed. 21,799 distinct recording IDs, all with matching paths for both resolutions. |
| AC-06 Originals | Passed. 21,799 header/data pairs in the 500 Hz tree. |
| AC-07 Copies | Passed. 21,799 header/data pairs in the 100 Hz tree. |
| AC-08 Integrity | Passed. All 87,203 publisher-listed files rehashed with zero mismatches. The ZIP's embedded index matched the separately retrieved index. |
| AC-09 Completeness | Passed. 87,204 source files including the index, zero missing, duplicate or unexpected files. |
| AC-10 Preservation | Passed. The local source bytes matched publisher hashes. The standalone index matched the embedded copy byte for byte. |
| AC-11 Provenance | Passed. The verification report references the acquisition ID and exact manifest SHA-256. Script, ZIP and index hashes matched on disk. |
| AC-12 Attribution | Passed. The [runbook](../data/README.md#attribution) cites the dataset, paper and PhysioNet. The preserved license states CC BY 4.0. |
| AC-13 Git privacy | Passed. Only the data README is tracked under data. The ZIP, raw files, original manifests and private journal remain ignored. |
| AC-14 Failure handling | Passed. All 35 fixtures passed again, including interrupted transfers, unsafe redirects, invalid archives, corruption and stale success. The initial real failure stopped before writing ZIP bytes. |
| AC-15 Repeat verification | Passed. A distinct later run independently rehashed the source tree offline against the retained index. |
| AC-16 Scope | Passed. No changes to the protocol, configuration or training code. No diagnostic, partition or waveform analysis. |
| AC-17 Lead acceptance | Passed. The lead explicitly accepted CL-003 on 2026-12-26 after reviewing the technical evidence. All 17 feature criteria are satisfied. Acceptance was provisional until [M1 verification](#m1-data-verification). |

Review commands included `shasum -a 256 scripts/acquire_ptbxl.py data/manifests/*.json data/raw/ptb-xl/1.0.3/SHA256SUMS.txt`, `.venv/bin/python -m unittest discover -s tests -p 'test_acquire_ptbxl.py' -v`, `git ls-files -- data`, `git check-ignore -v` on representative paths and `git diff --check`. A separate read-only `.venv/bin/python -I -B -` audit used the standard library to compare manifest fields, hash the ZIP and extracted files, compare ZIP names and the embedded index, and reconcile recording references with the inventory. It created no additional run or raw artifacts.

The decision applies to acquisition, file integrity and provenance. The [learning assessment](development_workflow.md#learning-assessment-after-publication) is pending and separate from acceptance. Additional active working time remains unreported.

The ZIP occupied approximately 1.72 GiB of allocated space at acquisition. The lead may reclaim it after review while preserving the complete raw tree, checksum index and both original manifests. No files were removed during review. At that point, the label, patient-separation and waveform checks and the M1 gate were still pending.

## CL-004 diagnostic label audit

**2026-12-27 · Implementation and synthetic checks.** The lead approved [D-032 through D-037](decisions.md#cl-004-diagnostic-labels) and all 20 feature criteria. Codex recorded the [protocol revision](research_protocol.md#diagnostic-label-policy) before any real audit and implemented [mapping](../src/cardiolens/labels.py), [aggregation](../src/cardiolens/label_audit.py), the [local interface](../scripts/audit_labels.py) and two fixture suites. The working tree is based on `1c197155e0cec442b5a611ff63f33961813f9831`. That commit contains CL-003. Both reports identify the uncommitted implementation by its file fingerprints.

| Feature-level check | Result |
|---|---|
| `.venv/bin/python -B scripts/audit_labels.py --help` | All three modes displayed on Python 3.11.15. |
| `.venv/bin/python -B -m unittest discover -s tests -p 'test_label*.py' -v` | Initial 35-test run reported six fixture errors from an incomplete simulated runtime. The tests now exercise the actual provenance function with read-only Git responses simulated. Expanded suite passed 39 tests with no failures, errors or skips. |
| `git diff --check`, `git diff --cached --exit-code`, `git ls-files -- data` and `git check-ignore -v` on planned outputs | No tracked whitespace errors or staged changes. Only the data README tracked. Derived CSVs, manifests and checksums ignored. |

The [mapping fixtures](../tests/test_labels.py) and [audit fixtures](../tests/test_label_audit.py) cover policy boundaries, protected-fold isolation, deterministic targets, a 21,799-row artificial input, quarantine, tampering, interruption and privacy. The artificial input tests scale and arithmetic only. All three modes ran against synthetic metadata in temporary directories.

### CL-004 evidence review

**2026-12-27 · Technical review passed · Accepted by the project lead.** The lead reported successful preflight, generation, verification, manual fingerprint checks and Git privacy checks. The lead also reported separate ChatGPT review. Codex reviewed both original reports and compared them with the local files. The [sanitized archive](tasks/CL-004-label-audit.json) retains their common evidence once, both manifest digests and a [training-only source review](research_record.md#cl-004-training-annotation-review). Archive SHA-256 `5fd9d97d57d38356bdb11029e2201d486ec763bda9b412a19c627321f5d85519`. Active time unreported.

| Lead command | Evidence |
|---|---|
| `.venv/bin/python -B scripts/audit_labels.py --preflight` | Passed per lead. This mode writes no manifest. |
| `.venv/bin/python -B scripts/audit_labels.py --run` | Generated, run `385fae5d7e2c4a6f87bb7c65f7526972`. |
| `.venv/bin/python -B scripts/audit_labels.py --verify-only` | Verified, run `9646f842d11841d797378430f4658646`. The linked generation ID and manifest SHA-256 matched. |

Both runs used Python 3.11.15, Darwin arm64, and a dirty checkout of `1c197155e0cec442b5a611ff63f33961813f9831`. The script and two module SHA-256 values identify the actual CL-004 implementation. Verification repeated the generation algorithm in a separate process. The subsequent read-only review used a separate implementation for the training comparison.

**2026-12-27 · Overwrite protection follow-up.** The lead reported another passing preflight and a refused generation attempt (`392fc5974d014731b29abf98fe12601e`) because outputs already existed. The [CLI](../scripts/audit_labels.py) checks for prior outputs before computing labels or writing any report. No manifest is expected for this refusal. The run ID comes from the lead's terminal observation. The original generation manifest, both CSVs and all three implementation files still match their recorded fingerprints.

An additional local verification report (`420198f1da2349608e76d85779dd14c4`, SHA-256 `a2205dfd7a66fb4a79349259fd89d9ffaef938243139a2d3fca8f048a959c777`) also records a verified result. Only the verification ID and timestamps differ from the original verification report. Both point to the same generation. The archive retains the original successful pair. This follow-up required no new generation or change to eligibility.

| Criterion | Disposition and evidence |
|---|---|
| AC-01 Metadata identity | Passed. Both CSV hashes match the publisher index anchored by CL-003. |
| AC-02 Recording identity | Passed. 21,799 distinct source identifiers equal the disjoint union of the eligible and excluded identifier sets. |
| AC-03 Parsing | Passed. Bounded dictionary syntax checks reject executable expressions, duplicate keys and invalid values in fixtures. No real quarantines. |
| AC-04 Diagnostic eligibility | Passed. The independent lookup used the publisher's diagnostic flag and class field. All eligible training vectors agreed. |
| AC-05 Binary order | Passed. All generated targets have five binary fields in NORM, MI, STTC, CD, HYP order and at least one positive. |
| AC-06 Multi-label targets | Passed. Multiple distinct classes survive. Six NORM/CD recordings had two CD codes and one CD bit each. |
| AC-07 Explicit NORM | Passed. Only the NORM code maps to that class in the catalog. All flagged training recordings contained it explicitly. Rhythm-only fixtures yielded no NORM. |
| AC-08 Likelihood | Passed. Valid training diagnostics included 169 unknown (zero), 6,014 intermediate and 18,390 at 100. The counts reflect statements before deduplication. |
| AC-09 Audit categories | Passed. Zero unknown codes or invalid diagnostic mappings. The training audit identified 24,260 non-diagnostic statements. |
| AC-10 NORM overlaps | Passed. The original codes reproduced exactly the same 353 training flags. No clinical adjudication or label edits. |
| AC-11 Reconciliation | Passed. 21,388 eligible + 411 excluded + 0 quarantined = 21,799. All 411 lacked an eligible diagnostic superclass. |
| AC-12 Descriptive statistics | Passed. Independently computed counts, prevalence fractions and all 25 matrix entries agreed for 17,084 eligible training recordings. |
| AC-13 Protected folds | Passed. Global checks were structural or eligibility checks. The source investigation filtered to folds 1–8 before annotation parsing. The training-isolation fixture passed. |
| AC-14 Determinism | Passed. Source, implementation and output fingerprints matched on separate executions. Generation and verification evidence agreed exactly. |
| AC-15 Verification integrity | Passed. Both original manifest hashes were independently calculated. Modification, stale evidence and interruption tests passed. |
| AC-16 Privacy | Passed. Only the data README is tracked under data. Derived CSVs, checksum, manifests and private journal remain ignored. |
| AC-17 Evidence | Passed. The archive reconciles with both local reports and the training-only review. No individual identifiers, source rows or individual vectors are included. |
| AC-18 Scope | Passed. Source metadata fingerprints unchanged. No waveform, partition validation, acquisition simulation or model work. |
| AC-19 Tests and discrepancies | Passed. All 39 feature fixtures passed again. No unresolved technical discrepancy. Annotation uncertainty is documented in the research record. |
| AC-20 Lead acceptance | Passed. On 2026-12-27 the lead formally accepted the technical verification, investigation of all 353 training flags, sanitized archive and scientific limitations. D-032 through D-037 and all eligibility decisions stand. Feature acceptance was provisional until [M1 verification](#m1-data-verification). |

Review checks included `shasum -a 256 scripts/audit_labels.py src/cardiolens/{labels,label_audit}.py data/manifests/cl-004-*.json data/processed/ptb-xl/1.0.3/*.csv`, a read-only `.venv/bin/python -I -B -` comparison, `.venv/bin/python -B -m unittest discover -s tests -p 'test_label*.py' -q`, `git ls-files -- data`, `git check-ignore -v` on private outputs and `git diff --check`. The complete suite and formal scientific checks were deferred to the M1 gate. CL-005 had not begun at the time of this CL-004 review.

## CL-005 partitions and waveforms

**2026-12-27 · Software checks only.** The lead approved 24 criteria and [D-038 through D-045](decisions.md#cl-005-partitions-and-original-waveforms). Codex recorded the decisions before execution and implemented the [indexer](../src/cardiolens/dataset.py), [reader](../src/cardiolens/waveforms.py) and [offline CLI](../scripts/verify_dataset.py) against the CL-004 checkout. The base revision predates this implementation. No dependencies or scientific rules changed. Additional active time unreported.

| Feature-level command | Observed result on Python 3.11.15 |
|---|---|
| `.venv/bin/python -B scripts/verify_dataset.py --help` | All three modes listed. |
| `.venv/bin/python -B -m unittest discover -s tests -p 'test_dataset.py' -q` | 19 passed. One initial exclusion fixture reused a flagged ID, triggering the duplicate guard first. The corrected fixture isolates the identity mismatch. |
| `.venv/bin/python -B -m unittest discover -s tests -p 'test_waveforms.py' -q` | 13 passed. Synthetic WFDB files exercise the installed decoder, explicit calibration, units, missing-value handling, dimensions, order, access and integrity safeguards. |
| `.venv/bin/python -B -m unittest discover -s tests -p 'test_verify_dataset.py' -q` | 17 passed. Temporary release, simulated Git and disk responses, provenance chain, sequential scans, independent verification, privacy, tampering, stale evidence and interruption. |

Final total 49 passed. No real-data CLI mode ran during implementation. The [execution guide](../data/README.md#cl-005-patient-partitions-and-waveforms) distinguishes one-time generation from repeat verification. The [research record](research_record.md#cl-005-structural-verification-plan) describes the scope and limits.

### CL-005 evidence review

**2026-12-27 · Accepted by the project lead. All 24 criteria passed.** The lead executed the two [documented commands](../data/README.md#cl-005-patient-partitions-and-waveforms), independently checked the fingerprints and compared the reports. Codex reviewed the original files, the [aggregate archive](tasks/CL-005-dataset-verification.json) and the [structural results](research_record.md#cl-005-structural-results). Active time unreported.

| Lead command | Result and run ID |
|---|---|
| `.venv/bin/python -B scripts/verify_dataset.py --run` | Generated `c464256d162b4d259e4fcd5731b368d9` |
| `.venv/bin/python -B scripts/verify_dataset.py --verify-only` | Verified `8849ff92190e41c2bccccef3ee529de6` |

The lead initially entered the generation ID when selecting a verification report. Selecting the verification ID resolved the lookup. Both original reports remain valid. No pipeline failure or change to the cohort occurred.

Both runs recorded Python 3.11.15, WFDB 4.3.1 and NumPy 2.4.6 on Darwin arm64, using uncommitted code based on `46e62736588d9395c71b50790c6438fd674e0a67`. Three implementation hashes identify the executed code. Archive SHA-256 `4c27947be69051870ae55bb6353b4f750716399ae294c69661f6d488d78c0ede`.

| Criterion | Disposition and evidence |
|---|---|
| AC-01 Provenance | Passed. CL-003 and CL-004 archives, original manifests, input hashes, implementation files and release checksum inventory matched. |
| AC-02 Source IDs | Passed. 21,799 distinct positive ECG IDs. |
| AC-03 Join | Passed. Every one of 21,388 eligible IDs joined once to the original metadata. |
| AC-04 Exclusions | Passed. Exactly the 411 accepted exclusions form the complement. No quarantines or new exclusions. |
| AC-05 Targets | Passed. Every binary vector matched CL-004 in NORM, MI, STTC, CD, HYP order. |
| AC-06 Patient identifiers | Passed. Exact decimal checks confirmed positive integral identifiers and agreed with every saved patient assignment. |
| AC-07 Fold mapping | Passed. All original fold assignments preserved. Folds 1–8 train, 9 validation and 10 test. |
| AC-08 Totals | Passed. 17,084 + 2,146 + 2,158 = 21,388 eligible recordings. |
| AC-09 Fold ownership | Passed. Each of the 18,869 original patient IDs appeared in exactly one publisher fold. |
| AC-10 Patient intersections | Passed. All three pairwise intersections were empty in both cohorts. |
| AC-11 Independent assignment | Passed. The CLI cross-check and a separate review of metadata, configuration and saved assignments agreed across all ten folds. |
| AC-12 References | Passed. 21,388 distinct canonical high-resolution references matched the source and checksum inventory. Both scans enforced local path and header checks. |
| AC-13 Pair integrity | Passed. Each scan checked 42,776 publisher hashes across all eligible header and data pairs. |
| AC-14 Decoding | Passed. Each scan validated 21,388 arrays of shape (5000, 12). |
| AC-15 Timing | Passed. 500 Hz and 10 seconds for every eligible waveform. |
| AC-16 Leads | Passed. All 12 leads in configured order after the three permitted spelling aliases. No channel reordering. |
| AC-17 Calibration | Passed. Explicit per-channel calibration checked before decoding and matched against WFDB metadata. Physical output in float64 mV. |
| AC-18 Values | Passed. All decoded values finite in both scans. The reviewed code applies no further conversion, filtering or repair. |
| AC-19 Resources | Passed. Sequential decoding. Four local outputs used 1.15 MiB allocated against 50 MiB. Free space checks cleared the 10 GiB reserve. |
| AC-20 Repeatability | Passed. Both evidence sections and implementation fingerprints matched. The stored generation digest, verification linkage and independent index digest agreed. |
| AC-21 Failure handling | Passed. Fixtures exercised stale reports, workflow interruption, overwrite refusal, invalid sources and unsafe references. |
| AC-22 Privacy | Passed. Only the data README tracked under data. Index, reports, labels, private journal and environment ignored. Public evidence contains aggregate structural results only. |
| AC-23 Review | Passed. 49 feature tests passed. No unresolved technical discrepancy. Measurements, limitations and the corrected report lookup are documented. |
| AC-24 Lead acceptance | Passed. The lead formally accepted CL-005 on 2026-12-27, including the technical verification and scientific limitations. Acceptance was provisional until [M1 verification](#m1-data-verification). |

Codex used a separate read-only `.venv/bin/python -I -B -` comparison with standard-library CSV, decimal, set and SHA-256 checks. It did not import the pipeline, rebuild the index or decode any waveform. Waveform coverage comes from the two linked executions and inspection of the matching code. The lead subsequently authorized the full regression suite and formal M1 session.

## M1 Data verification

**Accepted 2026-12-27 Pacific · 26/26 criteria satisfied.** The project lead ran phases A–I against `78e1e9d4051e63ec5a5c11c23ebb734ffc0ac515` on `main`. After reviewing the 25 technical criteria, 12 scientific safeguards and [research limitations](research_record.md#m1-data-review), the lead formally accepted M1. This satisfies M1-26 under [D-046](decisions.md#m1-data-acceptance). The verified revision identifies the CL-005 baseline. Publishing the acceptance record and verifying its annotated tag are separate lead actions.

The [sanitized archive](tasks/M1-data-verification.json) records all 26 dispositions, run IDs and SHA-256 links. Its SHA-256 is `3bc93e8e48f808764492d170d99982b8be29909d544ac1b75d2bee9c3059d3c4`. The original CL-003, CL-004 and CL-005 archives remain unchanged.

### M1 execution and evidence

| Phase | Check | Result |
|---|---|---|
| A | Revision, Git status, local storage | Clean baseline matching local `origin/main`. Lead confirmed local-only storage. 14.123 GiB free. |
| B | Environment checker, pip consistency and local pins | Python 3.11.15 on macOS arm64. Eight imports passed, no broken requirements and 62/62 matching versions. |
| C | `.venv/bin/python -B -m unittest discover -s tests -v` | 127/127 passed in 3.911 s. Four configuration, 35 acquisition, 39 label and 49 dataset tests. No failures, errors, skips, expected failures or unexpected successes. |
| D | `.venv/bin/python -B scripts/acquire_ptbxl.py --verify-only` | `159436d0bd234450875b5b3fb4a93097` in 26.300 s. 87,203 publisher checksums matched. The checksum list accounts for the additional release file. The retained ZIP matched its original local digest. |
| E | `.venv/bin/python -B scripts/audit_labels.py --verify-only` | `094cd665842243ea96f0c80e61ed29a0` in 1.093 s. Both CSVs matched. 21,388 eligible plus 411 excluded reconciled to 21,799. Zero quarantines or unknown statements. |
| F | `.venv/bin/python -B scripts/verify_dataset.py --verify-only` | `aa846567202d47f891cf6bf17ed52515` in 100.553 s. All six patient intersections empty. 21,388 waveforms and 42,776 file hashes checked. |
| G | Cross-feature comparison | All seven implementation hashes, the three original and three accepted verification manifests, source inputs, configuration, derived files and designated fresh reports reconciled. |
| H | Tracked inventory, ignored paths and content screening | 37 tracked files reviewed. All seven private paths ignored and untracked. No remaining findings after M1-H7-01. |
| I | Final preservation, resource and research checks | All four final fingerprints matched. Clean working tree and index, whitespace checks passed, all 12 safeguards satisfied. |

Both E and F passed `--preflight` before verification. The lead supplied execution results and conduct confirmations. Codex checked the test inventory, installed versions, code, report linkage and file fingerprints independently, without repeating the scans. The [research record](research_record.md#m1-data-review) distinguishes local evidence from personal confirmations.

### M1 review observations

- **M1-H7-01 resolved.** Screening flagged one file because four intentional exclusion rules in the root `.gitignore` matched a private-document pattern. The corrected inspection verified the digest and equality with HEAD and the index, then exempted only the four exact rules at their reviewed positions from that pattern. All six credential checks still covered the file. The lead reran the check with zero findings and exit code 0. No exclusion rule changed.
- **Additional label verifications.** Runs `420198f1da2349608e76d85779dd14c4` before the session and `f40f38d7f4d740b991af85305ade280b` during it matched the original generation and scientific evidence. Their causes are unknown. Neither replaced the designated Phase E report.
- **Resources.** Phase F peaked at 154.91 MiB process RSS. Five CL-005 files occupied 1.160 MiB allocated against 50 MiB. The lead reported 15.045 GiB free at closure, with 4.996 GiB above the 10 GiB reserve and feature budget. Free space was sampled at checkpoints. The lead confirmed zero additional infrastructure expenditure. The session elapsed time was 7,545 seconds. Additional active working time was unreported.

## CL-006 Lead selection and configuration enumeration

**2026-12-28 · Implemented, targeted checks passed.** The lead approved [D-047 through D-052](decisions.md#cl-006-lead-selection-and-configuration-enumeration) and 22 feature criteria. The checkout and index were clean at `d27bd909e4cd4a25275b92f2d954fa2f84b90650`, the local target of annotated tag `v0.2.0-m1`. That revision predates the uncommitted CL-006 changes. The [aggregate inventory](tasks/CL-006-acquisition-design.json) identifies the actual code and tests by SHA-256. No installation, external service or additional expenditure was required.

Codex ran the following from the repository root using Python 3.11.15, NumPy 2.4.6 and WFDB 4.3.1 on macOS arm64.

```bash
PYTHONPATH=tests .venv/bin/python -B -m unittest -v test_acquisition test_leads test_config test_waveforms
```

The recorded run passed 46/46 tests, with zero failures, errors or skips and exit code 0. The test runner reported 0.075 s. A parent process measured 0.712 s including startup and 110 MiB peak child RSS. These machine-specific measurements cover Python, imports, fixtures and tests. The three selected arrays individually occupied 40,000, 120,000 and 480,000 bytes. Fixtures used temporary storage and no selected signals were saved.

## CL-006 evidence review

**2026-12-28 · 21/21 technical criteria passed.** The lead reported successful independent execution of V1–V6 at the same M1 baseline. Codex reviewed the code, test assertions and recorded outputs, compared the archive with the approved grid by position, and rechecked fingerprints and exclusions. No additional test run or real-data scan was needed.

| Measurement | Original Codex execution | Independent lead execution |
|---|---:|---:|
| Targeted tests passed | 46/46 | 46/46 |
| Test runner seconds | 0.075 | 0.084 |
| Failures, errors, skips | 0, 0, 0 | 0, 0, 0 |
| Test exit code | 0 | 0 |
| Peak test process RSS | 110 MiB | Unreported |

V5 matched the pre-review archive SHA-256 `235331ecb6ec5d725370441ca6a44907fc394a656795274a0480cdd18c760110`. Adding the lead results and technical decision changed the archive digest. The [reviewed archive](tasks/CL-006-acquisition-design.json) preserves both executions separately. The protected inventory SHA-256 remained `20ceb8002bf49a7bbbd0748caea0c13d9f823776447ff07d59c1d8b3abcfb403`.

| Criterion | Disposition and evidence |
|---|---|
| AC-01 Approved inputs | Passed. The loader reads the unchanged MVP JSON. Protocol and configuration fingerprints match M1. |
| AC-02 Immutable representation | Passed. Validated frozen records store ordered tuples and derive the lead count. |
| AC-03 Grid size | Passed. Both runs produced 27 designs. |
| AC-04 Uniqueness | Passed. All 27 parameter tuples and IDs are distinct. |
| AC-05 Coverage | Passed. Each of the three subsets occurs with all nine rate and depth pairs exactly once. |
| AC-06 Determinism | Passed. Repeated enumeration and equivalent key and factor orderings give the same numeric order. |
| AC-07 Invalid parameters | Passed. [Design tests](../tests/test_acquisition.py) cover duplicate keys, wrong levels, malformed types, incomplete designs and inconsistent reference settings. |
| AC-08 Single lead | Passed. II selects zero-based column 1. |
| AC-09 Three leads | Passed. I, II, V2 select columns 0, 1, 7 in order. |
| AC-10 All leads | Passed. All twelve CL-005 canonical identities remain in source order. |
| AC-11 Shape | Passed. All outputs retain 5,000 rows with 1, 3 or 12 columns, including a two-dimensional single lead. |
| AC-12 Exact samples | Passed. Selected bytes matched the expected synthetic columns across all 27 selections. |
| AC-13 Physical metadata | Passed. All results retain ten seconds at 500 Hz in float64 mV. Target rates and ADC depths remain design parameters. |
| AC-14 Ownership | Passed. Independent read-only output buffers resist writes and re-enabling writes. Original bytes remain unchanged. |
| AC-15 Invalid input | Passed. [Lead tests](../tests/test_leads.py) reject malformed arrays, non-finite values, invalid timing and unsupported or misordered channels. |
| AC-16 Reader integration | Passed. The unchanged CL-005 reader decoded an invented WFDB pair with distinct channel gains and baselines. Expected mV values matched. |
| AC-17 Reference separation | Passed. The original is outside the grid. The twelve-lead copy has separate storage. `L12-F500-B16` identifies a future simulation. |
| AC-18 Preservation | Passed. All four implementation and test fingerprints matched. All 49 protected files matched, including prior evidence, labels and index. |
| AC-19 Resources and privacy | Passed. The lead reported 15.405 GiB free and 163,840 allocated public bytes at V5. The 10 GiB reserve and 10 MiB budget held. V6 confirmed exclusions, no tracked ignored files and no staged changes. |
| AC-20 Tests | Passed. Both executions passed 14 design, 15 selection, 4 configuration and 13 reader tests. |
| AC-21 Documentation | Passed. Decisions, aggregate inventory, measurements and [scientific limitations](research_record.md#cl-006-design-and-channel-selection) recorded. |
| AC-22 Lead acceptance | Passed. On 2026-12-28 the lead formally accepted the 21 technical results and documented scientific limitations. |

## CL-006 formal acceptance

**2026-12-28 · 22/22 criteria passed.** The lead accepted configuration enumeration and lead selection. GitHub publication was pending at acceptance. The evidence covers synthetic software behavior only. The original ECG remains separate from the planned simulated reference.

The archive reviewed before acceptance had SHA-256 `db13be80a52268d90db63a6412e3f4d42a3e657ae8f8ae928e17437047551827`. The [final archive](tasks/CL-006-acquisition-design.json) records AC-22 and has SHA-256 `7d3d786a455843eafe2175cf5fa11bd66f96ac021f2e5dbb02dd1253f937bd9c`. Both executions, the four implementation and test fingerprints and the 49-file protected inventory remain unchanged.

Full regression, integrated real-data checks and formal M2 verification remain pending. Additional active time was unreported.

## CL-006 publication

**2026-12-28.** The lead reported that ChatGPT independently verified the GitHub publication at [984cf08](https://github.com/Janiciete/cardio-lens/commit/984cf08b69cb4b8e1eeec94ab2c626994521a137). Before this documentation update, Codex confirmed a clean local checkout with HEAD and the local `origin/main` at that commit. Its parent matched the annotated `v0.2.0-m1` target. The ten changed files matched the reviewed inventory and combined SHA-256 `66477b5f5ed1c0a0adf0dd27b5aa44339a6967c4d4fcf0e80bd61ca99efa7092` (SHA-256 of the sorted `shasum -a 256` output by repository-relative path).

All nine individual fingerprints matched the reviewed values for the four CL-006 modules and tests, CL-005 reader, MVP configuration, protocol, M1 archive and CL-006 archive. The unchanged [acceptance archive](tasks/CL-006-acquisition-design.json) records all 27 design IDs and 22 passing criteria. Its publication field describes the earlier acceptance date. Integrated acquisition verification remains pending for M2.

## CL-007 anti-aliased resampling

**2026-12-28 · Implementation checks passed.** The lead approved [D-053 through D-060](decisions.md#cl-007-anti-aliased-resampling) and 24 criteria. Codex checked the CL-006 baseline `984cf08b69cb4b8e1eeec94ab2c626994521a137` and preserved the two prior publication edits to this log and the roadmap. The [resampler](../src/cardiolens/resampling.py) and [tests](../tests/test_resampling.py) were uncommitted at execution. Their fingerprints and the protected inventory of 54 files are in the [aggregate evidence](tasks/CL-007-resampling.json). The initial archive SHA-256 was `1058043c039fd709c27a2581001556815440591e6c0e6de2124ff3c3650db8de`.

Codex ran `PYTHONPATH=tests .venv/bin/python -B -m unittest -v test_resampling test_acquisition test_leads test_config test_waveforms` on macOS arm64, Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1 and WFDB 4.3.1. All 74 tests passed (28 new and 46 existing), 0 failures, errors or skips, exit 0. Runner time was 0.285 s. A Python parent measured 1.712308 s including startup and 180,977,664 bytes peak child RSS. These measurements cover imports, fixtures and tests. The machine had 15.262 GiB free before work and 15.258 GiB after checks. Local resources sufficed at $0 additional cost. Temporary WFDB files contained invented inputs. No resampled arrays were persisted.

All 27 designs yielded the expected nine lead/rate combinations independently of planned bit depth. Both filters met the [approved numerical limits](research_record.md#cl-007-resampling). Maximum absolute differences from the direct reference on seeded noise were 7.77 × 10⁻¹⁶ and 1.55 × 10⁻¹⁵ mV at 100 and 250 Hz. The respective boundary and off-grid impulse differences were 3.47 × 10⁻¹⁷ and 6.59 × 10⁻¹⁷ mV. Impulses at five seconds peaked at indices 500, 1250 and 2500. The identity branch preserved signed zero. No changes to the approved designs or tolerances were needed.

The [subsequent evidence review](#cl-007-evidence-review) covers both executions. Full regression and integrated real-data checks were deferred to M2. No patient data were processed for resampling.

## CL-007 independent execution

Historical handoff for the verified macOS environment, run from the repository root. V2 runs the tests once. V3 and V4 expose numerical measurements. V5 hashes local artifacts without interpreting their contents. Its pinned digest applies only to the initial archive before the review update. V6 expects the unpublished eight-file scope. Preserve these checks as the record of the original handoff.

### V1 Baseline and storage

```bash
git --no-optional-locks status --short --branch --untracked-files=all
.venv/bin/python -I -B - <<'PY'
import sys, subprocess, shutil, numpy, scipy, wfdb
def git(*args):
    return subprocess.check_output(['git','--no-optional-locks',*args]).decode().splitlines()
base = '984cf08b69cb4b8e1eeec94ab2c626994521a137'
assert git('rev-parse','HEAD','origin/main') == [base]*2
assert git('branch','--show-current') == ['main']
assert git('cat-file','-t','v0.2.0-m1') == ['tag']
assert git('rev-parse','v0.2.0-m1^{commit}') == ['d27bd909e4cd4a25275b92f2d954fa2f84b90650']
assert not git('diff','--cached','--name-only')
free = shutil.disk_usage('.').free
assert free >= 10*2**30 + 10*2**20
print(base, sys.version.split()[0], numpy.__version__, scipy.__version__, wfdb.__version__, free/2**30)
PY
```

### V2 Targeted tests

```bash
/usr/bin/time -l env PYTHONPATH=tests .venv/bin/python -B -m unittest -v \
  test_resampling test_acquisition test_leads test_config test_waveforms
echo "V2 exit code $?"
```

### V3 Independent filter response

```bash
PYTHONPATH=tests .venv/bin/python -B - <<'PY'
import numpy as np
from test_resampling import response_measurements, reference_kernel
for rate in (100, 250):
    r = response_measurements(rate)
    a = abs(np.fft.rfft(reference_kernel(rate), 200000))
    err, stop = max(abs(a[:rate*160+1]-1)), max(a[rate*200:])
    assert len(a) == 100001 and err <= .001 and stop <= .001
    assert abs(err-r['max_passband_error']) < 1e-12
    assert abs(stop-r['max_stopband_gain']) < 1e-12
    print(rate, r)
PY
```

### V4 Tone and time-domain checks

```bash
PYTHONPATH=tests .venv/bin/python -B - <<'PY'
import numpy as np
from test_resampling import reference_measurements, tone_measurements, single
x = np.zeros(5000)
x[2500] = 1
for rate in (100, 250, 500):
    y = single(x, rate)
    assert len(y) == 10*rate and np.argmax(abs(y)) == 5*rate
    print(rate, len(y), int(np.argmax(abs(y))))
    if rate != 500:
        m = tone_measurements(rate)
        assert all(abs(v-(0 if 'alias' in k else 1)) <= .001 for k,v in m.items())
        print(m, reference_measurements(rate))
    else:
        assert x.tobytes() == y.tobytes()
PY
```

### V5 Evidence and preservation

```bash
.venv/bin/python -I -B - <<'PY'
from pathlib import Path
import hashlib, json, subprocess, shutil
def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()
a = Path('docs/tasks/CL-007-resampling.json')
assert sha(a) == '1058043c039fd709c27a2581001556815440591e6c0e6de2124ff3c3650db8de'
r = json.loads(a.read_text())
for p, h in {**r['baseline']['sha256'], **r['implementation_sha256']}.items():
    assert sha(p) == h, p
docs = {'README.md','docs/decisions.md','docs/roadmap.md','docs/research_record.md','docs/project_log.md'}
tracked = subprocess.check_output(['git','--no-optional-locks','ls-files']).decode().splitlines()
protected = {p:sha(p) for p in tracked if p not in docs}
root = Path('data/processed/ptb-xl/1.0.3')
for p in [*Path('data/manifests').glob('*.json'), *root.rglob('*.csv'), *root.rglob('*.sha256')]:
    protected[str(p)] = sha(p)
digest = hashlib.sha256(json.dumps(protected,sort_keys=True).encode()).hexdigest()
assert len(protected) == 54
assert digest == r['preservation']['before_sha256'] == r['preservation']['after_sha256']
files = docs | set(r['implementation_sha256']) | {str(a)}
size = sum(Path(p).stat().st_blocks*512 for p in files)
free = shutil.disk_usage('.').free
assert size <= 10*2**20 and free >= 10*2**30
print('PASS',sha(a),len(protected),digest,size,free/2**30)
PY
```

### V6 Git scope and privacy

```bash
.venv/bin/python -I -B - <<'PY'
import subprocess
def git(*args):
    return subprocess.check_output(['git','--no-optional-locks',*args]).decode().splitlines()
assert set(git('diff','--name-only')) == {
    'README.md','docs/decisions.md','docs/project_log.md','docs/research_record.md','docs/roadmap.md'}
assert set(git('ls-files','--others','--exclude-standard')) == {
    'src/cardiolens/resampling.py','tests/test_resampling.py','docs/tasks/CL-007-resampling.json'}
assert not git('ls-files','-ci','--exclude-standard')
assert git('ls-files','--','artifacts','data','results') == [
    'artifacts/README.md','data/README.md','results/README.md']
paths = ['.env','.venv/bin/python','.streamlit/secrets.toml','data/raw/','data/processed/','data/manifests/']
assert set(git('check-ignore','--',*paths)) == set(paths)
assert not git('diff','--cached','--name-only')
git('diff','--check')
git('diff','--cached','--check')
print('PASS: five modified, three new, exclusions intact, no staged changes or whitespace errors')
PY
```

## CL-007 evidence review

**2026-12-28 · 23/23 technical criteria passed.** The project lead reported successful execution of V1–V6. Codex checked the original test output and [archive](tasks/CL-007-resampling.json), inspected the [implementation](../src/cardiolens/resampling.py) and [assertions](../tests/test_resampling.py), recomputed attenuation from the recorded gains and reconciled the protected inventory. No tests or waveform scans were repeated. The lead's mixed-tone result was a pass. Per-tone mixed amplitudes belong to the initial run.

| Measurement | Initial Codex execution | Independent lead execution |
|---|---:|---:|
| Tests passed | 74/74 | 74/74 |
| Failures, errors, skips | 0, 0, 0 | 0, 0, 0 |
| Exit code | 0 | 0 |
| Runner time (s) | 0.285 | 0.185 |
| Elapsed time (s) | 1.712308 | 1.94 |
| Maximum RSS (bytes) | 180,977,664 | 188,760,064 |
| Peak memory footprint (bytes) | Unreported | 130,680,768 |
| Free GiB before / after checks | 15.261719 / 15.258339 | 15.250694 / 15.246357 |

The original parent process measured child RSS and elapsed time. The lead used macOS `/usr/bin/time -l`. Memory footprint and RSS are distinct measurements. Runtime differences between the two runs do not establish a speed change.

V5 matched the initial archive digest recorded above. Adding the second execution and review changed the archive SHA-256 to `c316938fae6f777d5484c8b1c3009af3b25b2f9b9dae5116768495d1050c9385`. Both implementation and test hashes remained fixed. The protected inventory SHA-256 remained `632b527f07af9b57e338f5ecb9250f73d55426bacc82872c22e19e3f9655a493`.

| Criterion | Disposition and evidence |
|---|---|
| AC-01 Baseline | Passed. CL-006 commit `984cf08`, its reviewed ten files and the annotated M1 parent were verified before implementation. V1 confirmed the same baseline. |
| AC-02 Policies | Passed. Protocol v1.2, MVP configuration, eligibility and partition fingerprints remain unchanged. |
| AC-03 Interface | Passed. The unchanged CL-006 selection feeds the resampler. CL-005 and CL-006 source fingerprints match. |
| AC-04 Rates | Passed. Only integer 100, 250 and 500 Hz targets accepted. |
| AC-05 Direct conversion | Passed. Original 500 Hz selection only, up 1 and down 5 or 2. A resampled input is rejected. |
| AC-06 FIR design | Passed. Both coefficient hashes match the approved 301/121-tap Kaiser designs with beta 8.6 and cutoffs 45/112.5 Hz. |
| AC-07 Coefficients | Passed. Exact lengths, finite coefficients, zero measured asymmetry and DC error within 1e-12. |
| AC-08 Passband | Passed. Maximum magnitude errors 0.004836% and 0.004760% through 40 and 100 Hz, below 0.1%. |
| AC-09 Stopband and tones | Passed. 87.756 and 87.831 dB on 100,001 positions per filter against 60 dB. Alias residuals 4.54e-6 and 8.13e-6 mV against 0.001 mV. Mixed tones passed. |
| AC-10 Boundaries | Passed. Explicit reflection and full-length convolution matched the edge impulses and asymmetric ramp. No output samples discarded. |
| AC-11 Alignment | Passed. The five-second impulse peaked at 500, 1250 and 2500. Off-grid impulses agreed with the centered reference. |
| AC-12 Duration | Passed. 1,000, 2,500 and 5,000 rows per channel over ten seconds. |
| AC-13 Channels | Passed. All nine grids matched canonical columns in order. The isolated channel stayed separate. |
| AC-14 Configuration coverage | Passed. All 27 designs covered. The three planned bit depths gave identical bytes within each grid. |
| AC-15 Physical representation | Passed. Finite float64 mV and actual rate retained. No scaling, clipping or ADC processing. |
| AC-16 Identity | Passed. The 500 Hz bypass preserved signed zero and exact bytes without calling the filter or resampler. |
| AC-17 Ownership | Passed. Independent read-only buffers, unchanged inputs, immutable metadata and rejected attempts to enable writes. |
| AC-18 Validation | Passed. Invalid types, timing, lead order, shape, coefficients, non-finite samples and invalid numerical outputs triggered rejection. |
| AC-19 Independent reference | Passed. Windowed sinc, reflection, direct convolution and explicit stride agreed within relative 1e-12 and absolute 1e-12 mV on bounded fixtures. |
| AC-20 Tests | Passed. Both 74-test runs included 28 new tests with an invented WFDB pair and 46 regressions. |
| AC-21 Preservation | Passed. 54/54 protected fingerprints matched. V6 confirmed privacy exclusions, eight expected public changes, no staged changes and clean whitespace. |
| AC-22 Resources | Passed. V5 measured 172,032 allocated public bytes and 15.246 GiB free. The 10 MiB budget and 10 GiB reserve held. Zero persistent resampled copies and $0 additional cost. |
| AC-23 Evidence | Passed. The sanitized archive distinguishes the two executions and records thresholds, measurements, hashes and [scientific limitations](research_record.md#cl-007-resampling). |
| AC-24 Lead acceptance | Passed. On 2026-12-28 the lead formally accepted CL-007 based on all 23 technical criteria, independent V1–V6 results and the documented scientific limitations. |

## CL-007 formal acceptance

**2026-12-28 · 24/24 criteria passed.** The lead accepted the synthetic verification of offline resampling. Publication was pending at acceptance. Full regression and integrated real-data verification remain pending for M2.

The [final archive](tasks/CL-007-resampling.json) has SHA-256 `69118212b844907ea67d3075711f259dd2b00f617a1d7132d7d5e6ede92af88a`. Its V5 entry identifies the initial archive and its acceptance entry identifies the technical-review archive. The two execution records, both coefficient hashes, numerical limits, implementation and test fingerprints and protected inventory remain unchanged.

Additional active time was unreported. M2 remains open.

## CL-007 publication

**2026-12-29.** The lead reported independent GitHub review of [5e53bde](https://github.com/Janiciete/cardio-lens/commit/5e53bde46c833df228825816ac4a1e341f7b2561). Codex confirmed the clean checkout and local origin/main at this revision, the expected eight changed files, the ten individual fingerprints, the annotated M1 target and the combined publication SHA-256 `551b4091875007bedd3a78726fdb3639b3c9f9faf67755ed853bac6d21538dff`. The historical CL-007 archive remains unchanged.

## CL-008A synthetic verification

**2026-12-29 · Initial software checks passed.** The [approved decisions](decisions.md#cl-008a-quantization) preserve protocol v1.2. Changes were uncommitted at execution. The initial archive had SHA-256 `f768d75822f7c16c246694f16940278b893772a5d91f1fe1ecb378a36c5f7c88`. All 57 protected files matched, including the 54-file CL-007 inventory and the accepted CL-007 implementation, tests and archive.

Run from the repository root using local Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1 and WFDB 4.3.1 on macOS arm64.

```bash
.venv/bin/python -B scripts/audit_clipping.py --preflight
PYTHONPATH=tests .venv/bin/python -B -m unittest -v test_quantization test_clipping_audit test_audit_clipping test_resampling test_acquisition test_leads test_config test_waveforms
.venv/bin/python -B scripts/audit_clipping.py --synthetic
.venv/bin/python -B scripts/audit_clipping.py --verify-only
.venv/bin/python -B scripts/audit_clipping.py --throughput
```

An early preflight and synthetic invocation stopped before execution because two test modules in the fingerprint inventory had yet to be created. After those files were added, 106 tests passed. Following validation refinements, a single-tail accounting test and a synthetic example summary, the final suite passed 107/107 (33 new and 74 existing), zero failures, errors or skips, exit 0. Runner time 2.372 s, elapsed 4.926524 s and peak child RSS 191,938,560 bytes. All four CLI modes passed. The CLI emits aggregate JSON to stdout and takes no input files. The three-record verification replays the complete synthetic aggregate digest and checks all seven implementation fingerprints. The digest covers float64 calculations and is specific to the verified environment.

Across nine quantizers an exact integer-ratio oracle checked 629,019 boundary and adjacent inputs, including endpoints. Rational reconstruction covered all 209,664 midpoints. Random checks added 45,000 values. Code and midpoint mismatches were zero. An invented WFDB pair exercised all 81 candidate/design comparisons. The representative stress fixture intentionally adds large impulses. Its synthetic clipping rates have no role in choosing a range.

## CL-008A evidence review

**2026-12-29 · AC-01 through AC-19 passed.** The lead reported successful V1–V6 execution with all exit codes zero. Codex compared the original test output and CLI reports with the lead's results, reviewed the source and fixtures, and recalculated fingerprints and workload arithmetic. No repeated execution or waveform scan was needed.

| Measurement | Initial Codex execution | Independent lead execution |
|---|---:|---:|
| Tests passed, zero failures, errors or skips | 107/107 | 107/107 |
| Test runner / elapsed seconds | 2.372 / 4.926524 | 2.165 / 4.06 |
| Regression peak RSS, bytes | 191,938,560 | 194,805,760 |
| Boundary and adjacent inputs | 629,019 | 629,019 |
| Three-record evaluations | 3,672,000 | 3,672,000 |
| 32-record evaluations | 39,168,000 | 39,168,000 |
| Processing seconds | 6.013143 | 5.629408 |
| Evaluations per second | 6,513,731.896 | 6,957,747.445 |
| Throughput peak RSS, bytes | 176,128,000 | 179,355,648 |
| Projected compute minutes per training pass | 53.50 | 50.09 |

V1 passed baseline, environment, storage and preflight checks. V3 rejected benchmark use. V4 reproduced the complete three-record aggregate across 27 populations and 81 comparisons. V5 took 7.34 seconds including startup in the lead's execution. Both workload digests matched their initial values despite timing and memory differences. V6 reported 22.480770 GiB free, 233,472 public bytes allocated and passing privacy checks.

Before editing the records, Codex matched the seven implementation files, the 57-file protected inventory, the initial archive and the 13-file digest `e8c9e5f68fdb20c2db61680d1a23bffdbd73ab7a5ecf7cd6afe389aad0170a3b`. The inventory digest covers sorted relative paths with one SHA-256, two spaces, path and newline per entry. These initial file measurements precede the review edits. The [reviewed archive](tasks/CL-008-quantization.json) has SHA-256 `8e22fa9bbdcd2e670b83d5662daf0dde2a0cd3dd28d72947cc60af5332dd81c6`. Original execution fields and synthetic replay inputs are intact.

The [predetermined rubric](research_record.md#cl-008-clipping-review-rubric) still applies. Real-data execution requires separate permission. Technical verification of the synthetic implementation leaves the scientific range decision, feature acceptance and M2 gate open.

## CL-008 workload

Each ten-second source contributes (1+3+12) × (1,000+2,500+5,000) = 136,000 scalar observations per candidate. Share the nine grids and count strict clipping once per candidate and grid. The following are structural projections for a future authorized training pass using M1 counts, with no waveform access during Phase A.

| Quantity | Per recording | Per 17,084 training recordings |
|---|---:|---:|
| Lead/rate computations | 9 | 153,756 |
| Candidate/grid populations evaluated | 27 | 461,268 |
| Candidate/design comparisons | 81 | 1,383,804 |
| Scalar clipping observations | 408,000 | 6,970,272,000 |
| Scalar quantizer evaluations | 1,224,000 | 20,910,816,000 |

The 32-record throughput run measured 39,168,000 evaluations in 6.013143 s, about 6.514 million/s, peak process RSS 176,128,000 bytes. Linear projection gives 53.50 minutes per pass or 107.01 minutes including one replay. The timer covers invented source generation through aggregate reporting. Real I/O, publisher checks, WFDB decoding, sustained-load effects and independent verification overhead remain unmeasured. Local sequential execution appears feasible. No external compute was needed. Keep 10 GiB free and the feature within 10 MiB persistent storage. Additional cost $0.

## CL-008 acceptance framework

The original 28 criteria remain in force. AC-03, 05–09, 13, 15–16 and 19 now explicitly cover candidate policy, three ranges, exhaustive checks and throughput. AC-22–26 require all 27 populations and 81 comparisons, separate review and a single final range. These are preliminary sensitivity comparisons. The 27 benchmark designs remain frozen. Phase A results reflect both executions and evidence review.

| ID | Criterion and current evidence |
|---|---|
| AC-01 | Passed. CL-007 revision, eight-file publication and M1 target verified. |
| AC-02 | Passed. Protocol, configuration, cohort, partitions and prior evidence hashes preserved. |
| AC-03 | Passed. Version 1 policy, midpoint mathematics, endpoint convention and three candidate statuses recorded. |
| AC-04 | Passed. Accepted CL-007 input and upstream implementations preserved. |
| AC-05 | Passed. Exactly 8, 12 and 16 bits for each candidate. |
| AC-06 | Passed. All nine step sizes and all code midpoints verified. |
| AC-07 | Passed. Exact internal ties and both nearest floating-point neighbors verified. |
| AC-08 | Passed. Strict clipping, endpoints, signed zero and saturation verified across candidates. |
| AC-09 | Passed. Valid uint8/uint16 codes and logical bounds verified, including 65,535. |
| AC-10 | Passed. Canonical leads, actual sampling grid, ten-second shape and mV preserved. |
| AC-11 | Passed. Immutable independent output arrays and unchanged inputs verified. |
| AC-12 | Passed. Monotonicity, full coverage, midpoint idempotence and granular half-step bound verified. |
| AC-13 | Passed. Independent exact code and midpoint checks passed. Bounded numerical comparisons use rtol and atol of 1e-12. |
| AC-14 | Passed. Total, granular, overrange and in-range sample-level errors verified with pooled sums and null empty metrics. |
| AC-15 | Passed. Synthetic clipping counts, endpoint hits, recording fractions, lead denominators and exceedances verified. |
| AC-16 | Passed. 27 unchanged configuration IDs crossed with three ranges. Clipping shared across depths in each of 27 populations. |
| AC-17 | Passed. Invalid parameters, inputs, policy drift, unauthorized benchmark use and numerical failures rejected. |
| AC-18 | Passed. Invented WFDB integration, synthetic tests and targeted regressions passed. |
| AC-19 | Passed. Synthetic roster gates, interruption, read-only replay, privacy, reserve, storage and throughput checked. |
| AC-20 | Passed. Lead-authorized training preflight authenticated the published checkpoint and frozen inputs. |
| AC-21 | Passed. 17,084 recordings, 14,823 patients, folds 1–8. Ordered decoder gates restrict both runs to the authenticated training roster. |
| AC-22 | Passed. 27 populations, 81 comparisons, 6,970,272,000 observations and 20,910,816,000 scalar evaluations per reported workload. |
| AC-23 | Passed. Strict low/high, endpoints, 144 per-lead entries, severity and recording counts reviewed for all ranges. |
| AC-24 | Passed. Finite pooled metrics, decomposition and independent signed-bin and moment comparisons reconciled. |
| AC-25 | Passed. Distinct non-overwriting B2 and B3 reports, original file binding, identical canonical aggregates and provenance. |
| AC-26 | Passed. Lead reviewed residual clipping and approved D-075 for all 27 designs. Synthetic v2 tests passed. |
| AC-27 | Passed. [Independent verification and evidence review](#cl-008-independent-b5-review) reconciled the archive, resources, limitations and learning report. |
| AC-28 | Passed. The project lead [formally accepted CL-008](#cl-008-formal-acceptance) on 2026-12-30 after reviewing AC-01 through AC-27 and the scientific limitations. |

Real-data execution, a final ADC range, feature acceptance and M2 verification remain unauthorized or pending. Additional active time unreported.

## CL-008A-R1 synthetic test hardening

**2026-12-29 · Initial Codex verification.** The lead authorized changes to three test modules after inspecting the initial mutation results. Only synthetic inputs were used. No changes to production code, configurations, tolerances, accepted archives or scientific decisions. Phase B and range selection remain separate decisions.

The [R1 evidence](tasks/CL-008A-R1-test-hardening.json) has SHA-256 `51cb061f4b9013d357622b40262d9fdc3501f67e571ef369b3201bd697730526`. It records the original and revised inventories, exact substitutions, named detector for each mutation, observed effects, affected test methods, exit codes and limitations. The [historical Phase A evidence](tasks/CL-008-quantization.json) remains at `8e22fa9bbdcd2e670b83d5662daf0dde2a0cd3dd28d72947cc60af5332dd81c6`.

| Module | Before | R1 | Coverage |
|---|---:|---:|---|
| [Quantization](../tests/test_quantization.py) | 13 | 14 | TQ-08. Corrupt duration alone while leaving the sample count valid. |
| [Clipping audit](../tests/test_clipping_audit.py) | 14 | 23 | TQ-01–05, TQ-08–09. Separate fold and patient errors, observe exact decoder calls and contributions, vary event order, verify unequal endpoint counts, every lead denominator and both tails. |
| [CLI](../tests/test_audit_clipping.py) | 6 | 9 | TQ-06–07. Independent file and aggregate digests, three-record execution and replay, throughput dispatch and exact storage boundaries. |
| Earlier targeted regressions | 74 | 74 | CL-005 through CL-007 and configuration checks. |

The 120 targeted tests passed in 4.424 s. All 230 discovered tests passed in 14.066 s. Both processes exited 0 with no failures, errors or skips. All 217 original test names were retained. TQ-10 required no tolerance change. An independent Fraction calculation matched all 629,019 boundary cases. The actual three- and 32-record workloads reproduced both historical digests. The throughput dispatch unit test isolates timing arithmetic with a stub. V4 separately executes both workloads in full.

### Mutation review

| Category | Original detections | R1 detections |
|---|---:|---:|
| Quantization | 7/8 | 8/8 |
| Clipping | 4/7 | 7/7 |
| Aggregation | 7/7 | 7/7 |
| Partition and roster | 6/11 | 11/11 |
| CLI and evidence | 1/5 | 5/5 |
| Total | 25/38 | 38/38 |

The earlier two-of-five CLI subtotal was an arithmetic error. Only V3 failed the original tests. All 13 original survivors were detected in R1, including Q5, C3, C4, C6, P2, P7, P8, P9, P11, V1, V2, V4 and V5. This result covers the 38 selected faults only.

The control passed 120/120. Each single-change copy ran all 120 tests and exited 1. Codex inspected the individual results. A3 breached the denominator invariant. P4 also removed patient bookkeeping and rejected valid inputs. P10 separately isolated conflicting folds. P9 rejected authorized fold 8. These three primary detections used specific validation errors. The other 35 used assertions. No unrelated exceptions, import failures or fingerprint mismatches alone were credited. Each worker imported the copied implementation and used a separate temporary directory. Two workers ran concurrently during the Codex campaign. The manual replay below is sequential.

**Replay compatibility.** The original standalone `--verify-only` command compares all seven file fingerprints and rejects the three revised tests. The [R1 replay procedure](#r1-replay-on-a-checkout) preserves the historical check and independently authenticates the revised inventory.

## R1 independent evidence review

**2026-12-29 · Technical review passed.** This dated entry records the project lead's independent execution after the [original R1 campaign](#cl-008a-r1-synthetic-test-hardening). The historical JSON files preserve their status at capture. The lead reported V1–V6 from the pre-publication working tree. Codex reconciled the supplied results with the saved output, individual mutation records and local file hashes. No additional campaign or dataset scan was performed.

| Check | Initial Codex execution | Independent lead execution |
|---|---|---|
| V1 baseline | CL-007 at `5e53bde`, four unchanged files, three revised tests | Both archives and both file groups matched |
| V2 feature suite | 120/120 in 4.424 s, exit 0 | 120/120 in 4.692 s, exit 0 |
| V3 isolated control | 120/120 | 120/120 |
| V3 targeted faults | 38/38, including 13 prior survivors | 38/38, including 13 prior survivors |
| V4 rational cases | 629,019 passed | 629,019 passed |
| V4 scalar evaluations | 3,672,000 and 39,168,000 | Same counts and matching digests |
| V5 regression | 230/230 in 14.066 s, exit 0 | 230/230 in 10.584 s, exit 0 |
| V6 protected files | 57/57 | 57/57 |

For V4 both runs reproduced `06f3fb08196e58bbb26427e3e2a9e2a6cae5da31d04bb17edae60846f1fd3f69` for three records and `5e2cba12d2779d4a40987b21ee775adae7de73aed9a72653e145cd2275b6a82e` for 32. The timing differences have no observed effect on numerical results. The lead independently ran the same revised suite and substitutions. The per-fault explanations are from inspection of the original campaign.

**Fingerprint history.** Before these documentation updates, Codex reproduced the lead's V6 combined SHA-256 `9ff5b74b8f65f5d1cca678f1c1cb7ce0fa50f64e5c57803c52b04efb18259d09` and allocation of 307,200 bytes over five modified and nine new files. Staging was empty and private documents were untracked. V6 hashes every public file in this scope including this log. Record the resulting post-edit digest outside its own input set. The two archive digests above and the protected inventory `77462abfd06673d865206cc9c65e79f5566e0915100e6f50aee7f8ea3d4c66b1` remain unchanged.

### R1 criteria review

| Criterion | Evidence | Result |
|---|---|---|
| R1-01 Preserve original tests | All original 107 feature methods retained within 120. All 217 original methods retained within 230. | Pass |
| R1-02 Address each previous survivor | Each of the 13 has a recorded detector and observed effect. | Pass |
| R1-03 Detect prior survivors | 13/13 in both campaigns with revised tests. | Pass |
| R1-04 Detect the original mutation inventory | 38/38 in both executions. The unchanged control passed. | Pass |
| R1-05 Protect folds 9 and 10 | Separate invented patients, single and mixed rosters, zero decoder calls required. | Pass |
| R1-06 Admit folds 1–8 | Individual and combined positive controls, including fold 8. | Pass |
| R1-07 Verify decoder identity | Exact order and distinguishable contributions, including repeated-source mutation P7. | Pass |
| R1-08 Check endpoints and running maxima | Asymmetric counts and reordered recording sequences expose C3 and C4. | Pass |
| R1-09 Verify per-lead denominators | Time, rate, record count and population sums checked on all 27 grids across candidates. | Pass |
| R1-10 Recalculate fingerprints | Independent byte hashing and aggregate serialization expose V1 and V5. | Pass |
| R1-11 Check CLI workloads and storage | Both real synthetic workloads reproduced. Exact reserve plus budget boundaries checked. | Pass |
| R1-12 Preserve policies and tolerances | Protocol v1.2, reviewed policy, production hashes and original absolute and relative tolerances unchanged. | Pass |
| R1-13 Preserve prior evidence | Historical hashes retained. R1 independently records revised test hashes. | Pass |
| R1-14 Reconcile inventory and obtain independent execution | Lead completed V1–V6. Counts, workload digests and pre-edit public inventory agree. | Pass |

The campaign measures sensitivity to a fixed, known set of changes. It cannot rule out a shared error in the specification and test oracle, untested fault combinations, platform differences or leakage in a future data adapter. It provides no clinical or predictive-performance evidence. R1 acceptance, publication, Phase B access, range approval, full CL-008 acceptance and the M2 gate remain separate. Additional active time unreported.

## CL-008A-R1 formal acceptance

**2026-12-29 · Accepted by the project lead.** The lead accepted CL-008A-R1 based on [14/14 technical criteria](#r1-criteria-review) and successful independent V1–V6 execution. The lead approved publishing the CL-008A synthetic implementation and R1 tests as one checkpoint. Both runs passed 120/120 targeted tests and 230/230 regressions. The revised tests detected all 38 selected faults, including all 13 prior survivors. The result is specific to this mutation set.

The public inventory after evidence review and before acceptance edits had SHA-256 `8e2f9a477c19b871e1ce7058b286286f1fd7d9b72f118151ff7ca3eff95848ab`. Acceptance updates the documentation only. The [Phase A](tasks/CL-008-quantization.json) and [R1](tasks/CL-008A-R1-test-hardening.json) archives remain unchanged. Their earlier status fields describe the original executions. Codex reconciled the reviewed files and prepared the manual handoff. Additional active time was unreported.

At acceptance, publication awaited confirmation by the lead. See the [subsequent confirmation](#cl-008ar1-publication). The [approved B1–B5 decisions](decisions.md#cl-008a-quantization) allow software implementation and synthetic verification after confirmation. Real ECG processing and range selection remain unauthorized. Full CL-008 acceptance and M2 verification remain pending. No milestone tag is planned for this checkpoint.

### R1 replay on a checkout

Use the recorded environment from the repository root. This focused replay works independently of branch, staging state and the original pre-publication HEAD. It checks the R1 archive, verifies its link to the unchanged Phase A archive and authenticates all four implementation or policy files and three revised tests **before** loading the replay test. The test supplies a temporary report to the existing CLI with the unchanged historical synthetic result and independently calculated current fingerprints. It checks the complete three-record result and verifies that the reports stay unchanged.

```bash
.venv/bin/python -I -B - <<'PY'
import hashlib, json, shutil, sys, unittest
from pathlib import Path

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

r1 = Path("docs/tasks/CL-008A-R1-test-hardening.json")
original = Path("docs/tasks/CL-008-quantization.json")
assert digest(r1) == "51cb061f4b9013d357622b40262d9fdc3501f67e571ef369b3201bd697730526"
record = json.loads(r1.read_bytes())
assert digest(original) == record["phase_a_archive_sha256"]
old = json.loads(original.read_bytes())
assert old["implementation_sha256"] == {
    **record["unchanged_implementation_sha256"], **record["original_test_sha256"]}
current = {**record["unchanged_implementation_sha256"], **record["revised_test_sha256"]}
for name, expected in current.items():
    assert digest(name) == expected, name
assert shutil.disk_usage(".").free >= 10 * 2**30 + 10 * 2**20
sys.path.insert(0, str(Path("tests").resolve()))
case = "test_audit_clipping.CliTests.test_real_synthetic_replay_with_current_test_inventory"
suite = unittest.defaultTestLoader.loadTestsFromName(case)
result = unittest.TextTestRunner(verbosity=2).run(suite)
if result.testsRun != 1 or result.skipped or not result.wasSuccessful():
    raise SystemExit(1)
PY
```

Require one passing test, no skips and exit 0. Stop on any mismatch. Do not refresh expected fingerprints to make a run pass. The standalone historical CLI checks the original tests and therefore rejects R1. Use [V2](#v2-revised-feature-tests) for all 120 feature tests and [V4](#v4-independent-numerical-verification) for the exact rational comparisons and the two aggregate digests. The original V1 and V6 instructions below describe the pre-publication workspace only.

### R1 independent verification commands

Use the repository root and verified local environment. Run each block separately before staging. Stop at any failure. These commands assume the reviewed working tree and baseline. The detailed mutation results and digests apply to the recorded environment. Review the substitutions in the R1 archive before running V3. The [lead's results](#r1-independent-evidence-review) are recorded above.

#### V1 baseline and fingerprints

```bash
.venv/bin/python -I -B - <<'PY'
import hashlib, json, shutil, subprocess, sys
from pathlib import Path
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
head = subprocess.check_output(["git","--no-optional-locks","rev-parse","HEAD","origin/main"], text=True)
assert head.splitlines() == ["5e53bde46c833df228825816ac4a1e341f7b2561"] * 2
assert Path(sys.prefix).resolve() == Path(".venv").resolve()
assert sys.version_info[:3] == (3,11,15)
assert shutil.disk_usage(".").free >= 10 * 2**30 + 10 * 2**20
p = Path("docs/tasks/CL-008A-R1-test-hardening.json")
assert sha(p) == "51cb061f4b9013d357622b40262d9fdc3501f67e571ef369b3201bd697730526"
r = json.loads(p.read_bytes())
prior = Path("docs/tasks/CL-008-quantization.json")
assert sha(prior) == r["phase_a_archive_sha256"]
assert json.loads(prior.read_bytes())["implementation_sha256"] == {
    **r["unchanged_implementation_sha256"], **r["original_test_sha256"]}
for name, digest in {**r["unchanged_implementation_sha256"], **r["revised_test_sha256"]}.items():
    assert sha(name) == digest, name
print("PASS baseline, two archives, four unchanged files and three R1 tests")
PY
```

#### V2 revised feature tests

```bash
GIT_OPTIONAL_LOCKS=0 PYTHONPATH=tests .venv/bin/python -B -m unittest -v test_quantization test_clipping_audit test_audit_clipping test_resampling test_acquisition test_leads test_config test_waveforms
```

Expect 120 tests and OK.

#### V3 isolated mutations

This checks the pinned mutation inventory, test imports, process status and the failure and error method sets for each case. It intentionally runs only in temporary copies and prints a detector for each fault. Compare any discrepancy with the recorded cause before attributing it to a defect.

```bash
.venv/bin/python -I -B - <<'PY'
import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

raw = Path("docs/tasks/CL-008A-R1-test-hardening.json").read_bytes()
assert hashlib.sha256(raw).hexdigest() == "51cb061f4b9013d357622b40262d9fdc3501f67e571ef369b3201bd697730526"
evidence = json.loads(raw)
cases = evidence["mutations"]
assert len({m["id"] for m in cases}) == len(cases) == 38
modules = evidence["inventory"]["feature_modules"]
paths = [*Path("src/cardiolens").glob("*.py"),
         *(Path("tests", name + ".py") for name in modules),
         Path("scripts/audit_clipping.py"), Path("configs/mvp.json"),
         Path("configs/quantizer.json"), Path("docs/tasks/CL-008-quantization.json")]
baseline = {p: p.read_bytes() for p in paths}
for name, digest in {**evidence["unchanged_implementation_sha256"],
                     **evidence["revised_test_sha256"]}.items():
    assert hashlib.sha256(baseline[Path(name)]).hexdigest() == digest
driver = """
import io, json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / 'tests'))
names = sys.argv[1:]
suite = unittest.defaultTestLoader.loadTestsFromNames(names)
r = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
assert r.testsRun == 120 and not (r.skipped or r.expectedFailures or r.unexpectedSuccesses)
for name in ['cardiolens.quantization', 'cardiolens.clipping_audit', 'audit_clipping', *names]:
    assert Path(sys.modules[name].__file__).resolve().is_relative_to(Path.cwd())
def group(items):
    return sorted({getattr(t, 'test_case', t)._testMethodName for t, _ in items})
print(json.dumps([group(r.failures), group(r.errors)]))
sys.exit(0 if r.wasSuccessful() else 1)
"""
for m in [None, *cases]:
    assert shutil.disk_usage(".").free >= 10 * 2**30 + 10 * 2**20
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        assert not root.is_relative_to(Path.cwd())
        for p, body in baseline.items():
            (root / p).parent.mkdir(parents=True, exist_ok=True)
            (root / p).write_bytes(body)
        if m:
            p = Path(m["file"])
            old = m["from"].encode()
            assert baseline[p].count(old) == 1
            (root / p).write_bytes(baseline[p].replace(old, m["to"].encode()))
            assert [f for f in paths if (root / f).read_bytes() != baseline[f]] == [p]
        run = subprocess.run([sys.executable, "-I", "-B", "-c", driver, *modules],
                             cwd=root, text=True, capture_output=True, timeout=150,
                             env=dict(os.environ, TMPDIR=str(root), OPENBLAS_NUM_THREADS="1",
                                      OMP_NUM_THREADS="1"))
        assert run.stdout and not run.stderr, run.stderr
        failures, errors = json.loads(run.stdout)
        if m is None:
            assert run.returncode == 0 and not failures and not errors
            print("Control passed 120/120", flush=True)
            continue
        assert run.returncode == m["exit_code"] == 1, m["id"]
        assert failures == m["failures"] and errors == m["errors"], (m["id"], failures, errors)
        assert m["detector"] in (errors if m["detector_kind"] == "error" else failures)
        print(m["id"], "detected", m["detector"], flush=True)
assert all(p.read_bytes() == b for p, b in baseline.items())
print("PASS 38/38 targeted, including 13/13 previous survivors")
PY
```

#### V4 independent numerical verification

Expect 629,019 exact comparisons and both historical aggregate digests. The synthetic workloads cover 3,672,000 and 39,168,000 evaluations.

```bash
.venv/bin/python -I -B - <<'PY'
import sys, json
from pathlib import Path
from fractions import Fraction
import numpy as np
sys.path.insert(0,'scripts')
import audit_clipping as cli
from cardiolens.acquisition import AcquisitionConfig
from cardiolens.quantization import QuantizerSpec, quantize_waveform
from cardiolens.resampling import ResampledWaveform
archive=json.loads(Path('docs/tasks/CL-008-quantization.json').read_bytes())
checked=0
for name,R in [('narrow',5),('baseline',10),('wide',20)]:
    for b in (8,12,16):
        L=1<<b
        edges=np.linspace(-R,R,L+1)
        values=np.stack([np.nextafter(edges,-np.inf),edges,np.nextafter(edges,np.inf)]).ravel()
        spec=QuantizerSpec(name,b)
        cfg=AcquisitionConfig(('II',),500,b)
        for i in range(0,len(values),5000):
            x=values[i:i+5000]
            wave=ResampledWaveform(np.pad(x,(0,5000-len(x)))[:,None],('II',),500)
            out=quantize_waveform(wave,cfg,spec,purpose='comparison')
            for v,k,y in zip(x,out.codes[:,0],out.signal_mv[:,0]):
                ref=min(L-1,max(0,(Fraction(float(v))+R)*L//(2*R)))
                assert int(k)==ref and y==float(Fraction((2*ref+1-L)*R,L))
            checked+=len(x)
assert checked==629019
print('PASS exact rational cases',checked)
for mode,n in [('synthetic',3),('throughput',32)]:
    r=cli.execute(mode)
    assert (r['records'],r['populations'],r['comparisons'],r['scalar_evaluations'])==(n,27,81,n*1224000)
    assert r['aggregate_sha256']==archive[mode]['aggregate_sha256']
    print('PASS',mode,r['scalar_evaluations'],r['aggregate_sha256'])

PY
```

#### V5 complete regression

```bash
GIT_OPTIONAL_LOCKS=0 .venv/bin/python -B -m unittest discover -s tests -v
```

Expect 230 tests and OK. This is a software regression run. Integrated M2 verification remains pending.

#### V6 preservation and Git safeguards

Only file digests are used for the local predecessor inventory. No waveform or label analysis occurs.

```bash
.venv/bin/python -I -B - <<'PY'
import hashlib, json, shutil, subprocess
from pathlib import Path
def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args], text=True).splitlines()
def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()
p = "docs/tasks/CL-008A-R1-test-hardening.json"
assert sha(p) == "51cb061f4b9013d357622b40262d9fdc3501f67e571ef369b3201bd697730526"
r = json.loads(Path(p).read_bytes())
old = "docs/tasks/CL-008-quantization.json"
assert sha(old) == r["phase_a_archive_sha256"]
docs = {"README.md", "docs/decisions.md", "docs/project_log.md", "docs/roadmap.md",
        "docs/research_record.md"}
files = {**r["unchanged_implementation_sha256"], **r["revised_test_sha256"]}
assert all(sha(n) == h for n,h in files.items())
assert set(git("diff","--name-only")) == docs
assert set(git("ls-files","--others","--exclude-standard")) == set(files) | {old,p}
assert not git("diff","--cached","--name-only") and not git("diff","--check")
assert not git("diff","--cached","--check") and not git("ls-files","-ci","--exclude-standard")
assert git("ls-files","--","artifacts","data","results") == [
    "artifacts/README.md","data/README.md","results/README.md"]
protected = {n:sha(n) for n in git("ls-files") if n not in docs}
proc = Path("data/processed/ptb-xl/1.0.3")
for f in [*Path("data/manifests").glob("*.json"),*proc.rglob("*.csv"),*proc.rglob("*.sha256")]:
    protected[str(f)] = sha(f)
digest = hashlib.sha256(json.dumps(protected, sort_keys=True).encode()).hexdigest()
assert len(protected) == 57 and digest == r["protected_inventory_sha256"]
scope = docs | set(files) | {old,p}
size = sum(Path(n).stat().st_blocks*512 for n in scope)
assert len(scope) == 14 and size <= 10*2**20 and shutil.disk_usage(".").free >= 10*2**30
print("PASS 57 protected, 14 public, allocated bytes", size)
print("Public SHA-256",hashlib.sha256("".join(sha(n)+"  "+n+"\n" for n in sorted(scope)).encode()).hexdigest())
PY
```

```bash
git --no-optional-locks status --short --branch
git --no-optional-locks diff --cached --name-only
git --no-optional-locks check-ignore -v -- .venv/bin/python data/manifests/ data/processed/ data/raw/
```

Expect the original baseline, five modified and nine new public files, no staged files and all listed local paths ignored. No publication or training audit is authorized by these checks. Active project-lead time remains unreported.

## CL-008A/R1 publication

**2026-12-29.** The lead confirmed personal publication to main at [9011233](https://github.com/Janiciete/cardio-lens/commit/9011233c2c66ce66c1311b89765f078747a66cb8) and reported an independent GitHub review of all 14 files. Codex matched the local commit, parent `5e53bde46c833df228825816ac4a1e341f7b2561`, local origin/main, clean index and checkout, and SHA-256 `abc545e0feeba173134a965987f647993d8ebd79b264d4ef0faad3f1c81260fa` of the sorted publication inventory. The two historical archive digests and 57 protected file fingerprints were unchanged. The [checkout replay](#r1-replay-on-a-checkout) passed locally, 1 test in 0.302 s. No milestone tag was needed.

## CL-008B synthetic verification

**2026-12-29 · Initial software checks only.** The lead approved [B1–B5](decisions.md#cl-008b-engineering-decisions). Codex implemented the [local CLI](../scripts/audit_training_clipping.py), [training projection](../src/cardiolens/training_audit.py), [independent calculations](../src/cardiolens/clipping_verification.py), fixtures and fault injection. The publication above predates this working tree. [Synthetic software evidence](tasks/CL-008B-synthetic.json) SHA-256 `31eabcd430f59359561e0e4953690a4519789da51f075a77ae862f6481bad17a`. No local dataset execution, including preflight. The original [AC-20 through AC-28](#cl-008-acceptance-framework) remain open.

### Software checks

| Criterion | Initial evidence |
|---|---|
| B-S01 Preserve the previous checkpoint and scientific policies | Checked publication, replay, M1, CL-003 through CL-007 and both synthetic archives. |
| B-S02 Authenticate the cohort before any decode | Temporary input, index, manifest, linkage and code changes rejected. Actual roster authentication pending. |
| B-S03 Keep only original folds 1–8 | Synthetic mixed rosters, malformed keys, patient conflicts, duplicates and inconsistent protected folds tested. |
| B-S04 Stream in order with one decode per accepted record | Ordered decoder fixtures, invented WFDB pair, bad pair, shape and finiteness checks. |
| B-S05 Preserve the comparison design and denominators | All 27 populations and 81 comparisons match Phase A. Nested counts, per-lead denominators and full planned workload checked. |
| B-S06 Independently derive bin assignments | Exact integer-ratio and rational reference matched 629,019 boundary and neighbor cases. |
| B-S07 Verify pooled statistics and deterministic replay | Asymmetric, empty in-range and unequal batches checked. All fields compared. Tampered results rejected. |
| B-S08 Preserve reports across collisions and interruption | Temporary writes, hard-link collision, interruption, full restart, symlink and storage checks passed. |
| B-S09 Keep evidence aggregate and local | Temporary CLI outputs checked for private fields. No waveform cache. |
| B-S10 Measure local resource use | 32 invented records, both aggregate hashes reproduced. Peak process RSS 189,923,328 bytes. |
| B-S11 Exercise known defects | 18 unchanged detectors passed and all 18 targeted changes triggered their intended assertions. |
| B-S12 Preserve regression coverage | All 230 prior tests and 46 new tests passed. |
| B-S13 Lead reproduction and review | Passed on 2026-12-30. [V1–V6 reconciled](#cl-008b-independent-evidence-review). Real execution and range selection each require separate decisions. |

```bash
.venv/bin/python -I -B -m pip check
PYTHONPATH=tests .venv/bin/python -B -m unittest test_training_audit test_clipping_verification test_audit_training_clipping
.venv/bin/python -I -B tests/check_training_mutations.py
.venv/bin/python -B -m unittest discover -s tests -q
```

Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1 and WFDB 4.3.1. Dependency consistency passed with a local pip cache warning. Final targeted execution passed 46/46 in 2.299 s. Regression passed 276/276 in 8.023 s. Both exited 0. See the [mutation runner](../tests/check_training_mutations.py) for exact replacements and named detectors. A mutant must fail its specified assertion. Infrastructure and setup errors score no detection.

During development a NumPy scalar differed from the native fraction type. The verifier now converts the count explicitly. A concentration fixture needed consistent affected counts to isolate non-nested clipping. Independent provenance snapshots prevent reuse of a mock dictionary from hiding drift. The first mutation run credited 17/18. Removing decoder order validation triggered an unexpected call before the runner's anticipated check. Naming the precise call-count assertion allowed attribution on the second run. B01 and B02 check which gate rejects the invalid entry. A second guard in Phase A still blocked those inputs. This selected fault set cannot measure general correctness.

### Synthetic throughput reproduction

```bash
.venv/bin/python -I -B - <<'PY'
import hashlib, json, resource, shutil, sys, time
from pathlib import Path
sys.path[:0] = [str(Path.cwd()), str(Path("src").resolve())]
from scripts.audit_clipping import invented
from cardiolens.training_audit import compute
from cardiolens.dataset import Source, reference
assert shutil.disk_usage(".").free >= 10*2**30 + 10*2**20
rows = tuple(Source(i, (i-1)%8+1, (i-1)%8+1, reference(i)) for i in range(1,33))
for replay in (False, True):
    t = time.perf_counter()
    answer = compute(rows, invented, records=32, patients=8, replay=replay)
    elapsed = time.perf_counter()-t
    h = hashlib.sha256(json.dumps(answer["populations"],sort_keys=True,allow_nan=False).encode()).hexdigest()
    assert h == "5e2cba12d2779d4a40987b21ee775adae7de73aed9a72653e145cd2275b6a82e"
    assert answer["workload"]["scalar_evaluations"] == 39168000
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform=="darwin" else 1024)
    assert rss < 512*2**20
    print(json.dumps(dict(replay=replay,seconds=elapsed,projected_minutes=elapsed*17084/32/60,
                          peak_process_bytes=rss,workload=answer["workload"],sha256=h)),flush=True)
PY
```

Measured computation took 3.3704 s for the synthetic audit and 5.1301 s for replay with independent calculations. Each pass covered 39,168,000 production evaluations. Peak RSS is cumulative across both passes. Linear scaling to 17,084 sources suggests about 30 and 46 minutes, excluding filesystem, checksum, decoding, sustained load and thermal effects. Phase A previously projected 50–54 minutes for production alone. Allow several hours for the pair. No cost or external service was required. Lead active time unreported.

### Future local report contract

**Do not start any mode without separate permission.** The CLI requires local storage and authorization confirmations. Preflight fingerprints inputs, validates the full projected roster and checks file presence without decoding. Only authenticated index bytes can enter that projection. Metadata and predecessor outputs are checked by digest. Protected rows are skipped by partition and fold without using targets. Each pass uses CL-005 to check both publisher file hashes and decode each authorized pair exactly once. Inputs are rechecked before publication. Stop on mismatch, insufficient space, an unexpected existing audit, interruption or any incomplete run. Investigate final files and any orphan temporary name before a complete restart. Never replace or resume a partial result.

Local schema `CL-008B-v1` uses ignored `data/manifests/cl-008b-audit.json` (generated) and `cl-008b-verify-<run_id>.json` (verified). Each final JSON contains mode, unique ID, status, start and finish, elapsed seconds, free bytes, peak RSS, implementation and environment, predecessor and input digests, training roster digest, aggregate and its canonical SHA-256. Verification requires the separately captured original file hash and includes that hash and original ID. Failure exits without a success summary. A final hard link is the publication boundary. Check the final path if interrupted there. Use one process at a time. The 10 MiB budget reserves 1 MiB for implementation and documentation and caps cumulative local reports including temporary files at 9 MiB. Keep 10 GiB free.

A future public `docs/tasks/CL-008-training-audit.json` may include only reviewed provenance hashes and run linkage, aggregate coverage and per-grid statistics, replay checks, resources, limitations and review status. No source rows, paths, identifiers, waveforms or raw failure details. No such archive exists for this synthetic stage. Apply the [frozen review rubric](research_record.md#cl-008-clipping-review-rubric) before any range decision.

## CL-008B independent evidence review

**2026-12-30 · Synthetic software only.** The project lead reported successful V1–V6 execution with six zero exit codes. Codex checked the uncommitted files against the [initial evidence](tasks/CL-008B-synthetic.json), archived detector definitions and original campaign output. The lead's results below are reported measurements. No tests, mutations, throughput passes or training CLI modes were run during this review.

| Stage | Original Codex execution | Independent lead execution |
|---|---|---|
| V1 Baseline | 30 public predecessor fingerprints | 30/30 matched on `9011233c2c66ce66c1311b89765f078747a66cb8` |
| V2 Feature | 46/46 in 2.299 s | 46/46 in 2.185 s |
| V3 Mutations | 18/18 attributed in the final campaign | 18/18 detected |
| V4 Production | 3.370378 s | 3.376585 s |
| V4 Replay | 5.130100 s | 4.326853 s |
| V4 Peak process RSS | 189,923,328 bytes | 181,207,040 bytes |
| V5 Full regression | 276/276 in 8.023 s | 276/276 in 8.281 s |
| V6 Preservation | 57/57 protected and 13 public files | 57/57 protected, 5 modified and 8 new public files, 290,816 allocated bytes, 22.6937 GiB free, empty staging area and privacy checks passed |

Each V4 path exercised 32 invented recordings and 39,168,000 production scalar evaluations. Replay also ran the separate arithmetic path. Both executions matched the Phase A population SHA-256 `5e2cba12d2779d4a40987b21ee775adae7de73aed9a72653e145cd2275b6a82e`. This digest uses the Phase A sorted population serialization. Future training reports fingerprint a larger canonical aggregate and the entire local report separately.

Codex matched the pre-review V6 inventory SHA-256 `103e74b5529ea0188acc5514a7014b602a35c2a7822eaad196dfef4cd19b44a2`, seven implementation and verification files, all 30 public pins and the 57-file protected digest `77462abfd06673d865206cc9c65e79f5566e0915100e6f50aee7f8ea3d4c66b1`. The historical CL-008A, R1 and initial Phase B archives remain byte-identical. The initial archive's pending verification field describes its capture date. This entry records the later review. Documentation changes produce a new public inventory digest.

### Mutation attribution

All 18 archived replacements, named tests and diagnostics matched the original final campaign. The control exited 0. Each credited mutant produced the specified assertion and child exit 1. The lead independently reported the same total. The following attribution uses the original output and source inspection.

| Fault | Reason credited |
|---|---|
| B01 | Admitting a protected fold marked train bypassed the projection error. Phase A rejected the invalid roster before decoding, causing the expected error diagnostic to differ. The mutant stops on the first failing fold case. |
| B02 | A duplicate key bypassed strict ordering. The Phase A duplicate check rejected it before decoding, causing a different error than the expected record-order diagnostic. |
| B03 | An incorrect unique patient count no longer raised the roster-count error. |
| B04 | The stub requested the second authorized row first. Removing the order check allowed one synthetic decoder call when zero were expected. The later incomplete-pass error alone would have satisfied the broad exception check. The explicit call-count assertion detected the fault. |
| B05 | An altered lead denominator passed unchecked. |
| B06 | Non-nested per-lead clipping counts passed unchecked. |
| B07 | An injected oracle bias discrepancy went unchallenged. |
| B08 | Edge reconstruction disagreed with exact rational midpoints. |
| B09 | Counting endpoints as outside changed the worst recording fraction. |
| B10 | Unequal batches exposed MSE reported as RMSE. |
| B11 | The weakened absolute tolerance admitted a deliberately excessive difference. |
| B12 | A substituted index with a structurally valid changed patient key escaped the digest check. |
| B13 | A changed milestone verification manifest escaped authentication. |
| B14 | A free-space value one byte below reserve plus budget was accepted. |
| B15 | Direct publication over an existing temporary fixture path failed to raise the collision error. The CLI also checks prior existence. |
| B16 | A changed and rehashed aggregate escaped production replay comparison. |
| B17 | Mid-run implementation drift escaped the closing provenance comparison. |
| B18 | A stubbed extra tracked data entry escaped rejection. |

The first two results check which layer rejected an input. They do not demonstrate protected waveform access or duplicate decoding. B04 checks an observable side effect in isolation. This campaign addresses the specified faults only.

### Pre-experiment checkpoint and execution gates

All 13 software criteria are satisfied on synthetic evidence. The lead [accepted the software and approved separate publication](#cl-008b-software-acceptance) before any future training access. None of the 30 pinned predecessors is in the 13-file change set. The CLI records the runtime revision, clean/dirty state, versions and implementation hashes. It does not require the development parent as HEAD. Run both passes from the same reviewed clean commit and environment. A commit between them changes provenance. The historical V1/V6 commands are specific to the pre-publication checkout.

1. **Separate authorization and preflight.** Reconcile the published tree and its software fingerprints first. Confirm local-only storage, Git exclusions, available space of at least 10 GiB plus 10 MiB, the 9 MiB cumulative report allocation and no unexpected audit. Authenticate the frozen inputs, verify exactly 17,084 training rows and 14,823 patients and check presence of all training pairs. Preflight checks file presence. Each pass checks the actual publisher hashes before decoding.
2. **Production.** Run once, sequentially. Require one ordered decode per authorized recording, a complete generated report, a new ID and an independently captured SHA-256. Preserve it unchanged.
3. **Replay.** Supply that file digest to verification. Require a separate verified report with a distinct ID, linkage to production, matching provenance and canonical production aggregate, and independent mathematical reconciliation.
4. **Evidence review.** Rehash both reports and compare linkage, IDs, statuses, coverage, all [planned denominators](#cl-008-workload), finite metrics, exact counts, resources and storage. The CLI records peak RSS. Review the 512 MiB target separately. Any discrepancy, interruption or collision requires investigation before continuing. Preserve existing outputs. No partial resumption.
5. **Scientific decision.** Apply the [existing rubric](research_record.md#cl-008-clipping-review-rubric) only after verified coverage. Review every nonzero clipping result. Document the resolution trade-off for all candidates. Require a separate lead decision and versioned approval before using one shared range in the 27-design benchmark.

The lead's linear compute projections are 30.0446 and 38.5000 minutes, compared with 29.9893 and 45.6472 minutes initially. Allow two to three hours for planning, with contingency. Full-cohort I/O, hash checks, sustained performance and peak memory remain unmeasured. Additional active time unreported. AC-20 through AC-28 and M2 remain open.

## CL-008B software acceptance

**2026-12-30 · Formally accepted by the project lead.** The lead accepted the software implementation and synthetic verification after [all 13 software criteria](#software-checks) passed and approved publishing a separate checkpoint before experimentation. Publication confirmation is pending. The intended parent is `9011233c2c66ce66c1311b89765f078747a66cb8`. No milestone tag is planned.

Both executions passed 46/46 feature tests and 276/276 regressions, detected 18/18 targeted faults in the final campaigns and matched the synthetic population digest. The [independent review](#cl-008b-independent-evidence-review) records the arithmetic checks, shared upstream dependencies and limits of the mutation evidence. The 57 protected fingerprints and the original Phase A, R1 and Phase B synthetic evidence archives are preserved. The latter records the initial capture. This entry records the later decision. The 13-file inventory immediately before acceptance edits had SHA-256 `5a20d1ee343b956dc510faeb6d69ab5bf96c362a92ad3bdc4fe6a0e8c4b683a1`. Codex updated documentation and prepared the manual publication handoff. Additional active time was unreported.

After the lead verifies publication, follow the [staged execution gates](#pre-experiment-checkpoint-and-execution-gates) under separate authorization. Freeze the published revision, clean working tree, environment, configuration, protocol and authenticated inputs across production and replay. A new revision between passes breaks provenance equality. No real-data mode, including preflight, is authorized by this decision. No ECG clipping or clinical performance findings follow. The ADC range is provisional, overall CL-008 criteria AC-20 through AC-28 remain pending and M2 stays open.

## CL-008 B5 verification

**2026-12-30 · Range approval and implementation.** The lead confirmed publication of the 13-file software checkpoint `19d6e97472bef81651ff4dcbadc8e603c4c86ab3` (parent `9011233c2c66ce66c1311b89765f078747a66cb8`, combined SHA-256 `bf0700cae36599baa3930084d310ccdfc5e4232c06581a8e7fd86677c7570fcc`). The lead then executed the separately authorized stages below.

- **B1.** Local storage confirmed. After correcting operator input, preflight `35f88e8db6c94338a24afb2a3f92af38` authenticated 30 public predecessors, 15 inputs and the complete training roster. 34,168 training files available, no waveform opens or prior audit output.
- **B2.** Production `2b4195fc7c024a98b970930c8ad724f1` generated the original report in 1,189.363 s, peak RSS 224,706,560 bytes.
- **B3.** Replay `2e783a15cb054dd3bcb88c502c882ebe` verified the same inputs and production result in 2,168.532 s, peak RSS 223,395,840 bytes. Both reports occupied 155,648 allocated bytes combined. The lead reported all seven replay stages exited 0.
- **B4.** Codex rehashed both original reports and checked linkage, exact canonical aggregate and provenance equality, matched sample denominators, endpoint and concentration statistics, finite metrics and error identities. The [public training archive](tasks/CL-008-training-audit.json) contains the aggregate once, the two file fingerprints and execution records. Raw reports stay local. The separate numerical oracle had to agree to 1e-12 relative and absolute tolerance. [Interpretation and limitations](research_record.md#training-audit-and-range-decision).
- **B5.** The lead approved [D-075](decisions.md#d-075-common-benchmark-range). Codex implemented and tested a separate [v2 benchmark entry point](../src/cardiolens/benchmark_adc.py). The original audit was performed with v1. V2 enforces one fixed span with no per-design, per-recording or per-lead settings. The original MVP, comparison policy, decoder, grid, resampler, audit code, thresholds, comparison outputs and protocol remain unchanged. No additional real-data pass or model execution. Historical replay requires the original clean checkout and environment.

### Tested B5 state

Uncommitted additions on the published experiment revision. These SHA-256 values identify the tested content independently of subsequent documentation edits.

| Item | SHA-256 |
|---|---|
| [Benchmark policy](../configs/quantizer-v2.json) | `ac0eacb45ef1356434976297dfe83b8d39186757cf6cf8b65b0504ae72fa36a7` |
| [ADC](../src/cardiolens/benchmark_adc.py) | `12d03b1e6327130cdeedad208cba352f39e79287cebb2ef1da5e8d727b27b19a` |
| [Tests](../tests/test_benchmark_adc.py) | `95603c873d7b83f74c53ad5706e68b109bc7d7c640c629e43571663bc6bdb190` |
| [B5 mutation checks](../tests/check_benchmark_mutations.py) | `c232abae30818bc7aa3a4d4dbe210aebcb10b714917d668fb838ef459f90188d` |
| [Training archive](tasks/CL-008-training-audit.json) | `9f56c25710cd2af4492d752cdd5a00e3fd8b0f4fcf6c7cc5df41f393839e1b68` |

Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1 and WFDB 4.3.1. From the repository root, Codex used these commands with optional Git locks disabled. Wall times include process startup using Python's monotonic performance counter. A preliminary invocation of the macOS timing utility exited 1 on a restricted system query after pip reported no broken requirements. The commands below completed without that utility.

```bash
export GIT_OPTIONAL_LOCKS=0
.venv/bin/python -I -B -m pip --no-cache-dir check
env PYTHONPATH=tests .venv/bin/python -B -m unittest -q test_benchmark_adc test_training_audit test_clipping_verification test_audit_training_clipping test_quantization test_clipping_audit test_audit_clipping test_resampling test_acquisition test_leads test_config test_waveforms
.venv/bin/python -I -B tests/check_benchmark_mutations.py
.venv/bin/python -B -m unittest discover -s tests -q
.venv/bin/python -I -B tests/check_training_mutations.py
```

| Check | Result | Runner seconds | Wall seconds | Exit |
|---|---|---:|---:|---:|
| Dependency consistency | No broken requirements | — | 0.229 | 0 |
| Feature and related checks | 182/182 | 5.117 | 6.658 | 0 |
| B5 mutations | 10/10 detected | — | 18.041 | 0 |
| Complete discovery | 292/292 | 8.775 | 9.731 | 0 |
| Existing training mutations | 18/18 detected | — | 21.584 | 0 |

Both unittest runs had zero failures, errors and skips. The 16 new tests include 209,673 exact binary64 boundary and neighbor cases against integer-ratio floor arithmetic across three depths. Synthetic CL-006/007 integration also matched the original baseline codes and reconstructions on all 27 designs. The earlier development run of `GIT_OPTIONAL_LOCKS=0 PYTHONPATH=tests .venv/bin/python -B -m unittest -q test_benchmark_adc` passed 16/16 in 0.261 s before refinement of a detector message.

### B5 mutation evidence

A range override or stale policy would change the experiment silently. The [isolated runner](../tests/check_benchmark_mutations.py) therefore checks the specified test and assertion signature for each exact source replacement. Every unmodified control exited 0. Each listed mutant exited 1 through its expected assertion. Unrelated errors do not qualify.

| Fault | Change | Detector | Observed failure |
|---|---|---|---|
| M01 | Disable digest comparison | test_drift_after_warmup | Altered bytes accepted |
| M02 | Ignore approval ID | test_approval_independent_of_digest | Digest-matched null approval accepted |
| M03 | Skip v1 pin | test_drift_after_warmup | Altered v1 accepted |
| M04 | Drop final design | test_grid | Inventory differed |
| M05 | Widen only 16-bit to ±20 | test_common_range | Limits differed |
| M06 | Send internal ties down | test_every_threshold_and_neighbor | Code array differed |
| M07 | Reconstruct at lower edge | test_every_threshold_and_neighbor | Voltage array differed |
| M08 | Skip signal/grid validation | test_wrong_grid | Mismatched metadata accepted |
| M09 | Scale by recording peak | test_no_adaptive_gain | Fixed input code changed |
| M10 | Expose writable codes | test_immutable_and_independent | Write access restored |

The [existing training runner](../tests/check_training_mutations.py) reproduced B01–B18 with control exit 0 and each mutant exit 1. B01 and B02 triggered the secondary roster guard, B03 the missing patient-count rejection, B04 the unexpected decoder count. B05–B07 lost denominator, nesting and replay rejections. B08–B11 changed boundary vectors, worst fraction, RMSE and tolerance enforcement. B12–B14 lost index, predecessor and reserve checks. B15 lost collision protection. B16–B18 lost aggregate, changed-input and tracked-data rejection. These are selected faults, with no comprehensive correctness guarantee.

## CL-008 independent B5 review

**2026-12-30 · AC-01 through AC-27 passed.** The project lead executed V1–V6 on the B5 working tree based on `19d6e97472bef81651ff4dcbadc8e603c4c86ab3`. All verification commands returned zero according to the lead. The following measurements are separate from the initial B5 runs above.

| Lead verification | Result |
|---|---|
| V1–V2 | Dependency consistency passed. Seven fingerprints, both original reports, the training archive, canonical aggregate, provenance and 30 predecessor fingerprints matched. |
| V3 | 182/182 feature tests passed in 4.753 s. |
| V4 | All 27 designs passed independent ADC arithmetic, common-range, dimension and immutability checks. Both targeted mutation campaigns detected every selected fault (10/10 benchmark and 18/18 training). |
| V5 | 292/292 regression tests passed in 8.179 s. |
| V6 | 57/57 protected fingerprints matched. Ten private paths ignored, five modified and five new public files, no staged changes. Whitespace and privacy checks passed. Combined allocation 630,784 bytes and approximately 26.79 GiB free. |

Before recording this review, Codex reproduced the lead's ten-file SHA-256 `db2238e4fb30dbf088e8be3a94af58a8db53dd9b9f734b3544dfab015936f0ad` and protected inventory SHA-256 `77462abfd06673d865206cc9c65e79f5566e0915100e6f50aee7f8ea3d4c66b1`. The first hash identifies the state **before** these documentation edits. The [tested B5 fingerprints](#tested-b5-state) remain unchanged. Read-only checks confirmed both report hashes, replay linkage, canonical aggregate and provenance equality, workload totals and [D-075](decisions.md#d-075-common-benchmark-range) against the saved evidence. No waveform processing or repeat audit was required.

The [scientific limitations](research_record.md#training-audit-and-range-decision) remain. The independent review completed AC-27. Additional active time unreported.

## CL-008 formal acceptance

**2026-12-30 · The project lead formally accepted CL-008, Fixed-range Quantizer and Clipping Audit.** AC-28 completes [all 28 criteria](#cl-008-acceptance-framework). The lead accepted the [D-075 common ±10 mV policy](decisions.md#d-075-common-benchmark-range), verified training audit and replay, [independent B5 results](#cl-008-independent-b5-review) and documented residual clipping. The [training archive](tasks/CL-008-training-audit.json) preserves the original results.

Before recording acceptance, Codex confirmed the reviewed ten-file SHA-256 `ec2f7b685de800cd8afdb6b9c7fab707952227e4ac720a330d6fc39edbdc0f93`. Acceptance updates only documentation. The tested policy, implementation, tests, mutation runner and evidence retain their verified fingerprints. Publication and independent review of the final commit remain pending at this checkpoint. M2 stays open.

## CL-008 publication

The lead confirmed publication and independent public review of `03cddceffb624152cbc2b46e01b452c32f01a73d` on main. The ten published files have combined SHA-256 `29ce3d0ebbd2086909e83cd089225454d24a9fca70e723610fb8cff9e5f09fcd`. The CL-009A baseline check reproduced this digest from Git objects, authenticated the v2 benchmark policy, the archived training aggregate and its 30 predecessor pins, and checked the annotated M1 tag. The previous 292-test result belongs to CL-008.

## CL-009 acceptance framework

**2026-12-30 · Approved.** The project lead approved [D-076–D-085](decisions.md#cl-009-measurement-decisions), the [methods addendum](research_record.md#cl-009-measurement-policy), the four stages below, 13 criteria and 14 proposed mutation cases. Each stage requires separate execution authorization.

| Stage | Scope | Status |
|---|---|---|
| A | Payload arithmetic and specification checks | [Accepted locally](#cl-009a-stage-acceptance). |
| B | Alignment, boundary rules and stage-specific fidelity | [Accepted locally](#cl-009b-stage-acceptance). |
| C | Aggregation and synthetic acquisition integration | [Accepted locally](#cl-009c-stage-acceptance). |
| D | Controlled mutations, regression, independent review and acceptance | [Independent results reconciled](#cl-009d-independent-review). [Feature accepted](#cl-009-formal-acceptance). |

**Review status, 2026-12-31.** AC-01 through AC-12 passed for the approved synthetic scope. The project lead completed AC-13 by explicit acceptance. All 13 criteria are satisfied.

| Criterion | Requirement | Evidence through formal acceptance |
|---|---|---|
| AC-01 | Approved scope, authenticated baseline, frozen expectations and resource gates before code | Established through D including the frozen mutation plan |
| AC-02 | Exact 27-design inventory, duration, payloads, ties, ratios and reference | Local and lead checks passed |
| AC-03 | Distinguish logical payload from storage, communication overhead, cost, power and clinical claims | Documented with a worked example |
| AC-04 | Preserve CL-006–008, D-075, provenance, source and all observations | Single-source construction and synthetic preservation checked |
| AC-05 | Timing, identity, edges, shapes and disjoint windows | Both synthetic executions passed |
| AC-06 | Stage residuals, reference units, denominators and cross terms | Both synthetic executions passed |
| AC-07 | Retained and matched leads with explicit coverage | Both C runs covered 27 designs, individual leads and both matched groups |
| AC-08 | Pooled, per-lead, per-record and undefined-value checks | Both C runs passed pooling, exact distribution and zero-energy checks |
| AC-09 | Reject invalid designs, metadata and signals before publication without data access | A–C rejection checks independently verified within synthetic scope |
| AC-10 | Synthetic integration, feature and regression checks with reconciled inventories | Identical 369/369 test inventories passed in both D runs. Integrated outputs matched |
| AC-11 | Controlled mutations with attributed outcomes and resolved gaps | Each campaign passed 60 controls and detected 20/20 at intended assertions. No exclusions |
| AC-12 | Resources, privacy, fingerprints and reviewed evidence | Both executions within synthetic limits. Original and lead evidence authenticated, 58 public and 30 historical pins preserved |
| AC-13 | Independent lead verification, evidence reconciliation and explicit feature acceptance | Independent verification and review complete. [Explicit project-lead acceptance](#cl-009-formal-acceptance) on 2026-12-31 |

## CL-009A payload checks

**2026-12-31 · Local synthetic verification.** The authenticated [design loader](../src/cardiolens/benchmark_adc.py) supplies the ordered grid to [payload.py](../src/cardiolens/payload.py). The [tests](../tests/test_payload.py) use a literal specification table and rational comparisons. After a session interruption, the two methods documents and both Python files matched their creation checkpoint. No test outcome from the interrupted session was assumed. Static test inventories were recorded before running these commands from the repository root.

```sh
.venv/bin/python -B -m unittest discover -s tests -p 'test_payload.py' -v
(cd tests && ../.venv/bin/python -B -m unittest -v test_config test_acquisition test_benchmark_adc)
```

| Suite | Expected / discovered / passed | Failures / errors / skips | Runner / wall seconds | Exit |
|---|---|---|---|---|
| Payload | 11 / 11 / 11 | 0 / 0 / 0 | 0.007 / 2.325273 | 0 |
| Configuration, acquisition, benchmark ADC | 34 / 34 / 34 (4 + 14 + 16) | 0 / 0 / 0 | 0.256 / 1.138364 | 0 |

Local Darwin arm64, Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1, WFDB 4.3.1. Maximum child-process RSS across the checks was 184,123,392 bytes. An additional specification comparison verified the 27 ordered IDs, all four integer fields and both relative outputs against frozen rational values (0.853320 wall seconds, exit 0). The 408,000 scalar positions sum logical counts across the 27 hypothetical ten-second designs. No cohort signals were read. No new mutation run or complete regression campaign was performed.

| SHA-256 target | Digest |
|---|---|
| Payload implementation | `084ba481fbe3c4b3d8eb2591ffe72dd101cb1f271046c2ef752e39daf8f7b8e9` |
| Payload tests | `6cc36f20d0d38958843353fa7b44400d43809ff789bbfa057a1d90c139351445` |
| Theoretical table | `23b013b7ab20207fc1ba3d39f193d51ec734be7383506f0d0383a2d79b44e51a` |

To reproduce the table digest, serialize the ordered list of rows as compact Python JSON with comma and colon separators, UTF-8 and a final LF. Each row is a list of ID, scalar count, bits/s, recording bits, packed bytes, reference ratio and percent reduction, in that order. Integer fields are exact. Relative checks use the approved 1e−12 absolute and relative tolerances. This fingerprint identifies one representation of computed theoretical values.

The [subsequent lead verification](#cl-009a-independent-review) is recorded separately. Active time unreported. No empirical fidelity, predictive results, feature acceptance or M2 decision.

## CL-009A independent review

**2026-12-31 · Project-lead execution, reviewed by Codex.** The lead reported exit code 0 for each of V1–V6. The exact seven-file inventory reviewed before this log update was `59c910639aea28c5bb6e3eb5ba656e6a5ccd76cac4dc09f3a6815016ff7e462b`. This identifies the tested working files on the [CL-008 publication](#cl-008-publication), distinct from a published CL-009 revision.

| Stage | Lead's independent result |
|---|---|
| V1 | Baseline revision, ten-file publication fingerprint, annotated M1 tag and environment checks passed. |
| V2 | 58/58 protected public files and 30/30 CL-008 predecessors matched. Public inventory SHA-256 `9fbe5e9906e7cb01d26e507d6463cf64dc4f7b81ccdc68d7a374307021ca173c`. |
| V3 | 11/11 payload tests passed in 0.007 s. |
| V4 | 34/34 selected regression tests passed in 0.258 s. |
| V5 | 27/27 designs, 408,000 theoretical scalar positions and the [original table digest](#cl-009a-payload-checks) matched. |
| V6 | All 14 private paths ignored. Allocation 565,248 bytes and 25.275585174560547 GiB free. Whitespace checks passed and staging was empty. |

Codex authenticated the original 45 named test outcomes and both frozen mathematical records. The regression runner differed by 0.002 s between executions. The outcomes agreed. A separate reconstruction from the approved factors and rational ratios reproduced all 27 ordered rows and the same table digest. There are 22 distinct data rates, so indexing solely by rate would lose designs. The lead also reported a matching external recalculation. No successful suite was repeated for this review.

AC-01–03 are supported for A. The payload portions of AC-04, AC-09, AC-10 and AC-12 passed. The lead completed the stage-specific verification and reconciliation portion of AC-13. AC-05–08, AC-11 and outstanding integration, evidence and acceptance gates remain open. No discrepancy requires a method change. Explicit stage acceptance and separate B authorization are pending. No waveform fidelity measurement, mutation execution or M2 decision occurred.

## CL-009A stage acceptance

**2026-12-31 · The project lead formally accepted CL-009A.** All 16 stage-specific checks passed, including the [independent V1–V6 verification](#cl-009a-independent-review), 11/11 payload tests, 34/34 selected regressions and 27/27 theoretical designs. The 16 checks support the stage A portion of the 13 feature criteria. The reviewed seven-file SHA-256 before these acceptance edits was `38e7228aa637e49566ea6a07fabe204eae3b028cc504cf4d7237a544ef858dc1` on the CL-008 base `03cddceffb624152cbc2b46e01b452c32f01a73d`. The [payload implementation, tests and table hashes](#cl-009a-payload-checks) remain fixed.

The lead chose a local checkpoint and deferred publication until overall CL-009 acceptance. Preserve the tested files and their digests across stages. Only stage B single-record synthetic work is newly authorized. No new cohort access, mutation campaign or milestone decision.

## CL-009B single-record fidelity

**2026-12-31 · Implemented and verified locally on invented inputs.** The [methods](research_record.md#cl-009-measurement-policy) and [D-076–D-085](decisions.md#cl-009-measurement-decisions) remain unchanged. The intervening A acceptance documentation gave seven-file SHA-256 `00e419a21e8dc74cac0072088f1290af0f41d6b8e9bcaa5742f1ec4e077a31b0` before adding B code. The A module, tests and theoretical table remain unchanged.

[CL-009B](../src/cardiolens/fidelity.py) accepts one CL-005 source and one authenticated CL-006 design in `measure_fidelity`. CL-005 supplies calibrated mV and canonical metadata but carries no recording identifier. The comparison derives X, A and Q together through the accepted selection, resampling and D-075 ADC interfaces. Callers cannot supply separately obtained A or Q. The caller remains responsible for the identity and calibration of the original source. Channel coverage follows the retained design and explicit compared names. Optional matched channels are II or I, II, V2 when present. No missing lead is inferred.

`align_to_500` produces independent immutable float64 mV samples for evaluation. Straight segments between native knots and the reflected extension estimate unobserved values. They cannot recover lost detail. Sampling is scored against X, native ADC reconstruction against A, combined acquisition against X and the common-grid ADC contribution against U(A). Pointwise signed residuals must reconcile. The full ten seconds remain primary alongside three disjoint windows. Native counts separate endpoints from excursions. The granular and overrange RMS components use all native scalars. No clipped observations are removed.

RMS calculations scale by peak magnitude before squaring. An exactly zero reference returns a null relative value with the reason `zero_reference_energy`. Absolute errors and sample counts remain available. The tolerances of 1e−12 absolute in the reported unit and 1e−12 relative apply to bounded software fixtures. No clinical interpretation is implied.

### Stage B verification

The [fixture suite](../tests/test_fidelity.py) covers ramps, impulses, signed zero, exact knots, tiny and large energies, signed cancellation, matched channels, source preservation, malformed input and a centered impulse with an analytic Kaiser-sinc response. The expected ADC codes use a direct bin formula. The evaluation oracle interpolates from explicit knots. The 32 feature and 88 selected regression identities were specified before production code and matched discovered outcomes.

```sh
.venv/bin/python -B -m unittest discover -s tests -p 'test_fidelity.py' -v
(cd tests && ../.venv/bin/python -B -m unittest -v test_config test_acquisition test_leads test_resampling test_benchmark_adc test_payload)
```

| Local check | Expected / executed / passed | Failures / errors / skips | Runner / wall seconds | Exit |
|---|---|---|---|---|
| Single-record fidelity | 32 / 32 / 32 | 0 / 0 / 0 | 0.080 / 2.312702 | 0 |
| Configuration, acquisition, leads, resampling, benchmark ADC and payload | 88 / 88 / 88 (4 + 14 + 15 + 28 + 16 + 11) | 0 / 0 / 0 | 0.376 / 1.254219 | 0 |

Local Darwin arm64, Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1 and WFDB 4.3.1. Peak child RSS across the suites was 190,611,456 bytes. In a separate ramp check against NumPy interpolation the largest differences at 100, 250 and 500 Hz were 1.1102230246251565e−16, 0 and 0 mV respectively. Repeating +10, −10, +12, −12 mV on II at 500 Hz and 8 bits gave 1,250 samples below range, 1,250 above and 2,500 on the endpoints. Combined RMSE was 1.4420994691442925 mV on all 5,000 observations. This additional synthetic check took 1.346630 wall seconds and exited 0.

| Tested file | SHA-256 |
|---|---|
| Fidelity implementation | `5f740a39bbd776a8a67fb3d458d364028c9ea62d97df59388e6fca21f532fcd7` |
| Fidelity tests | `ae8b694a237b226f0a39e9023172bfca1d52d0933686a2bfc7937e457dc46987` |

The [lead's subsequent execution](#cl-009b-independent-review) is recorded separately. Active lead time unreported. The fixtures provide no empirical ECG fidelity or predictive results. Population summaries, complete grid integration, mutations, overall regression and the M2 decision remain deferred.

## CL-009B independent review

**2026-12-31 · Project-lead execution.** The lead reported six successful stages, each with exit code 0. Before recording this review, Codex reproduced the nine-file working SHA-256 `93927b55b31f955cbcf303f5e844b63a9a29cc4f367a6648b4116c3e0f92a1b6` on the CL-008 base `03cddceffb624152cbc2b46e01b452c32f01a73d`. The [tested B files](#stage-b-verification), [accepted A files](#cl-009a-payload-checks) and their evidence were unchanged.

| Stage | Lead's independent result |
|---|---|
| V1 | Published baseline, M1 tag, interpreter and reserve checks passed. |
| V2 | 58/58 protected public files and 30/30 historical predecessors matched. |
| V3 | 32/32 fidelity tests passed in 0.104 s. |
| V4 | 88/88 selected regressions passed in 0.403 s. |
| V5 | Maximum interpolation differences at 100, 250 and 500 Hz were 1.1102230246251565e−16, 0 and 0 mV. All five clipping fixture metrics matched. |
| V6 | Nine public files, 18/18 exclusions, 692,224 bytes allocated and 26.251605987548828 GiB free. Whitespace passed and staging was empty. |

The lead's 5,000-scalar fixture produced RMSE 1.4420994691442925 mV, MAE 1.0390625000000002 mV, zero bias, peak 2.0390625 mV and defined relative RMS 13.056155130649845%. Codex independently checked the four equally weighted signed residuals −0.0390625, +0.0390625, −2.0390625 and +2.0390625 mV using decimal arithmetic. Reference mean square is 122 mV². The resulting five values agreed within the approved bounds. This is a synthetic check of endpoint and overrange behavior.

The original 120 passing test identities matched the frozen inventory and source definitions. No suite was rerun. The scoring path derives all operands from one source. Recording identity and calibration must still be established upstream. Stage C will need separate error and reference energy totals to pool relative measurements, including zero-reference contributions. This does not change the single-record definitions.

All applicable B technical checks passed. Formal B acceptance is pending. Preserve both stages locally for combined publication after overall acceptance. No authorization for C, D, real data or M2 verification follows from this review.

## CL-009B stage acceptance

**2026-12-31 · The project lead formally accepted stage B** following [independent V1–V6 verification](#cl-009b-independent-review). The two suites passed 32/32 and 88/88 (120/120 total). All 58 protected public files and 30 historical predecessors matched. The reviewed nine-file SHA-256 before the acceptance edits was `a87948d8fe1a809b84cad30946d8c86fb75369285731c12e4ca4fc29d50af5b7`. Only the log had changed since the independent execution. The [original B file hashes](#stage-b-verification) identify the accepted implementation before the authorized internal extension.

Keep A and B local for publication after overall feature acceptance. The lead authorized [C1 and C2](decisions.md#cl-009c-engineering-decisions) for synthetic stage C only. No permission for D, real data or M2 verification follows.

## CL-009C synthetic integration

**2026-12-31 · Implemented and checked locally.** The lead approved C1 and C2. Codex used the sequential workflow. Independent lead execution, review and stage acceptance are pending. The nine-file SHA-256 after acceptance documentation and before extending B was `981ae53ada589b204366603dcadf85f4d51f67e7d8aa4f50d4927d67ab1421d3`. The prior implementation, its tests and earlier evidence remain identifiable by the original hashes. The v4 mathematical and inventory expectations were frozen before implementation at SHA-256 `c8a88798b19d7c56633345379e1d36ff6a99f381f02c4c23fff309640b439269`.

The [single-record scorer](../src/cardiolens/fidelity.py) and [streaming implementation](../src/cardiolens/acquisition_metrics.py) share signed residuals, windows and statistics. Scaled float64 block reductions feed wide rational scalar totals. Merges preserve those reduced values without squaring raw extreme voltages. Division and roots occur at finalization under the [approved definitions](research_record.md#cl-009-measurement-policy). Float64 block rounding remains possible. A record with zero reference energy increments the undefined count and still contributes its errors and denominator. The pooled relative result is undefined only when the entire reference has zero energy.

`aggregate_synthetic` consumes invented sources sequentially. Each input supplies three lead selections, nine direct resamplings and 27 fixed-range ADC reconstructions. Each design has four distinct comparisons and four windows including the primary full interval. Retained, individual, matched II and matched I/II/V2 contribute 27, 144, 27 and 18 channel groups. Overlapping labels never increase the denominator. Identical channels share storage only within a design, comparison and interval. Weights reflect scalar observations, so repeated recordings give a patient greater influence. Retained-channel errors cannot measure information missing from omitted leads.

### Stage C verification

The [32 feature tests](../tests/test_acquisition_metrics.py) and 120 selected regression identities matched the frozen inventory. Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1 and WFDB 4.3.1 on macOS arm64. Both commands exited 0 with no failures, errors or skips. Runner times were 5.011 and 0.487 seconds respectively. Complete command times were 6.529 and 1.645 seconds.

```sh
.venv/bin/python -B -m unittest discover -s tests -p 'test_acquisition_metrics.py' -v
(cd tests && ../.venv/bin/python -B -m unittest -v test_config test_acquisition test_leads test_resampling test_benchmark_adc test_payload test_fidelity)
```

An additional synthetic comparison checked the accepted B implementation against C1 across 27 designs on an invented ramp with excursions. All result fields agreed within the approved numerical requirements. Three invented records with II at 0, +12 and −12 mV and other leads zero took 1.244 seconds in the streaming call. Full retained measurements across designs counted 1,224,000 native scalars and 2,160,000 for each common-grid comparison. The 3,456 ordered report entries hashed to `36e01562f3f71a79741a4552bfcf420cb810ad54cf3db8f818565db4daf62383` using compact sorted-key JSON of key/value pairs. This is a synthetic fixture fingerprint for the tested environment.

Recording summaries sort one series at a time and interpolate at (n−1)p. Empty populations fail. The 2,736 distinct series required 65,664 logical bytes for three sources and 306,432 bytes including array headers and capacity. Observed peak process RSS for the comparison and stream check was 209,059,840 bytes. A hypothetical 17,084-record pass would need 373,934,592 logical bytes for RMSE alone. Capacity, interpreter, libraries, statistics and working arrays may exceed the 512 MiB target together. Reassess before any separately authorized real-data work. No waveform copies were persisted. No clinical or predictive inference follows.

| Tested file | SHA-256 |
|---|---|
| C1 fidelity.py | `6e23cbed979b95bceb6b7e8b3eeae01b98656f119ec71a4836fb3944ce988503` |
| acquisition_metrics.py | `f15c43f7b8c0b01811f03d2e9910183e72a9d34c6e3b19ab771d067705f0dd8f` |
| test_acquisition_metrics.py | `8b29a0b84c747281ba8daf042429f9b5562884cf79accae264c53873cf951168` |

The accepted payload module and both earlier test files are unchanged. Stage D, its 14 mutations and real-data measurements remain deferred. Additional lead time is unreported. M2 remains open.

## CL-009C independent review

**2026-12-31 · Technical review passed. Formal stage acceptance pending.** The project lead reported six successful verification stages with exit codes of 0 on the CL-008 base `03cddceffb624152cbc2b46e01b452c32f01a73d`. Before editing this log, Codex reproduced the 11-file working SHA-256 `fb86caeda18331d9d143d87be7f7dd0b62789a4f61fa4e96275644eeef6f1fbc`. Both verification helpers, [tested C files](#stage-c-verification), the historical B snapshot, accepted A and B tests, four frozen expectation revisions, 58 protected public files and 30 historical predecessor pins matched. The 152 named test methods matched the frozen inventory and original execution records. The review used existing outputs, static inspection and separate scalar arithmetic. No suite or signal pipeline was rerun.

| Observation | Original local execution | Project-lead execution |
|---|---:|---:|
| C feature tests | 32/32 in 5.011 s | 32/32 in 5.019 s |
| Selected regressions | 120/120 in 0.487 s | 120/120 in 0.527 s |
| Archived B versus C1 | 27/27 | 27/27 |
| Three-source streaming time | 1.2436954580480233 s | 1.2462939170072787 s |
| RMSE buffer allocation | 306,432 B | 306,432 B |
| Comparison process peak RSS | 209,059,840 B | 201,424,896 B |

**C1 and C2.** Both public function declarations and all four public result classes match archived B. The numerical comparison covers the bounded fixture at the approved tolerance. The ordered synthetic aggregate digest from both executions was `36e01562f3f71a79741a4552bfcf420cb810ad54cf3db8f818565db4daf62383`. The 216 labelled channel groups reduce to 171 distinct channel sets within their respective designs. Four comparisons and four intervals give 3,456 labels and 2,736 histories. Full retained totals were 1,224,000 native observations and 2,160,000 in each common-grid comparison. Each interval and overlapping reporting scope keeps its own denominator.

For three constant Lead II inputs of 0, +12 and −12 mV, the 500 Hz eight-bit combined residuals from the D-075 bin rule were 5/128, −261/128 and 261/128 mV. All 15,000 observations contributed. One recording had undefined relative error. The pooled reference energy was positive. Pooled RMSE was 1.6650403034880517 mV, MAE 1.3723958333333333 mV, bias +0.013020833333333334 mV, maximum absolute error 2.0390625 mV and relative RMS 16.99374643631072%. Recording median, p95 and maximum RMSE each equalled 2.0390625 mV. Separate unequal-value fixtures verified percentile interpolation.

**Limits and next gate.** The lead reported 36 private exclusions, 876,544 bytes allocated conservatively, 26.240055084228516 GiB free, empty staging and passing whitespace and content screens before this review. The hypothetical 17,084-record histories alone require 356.61 MiB. A separate capacity review is required before any real-data authorization. Recording provenance remains upstream. These synthetic measurements establish no empirical ECG, clinical or classification result.

The 19 applicable technical and verification checks are satisfied through C-19. Evidence review is complete and the explicit lead decision under C-20 remains open. Keep the combined publication strategy. Stage D's 14 approved mutation cases, full regression and sanitized feature archive await separate authorization. No additional mutations have been approved or executed. Additional active time remains unreported. M2 remains open.

## CL-009C stage acceptance

**2026-12-31 · C-20 passed by explicit project-lead acceptance.** [Independent evidence](#cl-009c-independent-review) established 19/19 technical checks, 6/6 independent stages, 32/32 and 120/120 tests (152/152), 27/27 historical compatibility comparisons and 58/58 protected and 30/30 historical matches. The accepted 11-file digest was `ada17dca707a305a6e347a6d5c7c801493fcd627125e8a38bf3107cd3328566b` before these documentation updates.

The lead approved Option A, preserving M01–M14 and adding X1–X6 for C1 and C2 coverage. Stage D is restricted to synthetic verification and evidence. Keep A–C local until combined feature acceptance and publication. No empirical evaluation or M2 decision.

## CL-009D local verification

**2026-12-31 · Synthetic results.** The [proposed evidence archive](tasks/CL-009-metrics.json) contains all test identities, per-case attribution, resource measurements and separate original and lead measurements. The base was `03cddceffb624152cbc2b46e01b452c32f01a73d`. The tested 13-file working inventory before final reporting hashed to `fbc9745463b703ffd4350ac320018f42ca4d3d4033fba59e777f500004df0671`. Accepted modules and tests were preserved.

The original 367 test methods across 20 files were authenticated before adding [two isolated detectors](../tests/test_metrics_verification.py). One controls the native voltage while using the actual ADC to expose exact cancellation. The other tests nonfinite rejection directly, since later conversion could also reject NaN.

Initial isolated discovery omitted the project root and stopped before execution. A second attempt passed 369 tests but exited 1 after the guard flagged 79 opens. An empty disposable fixture reproduced the ambiguous relative directory name used during descriptor-relative cleanup. Running from a temporary working directory with checkout-data and network guards active resolved the issue. Only the clean run counts. All 369 identities passed in 14.507 s (16.087 s command time), no failures, errors, skips, expected failures, unexpected successes or denied operations. Exit 0 and peak RSS 226,312,192 bytes.

The [runner](../tests/check_metrics_mutations.py) freezes each source edit, diff, detector and assertion signature. It copies only implementation modules, configurations and synthetic tests, checks the imported source and discards each temporary copy. Three equivalent controls establish each timeout as the greater of 30 seconds and five times their median. All 60 controls exited 0. All 20 mutants exited 1 at the specified assertion. All timeouts were 30 s. No secondary-guard credits, survivors, equivalent, invalid, timed-out or infrastructure cases. Campaign exit 0 in 136.694 s with child peak RSS 209,371,136 bytes. Detection among evaluable cases was 20/(20+0). This result applies only to the selected faults.

For local reproduction, run the unmodified suite first and stop if it fails or if the plan digest differs from the argument below. Keep detailed traces private.

```sh
GIT_OPTIONAL_LOCKS=0 .venv/bin/python -B -m unittest discover -s tests -v
.venv/bin/python -I -B tests/check_metrics_mutations.py | shasum -a 256
.venv/bin/python -I -B tests/check_metrics_mutations.py --run 15374ec2f4ab07b94435476bc404a41b776eec2bffb7387577e09f5e987621c4
```

Integrated reconciliation exited 0 in 0.956 s. The 27-row theoretical table matched the original fingerprint. The 3,456 labels, 2,736 histories and observation counts reconciled. The suite exercised synthetic integration. Historical B compatibility and the ordered C aggregate were authenticated from prior evidence. See the [approved definitions](research_record.md#cl-009-measurement-policy) and [capacity limitation](#cl-009c-independent-review). Independent D execution, evidence review and overall acceptance remain pending. Additional lead time unreported. M2 remains open.

## CL-009D independent review

**2026-12-31 · Technical evidence reconciled.** The lead reported V1–V6 passed with exit codes of 0. The three independent records authenticated against the supplied SHA-256 values. The [integrated archive](tasks/CL-009-metrics.json) keeps the lead measurements separate from [the original execution](#cl-009d-local-verification). Before reporting these results the 14-file inventory matched `e55e586dba3dae9b63e8ae2bd9111753027b5e0d9697e3bae04bc5357bae758e` and the archive matched `abe1b45a9d0632d5ca163d5c7101425eb1a165adc43d8aeded57490eebfc64a9`. The reviewed archive SHA-256 is `d666d022ac5716b13ff86e3d196de6328e89dbf8d39a52acd770fa8f3af99407`.

| Lead run | Outcome | Time | Peak RSS |
|---|---|---:|---:|
| Regression | 369/369, zero failures, errors, skips, expected failures, unexpected successes or denied operations | 12.942 s runner | 224,231,424 B |
| Mutation campaign | 60 passing controls, 20 intended detections, zero other classifications | 121.321 s wall | 210,993,152 B child peak |
| Integrated reconciliation | Identical output digest | 1.316 s wall | 172,130,304 B launcher child high-water mark |

The review matched all 369 test identities, both sets of 60 isolated controls and all 20 pairs of failure traces after removing temporary directory prefixes. Each mutant exited 1 at the predeclared assertion. The source changes, imports, numerical operands or guard failures and 30-second timeouts reconciled. No incidental failures received credit. Saved evidence was sufficient, so the review did not rerun any campaign.

The selected mutations establish sensitivity to those faults only. D used the accepted C aggregate and historical B comparison evidence. The 356.61 MiB projected history storage excludes other process allocations. A separate resource review and authorization are required before cohort work. No clinical or predictive conclusions follow. The [acceptance framework](#cl-009-acceptance-framework) remains open at AC-13. Combined publication follows formal acceptance. M2 remains open. Lead active time unreported.

## CL-009 formal acceptance

**2026-12-31 · AC-13 passed.** The project lead formally accepted Payload and Waveform Fidelity Metrics after the [independent evidence review](#cl-009d-independent-review). All [13 criteria](#cl-009-acceptance-framework) are satisfied across stages A–D. The lead authorized one combined publication. Publication confirmation remains separate from acceptance.

The reviewed 14-file inventory hashed to `562397c9787b72691691e915d3206e75801816a31743d9354cb5dc4990d952b1`. Only documentation and archive acceptance fields changed after review. The [accepted archive](tasks/CL-009-metrics.json) SHA-256 is `ee9b5e0fdbcad12c7c18209deed3f1500c804fbe85e2dc9b2a21c005c78add0d`. Both 369-test runs and both 20-case campaigns remain the basis of verification.

Acceptance covers theoretical payload and synthetic fidelity software. [Resource and scientific limitations](research_record.md#cl-009-measurement-policy) stand. No empirical waveform evaluation or milestone verification was authorized. M2 remains open.

## CL-009 publication

The lead published stages A–D together at [`ac17bb024da1f2f0cf5915382b5d6dc8e0c1d019`](https://github.com/Janiciete/cardio-lens/commit/ac17bb024da1f2f0cf5915382b5d6dc8e0c1d019). The reported independent publication review reconciled all 14 files, 27 theoretical payload rows and 20 mutation and diff fingerprints. Phase C authenticated the published inventory SHA-256 `76f2a0f9c4c47042daf18e7d07e44ce74f4c57ec6393a14ebf497e42bab096c2`. The earlier review inventory remains a separate checkpoint.

## M2 Acquisition verification

**2027-01-01 · 26/26 satisfied.** The project lead completed phases A–J on the published CL-009 revision, reviewed the 25 technical and scientific criteria, and formally accepted M2 under M2-26. See [D-086](decisions.md#m2-acquisition-acceptance), the [research limits](research_record.md#m2-acquisition-review) and the [criterion-by-criterion archive](tasks/M2-acquisition-verification.json).

| Phase | Evidence and result |
|---|---|
| A | Verified the published revision and parent, clean checkout, preserved annotated M1 tag, storage and 14 CL-009 files. |
| B | Python 3.11.15 on Darwin arm64. All eight imports and 62 dependency pins matched. Dependency consistency passed. |
| C | Authenticated six historical publications covering CL-006–009, 52 source/configuration and 13 public evidence fingerprints, 58 protected files and 30 predecessor fingerprints. |
| D | Fresh guarded regression passed 369/369 across 21 files with the frozen test identities. No failures, errors, skips, expected failures, unexpected successes or denied operations. Runner time 13.276 s, wall time 14.943 s. |
| E | Verified 27 designs and nine native grids, 408,000 exact ADC comparisons and three signed-zero selection and bypass checks each. Stopband attenuation was 87.75646 and 87.83148 dB at the 100 and 250 Hz targets. |
| F | Fresh synthetic integration checked 432 metric sets, 3,456 populations and 2,736 distinct RMSE histories. Payload and synthetic aggregate hashes matched. |
| G | Authenticated the original training audit and replay against the common ±10 mV decision. No new cohort execution. |
| H | Authenticated 38 R1, 18 training, 10 benchmark and 20 metrics cases. All 86 selected defects were detected in the accepted campaigns. No reruns. |
| I | Resource limits, research preservation, privacy and repository checks passed. The lead confirmed local-only handling, protected scope, no additional infrastructure expenditure and no unresolved issue. |
| J | The lead reported six successful final commands including two independent reconciliations. The review authenticated the chain and draft, recalculated scientific checks and satisfied M2-25. |

### Verification incidents and qualifications

- **M2-E-01.** The original E3 exited 1 after serialization lost a negative-zero sign in the fixture. The approved revised probes checked both signs before selection and compared bytes and sign bits across all three subsets. No production or tolerance change was needed.
- **Phase I screening.** A draft check exited 1 on a legitimate exclusion rule. The corrected screen recognized the reviewed rule and retained credential checks.
- **M2-I-01.** The lead reported exit 1 after entering mixed-case confirmation. The exact-input guard ran before checkpoint creation. The retry recorded all four confirmations. No partial checkpoint was found. The first attempt has no separate terminal capture.
- **Mutation evidence.** The earlier 25/38 and 17/18 attempts remain distinct from accepted results. Review reconstructed 66 source and diff fingerprint pairs. The remaining 20 also had runtime fingerprints. Secondary guards caught B01 and B02. The corrected B04 detector identified an unexpected synthetic decode. These selected cases cannot establish comprehensive correctness.

The verification session spanned 62,515.187 seconds through the Phase J recording. Project-lead active time remains unreported. The lead made the scientific decisions, executed the checks and accepted their limitations. AI assistance supported verification tooling, reconciliation and documentation.

The accepted [archive](tasks/M2-acquisition-verification.json) SHA-256 is `f97a02c06672e31d26713853f8b07143ef544646ed1ec646a6a73eadd70b92f8`. The lead approved a combined documentation and evidence publication with annotated tag `v0.3.0-m2`. This entry records acceptance only. Publication confirmation is a separate step.
