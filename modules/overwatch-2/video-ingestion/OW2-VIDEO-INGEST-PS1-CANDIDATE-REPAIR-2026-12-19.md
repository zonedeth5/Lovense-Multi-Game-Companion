# OW2 Video Ingestion — Single-File PowerShell Candidate Repair

**Date:** 2026-12-19  
**Repository:** zonedeth5/Lovense-Multi-Game-Companion  
**Candidate branch:** `candidate/ow2-single-ps1-video-ingestion`  
**Starting branch head:** `9c90551173e2999c8a0343d805f917d92583cbe9`  
**Repair head:** `4842e8658d6156c8ce6d56d666718c516896b73b`  
**Disposition:** CANDIDATE_ONLY / NOT_MERGED / NOT_RUNTIME_VERIFIED

## 1. Objective

Consolidate the Overwatch video intake, rights gate, download/cache, FFprobe provenance, chunking, labels, manifests, storage accounting, and backup into one deployable Windows PowerShell 5.1 entry point. Preserve the separate integration harness and keep all real-media acquisition blocked until source-specific authority and retention evidence are supplied.

## 2. Existing single-file runner inspected

Artifact: `modules/overwatch-2/video-ingestion/Invoke-OW2VideoIngestion.ps1`.

The existing candidate runner already provides:

- `-CatalogPath`: parse the Markdown video catalog into a reference-only intake template and work-remaining report.
- `-InputManifest`: accept a per-source manifest.
- `-SelfTest`: run embedded deterministic synthetic assertions.
- `-Materialize`: opt-in acquisition/processing path.
- Source-specific authorization evidence: authority status, evidence file and SHA-256, owner, basis, human review, purpose, retention policy, and permitted acquisition method.
- Direct HTTPS media-file acquisition through aria2c; platform/watch-page and stream-manifest URLs are rejected.
- Resumable cache, expected byte-count and optional SHA-256 checks.
- FFprobe source metadata and source PTS/time-base capture.
- Experimental physical FFmpeg stream-copy chunks and virtual 5/10/20/40/80-second PTS candidate plans.
- Per-chunk JSON provenance/metadata labels, JSONL manifests, storage ledger, and work-remaining report.
- rclone copy/check for chunks, labels, and manifests, with a mandatory configured remote when materializing.

The runner is explicitly noncanonical. Its own output keeps frame index, frame count, exact frame ownership, semantic truth, and winning chunk duration unresolved.

## 3. Changes committed in this repair

1. **Storage-ledger correction** — the pre-run free-space value was referenced as `$free` without being assigned. The runner now captures `$free=Get-DiskFreeBytes $outRoot` once, uses it for the preflight capacity gate, and writes that observed value to `storage_ledger.json`.
2. **Integration assertion** — the integration harness now asserts that pre-run free bytes, post-run free bytes, and the configured working-set cap are present and numeric/positive in the storage ledger.
3. **Windows PowerShell 5.1 CI path** — the candidate workflow now installs FFmpeg and rclone, runs the embedded self-tests and catalog preflight, runs the full synthetic downloader→probe→chunk→label→local-backup integration harness, and uploads the retained synthetic evidence directory as a workflow artifact.

### Exact commits

| Commit | Change |
|---|---|
| `87769a98a90d327896b6e20358af8df3995e25da` | Capture preflight free space |
| `4122ef791bca825b954d0c34288fbf249d4b617e` | Assert storage-ledger values in integration harness |
| `4842e8658d6156c8ce6d56d666718c516896b73b` | Run full integration pipeline in Windows CI and preserve artifacts |

All three changed paths were fetched back from the candidate branch. Exact fetch-back: PASS.

## 4. Catalog reconciliation

The candidate catalog file is `modules/overwatch-2/research/OVERWATCH_VIDEO_INGESTION_CANDIDATES_2026-12-18.md`.

An independent scan of the fetched Markdown table found:

- 112 candidate rows.
- 112 unique source IDs; no duplicate IDs in that table.
- 17 rows explicitly marked VERIFIED.
- 50 rows with a parseable 2026 upload date.

