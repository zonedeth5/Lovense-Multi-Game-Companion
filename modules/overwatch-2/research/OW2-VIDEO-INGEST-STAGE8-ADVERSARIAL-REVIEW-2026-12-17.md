# OW2 Video Ingestion — Stage 8 Adversarial Review

**Run 7 / Global Cycle 182 / Overwatch Module Cycle 181 / Turn 1**  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Review target:** Stage 7 candidate contract and benchmark schema v0.1 (blob `eef7bbdb03de4b8833a7069f6f1e181ff5acbd7c`)  
**Disposition:** STATIC REVIEW COMPLETE; CANDIDATE REMAINS NOT READY FOR IMPLEMENTATION  
**Evidence class:** STATIC_REVIEW + DERIVATION. No tests, code, media bytes, platform probes, benchmarks, or runtime operations.

## 1. Executive result

Stage 7 is a useful logical measurement design, but it is not yet an enforceable machine contract. Several important invariants exist only in prose, and the sample record cannot uniquely express or reconcile some boundary, telemetry, retry, storage, and publication states. The experiment matrix is directionally sound, but its initial repetition and quantile rules are screening guidance rather than a statistically defensible selection protocol.

No single chunk size, decoder, segmentation method, cache policy, or worker count can be selected from this review. Stage 7 v0.1 is preserved unchanged. This report records required corrections for a future v0.2 candidate.

## 2. Findings

### P0 — Blocking before implementation

#### S8-P0-01: Logical example is not a validator-enforceable schema
- **Finding:** The document explicitly calls the JSON an interchange shape and gives prose validation rules, but provides no formal JSON Schema, CBOR data model, required/optional field table, enum registry, numeric bounds, or cross-field validation contract.
- **Counterexample:** A record can omit `authority_status`, set `worker_count=-1`, use an unknown `status`, or set `quota_enforced=true` with `quota_bytes=null`; the example shape alone does not reject these.
- **Consequence:** Independent implementations can accept different records while claiming schema conformance. The “machine-readable” label is not yet operationally testable.
- **Required correction:** Publish a versioned normative schema plus semantic validator rules. Specify required fields, nullability, integer ranges, enum values, conditional requirements, unknown-field policy, and canonical serialization profile. Include positive and negative conformance vectors.
- **Verification needed:** Two independent validators must accept the same valid vectors and reject the same invalid vectors; cross-language canonical-byte and digest vectors must match.
- **Disposition:** BLOCKING; no implementation until resolved.

#### S8-P0-02: Frame ownership cannot be reconstructed unambiguously for repeated PTS and terminal boundaries
- **Finding:** The contract says equal-PTS frames remain together and uses `start_pts` / `end_pts_exclusive`, but it does not carry explicit PTS-group boundary identifiers or a normative mapping from the PTS group to the frame-ordinal interval. `domain_end_sentinel=true` does not identify the actual terminal ordinal or terminal group. `end_pts_exclusive=null` at terminal is not sufficiently specified.
- **Counterexample:** A stream contains three presentation frames with PTS=100 and two with PTS=200. A chunk boundary at PTS=200 must either own the whole PTS=100 group and stop before 200, or own group 200 in the next interval. If the decoder exposes equal-PTS frames in a different stable tie order across versions, PTS alone cannot identify each member. A final chunk also needs a finite frame-ordinal end even when there is no next PTS.
- **Consequence:** The claimed disjoint union of eligible frame IDs may be impossible to reproduce from the persisted fields alone.
- **Required correction:** Make timestamp-map frame ordinals the ownership authority. Persist each frame's stable ordinal, PTS, DTS (when available), and group ordinal/ID; define the total presentation ordering and tie-breaker under a pinned decoder. Persist chunk ownership as explicit half-open ordinal ranges `[start_ordinal,end_ordinal)`; PTS bounds become derived diagnostics. Terminal ownership ends at the exact eligible-frame count, not an implicit PTS sentinel. If an ordinal split inside an equal-PTS group is forbidden, enforce group-aligned ordinal boundaries.
- **Verification needed:** Synthetic fixtures with repeated PTS, absent PTS, negative PTS, discontinuities, B-frames, equal-PTS groups spanning proposed boundaries, and terminal group; prove each eligible frame is owned exactly once or explicitly quarantined.
- **Disposition:** BLOCKING; tests not run.

