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
