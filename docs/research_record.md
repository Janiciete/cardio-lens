# CardioLens research record

A chronological research notebook documenting the human-led engineering and scientific process. Use decision IDs from decisions.md for rationale; do not paste AI transcripts. Distinguish planned methods, observed measurements, verified results, and unresolved questions.

## Discovery and protocol (previously approved)
- Motivation: investigate resource/performance trade-offs for ECG acquisition, particularly for remote or resource-constrained healthcare settings; no hardware or clinical validation claimed.
- Focused literature review explored PTB-XL, ECG benchmarking, reduced leads, sampling and ADC approaches. References and limits are recorded in research_protocol.md.
- Scope selected: multi-label five-superclass classification; software-only virtual acquisition; fixed ADC range to be checked with training data; RF baseline required with CNN optional; local + Colab; Streamlit before design. Decisions D-001–D-018 capture approved scope and planned methods.
- Evidence: approved written scope/protocol, not empirical results. No data or code experiments performed in the original scaffold.

## Curriculum and final workflow checkpoint (2026-12-26)
- Completed and approved all 15 lessons across science, programming and development workflow.
- Project lead approved unweighted and class-weighted baselines; deferred synthetic training data (D-010).
- Approved interchangeable AI tooling, Codex in VS Code initially, feature-level approval, 30–90 min tasks, milestone testing, public repository from the start, private detailed AI notes, and a flexible 42-hour remaining target (D-019–D-023).
- Total active time reported by the lead: 6 hours. Breakdown unavailable.
- Starter revision prepared: shared agent rules, research decision register, workflow and roadmap. No actual ECG dataset loaded, model trained, or website deployed.
- Verification to be recorded in project_log.md, including starter config tests actually run and environments not yet checked.

## Foundation environment checkpoint (2026-12-26)