#### S8-P0-03: Null-plus-reason invariant is not represented in the record
- **Finding:** The prose says every null requires an availability reason, but the record has many nullable fields and only a generic `telemetry_availability` map. It does not bind a reason to each null field or define allowed reason codes.
- **Counterexample:** `ram_peak_bytes=null` with an empty availability map is structurally indistinguishable from a missing instrumentation write. A value of zero is also not distinguished from an unavailable measurement in a validator contract.
- **Consequence:** Missing telemetry can be silently treated as an acceptable record, biasing resource comparisons.
- **Required correction:** Use typed measurement envelopes, e.g. `{value, unit, status, reason_code, source_ref}`, or a required per-field availability map with exact field paths and controlled reason codes. Distinguish `MEASURED_ZERO`, `NOT_SUPPORTED`, `NOT_COLLECTED`, `PERMISSION_DENIED`, `FAILED`, and `NOT_APPLICABLE`. Define which fields are mandatory for each record type/status.
- **Verification needed:** Validator tests for every availability state, including missing reason, contradictory value/status, and required-but-absent measurements.
- **Disposition:** BLOCKING for trustworthy benchmark records.

#### S8-P0-04: Publication commit semantics remain platform-agnostic while the contract treats them as a gate
- **Finding:** “Durable flush → rename → write/flush marker” is not a complete crash-consistency contract. Atomic rename, file flush, directory flush, cross-volume behavior, marker visibility, and durability after power loss depend on the target platform and filesystem.
- **Counterexample:** The data file rename succeeds but directory metadata is not durable; after crash, marker and output may disagree or the revision directory may disappear. A marker written before all output files are durable can advertise incomplete content.
- **Consequence:** A reader could accept incomplete or non-durable output despite a nominal marker.
- **Required correction:** Define a platform-specific publication state machine and exact ordering: unique staging; validate complete manifest and all output digests; flush every output; flush staging directory; same-filesystem atomic rename; flush parent directory; create marker with immutable revision ID + manifest digest + schema/profile version; flush marker; flush containing directory. State the required crash guarantees and unsupported-platform fallback. Readers must verify marker, manifest digest, all output hashes, and revision identity before visibility.
- **Verification needed:** Platform-specific fault injection at each transition, including process termination and simulated power-loss/restart where available; test idempotent recovery and that uncommitted revisions are never returned as committed.
- **Disposition:** BLOCKING until platform and durability profile are pinned and proven.

### P1 — Required before performance claims or candidate selection

#### S8-P1-01: Metric denominators and timing scopes are not fully operational
- **Finding:** “Owned source-video seconds” may mean timeline duration, sum of owned frame durations, or nominal chunk duration. End-to-end wall time, attempt wall time, batch wall time, and queue/setup inclusion are not consistently tied to start/stop events. `timestamp_error_num/den` lacks a defined comparison target and unit.
- **Counterexample:** A 60-second source with 10 seconds quarantined can report 60 seconds of source throughput or 50 seconds of eligible owned duration; both may be defensible but are not comparable.
- **Required correction:** Define the authoritative duration numerator from the timestamp map, including treatment of gaps, discontinuities, quarantined intervals, and final-frame duration. Define monotonic-clock event boundaries for queue, setup, seek, decode, processing, flush, attempt wall, batch wall, and first committed output. Define timestamp error as an exact rational difference against a named reference, with signed/absolute reporting and tolerance.
- **Verification needed:** Hand-calculated fixtures covering gaps, overlaps, discontinuities, and zero-duration/unknown terminal intervals; reconcile component timings to wall time with explicit unaccounted overhead.

#### S8-P1-02: Retry and rework aggregation is ambiguous
- **Finding:** Retry rate uses “chunks retried / chunks attempted,” but the denominator can count attempts or unique logical chunks. `rework_ns` is per attempt without an aggregation rule; partial failed work can be counted twice or omitted.
- **Required correction:** Report both unique chunks retried / unique chunks scheduled and retry attempts / total attempts. Assign each attempt to one logical chunk and predecessor; define work units and whether failed partial decode/processing counts as rework. Record terminal chunk outcome separately from attempt outcome.
- **Verification needed:** Deterministic fault-injection examples with 0, 1, and multiple retries; manually reconcile counts and work seconds.

#### S8-P1-03: Three repetitions cannot support reliable p95 estimates
- **Finding:** The document correctly labels three repetitions as initial screening and asks for raw samples, but still permits p50/p95 reporting per attempt. With n=3, nearest-rank p95 is the maximum observation and has no useful tail-resolution.
- **Required correction:** Keep three repetitions as a minimum smoke/screening threshold only. For each reported quantile state the independent sampling unit, sample count, source/config strata, estimator, and uncertainty method. Do not infer per-chunk p95 from three whole-run repetitions. Use enough independent observations for the desired tail resolution, or mark p95 “INSUFFICIENT_SAMPLE” and report raw samples/range. Pre-register stopping and comparison criteria.
- **Verification needed:** Synthetic sampling demonstration showing nearest-rank behavior at small n and validation that insufficient samples cannot produce a selection-grade p95.

