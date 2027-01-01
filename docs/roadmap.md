# CardioLens roadmap

The starter is public and all three learning sections are approved. The lead accepted [CL-001](project_log.md#cl-001-local-verification) and [CL-002](project_log.md#accepted-hosted-run). [M0 Foundation](project_log.md#m0-foundation-verification) passed on 2026-12-26. The lead accepted [CL-003](project_log.md#cl-003-evidence-review) on 2026-12-26 and both [CL-004](project_log.md#cl-004-evidence-review) and [CL-005](project_log.md#cl-005-evidence-review) on 2026-12-27. The lead formally accepted [M1 Data](project_log.md#m1-data-verification) on 2026-12-27. The lead formally accepted [M2 Acquisition](project_log.md#m2-acquisition-verification) on 2027-01-01. Model training and predictive evaluation have yet to begin. The 42-hour estimate dates to the curriculum checkpoint. Additional active hours were unreported.

Future features require separate approval. Split any row further if it exceeds 30–90 minutes of project-lead active work.

| Milestone | Proposed task | Acceptance / dependency |
|---|---|---|
| M0: Foundation | CL-001 — Verify local repo, Python environment and starter config | Accepted by the lead. Local evidence recorded and implementation published at `03ca886`. |
| M0 | CL-002 — Verify Colab setup against the published starter | Accepted 2026-12-26. [Run cl-002-dxyzo07y](tasks/CL-002-colab-verification.json) passed against `03ca886`. [Snapshot](../requirements-colab.txt) reviewed. |
| M1: Data | CL-003 — Document and verify PTB-XL acquisition and provenance | Accepted 2026-12-26. [All 17 criteria satisfied](project_log.md#cl-003-evidence-review). [Aggregate evidence](tasks/CL-003-ptb-xl-provenance.json) archived. |
| M1 | CL-004 — Diagnostic label mapping and audit | Accepted 2026-12-27. [All 20 criteria passed](project_log.md#cl-004-evidence-review). [Policies](decisions.md#cl-004-diagnostic-labels) unchanged. [Aggregate audit](tasks/CL-004-label-audit.json) archived. |
| M1 | CL-005 — Patient-disjoint partitions and waveform ingestion | Accepted 2026-12-27. [All 24 criteria passed](project_log.md#cl-005-evidence-review). [Decisions](decisions.md#cl-005-partitions-and-original-waveforms) unchanged. [Aggregate evidence](tasks/CL-005-dataset-verification.json) archived. |
| M2: Acquisition | CL-006 — Lead selection and configuration enumeration | Accepted 2026-12-28 and [published at 984cf08](project_log.md#cl-006-publication). [All 22 criteria passed](project_log.md#cl-006-evidence-review) for the [27 planned designs](tasks/CL-006-acquisition-design.json) and synthetic lead selection. |
| M2 | CL-007 — Anti-aliased resampling | Accepted 2026-12-28 and [published at 5e53bde](project_log.md#cl-007-publication). [All 24 criteria passed](project_log.md#cl-007-evidence-review). [Aggregate evidence](tasks/CL-007-resampling.json) archived. |
| M2 | CL-008 — Fixed-range quantizer and clipping audit | [Phase A](project_log.md#cl-008a-evidence-review) passed AC-01 through AC-19. The lead [accepted R1](project_log.md#cl-008a-r1-formal-acceptance) on 2026-12-29, 14/14. The [combined checkpoint](project_log.md#cl-008ar1-publication) was published at `9011233`. [Phase B synthetic review](project_log.md#cl-008b-independent-evidence-review) satisfied 13/13 software criteria. The lead [accepted the software](project_log.md#cl-008b-software-acceptance) on 2026-12-30. The lead published `19d6e97` and completed the [training audit and replay](tasks/CL-008-training-audit.json). [D-075](decisions.md#d-075-common-benchmark-range) approves ±10 mV for all designs. [Independent B5 verification](project_log.md#cl-008-independent-b5-review) passed. [Formally accepted 2026-12-30](project_log.md#cl-008-formal-acceptance), 28/28 criteria satisfied. |
| M2 | CL-009 — Payload and waveform fidelity metrics | [Formally accepted 2026-12-31](project_log.md#cl-009-formal-acceptance), 13/13 criteria satisfied. The lead [published A–D together at `ac17bb0`](project_log.md#cl-009-publication). [Evidence](tasks/CL-009-metrics.json) covers theoretical payload and synthetic fidelity only. |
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

- **M0** passed on 2026-12-26. The [formal verification record](project_log.md#m0-foundation-verification) covers the local test suite, archived Colab run, source and configuration checks, snapshot reconciliation and repository review.
- **M1** passed on 2026-12-27. The [integrated evidence](tasks/M1-data-verification.json) covers CL-003 through CL-005, 127 passing tests, all 12 scientific safeguards and all 26 milestone criteria. The lead accepted the [scope and limitations](research_record.md#m1-data-review) and published the record at `d27bd90` with annotated tag `v0.2.0-m1`.
- **M2 Acquisition** passed on 2027-01-01. [All 26 criteria](tasks/M2-acquisition-verification.json) cover CL-006 through CL-009. Fresh verification included 369 tests and 27 synthetic designs. The review authenticated the existing training-only range audit, replay and 86 targeted mutation cases. [Empirical fidelity](research_record.md#m2-acquisition-review) requires a separate capacity assessment and authorization. M3 requires its own approval.
- **M3**: model workflow and metrics checks on controlled fixtures/pilot; no test-fold tuning.
- **M4**: run reproducibility, validation-only selection, held-out finalist report, assumptions and uncertainty.
- **M5**: local app functionality and deployment smoke tests (separate environments).
- **M6**: regression checks, usable research demo, verified documentation, honest contribution disclosure.

Feature acceptance is not milestone verification. Record actual evidence before marking a gate passed.
