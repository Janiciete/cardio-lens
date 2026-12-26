# Research and engineering decision register

This is the canonical record of decisions, not a transcript of conversations. IDs remain stable. Record new decisions with date, alternatives, rationale, lead approval, and verification/evidence. Preserve superseded decisions and explain changes rather than silently overwriting them.

“Approved” denotes a scope/method decision, not scientific validation. Earlier decisions are dated by project phase because exact approval dates were not recorded here.

| ID | Decision (and alternatives considered) | Rationale | Status / evidence |
|---|---|---|---|
| D-001 | Software-only ECG device-design exploration; not a diagnostic app or hardware prototype | No physical equipment available; prioritize engineering performance/resource trade-offs | Approved at discovery; retrospective simulation only |
| D-002 | PTB-XL v1.0.3; use 500 Hz source, not the low-resolution source | Standardized annotated ECG dataset with recommended patient folds; higher-resolution source enables controlled degradation | Approved; verify source manifest, units and counts in M1 |
| D-003 | Five diagnostic superclasses, multi-label, not a single mutually exclusive class | A recording may have multiple diagnostic findings; preserves co-occurrence | Approved; map/audit in M1 |
| D-004 | Folds 1–8 training, 9 validation, 10 test; verify patient separation | Avoid leakage and select designs without tuning to held-out data | Planned protocol approved; actual separation pending |
| D-005 | 1/3/12 lead sets (II; I, II, V2; conventional 12), 100/250/500 Hz, 8/12/16 bits | Factorial grid enables controlled comparisons; not electrode count or physical circuit validation | Planned protocol approved; 27 configurations; verify in M2 |
| D-006 | Fixed input-referred ADC range, training-only clipping check; initial ±10 mV | Fair bit-depth comparisons, preserves physical amplitude; reject record-by-record scaling before quantization | Fixed-range approach approved; numeric range provisional; audit before benchmark |
| D-007 | Anti-alias before resampling; proposed polyphase resampling and uniform midrise quantizer | Avoid aliasing; explicit quantization error and clip handling | Protocol specifies principles; implementation details to confirm before CL-007/008 |
| D-008 | Preserve unmodified source and use simulated 12-lead/500 Hz/16-bit reference separately | Requantizing source is not identical to original digitization; separates simulation effects | Planned protocol; validate implementation |
| D-009 | Feature-based multi-label RF required; prevalence baseline; CNN 1D optional | Practical, interpretable baseline; richer learned features if time/resources permit | Approved; exact features/hyperparameters and CNN subset open |
| D-010 | Unweighted and balanced per-label RF baselines; defer SMOTE/ADASYN and synthetic training data | Class imbalance requires comparison, while synthetic examples in multi-label ECG may distort labels/morphology | Explicitly approved after Lesson 1.5; actual performance pending |
| D-011 | Primary macro-AUROC and raw packed rate; additional per-label metrics, waveform fidelity and feasible latency/size | Compare discrimination and resource proxy; do not obscure individual classes | Planned protocol; metric edge cases and thresholds to specify on validation |
| D-012 | Pareto analysis using validation outcomes, then preselected finalists tested on fold 10 | Avoid selection leakage; quantify trade-offs without asserting universal optimum | Planned protocol; finalize finalists before test access |
| D-013 | Reproducibility and research depth before optional features; noise experiments deferred | Avoid unverified complexity and unsupported conclusions | Approved priority; log any reduction to grid before full runs |
| D-014 | Local coding + Colab compute; GitHub repository public from start | Practical compute split, public reproducible work, owner-controlled history | Approved. [Starter published on GitHub](https://github.com/Janiciete/cardio-lens) as confirmed by the lead on 2026-12-26. See [CL-001](project_log.md#cl-001-local-verification) for local evidence. Colab pending. |
| D-015 | Streamlit first, design refinement after functioning platform; reusable research code separate from UI | Enables reliable demo and future frontend replacement | Approved platform priority; modular structure proposed |
| D-016 | Raw ECG and large model artifacts excluded from Git, compact results/provenance tracked | Avoid data redistribution and repository bloat; enable reproducible downloads/runs | Starter convention; confirm release artifacts and trusted model loading later |
| D-017 | Public interpretation is research-only, no clinical/device safety or actual cost/energy conclusions | Simulation and classification outcomes are not hardware/clinical validation | Approved scope boundary; apply to documentation and UI |
| D-018 | Python 3.11 or 3.12 with the [scientific, visualization and testing dependencies](../requirements.txt), unittest and optional PyTorch. Use an isolated environment with a local version snapshot. | Installed 3.11.15 meets the requirement. Default 3.14.6 falls outside it. Keeping general version ranges lets other platforms resolve compatible packages. | Lead approved CL-001 on 2026-12-26. [Local checks](project_log.md#cl-001-local-verification) passed on macOS arm64. Python 3.12 and Colab remain untested. |
| D-019 | Use the public [development workflow](development_workflow.md) across tools, initially with Codex. Keep assistant-specific instructions and detailed notes private. | Contributors can follow the workflow with the published files alone | Approved workflow. Lead confirmed privacy requirements for CL-001 on 2026-12-26. |
| D-020 | Review/approve before and after each feature; 30–90 active minutes; 3–4-minute learning report | Scope control, understanding and interview readiness | Approved final workflow |
| D-021 | Feature implementation first, formal milestone-level testing; narrow safety/consistency checks as warranted | Batches verification without hiding untested behavior | Approved milestone strategy; feature-level checks proposed as safeguard |
| D-022 | Lead personally commits/pushes; public concise research records, private detailed AI interactions; honest AI assistance disclosure | Maintains ownership of decisions, privacy and accurate contributions | Approved final workflow; no AI Git writes |
| D-023 | Original 48-hour target; 6 active hours reported, 42 remaining flexible for research quality | Prioritize sound work over rushed completeness; no invented stage totals | Approved final workflow |
| D-024 | Software license | Public repository visibility is distinct from permission to reuse source; dataset license separate | Open. The starter was published before the planned license choice. The lead has yet to select a software license. |

## How to add a decision
Record date/phase, ID, question, alternatives and trade-offs, chosen approach, approval by project lead, verification plan, actual evidence/status and any superseded decision. Minor code refactors without a meaningful trade-off need not get separate decision IDs; material assumptions, exclusions, metric changes, experimental outcomes and deviations do.

## Open research choices
- Actual label eligibility/audit, diagnostics mapping and split checks.
- Quantizer implementation/boundary rules and final training-validated range; precise resampling behavior.
- Feature set, model parameters, class threshold policy, undefined metrics, validation selection and pilot resource budget.
- Finalists, uncertainty strategy, optional CNN/noise experiment scope and deployment artifact policy.
- Colab dependency versions and software license.
