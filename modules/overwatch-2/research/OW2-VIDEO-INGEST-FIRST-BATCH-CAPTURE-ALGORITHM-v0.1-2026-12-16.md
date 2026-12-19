# Video-ingestion first-batch capture algorithm v0.1

**Run 7 / Global Cycle 178 / Overwatch Module Cycle 177 / Stage 4**  
**Task:** `TASK-OW2-VIDEO-INGEST-001`  
**Disposition:** DESIGN / NOT IMPLEMENTED / NOT EXECUTED  
**Canonical pipeline:** unchanged

## 1. Purpose

Define the first bounded batch's deterministic intake, metadata capture, timestamp mapping, virtual chunk planning, measurement, validation, and resumable recordkeeping. The first batch is an instrumentation and correctness baseline, not a throughput contest and not authorization to acquire media.

The algorithm is designed to capture the variables needed to choose chunk duration, chunking method, decoder, and worker concurrency later. It must preserve source provenance and distinguish measured facts from derived estimates and unavailable values.

## 2. Execution boundary

1. A URL/reference may be registered as a reference with permitted metadata only. A public URL, API listing, or accessible page is not permission to copy audiovisual bytes.
2. Media-byte processing is allowed only for a source-specific, locally available fixture whose authority and rights basis have been reviewed and explicitly recorded.
3. If authority is missing, ambiguous, expired, or out of scope, stop at reference/metadata registration. Do not download, cache, extract, decode, or segment the media.
4. The 50 GB figure is a planning budget, not proof of available disk capacity. Probe actual free space and record the configured cap before any authorized processing.
5. First batch runs sequentially (one active media-processing job) to establish a low-confounder baseline. Do not optimize worker concurrency in this batch.
6. No live game, account, provider, client process, screen capture, device, bridge, or actuation interaction.
7. Keep source files immutable. Virtual chunks are the default; physical FFmpeg segmentation is not performed in this baseline.

## 3. Inputs and immutable configuration

Required inputs:

- Batch configuration with schema version and an explicit maximum source count/byte budget.
- A list of source references or authorized local fixture paths.
- For each media fixture: authority record ID, permitted purpose, permitted operations, expiry/review status, and reviewer/provenance.
- A pinned toolchain record: FFprobe/FFmpeg version, PyAV version if used, operating system, CPU/GPU model and driver where applicable.
- Chunk-planning configuration: target duration candidates, boundary policy, overlap policy, and timestamp tolerance.
- Storage cap and minimum free-space reserve, both explicitly configured.

No implicit defaults may authorize media access. Missing mandatory configuration produces a validation error before processing.

Canonicalize configuration as UTF-8 JSON with sorted keys, fixed numeric representations, and explicit schema version. Compute:

`config_hash = SHA256(canonical_config_bytes)`

Compute `batch_id` from the canonical ordered list of source reference IDs plus `config_hash`. Reordering the input list must not change the logical batch identity if the canonical ordering is unchanged.

## 4. Data records to capture

### 4.1 Batch record

- schema_version
- batch_id
- created_at_utc
- config_hash
- source_count_requested / accepted / deferred / rejected
- configured_storage_cap_bytes
- initial_free_bytes
- minimum_free_reserve_bytes
- toolchain and host identity
- execution mode (reference-only, authorized-local-fixture)
- batch status and terminal reason

### 4.2 Source/reference record

- source_id and source_reference
- source_kind (URL_REFERENCE or LOCAL_FIXTURE)
- authority_record_id and authority_status
- rights_scope, allowed_operations, expiry/review timestamp
- source_uri or local path (do not expose secrets or signed query tokens in logs)
- source_bytes, SHA-256, acquisition status, immutable-object location
- original filename as metadata only
- discovered container/format and probe status
- duplicate-of source_id, if content hash matches an earlier object

Do not hash or read media bytes before the authority gate. For reference-only items, retain only permitted reference metadata.

### 4.3 Stream and timebase record

For each stream:

- stream_index and stream_type
- codec name/profile, codec tag, pixel format
- width, height, sample aspect ratio, display aspect ratio
- average and nominal frame rate as reported (do not assume constant frame rate)
- time_base numerator and denominator
- start_time and duration as reported, including missing/null status
- frame count only when actually available or counted
- bitrate and container metadata
- audio stream sample rate/channel layout when relevant
- keyframe/index facts and probe warnings
- tool/version and raw probe-result hash

