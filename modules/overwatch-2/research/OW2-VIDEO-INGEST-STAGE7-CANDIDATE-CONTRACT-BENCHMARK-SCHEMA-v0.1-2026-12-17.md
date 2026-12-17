# OW2 Video Ingestion — Stage 7 Candidate Contract and Benchmark Schema v0.1

**Run 7 / Global Cycle 181 / Overwatch Module Cycle 180 / Turn 1**  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Disposition:** DESIGN ONLY; NOT IMPLEMENTED OR EXECUTED  
**Inputs:** Stage 6 synthesis blob 18a77c77574967716ffe414a9be15a3b0be0c78a; Stage 4 algorithm blob 417f0fb5ac75d02576d8dfb17ad5d1f622f9ec09; Stage 5 review blob 2abb3a90546af763abfc4895694c8b8413178309.

## 1. Purpose and invariants

This document defines one logical measurement record and a pre-registered experiment matrix so chunking choices can be compared using reproducible evidence.

Invariants:
1. No audiovisual bytes are accessed without a source-specific authority record covering the exact operation. Otherwise reference/metadata-only.
2. Preserve integer PTS and rational timebase; floating-point seconds are display derivatives.
3. Frame identity is unique only within a versioned timestamp-map revision and pinned decoder sequence.
4. Default time-based ownership uses half-open intervals over distinct PTS groups; equal-PTS frames remain together. Context reads are not ownership.
5. Eligible frame IDs must equal the disjoint union of chunk-owned frame IDs. Quarantined frames remain explicitly counted and block a complete-coverage claim.
6. Attempts and outputs are append-only. Retries never overwrite evidence.
7. A hard 50 GB cap requires a write-time quota or equivalent bounded allocator; free-space polling alone is insufficient. 50 GB remains a planning ceiling, not measured capacity.
8. Results become visible only after immutable publication and a verified hash-checked commit marker.
9. Every metric links to source, timestamp-map, plan, config, toolchain, host, and attempt revisions.
10. Unavailable telemetry is null plus a reason, never zero.

## 2. Logical machine-readable record

JSON below is a logical interchange shape, not a decision to use JSON as canonical bytes. Deterministic CBOR remains provisional pending profile/library conformance. Byte fields are integer bytes; PTS/timebase/ordinals are integers.

