# CardioLens research protocol — v1.1

Status: approved scope and class-imbalance decision incorporated; implementation not started. See decisions.md for approval/verification status of implementation details. The digitizer input range remains explicitly provisional pending training-only clipping assessment.

## Research question

How do ECG lead configuration, sampling frequency, and ADC resolution individually and collectively affect multi-label classification and waveform payload requirements?

## Hypotheses

- Reduced leads may affect diagnostic categories differently.
- Lower sampling rates may decrease payload without a proportional decrease in classification performance.
- Coarser quantization may distort waveforms and affect classification.
- Multiple configurations may provide non-dominated performance-resource trade-offs.
- Acquisition effects may depend on model architecture (conditional on CNN comparison).

## Data and labels

PTB-XL v1.0.3, 21,799 ten-second ECG records from 18,869 patients, source waveforms stored at 500 Hz. Map diagnostic SCP codes to the five superclasses NORM, MI, STTC, CD, HYP. Exclude records without an eligible superclass and report their count. Map only diagnostic entries in scp_statements.csv from scp_codes. Audit eligibility, ambiguous or unknown likelihood values (zero may indicate unknown rather than absent), exclusions, contradictory annotations and class co-occurrence. Do not infer NORM from absence of an abnormal label or from rhythm labels. Preserve the class order NORM, MI, STTC, CD, HYP.

Use folds 1–8 for training, 9 for validation, and 10 for held-out testing. Verify patient separation using metadata. Use waveform features only and fit learned preprocessing on training data. Select configurations and thresholds using validation data, then evaluate prespecified finalists on fold 10.

## Acquisition parameters

Full factorial target: 3 lead subsets × 3 sampling frequencies × 3 bit depths = 27 configurations.

- 1 lead: II; 3 leads: I, II, V2; 12 leads: conventional set.
- Sample frequencies: 100, 250, 500 Hz.
- ADC resolutions: 8, 12, 16 bits.
- Proposed fixed, input-referred quantizer range: −10 to +10 mV; assess clipping on training data, document any adjustment before benchmark runs.
- Use anti-alias filtering before downsampling (proposed scipy.signal.resample_poly). Preserve physical amplitude units (mV); no per-record normalization before quantization. Proposed uniform midrise reconstruction: 2^b equal bins across the fixed input range, midpoint reconstruction, explicit clipping and boundary convention. Final implementation and clipping assessment require approval before benchmark.
- Keep unmodified source recordings as a sanity reference. The 12-lead/500 Hz/16-bit simulated reference differs from the original source if re-quantized.

## Models

Required: feature-based Random Forest with fixed, documented training settings and a training-prevalence reference. Fit five independent binary models (one per label) per acquisition configuration. Compare unweighted (class_weight=None) and per-label balanced (class_weight="balanced") baselines using the same split and fair methods; the full grid would require 270 binary RF fits (excluding pilots/refits). Defer synthetic training data (including SMOTE and ADASYN). Feature sets, hyperparameters and threshold selection policy must be documented and approved before the benchmark. Target: lightweight 1D CNN compared on selected configurations only if time and resources allow. If resources are limited, prespecify a smaller experiment grid before running full benchmarks and state the reduction.

## Outcomes and interpretation

Primary: macro-AUROC and tightly packed raw waveform payload (lead count × samples/s × bits/sample). Also report macro-average precision, F1, per-class sensitivity, specificity, precision, quantization error, clipping, inference latency and model size as feasible. Use noise stress tests only after the core comparison works. Use measured validation objectives to construct a Pareto frontier (minimize raw payload rate; maximize macro-AUROC). Report strategy-specific comparisons or a prespecified joint comparison. Select finalists before inspecting fold 10. A 12-lead/500 Hz/16-bit raw payload is 96,000 bits/s; this excludes headers, compression, storage padding and device overhead. Provide uncertainty estimates for selected test contrasts where feasible.

A retrospective benchmark on simulated acquisition configurations does not establish hardware fidelity, safety, clinical validity, energy savings, manufacturing cost, or healthcare accessibility. No patient-specific diagnostic use.

## Selected references

- PTB-XL v1.0.3: https://physionet.org/content/ptb-xl/1.0.3/
- Strodthoff et al. (2021): https://doi.org/10.1109/JBHI.2020.3022989
- PhysioNet/CinC reduced-lead challenge (2021): https://physionet.org/content/challenge-2021/1.0.3/
- Saeed et al. (2021): https://doi.org/10.1109/TBCAS.2021.3136206
- González-Cabeza et al. (2025): https://doi.org/10.1016/j.medengphy.2025.104419
- Freedman et al. (2026): https://doi.org/10.1016/j.hrthm.2026.07.045
- ExChanGeAI (2026): https://doi.org/10.2196/81116

This initial focused literature review is not a systematic review or a patent search. Novelty of the integrated workflow has not been conclusively established.