#### S8-P1-04: Storage accounting does not yet define physical allocation semantics
- **Finding:** The document identifies hardlinks/reflinks/sparse files but leaves their accounting unresolved. “Peak managed allocated bytes” is undefined across filesystem blocks, deduplicated objects, metadata, snapshots, open-but-unlinked files, and cross-volume staging.
- **Required correction:** Specify the quota scope and accounting source; define allocated bytes versus logical length; count metadata and retained failed attempts; state how hardlinks, reflinks, sparse extents, deduplication, snapshots, deleted-open files, and filesystem reserve are treated. Distinguish admitted source bytes from unique physical content bytes. Define a non-spendable safety reserve and whether the cap includes it.
- **Verification needed:** Controlled fixtures for each file-allocation behavior and a write that crosses the enforced quota; prove the measured accounting matches the declared cap semantics.

#### S8-P1-05: Deterministic IDs lack a canonical preimage grammar
- **Finding:** Type-specific domain tags and schema versions are required, but the exact byte-level preimage composition, field order, optional/null encoding, Unicode normalization, integer representation, hash algorithm, and parent inclusion rules are not fixed. “CBOR provisional” means stable IDs cannot yet be implemented.
- **Required correction:** Freeze one canonical profile and exact ID derivation grammar. Include entity type, schema version, canonical parent IDs, and canonical payload bytes; specify text normalization and rejection of ambiguous encodings. Separate stable content identity from environment/run identity so host changes do not accidentally alter content identity.
- **Verification needed:** Published cross-language golden vectors, collision-domain separation tests, and negative vectors for ambiguous encodings.

#### S8-P1-06: Frame equivalence across decoder experiments needs an independent oracle
- **Finding:** E4 uses a pinned reference decoder, but a reference implementation is not automatically ground truth. “Frame-map equivalence” lacks a comparison definition for color conversion, crop, rotation, timestamp normalization, duplicate frames, and decoder error handling.
- **Required correction:** Define the semantic equivalence contract and a small independently specified synthetic oracle. Separate decoded sample identity from pixel equality; when pixel equality is required, specify pixel format, color metadata, rounding tolerance, and hash procedure. Pin exact tool/library versions and decode options.
- **Verification needed:** Synthetic fixtures with known expected frame order, PTS/DTS, dimensions, and pixel payloads; compare every candidate decoder against oracle.

#### S8-P1-07: E2 segmentation comparison may confound keyframe and remux effects
- **Finding:** E2 fixes target duration but does not define keyframe alignment, stream-copy behavior, segment start timestamp behavior, or whether decode coverage is equivalent after physical segmentation.
- **Required correction:** Record actual segment boundaries, keyframe/seek anchor, remux/transcode mode, timestamp rebasing, stream-copy flags, and boundary frame inclusion. Compare virtual and physical methods only after exact ownership and timestamp equivalence; report extra decode work and duplicated bytes separately.
- **Verification needed:** Synthetic GOP/keyframe fixtures including non-aligned target boundaries and discontinuous timestamps.

#### S8-P1-08: Quota gate does not cover the full write path
- **Finding:** A dedicated quota is required, but quota scope is not tied to every staging/cache/output path or to temporary files created outside the managed workspace.
- **Required correction:** Define one managed allocation boundary for all writes, including temp, logs, caches, failed attempts, and publication staging. Reject configurations that write outside it unless those bytes are separately metered and included. Clarify per-task versus per-user quota and concurrency reservation semantics.
- **Verification needed:** Concurrent writers, temp-file spill, retained failure, and one-write-over-limit cases; no path may exceed the declared managed budget.

#### S8-P1-09: Resource telemetry lacks sampling and aggregation semantics
- **Finding:** Peak RAM/GPU/cache/temp values are listed without sampling interval, source, process-tree scope, or aggregation. Short-lived spikes may be missed; host-wide counters may include unrelated work.
- **Required correction:** Record telemetry provider, process/container scope, monotonic sample timestamps, sampling interval, aggregation method, missing-sample count, and whether peaks are measured or estimated. Include per-worker and batch aggregate values without double counting shared memory.
- **Verification needed:** Synthetic telemetry stream with known peaks and gaps; verify aggregation and availability statuses.

### P2 — Clarify to improve reproducibility and avoid misleading comparisons

#### S8-P2-01: Source and stream metadata need stronger distinction between declared and observed values
Record container-declared duration/FPS separately from observed decoded duration/frame count; mark nominal, average, and measured rates distinctly. Avoid treating `fps_num/fps_den` as authoritative for VFR.