```json
{
  "schema": "ow2.video_ingest.measurement",
  "schema_version": 1,
  "record_type": "chunk_attempt",
  "record_id": "sha256:<digest>",
  "provenance": {
    "task_id": "TASK-OW2-VIDEO-INGEST-001",
    "run": 7,
    "global_cycle": 181,
    "source_ref_id": "sha256:<digest>",
    "source_content_sha256": null,
    "authority_record_id": null,
    "authority_status": "NOT_EVALUATED",
    "permitted_operations": [],
    "toolchain_fingerprint": "sha256:<digest>",
    "config_hash": "sha256:<digest>",
    "host_fingerprint": "sha256:<digest>"
  },
  "source": {
    "bytes": null, "container": null, "video_stream_index": null,
    "codec": null, "width": null, "height": null,
    "fps_num": null, "fps_den": null,
    "timebase_num": null, "timebase_den": null,
    "duration_pts": null, "frame_count_observed": null,
    "hash_before": null, "hash_after": null
  },
  "timestamp_map": {
    "revision_id": "sha256:<digest>",
    "decoder_fingerprint": "sha256:<digest>",
    "ordering_policy": "PINNED_PRESENTATION_ORDER",
    "eligible_frames": null, "quarantined_frames": null,
    "missing_pts": null, "repeated_pts_groups": null,
    "non_monotonic": null, "discontinuities": null,
    "complete": false
  },
  "chunk_plan": {
    "revision_id": "sha256:<digest>",
    "chunk_id": "sha256:<digest>",
    "method": "VIRTUAL_PTS_RANGE",
    "target_duration_ns": null,
    "start_pts": null, "end_pts_exclusive": null,
    "timebase_num": null, "timebase_den": null,
    "start_frame_ordinal": null, "end_frame_ordinal_exclusive": null,
    "expected_owned_frames": null,
    "overlap_before_ns": 0, "overlap_after_ns": 0,
    "seek_anchor_pts": null,
    "boundary_policy": "EQUAL_PTS_GROUP_INTACT",
    "domain_end_sentinel": false
  },
  "execution": {
    "job_id": "sha256:<digest>", "attempt_id": "sha256:<digest>",
    "attempt": 1, "worker_count": 1, "decoder": "PINNED_REFERENCE",
    "cache_policy": "DECLARED",
    "status": "NOT_RUN",
    "queue_wait_ns": null, "setup_ns": null, "seek_ns": null,
    "decode_ns": null, "processing_ns": null, "flush_ns": null,
    "wall_ns": null, "raw_timing_samples_ref": null,
    "raw_resource_samples_ref": null,
    "failure_class": null, "retry_of_attempt": null,
    "resume_checkpoint_ref": null, "rework_ns": null
  },
  "resources": {
    "cpu_time_ns": null, "ram_peak_bytes": null,
    "gpu_memory_peak_bytes": null, "disk_read_bytes": null,
    "disk_write_bytes": null, "cache_peak_bytes": null,
    "temporary_peak_bytes": null, "output_bytes": null,
    "managed_allocated_peak_bytes": null,
    "free_bytes_before": null, "free_bytes_after": null,
    "quota_bytes": null, "quota_enforced": false,
    "telemetry_availability": {}
  },
  "validation": {
    "frames_decoded": null, "frames_owned": null,
    "frames_context_only": null, "missing_owned_frames": null,
    "duplicate_owned_frames": null, "duplicate_decode_work": null,
    "timestamp_error_num": null, "timestamp_error_den": null,
    "source_hash_match": null, "manifest_valid": false,
    "output_hashes_valid": false, "ownership_set_equality": false,
    "storage_cap_respected": false, "result": "NOT_RUN",
    "failure_reasons": []
  },
  "publication": {
    "staging_revision_id": null, "immutable_revision_id": null,
    "manifest_sha256": null, "commit_marker_sha256": null,
    "committed": false, "durability_profile": "UNVERIFIED"
  }
}
```

### 2.1 Validation semantics

- Rational denominators must be positive; preserve signed PTS if the stream permits negative timestamps.
- Ordinary chunks require end > start. Terminal end uses an explicit domain sentinel, never max_pts + 1.
- Non-empty frame ordinal ranges require end ordinal > start ordinal.
- Hash algorithm and representation are fixed by a versioned profile. ID preimages include unique type-specific domain tag and schema version.
- Reject unknown schema versions, duplicate map keys, floats in identity-bearing fields, indefinite-length encodings, and out-of-range integers.
- Batch source refs are sorted by canonical encoded bytes; duplicate reference IDs are invalid. Equal content hashes may share stored bytes while retaining separate reference records.
- A committed result requires immutable revision ID, manifest digest, commit marker, verified output hashes, and verified platform durability profile.
- Null requires an availability reason; it never means zero.
- A complete chunk requires zero missing and zero duplicate owned frames and exact set reconciliation.
- Candidate ID hierarchy: source reference → content → timestamp-map revision → chunk-plan revision → chunk → job → attempt → result revision. Each level includes parent revision hashes and its own domain tag.

## 3. Derived metrics

