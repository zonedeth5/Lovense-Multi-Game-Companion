# OW2 Video Ingestion — First-Batch Capture and Chunk-Planning Algorithm v0.1

- Run: 7; Global cycle: 178; Overwatch module cycle: 177
- Task: TASK-OW2-VIDEO-INGEST-001; Stage 4
- Branch: community-development
- Status: PROPOSED / DOCUMENTED / NOT IMPLEMENTED / NOT EXECUTED
- Evidence: DEFINITION + DERIVATION + STATIC_REVIEW

## 1. Purpose

Define the first bounded batch algorithm that captures the evidence needed to choose chunking strategy and parameters. It produces comparable, provenance-linked records for every source and candidate chunk configuration.

The first batch is a capture-and-plan pass, not a media-download or inference pass. It records source references, checks local-fixture eligibility before touching media bytes, probes authorized local files, builds a source-clock map, and emits deterministic candidate chunk manifests. It does not choose a winning chunk duration.

## 2. Non-negotiable gates

1. A URL or video ID is a reference, not permission to copy audiovisual content.
2. No scraping, downloading, caching, stream extraction, or remote media probing.
3. A source enters byte-level processing only when it is an explicitly supplied local fixture with recorded source-specific authorization and permitted purpose.
4. Unknown authority fails closed: record the reference and blocker; do not read media bytes.
5. The 50 GB value is a planning ceiling. Measure available storage and peak working-set bytes before future processing; never assume 50 GB is free.
6. Original media is immutable. Do not transcode, segment, rename, overwrite, or move source objects.
7. Use original integer PTS and rational timebase. Do not use rounded seconds as the canonical clock.
8. Chunk ownership intervals are half-open: [start_pts, end_pts).
9. Assume at-least-once job execution. Stable IDs and idempotent result acceptance prevent duplicate results; do not claim exactly-once execution.
10. This algorithm does not adopt Decord/DALI/PyAV/FFmpeg or authorize production/live use.

## 3. Batch inputs

A batch is an ordered finite list of source intake records. Missing values are UNKNOWN, never guessed.

### 3.1 Reference-only intake record

Required fields:
- batch_id
- source_submission_id
- platform
- user_supplied_reference (URL or ID)
- submitted_at_utc
- submitter_ref (non-sensitive pseudonymous identifier)
- intended_use
- authority_status: UNKNOWN, AUTHORIZED_LOCAL_FIXTURE, DENIED, REVIEW_REQUIRED
- authority_evidence_ref
- retention_policy_ref

Reference-only records may be catalogued without contacting the platform. Do not enrich them through scraping or unapproved API aggregation.

### 3.2 Authorized local-fixture fields

Only read after the authority gate passes:
- local_fixture_ref
- source_sha256
- source_bytes
- container_format
- probe_tool_name and version
- probe_command_config_hash
- probe_started_at_utc
- probe_finished_at_utc

Do not put personal filesystem paths or credentials into shared manifests. Use a stable local object reference.

## 4. Algorithm

For each batch:

1. Validate the batch envelope and assign a deterministic batch ID.
2. Normalize user-submitted references without fetching their content.
3. Deduplicate exact reference submissions while preserving all submission provenance.
4. Evaluate the authority gate.
5. For reference-only or blocked records, emit a reference record with media_probe_status=NOT_ELIGIBLE; continue.
6. For authorized local fixtures, measure storage headroom, hash the source, and probe container/streams.
7. Build a stream clock map with integer PTS, rational timebase, stream index, frame-rate mode, duration evidence, and keyframe/seek facts where available.
8. Validate the clock map and mark uncertain fields rather than fabricating them.
9. Generate candidate virtual chunk manifests for a predeclared logarithmic duration sweep.
10. Generate deterministic chunk/job IDs and write the manifest atomically as a new immutable batch revision.
11. Emit capture metrics and a completeness report. Do not run decoder comparisons or claim a performance winner.

