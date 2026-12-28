# Acquire and verify PTB-XL 1.0.3

Use the [PhysioNet release](https://physionet.org/content/ptb-xl/1.0.3/) and [versioned file inventory](https://physionet.org/files/ptb-xl/1.0.3/). The [acquisition script](../scripts/acquire_ptbxl.py) uses the Python standard library, a local Git checkout and the project environment on macOS. The release contains both 500 Hz originals and 100 Hz copies. Only the 500 Hz originals are approved research inputs (D-002).

## Before downloading

1. From the repository root, use the [local setup](../README.md) with Python 3.11 or 3.12. Use the explicit interpreter below even if another environment is active.
2. Run the offline preflight. It checks the interpreter, dataset configuration, destination, Git exclusions and free space. Record the output. No network transfer occurs.

   ```bash
   .venv/bin/python scripts/acquire_ptbxl.py --preflight
   ```

3. Confirm local-only storage. Check the path with `pwd -P`. On macOS, open **System Settings → your name → iCloud → Drive (or iCloud Drive)**. If the repository is under Desktop or Documents, verify [Desktop & Documents Folders](https://support.apple.com/en-us/109344) is off or iCloud Drive sync is disabled. Check other sync and backup clients too. Git ignores have no effect on cloud sync. The script flags common paths but cannot determine your account settings. If sync is active or uncertain, stop and arrange a local-only location before retrying. Changing sync settings can move files.
4. Allow at least **16 GiB free** before starting. PhysioNet lists 1.7 GB compressed and 3.0 GB uncompressed. The initial estimate allows 6 GiB for the archive and one extracted copy, leaving a 10 GiB system reserve. Keep other disk-intensive work paused. The script checks the reported download length, measures the ZIP allocation and rounds each member up to the filesystem allocation unit. It checks free space during writes and stops if the revised estimate exceeds the budget or threatens the reserve. Other processes can still consume space.

## Run one command at a time

After the preflight passes and local-only storage is confirmed, start acquisition. Run only one instance, leave the checkout unchanged and avoid opening the raw folders in Finder during verification.

```bash
.venv/bin/python scripts/acquire_ptbxl.py --acquire --confirm-local-only
```

This retrieves the [publisher checksum inventory](https://physionet.org/files/ptb-xl/1.0.3/SHA256SUMS.txt) directly and the [official ZIP](https://physionet.org/content/ptb-xl/get-zip/1.0.3/) through one HTTPS 302 redirect to `https://physionet-open.s3.amazonaws.com/ptb-xl/ptb-xl-1.0.3.zip`. The script checks the destination before following it. If the publisher changes the route or encoding, stop and recheck the release page and response headers. Keep TLS and checksum checks enabled.

A previously downloaded local ZIP is checked against the same publisher inventory before use. The script allows only expected release paths, rejects links and conflicting names, and never runs the bundled example. Files are verified in staging before a same-filesystem rename into the final directory.

After a zero exit and a `PASS` line matching the acquisition run ID, run the independent local check.

```bash
.venv/bin/python scripts/acquire_ptbxl.py --verify-only
```

This creates a new run ID, checks the local checksum index against its acquisition fingerprint, rehashes every listed file and repeats inventory and metadata checks offline. A retained ZIP must also match its original local fingerprint. Keep the ZIP through review. If the lead later reclaims its space, the offline check records a null ZIP fingerprint and still verifies the source tree.

## Local files and evidence

Only this README belongs in Git under `data/`. Never force-add data. Keep these paths local.

| Path under `data/` | Contents |
|---|---|
| `downloads/ptb-xl-1.0.3.zip` | Archive, with adjacent `.zip.part` and `.zip.etag` as applicable |
| `.staging/ptb-xl-1.0.3/` | Extraction pending verification |
| `raw/ptb-xl/1.0.3/` | Preserved source files, including both waveform directories |
| `manifests/ptb-xl-1.0.3.json` | Original successful acquisition report |
| `manifests/ptb-xl-1.0.3-verify-<run_id>.json` | Fresh offline report linked to the acquisition run and report SHA-256 |
| `processed/` | Reserved for later derived data |

Keep experimental outputs in the project's separate `results/` area. Do not edit the preserved source files.

### Review checklist

- Compare both run IDs with their terminal output and check `result`, version, source URLs, times, runtime, archive sizes and free-space readings. Check the second report's acquisition ID and acquisition manifest digest against the first report.
- `base_git_head` identifies the checked-out base. A dirty tree or untracked script means the base alone cannot reconstruct the run. Compare `script_sha256` with the script actually used. Before changing files, independently check fingerprints with `shasum -a 256 scripts/acquire_ptbxl.py data/manifests/ptb-xl-1.0.3.json`.
- PhysioNet supplies **per-file SHA-256 values**. The local `publisher_index_sha256` identifies that list. An embedded index must match the separately fetched list byte for byte. If absent, the original fetched list is saved alongside the extracted files. The index has no self-checksum. The **local ZIP fingerprint** identifies the downloaded bytes and allows later comparisons. It provides no independent publisher certification of the archive.
- Expect 21,799 unique metadata recording IDs and one matching `.hea`/`.dat` pair per ID in each of `records500/` and `records100/`. Gaps in IDs are valid. The check reads only identifiers and waveform references for validation.
- Expect 87,196 waveform files and seven additional hashed files (`LICENSE.txt`, `RECORDS`, `example_physionet.py`, `ptbxl_database.csv`, `ptbxl_v102_changelog.txt`, `ptbxl_v103_changelog.txt`, `scp_statements.csv`). That gives 87,203 expected publisher entries and 87,204 local files including the index. The [reviewed CL-003 runs](../docs/tasks/CL-003-ptb-xl-provenance.json) matched these counts. Check them again on every acquisition. Missing, extra, duplicated or mismatched files block success.
- Check `git ls-files -- data` returns only `data/README.md`. Check `git status --short` for unexpected paths. Review the two aggregate JSON reports before sharing them. Keep all raw files, downloaded lists, diagnostic paths and patient-level information private. The [aggregate evidence](../docs/tasks/CL-003-ptb-xl-provenance.json) records the SHA-256 of each original local report. Compare the publisher index and inventory across independent installations. Run IDs, timestamps and manifest hashes are specific to each run.

## If a check fails

A failed or interrupted run has no valid pass. Do not use a previous report as current evidence. Retain the run ID and error, redacting any local paths or record-level examples before sharing.

| Situation | Recovery |
|---|---|
| Insufficient space | Stop, reassess free space and existing files, then repeat preflight. No automatic deletion occurs. |
| Interrupted transfer | Retry acquisition with the partial file and validator in place. Up to three ZIP transfer attempts are made for I/O errors. Appending requires a matching strong ETag, HTTP 206 and an exact byte range. |
| Server refuses resume, missing validator, invalid ZIP | Inspect the partial file and ETag together. Only after review, set them aside in ignored storage or manually remove the unusable pair before a clean retry. Account for any retained bytes. |
| Incomplete staging | Inspect the failure first. Keep any valid ZIP. After review, move the incomplete staging directory out of the expected path within ignored storage before retrying. Never rename it into the raw directory yourself. |
| Unexpected files, source changes, checksum or metadata discrepancy | Stop. Compare the versioned publisher listing, checksum inventory, archive contents and local paths. Investigate the cause before retrying. Never edit the published checksums or waive a mismatch. |
| Existing release or missing original report | Use verification-only for a documented release. If evidence is missing or a rename was interrupted, preserve all files including temporary reports and investigate before proceeding. |

These checks establish file integrity and structural completeness. Label mapping, patient separation, waveform decoding and experimental validity require later review.

## Attribution

Preserve the release's `LICENSE.txt` and credit the creators and PhysioNet under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain applicable notices and identify any changes to derived materials. CL-003 preserves the source bytes. CardioLens software licensing is a separate open decision.

- Wagner, Strodthoff, Bousseljot, Samek and Schaeffter (2022). [PTB-XL, a large publicly available electrocardiography dataset, v1.0.3](https://doi.org/10.13026/kfzx-aw45). PhysioNet.
- Wagner et al. (2020). [PTB-XL, a large publicly available electrocardiography dataset](https://doi.org/10.1038/s41597-020-0495-6). Scientific Data.
- Pollard et al. (2026). [PhysioNet as a global platform for biomedical research](https://doi.org/10.1038/s44360-026-00096-z). Nature Health.

## CL-004 diagnostic label audit

Use this procedure after CL-003. Keep the checkout local-only, including on Desktop. Run from the repository root with the project Python 3.11 or 3.12 environment. No network, new package, archive extraction or waveform access is needed. Leave at least 25 MiB of working space above the 10 GiB reserve.

### Run and verify

Execute these commands separately. Stop on any nonzero exit. Record each terminal run ID. Keep the inputs and code unchanged between runs.

1. Check the metadata, configuration, Git exclusions and disk capacity. This reads the recording header and validates the statement catalog without generating targets.

   ```bash
   .venv/bin/python -B scripts/audit_labels.py --preflight
   ```

2. After `PASS preflight`, generate the local files once. This command refuses to overwrite an existing release output directory or audit manifest.

   ```bash
   .venv/bin/python -B scripts/audit_labels.py --run
   ```

3. After `GENERATED`, run a separate process to recompute targets, issues and aggregates from the verified sources. It checks the original manifest fingerprint and compares the derived files byte for byte. It uses the same frozen algorithm, so shared logic errors still require tests and review.

   ```bash
   .venv/bin/python -B scripts/audit_labels.py --verify-only
   ```

4. After `VERIFIED`, inspect only the local reports and fingerprints. Each verification creates a distinct report. Match the terminal ID to the filename before using any result.

   ```bash
   for report in data/manifests/cl-004-*.json; do
     printf '%s\n' "$report"
     .venv/bin/python -B -m json.tool "$report"
   done
   shasum -a 256 data/manifests/cl-004-label-audit.json \
     data/processed/ptb-xl/1.0.3/labels.csv \
     data/processed/ptb-xl/1.0.3/label_issues.csv
   git ls-files -- data
   git status --short
   ```

The verification report's `audit_run_id` and `audit_manifest_sha256` must match the original ID and observed manifest hash. Both `evidence` sections must agree, including the CSV fingerprints in `output_sha256`. Only `data/README.md` should be tracked under data. Keep the two original reports local. Share reviewed aggregate evidence only. Never publish the CSVs, individual SCP dictionaries, identifiers or diagnostic examples.

### Interpreting the results

Compare the aggregate `evidence` with the [reviewed CL-004 audit](../docs/tasks/CL-004-label-audit.json). The separate `training_source_review` section records a read-only review of folds 1–8 after execution. See the [method and findings](../docs/research_record.md#cl-004-training-annotation-review). Run identifiers and report fingerprints are specific to each execution. The field `norm_with_abnormal_records` counts annotations selected for review. It does not establish a clinical inconsistency.

The [script](../scripts/audit_labels.py) checks the publisher index against the [CL-003 record](../docs/tasks/CL-003-ptb-xl-provenance.json) and validates both input files against that index. The [mapping module](../src/cardiolens/labels.py) accepts bounded, flat dictionary literals with unique string keys and finite numeric likelihoods. It inspects syntax without executing the input. The [audit module](../src/cardiolens/label_audit.py) uses only the recording ID, annotation dictionary and publisher fold number.

| Local file under `data/` | Contents |
|---|---|
| `processed/ptb-xl/1.0.3/labels.csv` | Eligible recording IDs in numeric order, then NORM, MI, STTC, CD and HYP binary columns. Multiple classes can coexist. |
| `processed/ptb-xl/1.0.3/label_issues.csv` | Restricted row-level dispositions, primary reasons, unknown codes and potential contradictions. Do not use for exploratory held-out analysis. |
| `processed/ptb-xl/1.0.3/audit.sha256` | Fingerprint of the generation manifest used to detect stale or modified evidence. |
| `manifests/cl-004-label-audit.json` | Generation run, input and code hashes, approved decisions, output hashes and aggregate checks. |
| `manifests/cl-004-verify-<run_id>.json` | Verification results linked to the original manifest. |

- `evidence.audit.cohort` covers all folds. Confirm that eligible, excluded and quarantined totals sum to 21,799. Only one primary exclusion or quarantine reason applies per recording. Unknown-code flags can overlap these dispositions. Investigate unknown codes before acceptance.
- `evidence.audit.training` covers folds 1–8 only. Class counts and prevalence use eligible training recordings. Prevalence is a fraction, or null for an empty denominator. Matrix entries count recordings with both labels. The matrix must be symmetric with class counts on its diagonal.
- Training likelihood counters cover valid parsed statements, including those from excluded records. The diagnostic counters restrict this to publisher-designated diagnostic statements before deduplication. Zero means unknown. The intermediate bucket covers values strictly between zero and 100. Review the training count of explicit NORM with another class. Do not discard these labels or tune policies on folds 9 or 10.

### If a check fails

A source or configuration mismatch, schema error or invalid diagnostic mapping blocks processing. Preserve the originals and investigate. A count mismatch or quarantined record blocks target release. Inspect `manifests/cl-004-blocked-<run_id>.json` locally. The corresponding `processed/ptb-xl/cl-004-blocked-<run_id>/` holds private issues, with no target CSV. Document every resolution and obtain approval before changing policy.

If a write was interrupted or the output directory already exists, preserve it. Preflight checks prerequisites and can pass with existing outputs. A repeated `--run` then stops before label computation and writes no report. This safeguard leaves the original generation and its matching verification evidence intact. The blocked manifests described above apply only to count or quarantine failures after computation. If evidence is incomplete or inconsistent, investigate before recovery. Never substitute a prior report for a failed verification.

## CL-005 patient partitions and waveforms

Use the local-only repository on macOS or Linux, the existing Python 3.11/3.12 environment and the accepted CL-003 and CL-004 artifacts. Keep the data directories private and idle throughout both scans. No network, ZIP extraction or waveform cache is needed. The CLI checks for at least 50 MiB above the 10 GiB reserve and budgets 50 MiB for CL-005 files. Do not move the checkout or edit inputs or code between runs.

The [CLI](../scripts/verify_dataset.py) pins the [accepted CL-004 archive](../docs/tasks/CL-004-label-audit.json) by SHA-256. That archive identifies the exact CL-003 record, configuration, predecessor code, release index and derived files. The CLI also requires the local original run manifests identified in the two archives. A new acquisition or label run will have different run-specific fingerprints. Review and approve a replacement provenance chain separately before using it. Never edit old manifests to make a check pass.

### Execute separately from the repository root

1. Check prerequisites. This writes no report and does not audit the partitions or decode records.

   ```bash
   .venv/bin/python -B scripts/verify_dataset.py --preflight
   ```

2. **One-time generation.** Only after a passing preflight with no existing CL-005 output, run once. Save the terminal run ID. Wait for `GENERATED` and exit status zero.

   ```bash
   .venv/bin/python -B scripts/verify_dataset.py --run
   ```

3. **Repeat verification.** After successful generation use only this mode to verify again. Each verification uses a new ID. Save it and require `VERIFIED` with exit status zero.

   ```bash
   .venv/bin/python -B scripts/verify_dataset.py --verify-only
   ```

Each full run streams all 21,388 eligible recordings sequentially. Progress displays only counts. Each report records the run ID, timestamps, Python, NumPy and WFDB versions, Git base and working-tree state, implementation hashes, upstream provenance, aggregate results and resource measurements. Compare the original and verification `evidence` sections exactly. Timestamps, peak process memory and free space may differ. Do not assume the base commit includes uncommitted code.

### Local files and review

| Path under `data/` | Purpose |
|---|---|
| `processed/ptb-xl/1.0.3/cl-005/index.csv` | Private rows sorted by numeric ECG ID. Patient, fold, partition, relative high-resolution reference and original five targets. |
| `processed/ptb-xl/1.0.3/cl-005/audit.sha256` | Generation manifest SHA-256. |
| `manifests/cl-005-dataset-audit.json` | Generation completion marker. |
| `manifests/cl-005-verify-<run_id>.json` | Separate full scan linked to the original run and digest. |
| `manifests/cl-005-failed-<run_id>.json` | Private diagnostic for audit failures when safe to write. May identify a recording. |

Check the fingerprints locally after both runs. The wildcard lists every successful verification file. Match the exact ID from this execution.

```bash
shasum -a 256 scripts/verify_dataset.py src/cardiolens/dataset.py src/cardiolens/waveforms.py
shasum -a 256 data/processed/ptb-xl/1.0.3/cl-005/index.csv
shasum -a 256 data/manifests/cl-005-dataset-audit.json data/manifests/cl-005-verify-*.json
cat data/processed/ptb-xl/1.0.3/cl-005/audit.sha256
git ls-files -- data
git check-ignore -v -- data/processed/ptb-xl/1.0.3/cl-005/index.csv \
  data/processed/ptb-xl/1.0.3/cl-005/audit.sha256 data/manifests/cl-005-*.json
```

Require the observed digests to match `evidence.code_sha256`, `evidence.index_sha256` and `audit_manifest_sha256`. Require `audit_run_id` to identify the successful generation. Only the data README should be tracked. Keep all these artifacts local. After review, public evidence may include approved aggregate counts, structural checks, provenance, software versions and resource totals. Never publish the index, paths to individual records, patient IDs, individual labels, signal samples or private diagnostics.

### How verification works

The [indexer](../src/cardiolens/dataset.py) checks numeric ECG IDs, patient identity, the exact exclusion set, all binary targets and the publisher path convention. It intersects patient sets for each partition pair and cross-checks a fresh patient-to-fold mapping, for all source records and the eligible subset. Check both cohorts for three zero intersections. A patient spanning two training folds also blocks success. Only structural counts are reported. The saved CSV is compared byte for byte with a fresh reconstruction and its columns are independently checked against the original source and label rows.

The [reader](../src/cardiolens/waveforms.py) requires a canonical local records500 reference, regular files, publisher hashes and single-file WFDB format 16 without skew or offsets. It requires explicit gain, baseline and mV per channel before WFDB decoding. Each result must be a finite float64 array of shape (5000, 12), 500 Hz for ten seconds. Only AVR, AVL and AVF spelling aliases are allowed. No channel permutation or second calibration is applied. Require 21,388 decoded records and 42,776 matching pair-member hashes in each successful report.

### Stop on failure

A nonzero exit is never success. Record the mode, run ID and reason. Initial prerequisite or overwrite refusals can occur before any failure report. A missing completion marker after interruption means the index is unusable. Preserve everything and investigate before retrying. Never delete or regenerate existing outputs to bypass a refusal. No source correction, patient reassignment, waveform repair or additional exclusion is authorized.

### Reviewed CL-005 reference

The [aggregate archive](../docs/tasks/CL-005-dataset-verification.json) preserves the common evidence from the original generation and verification once, both report hashes, structural counts by fold, calibration requirements and measured resource use. The [independent review](../docs/research_record.md#cl-005-structural-results) reconciles the original and eligible cohorts. The verification filename uses the verification run ID. Its `audit_run_id` points back to generation. A comparison using the wrong ID requires selecting the right existing report. Preserve the successful runs.