| Metric | Definition | Unit / reporting rule |
|---|---|---|
| Source-video throughput | owned source-video seconds / end-to-end wall seconds | video-s/s; state whether queue/setup included |
| Decode throughput | decoded frames / decode seconds | frames/s |
| Owned-frame throughput | uniquely owned frames / wall seconds | frames/s |
| First-usable latency | first valid committed chunk time − batch start | seconds |
| Chunk p50/p95 | nearest-rank quantiles of per-attempt wall time | seconds; include n and raw samples |
| Useful-frame fraction | owned frames / decoded frames | dimensionless |
| Storage amplification | peak managed allocated bytes / admitted source bytes | dimensionless; show operands |
| Storage growth | delta managed bytes / owned video minutes | bytes/video-minute; undefined at zero denominator |
| Retry rate | chunks retried / chunks attempted | dimensionless |
| Rework ratio | reprocessed work seconds / total work seconds | define treatment of failed partial work |
| Parallel efficiency | Q(W)/(W × Q(1)) | same host, workload, toolchain, cache state |
| Storage headroom | enforced quota − peak managed allocated bytes | bytes; valid only if quota enforced |
| Boundary coverage | eligible frame IDs = disjoint union of owned frame IDs | boolean plus missing/duplicate counts |

Nearest-rank quantile: sort samples (x_{(1)}\leq...\leq x_{(n)}); rank (r=\lceil pn\rceil); report (x_{(r)}). Preserve raw samples and report per-source/per-configuration strata; do not pool unlike sources.

## 4. Pre-registered experiment matrix

All tests begin with synthetic fixtures. Media-byte tests require a separate source-specific authority gate.

| ID | Variable changed | Fixed controls | Levels | Outcomes | Mandatory gate |
|---|---|---|---|---|---|
| E0 | Instrumentation repeat | One worker, virtual chunks, pinned toolchain | Repeat identical synthetic input | ID stability, schema validity, sample completeness | Same input → same IDs |
| E1 | Chunk duration | Same source/decoder, worker=1, zero overlap, cache declared | 5, 10, 20, 40, 80, 160 s as fixture allows | throughput, p50/p95, useful fraction, rework | Exact frame ownership |
| E2 | Chunk method | Same source, target duration, decoder, worker=1 | Virtual PTS ranges vs FFmpeg physical segments | wall time, first usable, I/O bytes, storage amplification | Frame/PTS equivalence |
| E3 | Worker count | Same workload and best eligible plan | 1, 2, 4, 8 bounded by resources | throughput, efficiency, queue delay, contention | Identical output hashes |
| E4 | Decoder | Same source, plan, workers, cache policy | PyAV reference; Decord; DALI only if prerequisites exist | decode rate, seek overhead, RAM/GPU, timestamp agreement | Frame-map equivalence |
| E5 | Context overlap | Same source/plan/decoder, worker=1 | 0, 0.5, 1, 2, 5 s each side if required | useful fraction, duplicate decode work, context coverage | Unique ownership |
| E6 | Cache policy | Same source and plan | Cold, warm, bounded | repeat latency, cache bytes, storage amplification | Report cold/warm separately |
| E7 | Retry/recovery | Synthetic deterministic fault injection | Before write; mid-write; post-output/pre-marker; after marker | lost work, recovery time, duplicate publication | No uncommitted result visible |
| E8 | Quota behavior | Dedicated synthetic workspace | Exact cap; near cap; one write crosses cap; retained failed attempts | allocated bytes, write failure, headroom | Hard quota proven |
| E9 | Timestamp edge cases | Synthetic PTS fixtures | Repeated, missing, negative, non-monotonic, discontinuous PTS; B-frame order; terminal end | quarantine, group ownership, map completeness | Eligible frames exactly once |

### 4.1 Execution protocol

1. E0 verifies deterministic IDs and complete telemetry before performance testing.
2. E1 is a logarithmic sweep; refine only around Pareto candidates.
3. E2 is permitted only after matched coverage equivalence.
4. E3 changes only worker count and uses a same-host W=1 baseline.
5. E4 changes only decoder; incompatible frame mapping disqualifies a decoder regardless of speed.
6. E5 runs only when downstream context needs are declared.
7. E7–E9 are correctness gates, not speed contests.
8. Randomize cell order within controlled blocks where practical; record order and host state.
9. Initial screening: at least 3 independent repetitions per performance cell; increase if variance is high. This is not a claim of statistical power.
10. Report raw per-run values, median, p50/p95, dispersion, n, and confidence-interval method.
11. Compare only matching source hashes, toolchain, hardware, output requirements, and cache conditions; otherwise stratify.
12. No winner is declared until all correctness/resource gates pass and performance differences exceed observed run-to-run variation.