## 5. Pseudocode

    CAPTURE_FIRST_BATCH(batch, policy, chunk_config):
        validate schema, finite source list, required fields
        batch_id = supplied stable ID OR hash(canonical batch intake)
        initialize immutable batch record and empty seen-reference map

        for intake in declared batch order:
            validate intake
            reference_key = HASH(platform + canonical user-supplied reference)
            preserve this submission's provenance

            if reference_key already exists:
                link submission to canonical source record
                mark duplicate_reference; continue

            create canonical source record

            if authority_status != AUTHORIZED_LOCAL_FIXTURE
               OR authority_evidence_ref missing
               OR intended_use not covered:
                set media_probe_status = NOT_ELIGIBLE
                set block_reason = AUTHORITY_UNKNOWN_OR_INSUFFICIENT
                append record; continue

            resolve explicitly supplied local fixture
            if absent or not a readable regular file:
                set status = FIXTURE_UNAVAILABLE
                append record; continue

            capture storage snapshot before
            if available storage is unknown or below safety reserve:
                set storage gate = UNKNOWN or FAIL
                do not probe; append record; continue

            source_hash = streaming SHA-256 of local fixture
            source_bytes = exact file size
            if hash differs from prior source revision:
                create new source revision; never overwrite old identity

            run local probe only
            retain probe tool/version/config and raw-result hash

            for each video stream:
                extract stream index, integer start PTS,
                    duration PTS if valid, timebase numerator/denominator,
                    avg/r_frame_rate as descriptive values,
                    frame-rate mode and keyframe facts if available

                if timebase invalid or presentation range unknown:
                    record clock status INVALID or UNKNOWN
                    do not invent values; skip chunk generation for this stream

                validate clock map and preserve raw probe evidence

                for target duration in configured geometric sweep:
                    calculate target PTS using exact rational arithmetic
                    if full frame index exists:
                        snap boundary to first presentation PTS >= target
                    else:
                        retain planned PTS boundary and mark PLANNED_ONLY

                    for each adjacent start/end pair:
                        reject if end <= start
                        create virtual chunk with [start,end) ownership
                        chunk_id = HASH(source hash, stream, timebase,
                                        start PTS, end PTS, chunker version)
                        job_id = HASH(chunk_id, task type,
                                      worker contract, decoder config)
                        expected frame count = indexed PTS count in interval
                            OR UNKNOWN if no complete index exists
                        append candidate chunk

            capture storage snapshot after
            record source, temporary, cache, output and peak-byte measurements
            append source record and candidate manifests

        validate ID uniqueness, references, interval order and ownership
        validate that no ineligible source has byte-probe records
        calculate completeness from expected manifest records
        write immutable batch revision and manifest digest
        emit summary, blocked list, unknown list and storage ledger
        return manifest and audit summary

## 6. Initial chunk-duration sweep

Use a predeclared geometric sweep:

    L = {5, 10, 20, 40, 80} seconds

This is an experiment grid, not a production setting or an asserted optimum. Each duration creates virtual PTS ranges against the same immutable source clock. Do not materialize physical clips during this first capture pass.

Initial overlap:
- Baseline: 0 seconds.
- Context variant: configured separately and recorded independently.
- Context reads may cross ownership boundaries but cannot change which chunk owns a timestamp.
- No overlap value is promoted until downstream temporal-context requirements are defined.

If the source is variable-frame-rate or lacks a complete frame index, actual frame ownership remains UNVERIFIED until a later decode/index pass.

## 7. Clock-map and boundary rules

For timebase a/b seconds per tick:

    time_seconds = PTS * a / b

Keep PTS, a and b as integers. Use exact rational arithmetic and a declared rounding policy. For actual frame boundaries, select the first indexed presentation timestamp at or after the target. Record both requested target and selected actual PTS.

A chunk owns [start_pts, end_pts). For consecutive chunks:
- the prior end equals the next start as a range boundary;
- a frame exactly at the boundary belongs only to the next chunk;
- context reads may cross boundaries but cannot change ownership;
- keyframe seek anchors are decoder details, not ownership boundaries;
- after seeking, decode forward and filter by original presentation PTS.

Do not discard original source timestamps in derived segments. Any future physical-segmentation experiment that resets timestamps must preserve a reversible source-to-segment clock map and pass boundary parity tests.