#### S8-P2-02: Acquisition chunking scope should be explicit
The current contract focuses on temporal chunking and physical segmentation. Explicitly declare byte-range/download acquisition chunking out of scope for this experiment matrix, or add a separate experiment family; do not conflate it with temporal ownership.

#### S8-P2-03: Cache and concurrency controls need blocked/randomized execution
Record cold-cache reset procedure, OS page-cache treatment, device cache, thermal/power state, background load, run order, and cooldown. Randomization “where practical” is insufficient for a controlled comparison unless deviations are logged.

#### S8-P2-04: Experiment fixtures need declared coverage strata
Define synthetic fixture classes by frame rate (including VFR), codec/container, GOP/keyframe interval, resolution, audio presence, timestamp pathology, duration, and file allocation behavior. A result applies only to represented strata.

#### S8-P2-05: Host fingerprint should not contaminate stable content IDs
Keep hardware/OS/runtime identity in provenance for comparability, but do not include volatile host identity in source-content or timestamp-map identity unless it changes the semantic transformation. Distinguish environment fingerprint from deterministic artifact identity.

## 3. Cross-cutting contract amendments for v0.2

1. Publish a normative schema and semantic validator; prose remains explanatory, not normative.
2. Make ordinal ownership authoritative; persist explicit half-open ordinal intervals and equal-PTS group identity. PTS intervals are descriptive/derived.
3. Represent every nullable measurement with a value/status/reason/source envelope or exact per-field reason map.
4. Define event clocks, duration numerators, timestamp error, retry aggregation, and storage accounting precisely.
5. Freeze canonical serialization and ID preimage grammar before deriving IDs.
6. Define decoder equivalence against independent synthetic oracle fixtures.
7. Pin target filesystem, quota scope, allocated-byte semantics, and platform-specific crash-durability protocol before publication implementation.
8. Treat three repetitions as screening only; selection-grade quantiles require adequate independent sample counts and uncertainty.
9. Expand fixture strata and log cache/host/run-order controls.
10. Explicitly separate temporal chunking, physical segmentation, and acquisition byte-range chunking.

## 4. Experiment matrix challenge

| Experiment | Adversarial gap | Required refinement |
|---|---|---|
| E0 | ID repeat test can pass while ambiguous serialization remains | Add independent canonical-byte golden vectors and invalid-record rejection |
| E1 | Fixed durations can cut across GOPs and heterogeneous source strata | Record actual seek anchors; stratify by source class; refine only after coverage gate |
| E2 | Segmentation can alter timestamps and keyframe coverage | Add segment boundary, rebasing, remux, and GOP controls |
| E3 | Same-host baseline alone does not control thermal/background drift | Block/randomize, record host load and thermal state; replicate W=1 anchors |
| E4 | Reference decoder is not an independent oracle | Compare against synthetic expected frame map and exact equivalence contract |
| E5 | Context interval vs ownership output needs explicit identity | Store context frame IDs separately; assert no context-only frame is published as owned |
| E6 | “Cold” cache is undefined | Specify reset and distinguish OS/device/application caches |
| E7 | Fault points are not exhaustive | Inject at every durable state transition and during concurrent reader visibility |
| E8 | Quota may omit temp paths and concurrent reservations | Exercise all write paths and concurrent near-cap allocations |
| E9 | Pathology labels do not define expected outcomes | Provide per-fixture expected ordinal map, quarantine policy, and terminal semantics |

## 5. Decision and preserved boundaries

- Stage 7 v0.1 is preserved unchanged; this report is additive.
- Candidate contract status: **NOT_READY_FOR_IMPLEMENTATION**.
- No implementation, dependency change, code edit, test, compilation, CI, platform probe, benchmark, or media-byte access occurred.
- Rights remain UNKNOWN / DEFERRED; **OW2-BLK-006 remains ACTIVE**.
- 50 GB remains a planning ceiling; capacity and allocation behavior are NOT_MEASURED.
- No chunk duration, decoder, segmentation method, cache policy, or concurrency level is selected.
- Canonical pipeline unchanged; F8/F9 untouched.

## 6. Stage 9 entry criteria

Stage 9 should synthesize a minimal v0.2 amendment plan, prioritize the blocking P0 corrections, and define acceptance tests/fixtures for each. It must not implement the pipeline. Implementation remains gated on a normative schema, ordinal ownership semantics, typed null semantics, and a verified target-platform quota/publication profile. Media access remains separately gated by source-specific authority.

**Next bounded action:** Stage 9 synthesis and amendment plan; preserve v0.1 and all open platform/authority gates.