## 5. Decision policy

Use constrained Pareto selection, not an arbitrary weighted score. Reject configurations failing authority, coverage, timestamp, quota, memory, hash, retry/resume, or publication gates. Among eligible configurations compare wall time, first-usable latency, throughput, p95 latency, storage amplification/headroom, useful-frame fraction, retry/rework, and resource peaks.

A dominates B only if it is no worse on all declared objectives and strictly better on at least one, under comparable repetitions. Otherwise preserve both as Pareto alternatives. This document selects no chunk duration, decoder, segmentation mode, or worker count.

## 6. Storage and publication contract

Use integer bytes. Decimal 50 GB = 50,000,000,000 bytes; 50 GiB = 53,687,091,200 bytes. User intent must decide which cap applies. Managed storage includes copied sources, outputs, staging, manifests, caches, temp files, logs, and retained failed attempts. Define hardlink/reflink/sparse-file allocated-byte semantics.

A dedicated filesystem/project quota or equivalent hard bounded allocator is required for a hard-cap claim. Free-space polling is advisory only. A non-spendable reserve is separate. Quota exhaustion fails closed and preserves prior committed revisions.

Publication candidate: unique same-filesystem staging → output/manifest validation → durable flush → rename to immutable revision → write/flush commit marker containing manifest digest and result ID. Readers accept only valid marker plus verified hashes. Orphans remain uncommitted/quarantined. Recovery is idempotent and never overwrites committed revisions.

**Open platform gates:** target filesystem; quota support; allocated-byte semantics; same-volume rename; file/directory flush guarantees; crash-recovery behavior.

## 7. Assumptions and falsifiers

| Assumption | Evidence required | Falsifier |
|---|---|---|
| CBOR profile is deterministic | Cross-language vectors, malformed input rejection | Same typed input yields different bytes |
| Frame ordinals are stable under pinned toolchain | Repeated B-frame/PTS fixtures | Same pinned inputs produce unstable order |
| Equal-PTS grouping is complete | Adversarial ownership set-equality tests | Any eligible frame missing or multiply owned |
| Quota is hard | Single-write quota-crossing test | Write exceeds declared cap |
| Publication is crash-safe | Fault injection at every durability boundary | Partial/uncommitted result becomes visible |
| Duration sweep predicts useful region | Replicated matched source classes | Winner reverses materially or variance dominates |
| Concurrency helps | Controlled worker sweep | Throughput falls/flatlines or resource gate fails |
| Virtual chunks reduce storage | Matched accounting | Storage or seek cost negates expected benefit |

## 8. Stage disposition

**STAGE7_CANDIDATE_SPECIFICATION_DRAFTED; NOT_READY_FOR_IMPLEMENTATION.**

- Logical schema and experiment matrix: drafted.
- Canonical encoding: unresolved; deterministic CBOR provisional.
- Frame identity/boundary rules: specified; tests not run.
- Hard quota and crash durability: platform-unverified.
- Optimal chunk duration, worker count, decoder, and method: NOT_ESTABLISHED.
- 50 GB capacity: NOT_MEASURED.
- Tests/compilation/CI/benchmarks: NOT_RUN.
- Media bytes: NONE_ACQUIRED_OR_INSPECTED.
- Rights UNKNOWN / DEFERRED; OW2-BLK-006 ACTIVE.
- Canonical pipeline unchanged; F8/F9 untouched.

**Next bounded action:** Stage 8 adversarial review of field ranges, null semantics, metric denominators, quantile/replication rules, equal-PTS ownership, quota accounting, and publication recovery. No implementation or media access until P0 issues and platform gates are resolved.
