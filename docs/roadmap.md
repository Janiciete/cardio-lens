# CardioLens roadmap

The starter is public and all three learning sections are approved. [CL-001 local checks](project_log.md#cl-001-local-verification) passed and await lead acceptance. Colab verification and the M0 gate remain open. No data acquisition, model training or experimental evaluation yet. The lead reported 6 of the original 48 active hours, leaving a flexible target of 42 hours. See the project log for the original allocation.

Future features require separate approval. Split any row further if it exceeds 30–90 minutes of project-lead active work.

| Milestone | Proposed task | Acceptance / dependency |
|---|---|---|
| M0: Foundation | CL-001 — Verify local repo, Python environment and starter config | Installed interpreter and dependency versions recorded, starter checks run; no data required |
| M0 | CL-002 — Verify Colab setup against the published starter | Record a matching commit and reproducible Colab environment. The lead retains Git control and the open license decision (D-024). |
| M1: Data | CL-003 — Document and verify PTB-XL acquisition and provenance | Dataset version, citations, expected paths and record manifest |
| M1 | CL-004 — Diagnostic label mapping and audit | Exact five-class order; invalid/unknown codes, exclusions, contradictions and prevalence reported |
| M1 | CL-005 — Patient-disjoint partitions and waveform ingestion | Verify patient independence; correct units, lead names/order, shape, sampling and fold counts |
| M2: Acquisition | CL-006 — Lead selection and configuration enumeration | 27 unique configurations and reproducible lead selection |
| M2 | CL-007 — Anti-aliased resampling | Correct rate, duration, shape and tests for synthetic signals |
| M2 | CL-008 — Fixed-range quantizer and clipping audit | Explicit bin/boundary rule; training-only range assessment; error and clipping reports |
| M2 | CL-009 — Payload and waveform fidelity metrics | Reference and raw data-rate arithmetic; distinction from physical storage/cost |
| M3: ML | CL-010 — Feature extraction and fit/transform pipeline | Deterministic features, missing feature handling, no leakage |
| M3 | CL-011 — Multi-label RF and prevalence baselines | Independent class models; unweighted and class-weighted comparison |
| M3 | CL-012 — Evaluation metrics and validation-only threshold selection | Per-class metrics and proper handling of undefined cases |
| M4: Experiments | CL-013 — Pilot benchmark and run manifests | Reproducible seed/config/environment and resource estimate |
| M4 | CL-014 — Validation grid experiments and Pareto analysis | Fair comparison, explicit objective directions and saved results |
| M4 | CL-015 — Preselected finalist test evaluation/uncertainty | Test fold remains locked until finalist decisions recorded |
| M4 optional | CL-016 — Lightweight 1D CNN or noise stress | Only after required RF baseline; separate approved scope and time check |
| M5: Platform | CL-017 — Functional Streamlit dashboard and results loading | Interactive engineering comparisons; no personal medical uploads/diagnosis |
| M5 | CL-018 — Deployment readiness and approved demo data | Reproducible artifact loading; software limitations visible |
| M6: Portfolio | CL-019 — UI/UX refinement | Original design, visual clarity, accessible interaction after working platform |
| M6 | CL-020 — Final verification, research write-up, demo | Verified methods, evidence, remaining limitations and clear reproducibility instructions |

## Milestone gates

- **M0**: local dependency/environment and smoke checks; Colab verification independently.
- **M1**: actual dataset counts, eligible labels, patient disjointness, waveform units/shape (no benchmark before this).
- **M2**: signal-processing unit/integration checks, training clipping audit, grid and resource math.
- **M3**: model workflow and metrics checks on controlled fixtures/pilot; no test-fold tuning.
- **M4**: run reproducibility, validation-only selection, held-out finalist report, assumptions and uncertainty.
- **M5**: local app functionality and deployment smoke tests (separate environments).
- **M6**: regression checks, usable research demo, verified documentation, honest contribution disclosure.

Feature acceptance is not milestone verification. Record actual evidence before marking a gate passed.