## 8. Required captured metrics

### Source-level
- source hash and exact bytes
- duration and duration evidence
- container, codec, resolution, pixel format, bit depth
- stream index and stream timebase
- average and nominal frame rate, labelled descriptive
- variable/constant/unknown frame-rate mode
- start PTS, duration PTS, presentation-end evidence
- keyframe count/spacing if actually indexed
- probe wall time and tool/config revision

### Chunk-plan-level
- target duration
- actual start/end PTS and rational duration
- chunk count
- expected frame count or UNKNOWN
- boundary snap delta
- overlap before/after
- ownership interval
- deterministic chunk/job ID
- manifest bytes and revision

### Resource-level
- free and total disk bytes before/after
- source, temporary, cache and output bytes
- peak working bytes
- RAM/GPU memory only when measured by an available local monitor
- no extrapolation from planning budget to actual capacity

### Timing-level
- batch intake, authority-check, hash, probe and manifest-construction times
- later worker queue/start/finish times
- source event time (PTS) stored separately from processing timestamps

### Correctness-level
- invalid/missing timebase count
- unknown duration count
- duplicate chunk ID count
- missing interval count
- overlapping ownership interval count
- missing frame count (only after actual indexing/decoding)
- duplicate frame ownership count (only after actual indexing/decoding)
- timestamp drift (only after independent reference comparison)
- unauthorized media-byte access count; required value zero

## 9. First-batch acceptance gates

The batch passes only if:

1. Every submitted source has an immutable source/submission record.
2. Duplicate references retain all submission provenance and resolve to one canonical reference record.
3. No source without explicit authority is opened, hashed, probed, downloaded, cached or decoded.
4. Every byte-eligible local fixture has a source SHA-256 and exact byte count.
5. Every PTS chunk references one source hash, stream index and rational timebase.
6. Candidate ownership intervals are ordered, half-open and non-overlapping.
7. Unknown timestamps, duration, FPS, frame counts and keyframe facts remain explicitly unknown.
8. Chunk/job IDs are deterministic for identical source/config inputs.
9. Storage snapshots include source, temporary, cache and output categories where observable.
10. Batch completeness is calculated from expected source/stream/config/chunk records.
11. The manifest can be re-read and its digest reproduced.
12. No throughput winner, decoder winner, optimal chunk duration or production readiness is claimed.

## 10. Output artifacts

The first batch emits:
- batch_manifest.json — immutable batch identity and source list
- source_records.jsonl — one source record per canonical source, with submission provenance
- probe_records.jsonl — raw probe evidence hashes and normalized stream facts for eligible local fixtures only
- clock_maps.jsonl — source PTS/timebase mappings and validation findings
- chunk_candidates.jsonl — virtual candidate intervals for each duration
- storage_ledger.jsonl — storage snapshots and deltas
- batch_summary.json — counts, blocked items, unknowns, completeness and manifest hashes

Write new revisions rather than overwriting existing records. Raw probe output is retained only within the authorized local-fixture scope and its retention policy.

## 11. Deliberately deferred decisions

This first batch does not decide:
- virtual versus physical segmentation winner
- optimal chunk duration or overlap
- Decord versus DALI versus PyAV/FFmpeg performance winner
- optimal worker count
- retry/lease timings
- production storage layout
- media acquisition from YouTube or other platforms
- inference, annotation truth, event-detection accuracy or live operation

Those decisions require separate controlled benchmark batches after this capture contract passes.

## 12. Evidence and limitations

This algorithm is derived from Stage 2 event-time/idempotency/immutable-revision research and Stage 3 candidate inspections. Stage 3 distinguished Decord frame batching, DALI conditional GPU decoding, PyAV timestamp/seek reference, FFmpeg physical segmentation and aria2 resumable transfer. None is adopted or benchmarked here.

No source code was added or executed. No media was acquired. No tests, compilation, CI, benchmark, runtime or hardware measurement occurred. Rights remain UNKNOWN/DEFERRED and OW2-BLK-006 remains active. This document is a proposed first-batch algorithm, not authorization to process platform audiovisual content.
