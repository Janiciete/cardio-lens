# Research and engineering decision register

This is the canonical record of decisions, not a transcript of conversations. IDs remain stable. Record new decisions with date, alternatives, rationale, lead approval, and verification/evidence. Preserve superseded decisions and explain changes rather than silently overwriting them.

“Approved” denotes a scope/method decision, not scientific validation. Earlier decisions are dated by project phase because exact approval dates were not recorded here.

| ID | Decision (and alternatives considered) | Rationale | Status / evidence |
|---|---|---|---|
| D-001 | Software-only ECG device-design exploration; not a diagnostic app or hardware prototype | No physical equipment available; prioritize engineering performance/resource trade-offs | Approved at discovery; retrospective simulation only |
| D-002 | PTB-XL v1.0.3; use 500 Hz source, not the low-resolution source | Standardized annotated ECG dataset with recommended patient folds; higher-resolution source enables controlled degradation | [Source files and recording counts checked](project_log.md#cl-003-evidence-review). [CL-005 checked waveform units and sampling](research_record.md#cl-005-structural-results). [M1 accepted](#m1-data-acceptance). |
| D-003 | Five diagnostic superclasses, multi-label, not a single mutually exclusive class | A recording may have multiple diagnostic findings; preserves co-occurrence | [Mapping and audit verified](project_log.md#cl-004-evidence-review) under D-032 through D-037. |
| D-004 | Folds 1–8 training, 9 validation, 10 test; verify patient separation | Avoid leakage and select designs without tuning to held-out data | [Zero pairwise patient-ID overlaps](research_record.md#cl-005-structural-results) in both cohorts. [M1 accepted](#m1-data-acceptance). |
| D-005 | 1/3/12 lead sets (II; I, II, V2; conventional 12), 100/250/500 Hz, 8/12/16 bits | Factorial grid enables controlled comparisons; not electrode count or physical circuit validation | Planned protocol approved; 27 configurations; verify in M2 |
| D-006 | Fixed input-referred ADC range, training-only clipping check; initial ±10 mV | Fair bit-depth comparisons, preserves physical amplitude; reject record-by-record scaling before quantization | [D-075](#d-075-common-benchmark-range) confirms ±10 mV after the training audit. |
| D-007 | Anti-alias before resampling and use uniform midrise quantization | Avoid aliasing and make reconstruction and saturation explicit | [CL-007 resampling](#cl-007-anti-aliased-resampling), [candidate comparison](#cl-008a-quantization) and [common range](#d-075-common-benchmark-range) approved. |
| D-008 | Preserve unmodified source and use simulated 12-lead/500 Hz/16-bit reference separately | Requantizing source is not identical to original digitization; separates simulation effects | Planned protocol; validate implementation |
| D-009 | Feature-based multi-label RF required; prevalence baseline; CNN 1D optional | Practical, interpretable baseline; richer learned features if time/resources permit | Approved; exact features/hyperparameters and CNN subset open |
| D-010 | Unweighted and balanced per-label RF baselines; defer SMOTE/ADASYN and synthetic training data | Class imbalance requires comparison, while synthetic examples in multi-label ECG may distort labels/morphology | Explicitly approved after Lesson 1.5; actual performance pending |
| D-011 | Primary macro-AUROC and raw packed rate; additional per-label metrics, waveform fidelity and feasible latency/size | Compare discrimination and resource proxy; do not obscure individual classes | Planned protocol; metric edge cases and thresholds to specify on validation |
| D-012 | Pareto analysis using validation outcomes, then preselected finalists tested on fold 10 | Avoid selection leakage; quantify trade-offs without asserting universal optimum | Planned protocol; finalize finalists before test access |
| D-013 | Reproducibility and research depth before optional features; noise experiments deferred | Avoid unverified complexity and unsupported conclusions | Approved priority; log any reduction to grid before full runs |
| D-014 | Local coding + Colab compute; GitHub repository public from start | Practical compute split, public reproducible work, owner-controlled history | [Public starter](https://github.com/Janiciete/cardio-lens) confirmed by the lead on 2026-12-26. [CL-001](project_log.md#cl-001-local-verification) accepted and published. [CL-002](project_log.md#accepted-hosted-run) accepted under D-025. |
| D-015 | Streamlit first, design refinement after functioning platform; reusable research code separate from UI | Enables reliable demo and future frontend replacement | Approved platform priority; modular structure proposed |
| D-016 | Raw ECG and large model artifacts excluded from Git, compact results/provenance tracked | Avoid data redistribution and repository bloat; enable reproducible downloads/runs | [CL-003 aggregate evidence](tasks/CL-003-ptb-xl-provenance.json) archived. Raw files remain ignored. Model handling remains future work. |
| D-017 | Public interpretation is research-only, no clinical/device safety or actual cost/energy conclusions | Simulation and classification outcomes are not hardware/clinical validation | Approved scope boundary; apply to documentation and UI |
| D-018 | Python 3.11 or 3.12 with the [scientific, visualization and testing dependencies](../requirements.txt), unittest and optional PyTorch. Use an isolated environment with a local version snapshot. | Installed 3.11.15 meets the requirement. Default 3.14.6 falls outside it. Keeping general version ranges lets other platforms resolve compatible packages. | Lead accepted CL-001 on 2026-12-26. [Local checks](project_log.md#cl-001-local-verification) passed on macOS arm64. [Colab checks](project_log.md#accepted-hosted-run) passed on Python 3.12.16, Linux x86_64. |
| D-019 | Use the public [development workflow](development_workflow.md) across tools, initially with Codex. Keep assistant-specific instructions and detailed notes private. | Contributors can follow the workflow with the published files alone | Approved workflow. Lead confirmed privacy requirements for CL-001 on 2026-12-26. |
| D-020 | Review/approve before and after each feature; 30–90 active minutes; 3–4-minute learning report | Scope control, understanding and interview readiness | Approved final workflow |
| D-021 | Feature implementation first, formal milestone-level testing; narrow safety/consistency checks as warranted | Batches verification without hiding untested behavior | Lead authorized formal M0 verification after accepting both features. [M0 passed on 2026-12-26](project_log.md#m0-foundation-verification) for environment compatibility and configuration checks. |
| D-022 | Lead personally commits/pushes; public concise research records, private detailed AI interactions; honest AI assistance disclosure | Maintains ownership of decisions, privacy and accurate contributions | Approved final workflow; no AI Git writes |
| D-023 | Original 48-hour target; 6 active hours reported, 42 remaining flexible for research quality | Prioritize sound work over rushed completeness; no invented stage totals | Approved final workflow |
| D-024 | Software license | Public repository visibility is distinct from permission to reuse source; dataset license separate | Open. The starter was published before the planned license choice. The lead has yet to select a software license. |
| D-025 | For CL-002, verify the full CL-001 commit on a hosted CPU runtime. Install from the general requirements into a fresh virtual environment and pair the report and snapshot by run ID. Stop on unsupported Python. | Following a moving branch or reusing installed packages could obscure changes. A fresh run costs setup time and avoids stale results. The macOS pins remain platform-specific. | Lead approved CL-002 on 2026-12-26 and requested host pip targeting the new environment after `ensurepip` failed. Pinning pip 26.3.1 matches CL-001 and avoids installer drift. Lead accepted [run cl-002-dxyzo07y](project_log.md#accepted-hosted-run) after review on 2026-12-26. |
| D-026 | Close M0 using fresh local checks and the accepted hosted run. Retain separate snapshots instead of forcing identical package versions. | The source inputs matched, direct versions satisfied the approved ranges and both environments passed the same checks. Numerical agreement needs experimental evidence. | Lead authorized the gate. [M0 passed on 2026-12-26](project_log.md#m0-foundation-verification). CL-003 requires separate approval. |
| D-027 | The lead alone stages, commits, tags and publishes. Assistants inspect read-only and prepare the [manual handoff](development_workflow.md#git-and-handoff) for each approved feature and milestone. | Keeps control of publication and final privacy checks with the lead. The one-time M0 exception to D-022 ended with that release. | Lead confirmed 2026-12-26. Existing acceptance and milestone gates remain in force. |
| D-028 | Apply the [four dimensions of AI fluency](development_workflow.md#ai-fluency-in-practice) and preserve dated private learning records alongside conversational reviews. Compare external services with local and Colab options during planning. | Preserve independent engineering judgment and assess service costs, data handling and reproducibility before adoption. | Lead approved 2026-12-26. External service actions require explicit approval under the [service assessment](development_workflow.md#service-assessment). |
| D-029 | Acquire complete PTB-XL 1.0.3 locally from PhysioNet. Preserve both resolutions, use only the 500 Hz originals for research and keep downloads under ignored `data/`. Require local-only confirmation, 16 GiB initially free, a 6 GiB estimated budget and a 10 GiB reserve. | The complete release supports inventory reconciliation. Same-filesystem staging avoids duplicate extraction. Local capacity appears sufficient, so cloud infrastructure and new dependencies are deferred. | Lead approved CL-003 scope on 2026-12-26. The lead [accepted CL-003](project_log.md#cl-003-evidence-review) after successful execution and offline verification following the ZIP redirect fix. D-002 and D-024 remain unchanged. |
| D-030 | Verify all published per-file SHA-256 entries and both resolutions against metadata paths. Record the independently fetched index fingerprint, local ZIP fingerprint, script fingerprint, base Git revision and working-tree state. | Counts alone can miss corruption. A local ZIP digest cannot establish publisher identity. A revision alone omits uncommitted work. Retain reviewed aggregate evidence only. | Lead approved 2026-12-26. [Both reports](tasks/CL-003-ptb-xl-provenance.json) agree. Independent local review confirmed every publisher-listed hash and the two reports’ linkage. [Lead accepted CL-003 on 2026-12-26](project_log.md#cl-003-evidence-review). |
| D-031 | Keep technical learning reports and prepare multiple-choice topics for every completed feature. The lead decides acceptance on technical evidence. After personal publication, the lead requests repository verification and assessment in a separate conversation. | Separating feature acceptance from assessment avoids treating a successful implementation as evidence of individual understanding. Keep results, misconceptions and study recommendations private. | Lead approved 2026-12-26, starting with CL-003. [Assessment workflow](development_workflow.md#learning-assessment-after-publication) supplements D-020 and D-028. |

### CL-004 diagnostic labels

The lead approved these six policies on 2026-12-27 before the first real label audit. They implement D-003 and D-004. See the [protocol](research_protocol.md#diagnostic-label-policy) and [verification record](project_log.md#cl-004-diagnostic-label-audit). On the same day the lead [accepted CL-004](project_log.md#cl-004-evidence-review) after reviewing the [aggregate evidence](tasks/CL-004-label-audit.json) and [training annotations](research_record.md#cl-004-training-annotation-review). All six policies and recording eligibility decisions remain unchanged. The 353 NORM overlaps are review flags. Clinical consistency remains unadjudicated.

| ID | Approved policy | Rationale and alternative considered |
|---|---|---|
| D-032 | Map eligible diagnostic statements by presence at any finite numeric likelihood in [0, 100]. Audit zero (unknown), intermediate and 100 separately. No weighting or likelihood features. | A positive-only rule would discard explicit annotations of unknown likelihood. A confidence threshold would change the cohort. |
| D-033 | Ignore unknown codes for mapping, retain other valid labels and flag unknown occurrences for investigation before acceptance. | Dropping the whole recording could suppress valid evidence. |
| D-034 | Keep explicit NORM alongside other diagnostic classes and flag the combination for review. | Removing one label or the recording would impose an unapproved precedence rule. |
| D-035 | Quarantine malformed annotations and invalid records. Resolve and document every case before acceptance. | Treating parse failures as negative labels or ordinary exclusions would hide data problems. |
| D-036 | Unresolved invalid or missing diagnostic superclass mappings block verification, including errors in unused diagnostic entries. | Ignoring them would silently alter the mapping vocabulary. |
| D-037 | Apply the same frozen rules to every recording. Reconcile structure and eligibility globally. Restrict label statistics, including prevalence, co-occurrence and contradiction summaries, to folds 1–8. | Pooled label statistics could expose information from validation fold 9 or held-out fold 10. No tuning or policy revision using those distributions. |

### CL-005 partitions and original waveforms

The project lead approved D-038 through D-045 on 2026-12-27 before real-data execution. These implement D-002, D-004 and D-008 under protocol v1.2. The CL-004 cohort and label policies remain frozen. The lead [accepted CL-005](project_log.md#cl-005-evidence-review) on 2026-12-27 after reviewing the [structural results and limitations](research_record.md#cl-005-structural-results). All eight decisions stand after the [M1 review](#m1-data-acceptance).

| ID | Approved decision | Reason and alternative considered |
|---|---|---|
| D-038 | Canonicalize positive integer patient IDs exactly, including equivalent decimal forms with zero fractional part. Reject invalid values. | Literal strings can split one identity. Floating-point conversion, rounding or imputation can merge people. |
| D-039 | Check all source rows and the eligible cohort separately. Require one publisher fold per patient and zero pairwise partition overlaps. Cross-check sets against a fresh source assignment map. | Checking only eligible rows or only the three partitions can conceal a publisher fold conflict. |
| D-040 | Permit only AVR → aVR, AVL → aVL and AVF → aVF in lead metadata. | These spellings reconcile the source with the configuration. Broad case folding could conceal unexpected names. |
| D-041 | Require exact configured order after these aliases. | Reject permutations to expose channel mismatches. Never reorder the samples. |
| D-042 | Require explicit valid gain, baseline and mV in each original signal specification. Use WFDB physical float64 decoding and independently validate its output. | Library defaults can hide missing fields. Hardcoded gain or a second voltage conversion could distort the reference. |
| D-043 | Stream all 21,388 eligible 500 Hz records on generation and again on verification. | Sampling can miss a single bad record. Restrict these checks to structure and integrity. |
| D-044 | Block success on unresolved discrepancies. Preserve source, labels and assignments. | Repair, reassignment or extra exclusions would alter the study and require separate approval. |
| D-045 | Local CSV index and JSON reports, sequential decoding, 50 MiB storage budget and 10 GiB system reserve. | Avoid waveform caches, new services and dataset-sized arrays. |

### M1 Data acceptance

**D-046 · Accepted by the project lead on 2026-12-27.** Close the data milestone under [protocol v1.2](research_protocol.md) using the [integrated verification](project_log.md#m1-data-verification) at `78e1e9d`. The lead accepted all 25 technical criteria, 12 scientific safeguards and [documented limitations](research_record.md#m1-data-review). That decision satisfies M1-26.

The original feature reviews established individual results. Fresh verification against the same published revision also checked the links between them. Reusing the original inputs and derived files allowed byte comparisons with the accepted outputs. Replacing the originals would have removed the baseline for that comparison. The [aggregate archive](tasks/M1-data-verification.json) retains the original and fresh report fingerprints.

D-002 through D-004 and D-032 through D-045 remain in force. Acceptance covers data preparation only. The lead handles publication separately under D-027. Starting M2 requires a new approval.

### CL-006 lead selection and configuration enumeration

The project lead approved these implementation decisions on 2026-12-28 under D-002, D-005, D-008 and D-040 through D-042. Following [independent verification and technical review](project_log.md#cl-006-evidence-review), the lead formally accepted CL-006 the same day. All six decisions stand. Protocol v1.2 remains unchanged.

| ID | Approved approach | Rationale and alternative |
|---|---|---|
| D-047 | Frozen acquisition dataclass with an ordered tuple of canonical lead names. Derive the count. | A mutable dictionary can retain a stale count after its lead list changes. |
| D-048 | Read the JSON design and enforce the approved factors, source and reference settings. Reject duplicate keys and levels. | Counting levels alone can conceal a missing design. Silent deduplication would discard evidence of an error. |
| D-049 | Enumerate by increasing lead count, then Hz, then bits. Derive IDs such as `L03-F250-B12`. | Positional IDs depend on input order. Count-based IDs are unique because this protocol allows exactly one subset per count. Revisit before adding another subset of the same size. |
| D-050 | Validate the entire canonical source, select by name and return a separate read-only array at the original timing in mV. | Independent immutable storage costs a small copy and prevents accidental source edits through a shared view. Target Hz and ADC depth belong to the design. |
| D-051 | Use invented arrays and a temporary calibrated WFDB pair with the actual CL-005 reader. | Known expected samples expose wrong columns and repeated voltage conversion without a new patient-data scan. |
| D-052 | Store the [ordered inventory and aggregate results](tasks/CL-006-acquisition-design.json) locally in the repository. | A compact JSON file supports comparison without a tracking service, patient identifiers or signal samples. |

### CL-007 anti-aliased resampling

The project lead approved D-053 through D-060 on 2026-12-28 under protocol v1.2. The [technical review](project_log.md#cl-007-evidence-review) confirmed both filters met the original requirements without redesign or tolerance changes. The lead [formally accepted CL-007](project_log.md#cl-007-formal-acceptance) that day based on the [synthetic evidence](tasks/CL-007-resampling.json) and [documented limitations](research_record.md#cl-007-resampling). M2 verification remains pending.

| ID | Approved approach | Rationale and alternative |
|---|---|---|
| D-053 | Apply SciPy polyphase FIR directly to 500 Hz along the time axis, up 1 and down 5 or 2. | Avoid cascaded conversions and the periodic extension assumed by Fourier resampling. |
| D-054 | Use explicit unity-DC Kaiser FIRs, beta 8.6. For 100 and 250 Hz use 301 and 121 taps, cutoffs 45 and 112.5 Hz. Require ≤0.1% passband error through 40 and 100 Hz, ≥60 dB rejection from 50 and 125 Hz. | Fixed specifications make the bandwidth trade-off testable across library versions. Default windows leave that choice implicit. |
| D-055 | Reflect at each boundary without repeating endpoints. Retain all ten seconds. | Zero extension can introduce a step. Reflection assumes mirrored structure near the ends. |
| D-056 | Center symmetric odd-length kernels, compensating delay. Start the grid at zero. | Preserves offline alignment. A causal filter would delay features. |
| D-057 | At 500 Hz bypass filtering and copy the selected bytes exactly. | Avoid arithmetic and shared storage, including for the planned reference. |
| D-058 | Return immutable physical float64 mV with actual rate, duration and ordered leads. | A bare array loses metadata. Planned ADC resolution stays with the design. |
| D-059 | Reject malformed inputs, numerical failures and unexpected shapes. | Implicit repairs or skips could change the experimental inputs. |
| D-060 | Compare synthetic outputs with direct convolution, analytic tones and an invented WFDB fixture. | A second polyphase call could reproduce the same errors. Defer integrated real-data checks to M2. |

### CL-008A quantization

On 2026-12-29 the project lead approved the following decisions in D1–D14 order. D5 uses option B. The other decisions use option A. Approval covers synthetic comparison under protocol v1.2. The [range review](research_record.md#cl-008-clipping-review-rubric) and [technical evidence](tasks/CL-008-quantization.json) do not authorize training access or select a range.

| ID | Decision | Rationale and alternative |
|---|---|---|
| D-061 | Uniform midrise with 2^B equal bins and midpoint reconstruction. | Uses every code. Unlike midtread, exact zero reconstructs one positive half-step above zero. |
| D-062 | Internal ties enter the higher bin. Include the upper endpoint in the last bin. | Explicit half-open bins avoid implicit rounding and inconsistent tie handling. |
| D-063 | Count only inputs strictly outside the closed interval as clipped. Count exact endpoints separately. | An extreme code can also represent a valid outer-bin value. |
| D-064 | Version and pin the [candidate policy](../configs/quantizer.json), referencing the existing baseline. Reject benchmark use of v1. | Editing the MVP in place would invalidate historical checks. Any final approval requires a reviewed successor version. |
| D-065 | Compare ±5, ±10 and ±20 mV, with ±10 mV provisional. Choose one common range later. | A predetermined sensitivity comparison tests the resolution and clipping trade-off. The benchmark stays at 27 designs. |
| D-066 | Review every nonzero aggregate clipping result. Require explicit range approval even if none clip. | No automatic threshold, gain adjustment or exclusion. |
| D-067 | Count scalar samples, affected recordings, lead concentrations, extrema and worst within-record fraction. | A pooled percentage alone can hide concentration. |
| D-068 | Measure clipping on all nine resampled grids per candidate, once across bit depths. | Filtered peaks can differ from source peaks. Repeating the same clipping count three times inflates denominators. |
| D-069 | Use float64 pooled bias, MAE, RMSE and maximum absolute error. Separate granular, overrange, total and in-range errors. | Equal weighting of record RMSEs loses sample weights and the order of operations. Empty in-range metrics are null. |
| D-070 | Store 8-bit codes in uint8 and 12/16-bit codes in uint16. | Preserve logical depth separately from memory width. Packing is outside scope. |
| D-071 | Binary-search ordered internal thresholds on the right. Cache only nine threshold arrays. | Adding an offset before flooring can erase small differences around zero. |
| D-072 | Copy codes and reconstructed values into immutable storage. Reject invalid inputs. | Shared mutable views and silent fixes threaten provenance. Valid overrange samples remain in the comparison. |
| D-073 | Stream locally, one source per record. Reuse selection and resampling. | Avoid persistent waveform caches, external data transfer and unnecessary resampling. |
| D-074 | Use an independent integer-ratio and rational oracle, then a separately authorized training-only audit and verification. | Comparing production output only with itself would miss shared numerical errors. |

**2026-12-29 evidence review.** [Both Phase A executions](project_log.md#cl-008a-evidence-review) support the synthetic implementation of D-061 through D-074. The training audit, common range decision and benchmark authorization remain separate. No scientific policy changed.

**2026-12-29 checkpoint decision.** The lead [formally accepted R1](project_log.md#cl-008a-r1-formal-acceptance) and approved publishing the synthetic implementation and hardened tests together. This preserves a reviewable baseline before real-data integration. Both evidence archives retain their original fingerprints. The lead approved B1–B5 option A for subsequent software work only, conditional on publication confirmation. These choices cover a separate CLI, complete replay with independent calculations, atomic reports with full restart, a separate audit archive and local sequential execution. No training access or voltage range was approved.

### CL-008B engineering decisions

On 2026-12-29 the lead confirmed [checkpoint publication](project_log.md#cl-008ar1-publication), satisfying the condition for software and synthetic verification only. D-061 through D-074 and protocol v1.2 stand.

| Approved choice | Reason and trade-off |
|---|---|
| B1 Separate CLI | Isolate the training adapter from the reproducible synthetic interface. All modes need explicit authorization and local storage confirmation. |
| B2 Full replay and independent arithmetic | Extra computation checks production aggregates against a second derivation. Decoding, selection and resampling remain shared dependencies. |
| B3 Atomic final files and complete restart | Hard linking a fully written file prevents replacement. Restarting from the beginning avoids stale partial statistics at the cost of lost compute. |
| B4 Separate evidence | Retain both historical archives. The new software evidence contains synthetic checks only. A public training summary requires actual execution and review. |
| B5 Local sequential work | Bound memory and keep data local. Synthetic measurements give no reason to provision additional infrastructure. |

**2026-12-30 · [Evidence review](project_log.md#cl-008b-independent-evidence-review).** Both synthetic executions support B1–B5. The lead [accepted the software and approved a separate checkpoint](project_log.md#cl-008b-software-acceptance) to freeze the implementation before observing any training results. Publication leaves the pinned predecessors intact. Keep the runtime revision and environment unchanged from production through replay. Lead acceptance, publication and permission for real-data access remain distinct decisions.

## D-075 Common benchmark range

**2026-12-30 · Approved by the project lead.** After reviewing the authenticated B2/B3 reports and [B4 comparison](research_record.md#training-audit-and-range-decision), the lead chose Option B, −10 to +10 mV (20 mV span), for every one of the 27 benchmark designs. The lead prioritized lower-depth resolution and reduced saturation together. Relative to ±5 mV, twelve-lead 500 Hz clipping fell 85.6% and affected recordings fell from 238 to 34. The approved setting had the lowest eight-bit total RMSE on five grids and half the voltage step of ±20 mV.

±5 mV offered finer resolution. ±20 mV reduced multilead high-depth RMSE. The selected range still clipped on eight grids, reaching 9.5% within one recording. The rubric established no automatic optimum. Retain clipped samples and recordings. No adaptive range, normalization, exclusion or configuration-specific override is authorized.

The [version 2 policy](../configs/quantizer-v2.json) implements this decision under D-064. Its authority is limited to the common benchmark ADC. The protocol v1.2 text, historical MVP, v1 comparison policy, experiment and frozen input fingerprints retain their original meaning. [Synthetic verification](project_log.md#cl-008-b5-verification) confirmed the midpoint specification and agreement with the frozen baseline across all 27 designs. The lead [formally accepted CL-008](project_log.md#cl-008-formal-acceptance) on 2026-12-30. Benchmark execution and M2 verification remain separate decisions.

## CL-009 measurement decisions

**2026-12-30 · Project-lead approval.** These [measurement definitions](research_record.md#cl-009-measurement-policy) extend the protocol v1.2 resource objective. Initial authorization covered CL-009A payload software and its synthetic checks. The remaining stages required separate authorization.

| ID | Approved choice | Rationale and trade-off |
|---|---|---|
| D-076 | Report scalar count, bits/s, total bits, packed bytes, reference ratio and percent reduction. | Relative values make the 96,000 bits/s baseline visible alongside absolute totals. Storage and link costs require separate evidence. |
| D-077 | Compare against the original calibrated retained channels on the common grid and the native pre-ADC voltage for ADC error. | Using the simulated reference as truth would hide its own quantization. The source still contains measurement noise. |
| D-078 | Linear interpolation for evaluation at 500 Hz, exact knots, non-repeating right reflection and exact identity at 500 Hz. | Comparing coincident samples alone misses intervening errors. Linear reconstruction introduces smoothing and a boundary assumption. |
| D-079 | Measure all ten seconds and separately report [0,1), [1,9), [9,10) seconds. | Edge summaries expose concentrated errors while every observation remains in the primary result. |
| D-080 | Separate native ADC, sampling with interpolation, combined and common-grid ADC errors. | A single score obscures attribution. Preserve granular versus clipping effects and the cross term in combined squared error. |
| D-081 | Report retained channels and coverage. Match II across all designs and I, II, V2 between 3 and 12 leads. | Different channel populations confound rankings. No missing-lead imputation. |
| D-082 | Headline fidelity RMSE, plus MAE, signed bias, peak absolute error (mV) and uncentered relative RMS (%). | Complement absolute error with scale and direction. Macro-AUROC remains the future primary predictive metric. No clinical thresholds. |
| D-083 | Pool scalar totals separately by design and comparison. Also report per-lead and per-record results with deterministic recording summaries. | Averaging RMSE changes the estimand. Patients with repeated recordings contribute more observations. |
| D-084 | Exact structural and integer checks, strict validation, bounded numerical tolerances and explicit undefined relative values. | Floating reductions need scale-aware checks. Denominator offsets would alter the measurement. |
| D-085 | Synthetic software verification only. | Empirical fidelity requires separate authorization and provenance checks. Preserve the frozen cohort, folds and D-075. |

## CL-009C engineering decisions

**2026-12-31 · Approved by the project lead.** These engineering choices implement D-083 and D-084 without changing D-075–D-085 or the reporting populations.

- **C1, option A.** Share internal sufficient statistics between the single-record scorer and population calculations. Preserve B's public signatures and frozen result fields. Rounded record metrics lose reference energy. A second implementation would duplicate the formulas and risk drift. Retain the historical B hash and verify compatibility against its tests.
- **C2, option A.** Retain compact in-memory recording RMSE values for exact linear quantiles and maximum. This avoids approximation and disk-backed scalar files. Memory grows linearly with recording count. Reassess the full working set before any separately authorized cohort work.

**2026-12-31 · Acceptance.** Following [independent review](project_log.md#cl-009d-independent-review), the lead [accepted CL-009A–D together](project_log.md#cl-009-formal-acceptance) and authorized one combined publication. D-075 through D-085 remain unchanged. Empirical fidelity evaluation requires its own resource review and approval.

## M2 Acquisition acceptance

**D-086 · Approved by the project lead on 2027-01-01.** Accept [M2 Acquisition](project_log.md#m2-acquisition-verification) at CL-009 revision `ac17bb0` under [protocol v1.2](research_protocol.md). The lead reviewed the 25 technical and scientific criteria and [limitations](research_record.md#m2-acquisition-review), then explicitly satisfied M2-26. D-075 through D-085 remain in force.

| Approved verification choice | Reason and boundary |
|---|---|
| 1A · Authenticate the original training audit and replay | Reusing both reports preserved the original comparison and avoided another real-data run. They support range selection only. |
| 2A · Authenticate 86 historical mutations and repeat only invalidated or insufficient cases | Source changes, controls, tests and observed failure attribution reconciled. No case required another run. Earlier unsuccessful campaigns remain part of the record. |
| 3A · Measure synthetic resource use and defer empirical capacity approval | The recording histories grow with cohort size. Passing the synthetic memory check alone cannot establish full-cohort feasibility. |

The [aggregate evidence](tasks/M2-acquisition-verification.json) separates those historical checks from fresh regression and integration results. Publication and the approved annotated tag `v0.3.0-m2` remain lead-owned operations. This decision grants no empirical execution or model development authority.

## How to add a decision
Record date/phase, ID, question, alternatives and trade-offs, chosen approach, approval by project lead, verification plan, actual evidence/status and any superseded decision. Minor code refactors without a meaningful trade-off need not get separate decision IDs; material assumptions, exclusions, metric changes, experimental outcomes and deviations do.

## Open research choices
- Clinical annotation uncertainty remains a limitation. Any adjudication or change to D-032 through D-037 requires separate approval.
- Feature set, model parameters, class threshold policy, undefined predictive metrics, validation selection and pilot resource budget.
- Finalists, uncertainty strategy, optional CNN/noise experiment scope and deployment artifact policy.
- Software license (D-024).