These are catalog/table observations, not full-video verification. The runner's parser creates reference-only records and initializes each source's authority status to UNKNOWN. The Windows workflow contains exact assertions for the 112 / 17 / 50 counts, but its PowerShell execution has not yet been observed.

**No catalog video is thereby authorized for download.** The current catalog URLs are primarily YouTube references. The runner deliberately rejects watch-page/platform URLs and accepts only an owner-supplied direct media file or a user-owned local export with hashed authority evidence and a declared retention policy.

## 5. Segmentation boundary observation

A separate Linux FFmpeg smoke experiment generated a 21-second synthetic 30 fps MP4 and used the runner's stream-copy segmenter settings with a 5-second target. FFmpeg produced five chunks. The segment CSV reported starts/ends:

- 0.000000–5.021354
- 5.021354–10.021354
- 10.021354–15.021354
- 15.021354–20.021354
- 20.021354–21.021354

The probed chunk stream start PTS values did not directly equal the CSV start times when interpreted using the source stream time base. Therefore, the physical segment file's FFprobe `start_pts` must not be treated as canonical source-frame ownership without an independent source-frame/timestamp map.

Official FFmpeg documentation states that the segment muxer starts a new segment at the next keyframe after the requested split unless the input keyframes align with the intended split times: https://www.ffmpeg.org/ffmpeg-formats.html#segment_002c-stream_005fsegment_002c-ssegment

This smoke experiment validates only the installed FFmpeg command path and observed segmentation behavior. It is not execution of the PowerShell runner or the integration harness.

## 6. Evidence and verification matrix

| Check | Status | Basis |
|---|---|---|
| Candidate branch and head identified | PASS | GitHub branch read |
| Runner, harness, workflow fetched back | PASS | Exact GitHub fetch-back |
| Catalog table count | PASS — static scan | 112 unique IDs, 17 VERIFIED, 50 2026 dates |
| FFmpeg synthetic segment smoke test | PASS — command-level only | Linux FFmpeg/FFprobe run; 21-second synthetic source |
| Windows PowerShell 5.1 self-tests | NOT_RUN | No PowerShell 5.1 runtime in this execution environment |
| Full PowerShell integration harness | NOT_RUN | Workflow configured; no completed workflow run observed |
| GitHub Actions artifact | NOT_AVAILABLE | No run/artifact reference observed |
| Real media acquisition | BLOCKED / NOT_RUN | All catalog rights UNKNOWN; no approved source manifest |
| Google Drive backup | NOT_RUN | CI uses a local rclone emulator; user Drive remote/folder not configured |
| Frame index and canonical ownership | NOT_IMPLEMENTED | Clock map explicitly reports frame index NOT_BUILT |
| Semantic annotation truth | NOT_STARTED | Labels preserve unknown/review-required states |
| 5/10/20/40/80 duration winner | NOT_ESTABLISHED | Virtual plans only; no comparative benchmark |
| Decord / PyAV / conditional DALI benchmark | NOT_RUN | Separate decoder evaluation remains open |
| 50 GB peak working-set sufficiency | NOT_MEASURED | Formula is a preflight estimate, not peak telemetry |

## 7. Remaining work to make this operational

1. Obtain a completed Windows PowerShell 5.1 CI run and inspect retained raw integration artifacts. Repair any failures before using the runner.
2. Add a source frame index preserving frame ordinal, PTS, DTS, duration, time base, keyframe flag, decode order, presentation order, and discontinuity segments. Compare FFprobe output against PyAV as a timestamp-correctness reference.
3. Separate primary ownership chunks (disjoint half-open frame-ordinal intervals) from semantic event intervals and execution microchunks. Preserve equal-PTS groups and quarantine ambiguous/discontinuous frame records.
4. Validate the machine-readable manifest against the current 0.3.0 draft and complete the A9 F01–F11 remediation/semantic validator work; do not silently mark the draft canonical.
5. Benchmark physical 5/10/20/40/80-second chunking and virtual chunk plans on synthetic CFR, VFR, B-frame, duplicate-PTS, missing-timestamp, and discontinuity fixtures. Keep Decord as the batched frame-reader candidate, PyAV as the timestamp reference, and DALI conditional on actual GPU compatibility.
6. Configure the user's approved Google Drive folder through rclone and run a synthetic remote copy/check before any media batch. The current CI test's local rclone emulator does not establish Drive connectivity.
7. Complete retention/deletion automation, peak storage/RAM/throughput measurement, human semantic annotation/adjudication, and per-source rights review.
8. Only then process a first authorized media batch. No bulk YouTube download is enabled by this candidate.