Keep reported values distinct from values calculated from decoded timestamps. Never replace missing values with guessed estimates.

### 4.4 Timestamp-map record

For each decoded video frame used to validate the map:

- source_id, stream_index
- decode sequence number
- integer best-effort presentation timestamp (or explicit missing marker)
- integer frame PTS when present
- rational stream timebase numerator/denominator
- derived presentation time as an exact rational
- keyframe flag where available
- decode timestamp separately from presentation timestamp
- discontinuity / non-monotonic / missing-PTS flags

Exact conversion:

`presentation_time = PTS × time_base_num / time_base_den`

Retain integer PTS and rational timebase as authoritative. Floating-point seconds are display/analysis derivatives only. Record timestamp gaps, repeats, discontinuities, and unknowns; do not silently normalize them.

### 4.5 Chunk-plan record

- chunk_id, source_id, stream_index
- method = VIRTUAL_PTS_RANGE
- start_pts and end_pts (half-open interval)
- rational timebase
- start/end presentation time as exact rational
- target_duration_seconds and actual_duration
- overlap_before/after
- ownership interval and context interval
- expected frame count only if derived from a complete timestamp map
- seek anchor/keyframe PTS used for decode-forward
- config_hash and plan revision

Use half-open ownership intervals:

`C_i = [start_pts_i, end_pts_i)`

Adjacent chunks must satisfy `end_pts_i = start_pts_(i+1)` on the same stream/timebase where a continuous interval exists. A frame is owned by exactly one chunk according to its presentation timestamp. Context frames may be read by neighboring workers but may not create duplicate ownership/output records.

### 4.6 Job/attempt and observation record

- job_id, chunk_id, deterministic job key
- attempt number, worker ID, lease start/end, status
- queue wait, setup, seek, decode, processing, flush and total elapsed times
- frames requested / decoded / emitted
- video-seconds covered
- bytes read/written where measurable
- CPU utilization and process CPU time
- GPU utilization and GPU memory only if supported by the host
- peak RSS / RAM, process and system memory
- disk read/write bytes and I/O time where available
- cache hit/miss and cache bytes
- temporary bytes and peak working-set bytes
- retry count, failure category, resume point and rework
- output bytes, output hash, result revision
- exact toolchain/config/source hashes

Store raw samples or event observations needed to recompute p50/p95; do not retain only averages.

### 4.7 Validation record

- frame coverage count
- missing frame timestamps / intervals
- duplicate ownership count
- duplicate decode work count
- timestamp monotonicity and discontinuity report
- boundary assignment check
- seek-to-boundary decode-forward check
- source/output hash checks
- manifest schema validation
- deterministic ID recomputation
- storage-cap check
- validation status and explicit reason

## 5. Algorithm

### Phase A — batch preflight

1. Parse and validate the batch configuration and schema version.
2. Canonicalize configuration and calculate `config_hash` and `batch_id`.
3. Probe host identity, tool versions, available CPU/GPU/RAM, filesystem capacity, free bytes, and configured reserve. Mark unsupported telemetry as unavailable, not zero.
4. Confirm the configured storage cap is no greater than the user's 50 GB planning budget. Record bytes using an explicitly declared unit convention (decimal GB or GiB); do not mix them.
5. Validate source-count and byte-budget caps before accepting entries.
6. Create an append-only batch ledger. Do not mutate source files or canonical pipeline settings.

### Phase B — source admission

For each source reference in deterministic order:

1. Create a reference record without accessing audiovisual bytes.
2. Determine source kind.
3. If it is a URL/reference, retain only permitted metadata and mark `REFERENCE_ONLY`; do not fetch audiovisual content.
4. If it is a local fixture, require an authority record that explicitly covers the source, purpose, and operations.
5. If the authority check fails or is indeterminate, mark `DEFERRED_AUTHORITY` and continue to the next source without reading bytes.
6. For an authorized local fixture, verify it is a regular file within the configured input boundary and check available storage.
7. Calculate source SHA-256 and byte size. If the hash already exists in the immutable object store, link the duplicate reference to the existing object rather than copying it again.
8. Record source identity, authority, hash, size, and admission result.

