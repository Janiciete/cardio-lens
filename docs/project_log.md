# Development log

## Status

Phase 1 — Research MVP. Current milestone: repository initialization and environment setup.

- [x] Product vision and constraints established.
- [x] Research scope approved: multi-label five-superclass classification, research reproducibility, local + Colab.
- [x] Focused literature review and protocol approved.
- [x] Initial repository scaffold prepared with AI assistance.
- [x] All 15 curriculum lessons approved.
- [x] Feature-driven development workflow and research records prepared.
- [ ] CL-001: verify local environment and starter checks.
- [ ] Project lead creates first Git commit and publishes GitHub repository.
- [ ] Local dependency environment and smoke tests verified by project lead.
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

## Next task

CL-001: inspect the starter folder and verify the local Python environment with the project lead's approval. Then, after license choice, the lead will publish the public repository and verify Colab separately in CL-002. No Git commit or remote is included in the starter archive. Dataset work begins after the foundation gate.

## Starter v2 verification (2026-12-26, preparation environment)
- `python -m unittest discover -s tests -v`: 4 passed, 0 failures. Tests cover configured fold sets, factorial grid/lead sets, reference raw rate, and ADC bounds. They do not test actual patients, signals, RF performance, or application behavior.
- A separate standard-library sanity check confirmed the class-weight choices and deferred synthetic data in the JSON, and the shared instruction files are present.
- Local VS Code, installed scientific dependencies and Colab remain unverified. No model/data/application tests have been run.