## 8. Claims appended for this turn

- `OW2-KNOW-051`: FFmpeg segment boundaries under stream copy are keyframe constrained; requested duration is not an exact-boundary guarantee. EXTERNAL + DERIVATION; official FFmpeg documentation; not promoted.
- `OW2-KNOW-052`: The synthetic 21-second run produced five stream-copy segments and showed that chunk FFprobe start PTS cannot be assumed to equal segment CSV start time in the source clock. OBSERVATION + DERIVATION; command-level synthetic experiment; not promoted.

## 9. Change-control disposition

This is an isolated candidate branch. No changes were made to `community-development` or `main`. No merge, vote, canonical adoption, real media acquisition, account access, live game activity, device interaction, or actuation occurred.


## 10. First Windows CI result and remediation

GitHub Actions run `50480979279` executed on Windows PowerShell `5.1.26100.34029` at commit `4842e8658d6156c8ce6d56d666718c516896b73b`.

- Embedded self-tests: **PASS, 15 synthetic assertions**.
- Real catalog preflight: **PASS**, 112 candidates / 17 metadata VERIFIED / 50 2026-dated / all 112 rights UNKNOWN; no media bytes accessed.
- Full integration pipeline: **FAIL** at the mocked aria2 downloader invocation. The test shim exited with code 2 before copying the synthetic fixture. This is a test-harness defect, not evidence of a production download failure.
- Raw workflow artifact was preserved: artifact ID `17307182121`, name `ow2-video-ingestion-synthetic-evidence`, SHA-256 `9ee5e2d98b7675a1702f147795f815d976aaa707c242dde1e3249218bad5804c`.

The harness has since been changed to use a deterministic, precomputed synthetic download destination rather than parsing aria2 command-line switches in a CMD shim. The workflow path filter now also watches the integration harness. This repair is committed at `d28dadf223fb1ea568290735b655efa987808925` and `47c1cd0fa4f68c16a21196b09b817485a3242aea`. The follow-up workflow result is pending/not yet observed at report time.


### Second Windows CI attempt

GitHub Actions run `50481185357` on Windows PowerShell 5.1 again passed all 15 embedded assertions and the 112/17/50 catalog preflight. The deterministic aria2 shim-resolution assertion also passed. The integration then failed when native FFmpeg stderr was surfaced as a PowerShell `NativeCommandError` under `$ErrorActionPreference='Stop'`, despite the failure occurring at the native-command boundary rather than a pipeline assertion.

The second synthetic evidence artifact was retained: artifact ID `17306968337`, SHA-256 `44429ed780e2b385fed97377de1422adbe913249b94c5383831109813dbb6859`.

**Repair committed:** `b2d4d4d1c75ac1fdfb2ac76fb553c34947d3cd05`. Both FFprobe and general native-tool wrappers now temporarily use `$ErrorActionPreference='Continue'` while capturing native output and exit status, then restore the caller's preference before applying explicit exit-code checks. This specifically addresses PowerShell 5.1's native stderr promotion behavior. A third workflow run is pending; do not mark the integration harness green until that run completes.


## 11. Windows PowerShell 5.1 synthetic integration — first complete pass

GitHub Actions run `50481440105` on Windows PowerShell 5.1 completed **SUCCESS** at runner commit `cee806ac1c2ed5686cd91c03d729c0434c269f6b`.

Observed results:

- Embedded self-tests: **15/15 PASS**.
- Catalog preflight: **112 source rows**, **112 unique IDs**, **17 VERIFIED metadata rows**, **50 rows dated 2026**; all 112 remain rights UNKNOWN and no catalog media bytes were accessed.
- Full synthetic integration: **PASS**.
- Synthetic direct-file downloader shim: PASS; no external network request.
- FFprobe provenance and source clock-map artifacts: emitted.
- Physical chunks: **5** for one 21-second synthetic video at a 5-second target.
- Per-chunk JSON labels: emitted.
- Chunk, label, and manifest local-backup trees: file counts and SHA-256 parity verified by rclone check.
- Storage ledger: pre-run free bytes `157841350656`; post-run free bytes `157840109568`; configured cap `53687091200`; peak working bytes remains NOT_MEASURED.
- Final batch ID: `OW2B-bd73afdaffcfdeae`.
- Synthetic source bytes: `580959`; chunk bytes written: `586815`.
- Backup disposition: `CHUNKS_LABELS_AND_MANIFESTS_VERIFIED` against a local rclone emulator, not Google Drive.
- Raw CI artifact: ID `17306767903`; SHA-256 `9e929eb4ccbafb907dbbff1537590201573fba821e9008904930436d0cc1679e`; 1,908,676 bytes.

The complete run log records `INTEGRATION_TEST_PASS` and explicitly states that all media and authority data were synthetic and no network request was made.

## 12. Final remaining-work report correction

Inspection of the retained run-33 artifact found that the initial `work_remaining.json` is created before the backup phase and therefore still said backup verification was required, even though the final batch summary recorded successful local-emulator verification.

An additive `work_remaining_final.json` is now emitted after chunk/label/manifest backup checks, with `drive_backup_status` and the remote batch reference updated. The integration harness now asserts that this final report records verified backup while keeping `frame_index=NOT_BUILT`. This change is committed at `4dfa445fc16b64e6c7ffa68d83aca3593c52cf0f` and `859de27dea80ff126f93d6a9a95f4f8417aeea9c`. The follow-up CI run remains pending.


## 13. Final-work-report integration gate — PASS

GitHub Actions run `50481571970` on Windows PowerShell 5.1 completed **SUCCESS** at runner commit `859de27dea80ff126f93d6a9a95f4f8417aeea9c`.

- Embedded runner self-tests: **15/15 PASS**.
- Real-catalog preflight: **112/112 parsed**, **17 VERIFIED metadata**, **50 dated 2026**, **112/112 rights UNKNOWN**; no catalog media downloaded.
- Synthetic integration pipeline: **PASS**.
- Synthetic source: one 21-second test video; one source processed; zero blocked; five physical chunks; five per-chunk label JSON records.
- Download cache SHA-256 matched the synthetic source.
- rclone local-emulator backup: chunk, label, manifest and final-work-report files passed count and SHA-256 parity checks.
- `work_remaining_final.json` was present in the local output, manifest bundle, and backup emulator. It reports `drive_backup_status=CHUNKS_LABELS_AND_MANIFESTS_VERIFIED` while retaining `frame_index=NOT_BUILT` and `frame_count=UNKNOWN`.
- The configured 50 GiB cap is recorded; peak working bytes remain NOT_MEASURED.
- Raw evidence artifact ID `17306399012`; SHA-256 `d03ffbea8e67b05e3be3b5f5fa0b5f29d4271f57ac106aaf89678b7eca164cd5`; 1,912,573 bytes.

This establishes a successful synthetic Windows PowerShell 5.1 end-to-end test of the candidate script and its local backup emulator. It does **not** establish Google Drive connectivity, permission to acquire the 112 catalog videos, real-media timestamp correctness, frame-ordinal ownership, semantic annotation truth, throughput, or 50 GB peak capacity.

## 14. Current candidate disposition

**SYNTHETICALLY_CHECKED for the tested POC scope; NOT_CANONICAL; NOT_MERGED.**

The candidate runner can now parse the 112-row catalog into a rights-blocked intake template and can process an authorized synthetic direct-file source through download shim, probing, physical chunking, per-chunk metadata labels, manifests, storage reporting, and hash-verified local backup.

The next implementation slice is source-frame indexing and canonical ownership mapping (including PTS/DTS/timebase and discontinuity handling), followed by schema/semantic validation and chunk-duration/decoder benchmarking. Do not run real catalog acquisition until source-specific authority and retention evidence is supplied and Google Drive has been configured and verified.