### Phase C — metadata probe

For each admitted authorized local fixture:

1. Run a pinned FFprobe metadata inspection and preserve the raw output or its content hash.
2. Record container and all stream metadata, including rational timebases and missing values.
3. Use PyAV as an independent timestamp/seek reference only if included in the pinned toolchain; record disagreements rather than selecting whichever value looks convenient.
4. Record keyframe/index availability and seek limitations.
5. Reject or quarantine malformed/unreadable sources with an explicit reason; do not silently skip them.
6. Do not infer constant frame rate from nominal/average FPS fields.

### Phase D — timestamp-map construction

1. Enumerate video frames in presentation order using the selected reference path.
2. For each frame, record integer PTS or explicit missing PTS, rational timebase, decode sequence, keyframe flag, and decode timestamp separately.
3. Convert presentation timestamps using exact rational arithmetic.
4. Detect repeated, missing, non-monotonic, or discontinuous timestamps.
5. Where timestamps are absent or ambiguous, mark the affected interval `TIMESTAMP_MAP_INCOMPLETE`; do not generate a falsely precise chunk plan for it.
6. Record the timestamp-map revision and content hash.

### Phase E — virtual chunk planning

1. Generate candidate boundaries from the declared target-duration configuration. The first batch records a small pre-registered set of duration candidates; it does not adapt the candidates after seeing results.
2. Convert candidate times to stream PTS using the rational timebase and snap ownership boundaries to actual frame presentation timestamps.
3. Create contiguous half-open intervals `[start_pts,end_pts)` over the validated timestamp domain.
4. Select a seek anchor at or before the chunk start (normally a preceding keyframe where available); record the anchor and decode-forward requirement.
5. Apply context overlap separately from ownership. The first batch uses zero overlap unless the batch configuration explicitly requires a context experiment.
6. Compute deterministic `chunk_id = SHA256(source_sha256 || stream_index || start_pts || end_pts || config_hash)`, using an unambiguous canonical encoding.
7. Verify no ownership gaps, overlaps, duplicate IDs, invalid intervals, or unassigned in-domain frames.
8. Persist the chunk plan before scheduling any processing job.

### Phase F — sequential baseline execution

1. Schedule one chunk at a time in deterministic order. No concurrent media workers in the first baseline.
2. Before each job, check free space against the configured reserve and cap. If the guard would be crossed, stop admission and mark remaining work `DEFERRED_STORAGE_CAP`.
3. Create an attempt record before work begins.
4. Seek to the recorded anchor, decode forward, and assign frames by presentation timestamp to the chunk's half-open ownership interval.
5. Count decoded context frames separately from owned/emitted frames.
6. Record timing and resource observations at a declared sampling interval; preserve raw samples and sampling interval.
7. Write outputs to a temporary revision-specific location, validate them, then atomically publish the completed output and result manifest.
8. On failure, preserve the attempt and partial-progress metadata. Retry only from a verified checkpoint or restart the chunk; increment attempt number and never overwrite prior attempt evidence.
9. Mark a chunk complete only after output hash, frame ownership, timestamp and manifest validations pass.

### Phase G — batch closeout

1. Reconcile requested, admitted, deferred, rejected, completed, failed, and pending source/chunk counts.
2. Reconcile storage ledger: source objects, segments (expected zero in this virtual baseline), caches, temporary files, outputs, and measured peak working set.
3. Recompute frame coverage and ownership across all chunks for each source/stream.
4. Calculate throughput as `owned_video_seconds / wall_clock_seconds`; report source-video throughput separately from decoded-frame throughput.
5. Calculate p50/p95 chunk latency from raw observations; include sample count and method.
6. Report first-usable-chunk latency, total wall time, retries, rework, CPU/RAM/GPU/I/O observations, storage amplification, and unmeasured fields.
7. Emit a versioned aggregate report with references to exact source, configuration, timestamp-map, chunk-plan, job, attempt, and output revisions.
8. Close the batch only when all admitted work is terminal and all storage/coverage reconciliations pass. Otherwise mark `PARTIAL` with explicit remaining work.