- The lead accepted CL-001 and published `03ca886cbeefa0534188b574e877b7cb787e59b3`. The [local record](project_log.md#cl-001-local-verification) documents Python 3.11.15, macOS arm64, eight imports and four configuration checks. Additional CL-001 active hours were unreported.
- The lead approved the CL-002 implementation to check the same project inputs on a hosted CPU runtime (D-014, D-018, D-025). A separate project environment and snapshot allow comparison of resolved package versions across platforms.
- The first Colab attempt stopped because the runtime lacked `ensurepip`. The revised notebook used host pip to install the pinned pip into a new isolated environment. The lead accepted CL-002 after reviewing [run cl-002-dxyzo07y](project_log.md#accepted-hosted-run) and its [snapshot](../requirements-colab.txt). Colab 2026.07 on CPU with Python 3.12.16 passed all 18 commands, including eight imports and four configuration tests.
- The lead authorized formal verification and [M0 passed on 2026-12-26](project_log.md#m0-foundation-verification). The local suite and archived Colab evidence agreed on all four configuration tests. [Five shared package versions differed](project_log.md#environment-comparison). Future experiments must record the environment used and assess numerical agreement for relevant outputs.
- The checks establish environment compatibility. No ECG analysis, training or assessment of experimental reproducibility has been performed. CL-002 and M0 active hours were unreported.

## CL-003 acquisition preparation (2026-12-26)

The lead approved local acquisition of the complete PhysioNet PTB-XL 1.0.3 release (D-029, D-030). Storing both resolutions preserves the published inventory. Only the original 500 Hz recordings are eligible as research inputs under D-002. No protocol or configuration changes were made.

Codex implemented the [procedure](../data/README.md) and ran [synthetic checks](project_log.md#cl-003-acquisition-tooling). The expected 21,799 records and corresponding file counts come from release documentation. At preparation time, observed counts and integrity results were pending. No label, partition, signal or experimental claims follow from these checks. Active time unreported.

## CL-003 source integrity review (2026-12-26 local)

The lead executed acquisition and a separate offline verification after the publisher redirect fix. The [aggregate evidence](tasks/CL-003-ptb-xl-provenance.json) preserves UTC times, source identifiers, the script fingerprint, both report hashes and their linkage. The base Git commit preceded the untracked script (D-029, D-030).

The metadata referenced 21,799 distinct recording IDs, each with a header and data file at both resolutions. The two resolutions describe the same collection. A separate read-only review matched 87,203 publisher checksums and the embedded checksum index. On 2026-12-26 the project lead formally accepted CL-003 after [reviewing all 17 feature criteria](project_log.md#cl-003-evidence-review). The archived aggregate preserves the original run evidence. The M1 gate was still open at this acquisition review.

These observations establish the integrity of this local release. The approved 500 Hz research input remains unchanged. Patient counts, diagnostic eligibility, patient separation, waveform characteristics and research outcomes were outside this review. No scientific methodology changed. Active time unreported.

## CL-004 diagnostic label policy freeze (2026-12-27)

The lead approved [D-032 through D-037](decisions.md#cl-004-diagnostic-labels) before execution on real recordings. [Protocol v1.2](research_protocol.md#diagnostic-label-policy) records the target definition, treatment of uncertainty and review rules. The [publisher](https://physionet.org/content/ptb-xl/1.0.3/) uses zero for unknown likelihood. Presence-based mapping preserves that annotation without assigning a confidence weight. An explicit normal label can coexist with another class and must be flagged for review.

Codex implemented the metadata procedure and ran [synthetic checks](project_log.md#cl-004-diagnostic-label-audit). The approved inputs are the two original CSV files from the verified CL-003 release. At policy freeze, the source inventory of 21,799 recordings was known and the audit outcomes were unknown.

## CL-004 training annotation review

**2026-12-27 · PTB-XL v1.0.3 · D-032 through D-037**

The lead generated and verified the labels. The [technical review](project_log.md#cl-004-evidence-review) accounted for all source recordings. Of 21,799, 21,388 had eligible targets, 411 lacked an eligible diagnostic class and none were quarantined. No unknown codes were reported. Only these structural and eligibility checks apply across the full cohort. All label statistics below describe training folds 1–8. The [aggregate archive](tasks/CL-004-label-audit.json) includes the complete co-occurrence matrix.

### Independent source comparison

To test for a shared implementation error, Codex used a separate in-memory check without importing the label modules. The check filtered on `strat_fold` before parsing any training annotations with `ast.literal_eval` from the checksum-verified source. It joined exact statement keys to the first column of `scp_statements.csv`, kept rows with numeric `diagnostic == 1`, and formed a set of `diagnostic_class` values per recording. It compared every training vector and the set of flagged recordings with the local outputs. No identifiers or per-record examples were retained in public evidence.

All 17,084 eligible training vectors agreed. For each class, the check divided its recording count by 17,084 and recomputed pair counts using intersections of the recording sets. All 25 matrix entries matched, including diagonal counts. Each percentage uses the same denominator. Multiple labels can apply to one recording.

| Class | Training recordings | Prevalence |
|---|---:|---:|
| NORM | 7,596 | 44.46% |
| MI | 4,379 | 25.63% |
| STTC | 4,186 | 24.50% |
| CD | 3,907 | 22.87% |
| HYP | 2,119 | 12.40% |

### What produced the NORM flags

All **353** flagged training recordings (2.07% of eligible training recordings) contain the literal `NORM` code and at least one other diagnostic superclass in the source. The independently reconstructed and generated flag sets matched exactly. NORM paired with CD 332 times, STTC 24, HYP twice and MI once. The 359 pair memberships cover 353 distinct recordings because 348 have one additional class, four have two, and one has three.

CD accounts for 332 of the 353 flags (94.05%). For 327 of those 332, CD was the only additional superclass. The following are source code occurrences within the NORM/CD group, using the [publisher's statement definitions](https://physionet.org/content/ptb-xl/1.0.3/scp_statements.csv).

| SCP code | Publisher description, abbreviated | Occurrences |
|---|---|---:|
| IRBBB | Incomplete right bundle branch block | 203 |
| IVCD | Nonspecific intraventricular conduction disturbance | 80 |
| 1AVB | First-degree AV block | 32 |
| LAFB | Left anterior fascicular block | 17 |
| LPFB | Left posterior fascicular block | 5 |
| 2AVB | Second-degree AV block | 1 |

Six recordings had two CD statements, giving 338 code occurrences and 332 distinct CD memberships. None of these CD statements had likelihood zero. In 326 recordings at least one CD statement had likelihood 100. In 116 both NORM and at least one CD statement carried 100. Thus retaining unknown likelihoods does not explain the CD overlaps. A score of 100 is an annotation value and cannot establish clinical correctness.

The 24 NORM/STTC pairs came from `NST_` (22), `NDT` (1) and `EL` (1). All 22 `NST_` occurrences in this group had unknown likelihood. In 20 flagged recordings every additional diagnostic statement had unknown likelihood. The publisher marks both `NST_` and `NDT` as diagnostic and form statements. The diagnostic flag controls inclusion even when a description or another category could suggest otherwise. The HYP overlaps came from `LVH` and `LAO/LAE`, and the MI overlap from `IMI`. No extra exclusions were made.

### Interpretation and limits

The result identifies co-annotations in published metadata. A normal statement paired with a second diagnostic label raises a review question. These fields alone cannot distinguish annotation mistakes, differing reporting conventions or clinically compatible observations. No genuine clinical inconsistency has been established. Other superclass pairs are permitted in a multi-label task. For example, 418 of 1,434 MI/CD overlaps had both `ASMI` and `LAFB`, and 943 of 1,222 STTC/HYP overlaps had `ISC_` and `LVH`. These examples trace class pairs to underlying codes without adjudicating diagnoses.

The audit establishes agreement with the frozen mapping. Both reconstructions depend on the same publisher taxonomy. Reference-label uncertainty may affect downstream evaluation even with perfect implementation fidelity. Preserve the labels and flags. No held-out distribution analysis, clinical report review, waveform interpretation, patient-separation check or experiment was performed. Clinical adjudication or methodological changes require a separate decision. Active time unreported.

**2026-12-27 · [CL-004 accepted](project_log.md#cl-004-evidence-review).** The lead accepted the investigation and its limitations. All 353 flagged training recordings retain their original mapped labels. The eligible cohort remains 21,388 recordings with 411 excluded and zero quarantines. M1 verification was still pending at this label review.

## CL-005 structural verification plan

**2026-12-27 · Approved before execution.** [D-038 through D-045](decisions.md#cl-005-partitions-and-original-waveforms) implement protocol v1.2. The question is whether the original publisher assignments separate patients and whether the original 500 Hz files can be read in the documented physical units. Preserve the CL-004 recording identities, exclusions and targets, including eligible rows in the issues file.

Check patient intersections in the source and eligible populations separately. Cross-check each assignment against a new pass over the original fold column. Repeated ECGs within a patient and fold are allowed. Require the original totals of 21,799 source, 21,388 eligible, 411 excluded and 17,084 eligible training recordings. Measure all other partition and patient counts during the audit.

For every eligible recording, validate the original pair, calibration, lead identity and order, timing, dimensions, dtype and finiteness. Keep the original mV values. No amplitude summaries, signal-quality exclusions, clinical interpretation, label distribution analysis or experimental use of validation or test signals. Patient-ID separation cannot establish identity beyond the published identifiers. A structural pass cannot establish signal quality or model performance.

The [synthetic checks](project_log.md#cl-005-partitions-and-waveforms) preceded the lead’s two real-data runs. See the [acceptance criteria](project_log.md#cl-005-evidence-review) and [aggregate archive](tasks/CL-005-dataset-verification.json).

## CL-005 structural results

**2026-12-27 · PTB-XL v1.0.3 · Protocol v1.2 · D-038 through D-045**

The lead completed generation and verification. Codex compared both original manifests, the index digest and every saved row with the original metadata and accepted labels. The independent check used exact decimal patient IDs and built a set of publisher folds for each ID. Every set contained one fold. For each cohort, the three pairwise intersections of patient IDs were empty. The [archive](tasks/CL-005-dataset-verification.json) also lists the per-fold structural counts.

| Partition | Source recordings | Source patients | Eligible recordings | Eligible patients | Excluded recordings |
|---|---:|---:|---:|---:|---:|
| Training, folds 1–8 | 17,418 | 15,023 | 17,084 | 14,823 | 334 |
| Validation, fold 9 | 2,183 | 1,942 | 2,146 | 1,917 | 37 |
| Test, fold 10 | 2,198 | 1,904 | 2,158 | 1,877 | 40 |
| Total | 21,799 | 18,869 | 21,388 | 18,617 | 411 |

The 411 exclusions involved 329 patients. Of these, 77 retained at least one eligible ECG and contributed 105 excluded recordings. The other 252 patients contributed 306 excluded recordings and had no eligible ECG. This accounts for the decline from 18,869 to 18,617 patients. Eligibility remained recording-based. No patient was reassigned and no additional exclusions were introduced.

### Waveform and resource evidence

Both linked executions streamed 21,388 distinct original references. Each required two matching publisher SHA-256 digests per recording, 42,776 checks per scan. The matching reader code requires explicit calibration, all configured leads in order, 5,000 samples per channel, 500 Hz, ten seconds and finite float64 values in mV. No rescaling after WFDB decoding or signal transformation occurred. The structural review used the reports and code without a third scan.

| Run | Elapsed seconds | Peak process RSS (MiB) | Free at start (GiB) | Free before publication (GiB) |
|---|---:|---:|---:|---:|
| Generation | 58.571716 | 173.89 | 15.259 | 15.258 |
| Verification | 58.809337 | 151.50 | 15.250 | 15.249 |

Elapsed times use each manifest's UTC start and finish, excluding interpreter startup and final publication. Peak resident set size includes the process and libraries through report construction. These are machine-specific observations. The 1,187,391-byte index, stored digest and two manifests totaled 1,196,159 logical bytes, or 1,208,320 allocated file bytes (1.15 MiB). No waveform cache was produced. These file sizes exclude source data, earlier artifacts and directory overhead. Free-space readings are checkpoints on a shared filesystem. They do not measure continuous peak disk use or human effort.

### Limits and remaining verification

- Patient separation is established for the supplied identifiers. It cannot rule out identifier errors, other forms of leakage or dependence between repeated ECGs within a partition.
- Both scans used the same WFDB version and reader. Repetition and synthetic known-voltage tests reduce risk, but shared implementation errors remain possible. A publisher digest establishes byte identity. It cannot validate electrode placement, physical device accuracy, signal quality or clinical annotations.
- The reader supports the reviewed single-file format-16 layout, explicit mV calibration and the three approved aliases. A different layout or a replacement predecessor run needs review. The digest chain assumes trusted local artifacts and an idle source tree.
- Only integrity and eligibility checks used protected folds. No held-out label or waveform distributions were analyzed. No adjudication, acquisition experiment, model performance, generalization, clinical validation or experimental reproducibility claim follows. CL-004 annotation uncertainty remains.

**2026-12-27 · [CL-005 accepted](project_log.md#cl-005-evidence-review).** The project lead accepted the structural findings and limitations. Protocol v1.2, eligibility, patient assignments and original waveforms remain unchanged. Additional active time was unreported. The lead subsequently published CL-005 and authorized the integrated review below.

## M1 Data review

**2026-12-27 Pacific · [D-046](decisions.md#m1-data-acceptance) · Accepted by the project lead.** The research question for this gate was whether the published CL-003 through CL-005 pipeline preserved the same source, eligible targets, patient assignments and calibrated waveform reference under [protocol v1.2](research_protocol.md). The [execution record](project_log.md#m1-data-verification) and [aggregate archive](tasks/M1-data-verification.json) identify the commands, inputs and verification runs at `78e1e9d`.

The offline check matched all 87,203 publisher-listed files. Of 21,799 recordings, 21,388 remained eligible and 411 had no eligible diagnostic superclass. There were no unknown statements or unresolved quarantines. All 353 training recordings flagged for explicit NORM alongside abnormal labels retained their targets. These flags remain unadjudicated.

The original ten folds and the [partition counts](#cl-005-structural-results) were unchanged. Each of the 18,869 source patient IDs belonged to one fold. Pairwise patient intersections were empty in both the source and eligible cohorts. The 18,617 eligible patients contributed 17,084 training, 2,146 validation and 2,158 test recordings. Sequential verification checked all 21,388 eligible signals and 42,776 corresponding file digests within the release inventory.

**Evidence boundaries.** Local evidence supported safeguards I6.1–I6.5. For I6.6–I6.12 the lead also confirmed protected-fold conduct, no experiments, no unnecessary copies or external biomedical transfers, no added infrastructure or spending, and no known material discrepancy. Descriptive label analysis remained restricted to folds 1–8. Protected folds were used only for frozen mapping, eligibility, partition and integrity checks. No model or preprocessing choice was made from their distributions.

The results support repeatability of local data preparation with the reviewed inputs and implementation. Errors shared by the decoder, limitations of publisher identifiers, dependence between repeated observations and annotation uncertainty remain possible. These checks establish neither clinical accuracy nor device fidelity. Predictive performance and experimental reproducibility remain untested. No methodology changed. Additional active time was unreported.

## CL-006 design and channel selection

**2026-12-28 · [D-047 through D-052](decisions.md#cl-006-lead-selection-and-configuration-enumeration) · Feature checks only.** The question was whether each approved target can be named unambiguously and whether selecting channels preserves the original calibrated samples. The source contract and [MVP design](../configs/mvp.json) remain those of protocol v1.2. The input range remains provisional.

The [inventory](tasks/CL-006-acquisition-design.json) contains nine designs per lead subset. Within a subset the three target rates and three bit depths all give the same selected samples at this stage. The synthetic checks compared full columns to independent expectations at zero-based positions 1, 0/1/7 and 0 through 11 for the one-, three- and twelve-lead designs respectively. The WFDB fixture exercised explicit channel gains and baselines. All selections preserved 5,000 samples per channel, ten seconds, 500 Hz and physical float64 mV. Selecting all twelve leads retains the original values in separate storage. The original remains outside the 27 planned designs.

The [feature checks](project_log.md#cl-006-lead-selection-and-configuration-enumeration) used invented signals only. No patient waveforms or label distributions were analyzed. No partition, eligibility or diagnostic policy changed. Source channel selection alone cannot establish hardware equivalence, diagnostic sufficiency, waveform fidelity after simulation or predictive performance. No simulation or benchmark was run.

**2026-12-28 · [Independent verification and review](project_log.md#cl-006-evidence-review).** The lead reproduced all 27 ordered designs and verified exact synthetic samples and independent read-only storage for every selection. The two executions used the same code and WFDB decoder. Separate execution and expected-column comparisons support software repeatability. They cannot rule out all shared errors or establish integrated performance on PTB-XL recordings.

**2026-12-28 · [Feature acceptance](project_log.md#cl-006-formal-acceptance).** The lead accepted the software evidence and its limitations. Clinical effectiveness and diagnostic performance remain unevaluated. Integrated real-data acquisition verification remains pending for M2. Active time unreported.

## CL-007 resampling

**2026-12-28 · [D-053 through D-060](decisions.md#cl-007-anti-aliased-resampling) · Synthetic software checks.** The experiment design fixes each filter before evaluation. The question here is whether rate reduction attenuates out-of-band tones while retaining alignment, channel order and calibrated voltage units. Use only a ten-second 500 Hz selection as input. The original reference stays separate. Planned ADC depth has no numerical effect at this stage.

| Target | Decimation | Output rows | Passband through | Cutoff | Stopband from | Taps | Half support |
|---|---:|---:|---:|---:|---:|---:|---:|
| 100 Hz | 5 | 1,000 | 40 Hz | 45 Hz | 50 Hz | 301 | 300 ms |
| 250 Hz | 2 | 2,500 | 100 Hz | 112.5 Hz | 125 Hz | 121 | 120 ms |
| 500 Hz | 1 | 5,000 | — | — | — | bypass | 0 ms |

SciPy `firwin` uses a symmetric Kaiser window (β = 8.6), unity DC scaling and a half-amplitude cutoff. `resample_poly` processes each lead along the time axis, up 1, with the coefficients above. Centering compensates the linear-phase delay of 150 or 60 input samples. Sample k belongs at k divided by the output rate on [0, 10) seconds. A matching time origin does not guarantee unchanged endpoint voltages. Reflection excludes the endpoint itself from the mirrored extension. This assumes local symmetry and can affect samples within the half support of either end. Keep every output sample.

The [synthetic evidence](tasks/CL-007-resampling.json) reports frequency responses at 100,001 points spaced 0.0025 Hz apart from DC through 250 Hz, including the band edges. Maximum passband magnitude errors were 0.004836% and 0.004760% respectively against a 0.1% limit. Minimum sampled stopband attenuation was 87.756 and 87.831 dB against a 60 dB minimum. The finite grid cannot establish a continuous supremum.

For the 1 mV sine tests, projections on sine and cosine over [1, 9) seconds isolate steady-state amplitude. Unfiltered decimation maps 70 Hz to 30 Hz and 180 Hz to 70 Hz at the respective rates. Residuals after filtering measured 4.54 × 10⁻⁶ and 8.13 × 10⁻⁶ mV. Each corresponding mixture with a 10 Hz tone also passed. Full-record direct convolution checks include the endpoints, off-grid impulses and seeded noise. Both methods use the same approved boundary assumption, so agreement cannot establish what an ECG would have contained outside the recording.

**2026-12-28 · [Independent execution and technical review](project_log.md#cl-007-evidence-review).** The lead reproduced both coefficient fingerprints, all reported response extrema, single-tone residuals and maximum differences from the direct reference. The lead reported that mixed tones passed. The detailed mixed-tone values in the archive come from the original execution. Peak indices 500, 1250 and 2500 place the impulse at five seconds on every grid. The 500 Hz bypass preserved signed zero and exact bytes.

Both runs used the same software and fixtures. The separate NumPy calculation checks the polyphase algorithm under the same reflection assumption. Centering uses future samples and cannot establish real-time hardware behavior. The finite grid leaves between-bin behavior unmeasured. Reflection can influence the first and last 300 ms or 120 ms respectively. Passband and transition choices can affect morphology. No patient waveforms, diagnostic distributions, signal fidelity benchmarks or clinical outcomes were evaluated in CL-007.

**2026-12-28 · [Feature acceptance](project_log.md#cl-007-formal-acceptance).** The lead accepted the offline resampling implementation and its limitations after independent execution of V1–V6. Protocol v1.2, filter specifications, numerical thresholds, eligibility and partitions remain unchanged. Integrated real-data verification remains pending for M2.

## CL-008A fixed-range comparison

**2026-12-29 · [D-061 through D-074](decisions.md#cl-008a-quantization).** The [version 1 policy](../configs/quantizer.json) authorizes synthetic comparison only. The historical [MVP](../configs/mvp.json) supplies the provisional baseline. The additional symmetric ranges are comparison candidates. Final range approval is absent. A later decision must freeze one common range across the original 27 designs before any benchmark.

For limit R in mV and B bits, let L = 2^B and Δ = 2R/L. The code is the number of internal thresholds −R + jΔ (j = 1 through L−1) less than or equal to the input x. Reconstruct q = −R + (code + 0.5)Δ. This gives code zero at −R and code L−1 at +R. Both signed zeros reconstruct to +Δ/2. A concentration of exact zeros could contribute bias. Bin widths here are exactly representable in binary.

| Candidate | 8-bit step (µV) | 12-bit step (µV) | 16-bit step (µV) |
|---|---:|---:|---:|
| ±5 mV | 39.0625 | 2.44140625 | 0.152587890625 |
| ±10 mV provisional | 78.125 | 4.8828125 | 0.30517578125 |
| ±20 mV | 156.25 | 9.765625 | 0.6103515625 |

Let c be x limited to [−R, R]. Total signed error q−x equals granular error q−c plus overrange contribution c−x. The granular bound is Δ/2. Overrange samples may exceed that bound for total error. The in-range subset includes both endpoints. Within that subset granular and total errors coincide and overrange is zero. Bias, MAE, RMSE and maximum absolute error use the sample count, signed sum, absolute sum, sum of squares and maximum magnitude. Divide the sum of squares by the sample count before taking the square root. Empty in-range subsets retain count zero and null metrics.

The [synthetic checks](project_log.md#cl-008a-synthetic-verification) use invented WFDB calibration and mathematical fixtures. Re-quantizing previously digitized ECGs cannot recover original analog detail. This ideal model does not measure front-end noise, gain, cost, power, clinical benefit or diagnostic performance.

### Phase A evidence and limits

On 2026-12-29 the [independent execution and review](project_log.md#cl-008a-evidence-review) confirmed the two synthetic digests, including the effect of deliberate overrange pulses. Independent boundary calculations tested all nine specifications. Repeating the same implementation checks reproducibility in the recorded environment. The exact arithmetic reference separately checks bin assignment. Neither establishes the frequency of clipping in PTB-XL.

The [reviewed results](tasks/CL-008-quantization.json) support planning a local training-only audit. The two extrapolations give about 50–54 minutes of synthetic-equivalent computation per pass. Real decoding, sustained execution and an independent numerical verifier can change elapsed time. No training data were processed for this review. Range selection and the 27-design benchmark remain pending.

The [R1 review](project_log.md#r1-independent-evidence-review) confirmed that both executions detected the 38 selected faults, including 13 previously missed. The revised fixtures isolate protected folds from patient conflicts and check the exact sources passed to the decoder. These tests use invented records. The fault set was chosen deliberately and guided the revisions, so its detection rate cannot estimate coverage of unseen faults. Replaying the same synthetic calculations in the recorded environment cannot establish behavior on a training cohort or across platforms.

On 2026-12-29 the lead [accepted the R1 test hardening](project_log.md#cl-008a-r1-formal-acceptance) and approved publication with the Phase A implementation. This checkpoint establishes synthetic software behavior. The original 27-design benchmark and provisional ±10 mV baseline remain unchanged. The three-range sensitivity comparison has yielded no training-cohort findings.

## CL-008 clipping review rubric

**Predetermined before training access.** Apply only after explicit Phase B authorization. Use the accepted index, authenticated source files and folds 1–8. Validate the full training roster before the first decode. No label stratification, held-out waveform inspection, adaptive gain, rescaling or recording exclusion. Retain all ten seconds, including reflected-filter boundary regions.

1. **Validate coverage first.** Require all expected records, patients, populations, designs and sample counts in the [workload plan](project_log.md#cl-008-workload). Investigate missing data, non-finite results or discrepancies before interpreting a range. Replay independently from the same inputs. Preserve both reports.
2. **Count strict overrange.** For each population report lower, upper and combined counts divided by all scalar samples. Separately report exact endpoint hits. Compare matched lead/rate populations across ranges. Counts and affected recordings cannot increase as the range widens. Review every nonzero result, even if small.
3. **Assess concentration.** Compare affected-recording fractions, per-lead counts and rates, maximum fraction within a single recording and maximum lower and upper exceedance in mV. Use the full per-lead denominator. Document concentrated or asymmetric effects and consider post-filter peaks. Do not pool overlapping lead sets as independent observations.
4. **Compare resolution with saturation.** Within each grid and depth compare granular and total bias, MAE, RMSE and maximum error, plus in-range metrics and their changing denominators. Check error decomposition and the half-step bound. A wider range doubles the step for each doubling of R. Discuss how the change trades granular precision for lower overrange severity. Keep all clipped samples.
5. **Escalate the scientific decision.** Show trade-offs and unresolved concerns for all three candidates. No automatic ranking rule, clinical cutoff or implied approval from zero observed clipping. The lead must document the rationale, limitations, policy version and evidence for one shared range. Any new candidate or substantive method change requires prior approval and re-verification. Preserve the original reference and all historical fingerprints.

## CL-008B software review

**2026-12-29.** The lead published the combined Phase A/R1 checkpoint at `9011233`. The [new verification](project_log.md#cl-008b-synthetic-verification) uses invented inputs. The [predetermined rubric](#cl-008-clipping-review-rubric) applies unchanged. No cohort clipping findings or ADC decision exist.

The planned audit streams one calibrated source per training record. Production uses the accepted ordered-threshold quantizer. Replay repeats production and independently estimates zero-centered integer bins by division, correcting at the exact binary edges. The second path reconstructs midpoints directly from signed integers. It pools separate signed, absolute and squared sums, retains extrema and uses strict overrange comparisons. Counts must match exactly. Float metrics use relative and absolute tolerances of 1e-12. The production aggregate must also reproduce byte for byte under canonical serialization. A mismatch stops verification.

Both paths share the source decoder, lead selector and resampler. Matching summaries cannot establish clinical accuracy, reveal every compensating error or validate the analog front end. Processing all ten seconds includes the approved filter boundaries. No diagnostic grouping, new exclusion or patient reassignment is permitted. The additional range comparisons do not expand the 27-design final benchmark.

**2026-12-30 · [Independent synthetic review](project_log.md#cl-008b-independent-evidence-review).** Both V4 paths matched the accepted synthetic population digest. The lead measured 3.376585 s for production and 4.326853 s for replay using 32 invented sources. Scaling gives 68.5446 minutes combined before real-data overhead. The synthetic replay compares aggregate quantities. It shares the upstream processing and NumPy floating-point operations, so agreement does not rule out common errors or cancellation. No real clipping measurements exist. Keep ±10 mV provisional pending separately authorized training-only evidence and a recorded decision.

**2026-12-30 · [Software acceptance](project_log.md#cl-008b-software-acceptance).** The lead accepted the synthetic evidence and approved publishing the software before any observations from the training cohort. Record the verified publication revision for both future passes. Keep protocol v1.2, the candidate policy, upstream inputs and the environment fixed. This decision leaves the [range review rubric](#cl-008-clipping-review-rubric) and 27-design benchmark unchanged. Training access, range approval and overall CL-008 acceptance remain separate decisions.

## Append a research session
- Date / session ID:
- Research question or engineering objective:
- Decision IDs and associated reasons (include alternatives, trade-offs, approval):
- Methods and inputs (dataset version, split, configuration, code version, environment and seed as applicable):
- Actual observations, units and checks; exact command/result paths:
- Interpretation, limitations and potential confounders:
- Deviations and why (new decision ID if methodology changed):
- Open questions / next proposed action:
- Active time reported by lead:

Do not enter estimated results as observations. Keep experiment manifests and compact result files under results/ when produced. Link evidence by relative path or commit after the lead creates it; no fabricated commit IDs.

## Training audit and range decision

**2026-12-30 · Protocol v1.2, [D-075](decisions.md#d-075-common-benchmark-range).** After software publication at `19d6e97472bef81651ff4dcbadc8e603c4c86ab3`, the lead personally ran preflight, production and complete independent replay in the same clean environment. The [aggregate archive](tasks/CL-008-training-audit.json) retains the original measurements and identifies the later policy separately. Both passes covered 17,084 eligible training recordings from 14,823 patients in folds 1–8. No label stratification, rescaling, additional exclusions or held-out waveform analysis. Keep the 21,388-record eligible cohort and publisher assignments unchanged.

The [predetermined rubric](#cl-008-clipping-review-rubric) requires inspection of every nonzero population. For each matched grid, the table gives strictly clipped scalar samples / affected recordings / maximum percentage clipped within a recording. Scalar denominator = 17,084 × 10 × Hz × lead count. Do not pool overlapping subsets or count the same clipping three times for bit depth.

| Leads | Hz | ±5 mV | ±10 mV | ±20 mV |
|---:|---:|---:|---:|---:|
| 1 | 100 | 32 / 2 / 2.900 | 0 / 0 / 0 | 0 / 0 / 0 |
| 1 | 250 | 78 / 2 / 2.800 | 1 / 1 / 0.040 | 0 / 0 / 0 |
| 1 | 500 | 155 / 2 / 2.800 | 2 / 1 / 0.040 | 0 / 0 / 0 |
| 3 | 100 | 2392 / 61 / 33.267 | 150 / 8 / 2.533 | 49 / 4 / 1.167 |
| 3 | 250 | 6125 / 62 / 33.133 | 611 / 10 / 5.720 | 227 / 4 / 1.427 |
| 3 | 500 | 12544 / 64 / 33.140 | 1790 / 10 / 9.500 | 1048 / 4 / 5.360 |
| 12 | 100 | 9208 / 218 / 25.567 | 1125 / 30 / 4.267 | 387 / 9 / 1.908 |
| 12 | 250 | 23170 / 233 / 25.540 | 3071 / 33 / 4.273 | 1068 / 10 / 1.880 |
| 12 | 500 | 46662 / 238 / 25.545 | 6716 / 34 / 4.275 | 2727 / 10 / 1.853 |

At ±10 mV and 500 Hz, 12 leads gave 4,120 low and 2,596 high excursions, or 6.55 per million combined. One exact positive endpoint remained in range. V5 contributed 2,564 excursions. With three leads, I contributed 1,661 of 1,790. The pooled fractions conceal concentration. At 250 Hz, the largest positive input implied by the upper exceedance was approximately 38.306 mV compared with 32.716 mV at 500 Hz. Different sampling grids and filtering can affect extrema. Aggregate data cannot determine the source or significance of any individual excursion.

The archive gives signed bias, MAE, RMSE and maximum absolute error in mV for all comparisons. Granular and total errors include every sample. In-range denominators change with the candidate. At 12 leads, 500 Hz and 12 bits, total MAE was 0.738 / 1.312 / 2.457 µV for ±5 / ±10 / ±20 mV. Corresponding total RMSE was 40.052 / 27.933 / 11.066 µV. Rare large errors carry more weight when squared. ±5 mV minimized granular and in-range RMSE on all 27 matched designs. ±20 mV minimized total RMSE on every multilead grid at 12 and 16 bits.

The lead approved **−10 to +10 mV** as a lower-depth precision and saturation compromise. The 12-lead 500 Hz clipping reduction versus ±5 mV was approximately 85.6%. At 8 bits this choice minimized total RMSE on five grids and retained half the step of ±20 mV. Eight grids still clipped. There is no automatic optimum. The [v2 policy](../configs/quantizer-v2.json) governs future use while v1 and the MVP remain frozen historical inputs. Retain all samples, including clipped ones, and the unmodified source separately from the simulated reference.

Repeated production and original aggregates matched in canonical bytes. The separate signed-bin and moment calculations agreed under the specified tolerances. Both paths share decoding, calibration, selection, filtering and numerical libraries. No isolated oracle residuals were saved. These data cannot establish physical device performance, safety, clinical validity or effects on classification. A future benchmark will be conditional on this common range.

**2026-12-30 · [CL-008 accepted](project_log.md#cl-008-formal-acceptance).** The project lead accepted the fixed-range quantizer and clipping audit after independent verification of D-075. The training measurements remain attributed to the three-candidate audit on the original experiment revision. The later benchmark policy was verified on synthetic inputs. No additional waveform processing or predictive evaluation was part of acceptance.

## CL-009 measurement policy

**2026-12-30 · Approved methods addendum to protocol v1.2.** The lead approved [D-076 through D-085](decisions.md#cl-009-measurement-decisions). The pinned protocol, historical audit, benchmark grid and common ±10 mV range remain unchanged. Only theoretical payload calculations and synthetic payload verification are authorized in stage A.

### Logical payload

For C retained channels, f samples per second per channel, b logical bits per scalar code and T = 10 seconds, count C × f × T scalars. Raw rate R = C × f × b bits/s. Recording bits = scalar count × b. Every approved recording divides exactly into bytes at eight bits per byte. Report R / 96,000 and 100 × (1 − R / 96,000) percent reduction relative to L12-F500-B16 (120,000 bytes). Equal rates can describe different designs.

For L03-F250-B12, 7,500 samples at 12 bits occupy 11,250 bytes under ideal packing. NumPy element storage would take 15,000 bytes for uint16 codes or 60,000 for float64 voltages. Serialized file sizes also depend on format. Communication framing, retransmission, compression and hardware behavior are outside this model. These theoretical values imply no measured link throughput, hardware cost or power consumption.

### Approved fidelity definitions

Let X be the original calibrated retained channels at 500 Hz, A the native CL-007 output and Q the reconstructed CL-008 voltage. The simulated 16-bit reference has undergone quantization. Keep X separate. For evaluation alone, U maps a native series s of length N to indices j = 0…4999. With m = 500/f and (i,r) = divmod(j,m), retain s[i] exactly at r = 0. Otherwise use (1 − r/m)s[i] + (r/m)s[i+1], with virtual s[N] = s[N−2]. Use identity at 500 Hz. Four final points at 100 Hz and one at 250 Hz use that reflection. Interpolation cannot recover information lost during downsampling.

Measure Q−A at the native rate, U(A)−X for sampling and interpolation, U(Q)−X for combined error and U(Q)−U(A) for the common-grid ADC contribution. The last two component residuals U(A)−X and U(Q)−U(A) sum to the combined residual. Squaring introduces a cross term, so adding stage RMSEs is invalid. Retain all samples. Preserve the CL-008 separation of granular error from strict overrange distortion and report exact endpoints separately from clipping.

For each comparison use its subtracted operand as reference x and estimate minus reference as error e. Pool n corresponding scalar observations before division. Report RMSE = √(Σe²/n), MAE = Σ|e|/n, bias = Σe/n, maximum |e| in mV and 100√(Σe²/Σx²) percent. If reference energy is zero, report an undefined relative value with reason and count. Preserve absolute metrics and pooled contributions. Never insert an epsilon. Reject malformed, empty or nonfinite inputs and unrepresentable results. Test tiny nonzero energy separately for scale sensitivity. For bounded synthetic fixtures use absolute and relative tolerances of 1e−12 in output units (percentage points for absolute percentage tolerance). Counts, metadata and specified identity operations are exact.

Keep designs, comparisons, lead groups and windows separate. Measure the full [0,10) seconds, plus [0,1), [1,9) and [9,10). Report retained channels and coverage, matched II across designs and I, II, V2 for three versus twelve leads. Never impute missing channels. Report pooled per-lead results and per-record measurements. Summarize recording RMSE by median, p95 and maximum. Interpolate sorted values at zero-based position (k−1)p for k recordings. Repeated recordings give those patients greater pooled weight. These metrics cannot assess unmeasured channels, clinical validity or diagnostic performance. Macro-AUROC remains a future predictive endpoint.

**2026-12-31 · [CL-009 accepted](project_log.md#cl-009-formal-acceptance).** The [combined evidence](tasks/CL-009-metrics.json) covers 27 theoretical designs and synthetic comparisons. The three invented sources contributed 1,224,000 native ADC observations and 2,160,000 in each common-grid comparison. Each comparison has its own denominator. At 17,084 recordings, the 2,736 RMSE histories alone would require approximately 356.61 MiB before capacity overhead, interpreter, libraries, accumulators and transient arrays. Any proposed cohort run requires separate resource review and authorization.

## M2 Acquisition review

**2027-01-01 · Accepted under [D-086](decisions.md#m2-acquisition-acceptance).** The [integrated review](tasks/M2-acquisition-verification.json) answers two distinct questions.

**Does the acquisition software implement the approved design?** Fresh synthetic verification covered all 27 configurations. They produce 22 distinct theoretical rates because different combinations of channel count, sampling rate and bit depth can have the same product. A 12-bit value stored in a 16-bit element still contributes 12 logical bits. Packed payload excludes framing, file formats and transport overhead. It cannot establish hardware cost or energy savings.

The alignment and error checks used invented signals. The largest absolute alignment difference was 8.88 × 10⁻¹⁶ mV and the largest signed decomposition difference was 5.55 × 10⁻¹⁷ mV. These are numerical verification differences. They do not estimate acquisition error in patients. The original calibrated reference stays separate from the simulated 16-bit design. Centered filtering uses future samples and assumes reflected boundaries. Interpolation cannot restore lost bandwidth. Matching retained channels leaves omitted information unmeasured. Compatible arrays alone cannot prove recording identity. Scalar pooling gives greater weight to patients with multiple recordings.

**What real-data evidence supports the fixed range?** Phase G authenticated the [existing CL-008B production and replay evidence](tasks/CL-008-training-audit.json) for 17,084 training recordings from 14,823 patients in folds 1–8. The stored canonical aggregates and provenance matched exactly. Independently calculated quantization and pooled statistics agreed within tolerance. Both paths shared decoding, lead selection and resampling. No separate independent residual series was retained.

At 12 leads and 500 Hz, ±10 mV reduced clipped samples by about 85.6% compared with ±5 mV. Affected recordings fell from 238 to 34. The selected range gave the lowest eight-bit total RMSE in five of nine grids. Clipping remained in eight grids, with a worst recording fraction of 9.5%. The wider ±20 mV range often performed better at higher bit depths on multilead signals. The [D-075](decisions.md#d-075-common-benchmark-range) compromise preserves every eligible recording. The reasons for extreme amplitudes and their predictive consequences remain unknown.

### Capacity and inference limits

The highest measured individual process RSS during milestone verification was 222,461,952 bytes. The three-record synthetic integration allocated 306,432 bytes for RMSE buffers. The projected numerical values alone for 2,736 histories × 17,084 recordings × 8 bytes require 373,934,592 bytes (356.61 MiB). Array capacity, interpreter, libraries, accumulators, transient arrays and percentile calculations add memory. The regression RSS and projection describe different workloads and cannot simply be added to estimate peak usage.

**Full-cohort feasibility remains unresolved.** Require a separate capacity assessment and explicit authorization before empirical waveform fidelity execution. No new patient data were processed for this milestone. No validation or test distributions informed these decisions. This evidence supports no conclusions about predictive performance, clinical safety or physical device suitability.