## 6. Required equations and derived metrics

- Source size estimate: `bytes ≈ bitrate_bits_per_second × duration_seconds / 8`; measured file bytes remain authoritative.
- Chunk count: `N = ceil(T / L)` for a duration-based estimate; actual count comes from the generated PTS plan.
- Frame time: `t = PTS × time_base_num / time_base_den`.
- Storage amplification: `A_s = peak_working_bytes / source_bytes`.
- Storage growth: `G_s = delta_working_bytes / owned_video_minutes`.
- Throughput: `Q = owned_video_seconds / wall_clock_seconds`.
- Parallel efficiency is not evaluated in this sequential baseline; it requires a later controlled concurrency experiment.
- Retry/rework ratio: `rework_seconds / total_processing_seconds`.
- Useful-frame fraction: `owned_frames / decoded_frames`; context/seek decode overhead is therefore visible.
- Boundary correctness: every in-domain frame has exactly one owner; context reads do not count as ownership duplicates.

All derived metrics must include numerator, denominator, units, sample count, and provenance.

## 7. First-batch experiment design

The first batch is a baseline capture, not a broad parameter search:

- Use only authorized local fixtures or synthetic fixtures whose use is permitted.
- Pin the same source files and toolchain for all comparisons.
- Run sequentially to avoid concurrency confounding.
- Capture a timestamp-map and virtual chunk plan first.
- Pre-register the candidate chunk durations and any context requirement before processing.
- Capture the same requested frame/interval workload for each candidate duration.
- Do not compare decoder candidates in the same run unless the protocol explicitly treats decoder as the sole changed variable.
- Do not perform physical segmentation in this baseline; preserve it for a later matched comparison.
- Preserve raw per-chunk timing and resource samples, including failed attempts.
- Report per-source results and aggregate results; do not hide outliers inside a mean.
- Do not declare an optimum from one small batch. This batch establishes the measurement pipeline and correctness baseline.

## 8. Stop conditions

Stop the affected source or batch when any of the following occurs:

- Authority is missing, unclear, expired, or does not cover the intended operation.
- Actual free storage crosses the configured reserve or the working-set cap would be exceeded.
- Source hash changes during processing.
- Timebase is invalid or timestamp mapping is incomplete for the requested interval.
- Frame ownership has a gap or duplicate.
- Manifest or output hash validation fails.
- A worker exceeds the configured memory/resource limit.
- The toolchain differs from the pinned configuration.
- A failure cannot be resumed without risking silent data loss.

A stop must produce a terminal reason and preserve prior records. Never silently drop a source or chunk.

## 9. Acceptance criteria for the algorithm specification

Before implementation, reviewers should verify:

1. No audiovisual bytes are accessed before source-specific authority passes.
2. Every media result is traceable to a source hash, authority record, toolchain, config hash, and manifest revision.
3. Rational PTS/timebase values are preserved without lossy rounding.
4. Ownership intervals are half-open, contiguous where expected, and assign each frame exactly once.
5. Context overlap is distinguished from ownership.
6. Chunk/job IDs are deterministic and collision-resistant under canonical encoding.
7. Storage accounting includes source, temporary, cache, output, and peak working bytes.
8. Raw timing/resource observations are sufficient to recompute summary statistics.
9. Retries create new attempts and do not erase previous evidence.
10. The sequential baseline does not claim parallel efficiency or a chunk-size winner.
11. Unavailable measurements remain explicitly unavailable.
12. The 50 GB planning cap and active OW2-BLK-006 boundary are preserved.

## 10. Current status

- Algorithm: WRITTEN / DESIGN ONLY.
- Implementation: NOT_STARTED.
- Tests: NOT_RUN.
- Compilation/CI: NOT_RUN.
- Benchmark: NOT_RUN.
- Media bytes acquired: NONE.
- Rights: UNKNOWN / DEFERRED.
- OW2-BLK-006: ACTIVE.
- Canonical pipeline, workers, queue, schema, dependencies, and chunk settings: UNCHANGED.
- F8/F9: NOT_TOUCHED.

**Next bounded step:** independent adversarial review of this algorithm and the manifest fields; only after review should a separate implementation plan be proposed for synthetic/authorized-local fixtures.
