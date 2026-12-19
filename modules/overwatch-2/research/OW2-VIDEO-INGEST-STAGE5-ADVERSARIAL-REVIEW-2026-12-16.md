# OW2 Video Ingestion — Stage 5 Adversarial Review

**Run:** 7  
**Global cycle:** 179  
**Overwatch module cycle:** 178  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Reviewed artifact:** `OW2-VIDEO-INGEST-FIRST-BATCH-CAPTURE-ALGORITHM-v0.1-2026-12-16.md`  
**Reviewed blob:** `417f0fb5ac75d02576d8dfb17ad5d1f622f9ec09`  
**Change-control charter:** `PIPELINE_CHANGE_CONTROL_CHARTER_v0.1.md`, blob `db4c688086d2a922f9dab21986301d21eda52924`

## 1. Scope and method

Independent static adversarial review of the first-batch capture algorithm and its manifest/record requirements. Reviewed source admission, identity/canonicalization, stream/timebase metadata, timestamp mapping, chunk ownership, seek behavior, sequential execution, retries, storage accounting, resource metrics, closeout, and stop conditions.

Evidence class: STATIC_REVIEW + DERIVATION. No code, test, media, runtime, benchmark, or external service was executed. No audiovisual bytes were acquired or inspected. The canonical pipeline remains unchanged.

## 2. Findings

### P0 — Resolve before implementation

1. **Canonical encoding is named but not defined.** The algorithm requires sorted-key JSON and an “unambiguous canonical encoding” for chunk IDs, but does not define byte-level encoding for typed integers, negative values, rationals, stream indexes, strings, or schema/domain separation. SHA-256 cannot repair ambiguous serialization. Define a versioned, typed, length-delimited encoding; include the identifier-schema version and domain tag; publish test vectors. The same exactness is needed for source-list ordering and duplicate source-reference IDs in batch identity.
2. **Frame identity is underspecified when timestamps repeat or are absent.** PTS is a time coordinate, not a unique frame identifier. Keep a stable per-stream decode/frame ordinal in addition to PTS/DTS/best-effort PTS. Specify precedence when PTS and best-effort PTS differ, and how repeated, missing, negative, non-monotonic, or discontinuous timestamps are represented. Do not infer a complete timestamp domain when mapping is incomplete.
3. **Boundary snapping needs deterministic tie semantics.** If multiple frames share a PTS at a candidate boundary, define whether all equal-PTS frames are owned by the right-hand interval (consistent with half-open PTS ranges) or whether a stronger frame-ordinal boundary is required. Define final exclusive end handling and prove that every accepted frame is assigned once, with no zero-length chunks or silent omissions.
4. **Storage-cap enforcement is not yet a hard bound.** A free-space check before each sequential job cannot prevent a single output/cache/temp write from crossing the configured cap before the next check. Specify a write-time quota/reservation contract, accounting units (decimal GB or GiB), filesystem reserve, logical versus allocated bytes, and stop behavior during a write. Keep the 50 GB target explicitly unmeasured and not an available-capacity assertion.
5. **Atomic publication and crash recovery lack a filesystem contract.** “Atomically publish” is only meaningful under stated same-filesystem and platform semantics. Specify temp/final location constraints, durable flush/rename/manifest commit ordering, incomplete-output recovery, and how an interrupted publication is distinguished from a committed result.

### P1 — Specify before a reproducible baseline

6. **Source immutability needs post-run verification.** Hashing before processing is insufficient to detect a source changed during a long read. Revalidate identity/hash after processing and preserve the before/after values; mismatch invalidates outputs from that attempt.
7. **Seek/decode behavior needs explicit edge cases.** Define no-preceding-keyframe behavior, decode-forward termination, B-frame reordering/flush, DTS versus PTS use, and how decoder output is matched to the source frame ordinal. PyAV/FFprobe disagreements must remain explicit rather than silently selecting one.
8. **Metrics need clock and quantile definitions.** Use a monotonic clock for durations and separately record UTC audit timestamps. Declare sampling interval, missing-sample handling, p50/p95 quantile estimator, sample count, and whether resource samples are per-process or host-wide. Distinguish wall-clock from CPU time and report unsupported GPU telemetry as unavailable.
9. **Retry and idempotency need state-machine invariants.** Define legal job/attempt transitions, lease/fencing identity even in the sequential baseline, stable job-key canonicalization, duplicate attempt handling, and the exact condition under which a result revision becomes authoritative. Preserve every failed attempt.
10. **Storage accounting needs allocation semantics.** Define whether hard links/reflinks, sparse files, filesystem metadata, open-but-unlinked temporary files, and shared caches count toward the cap. Avoid double-counting immutable objects referenced by multiple sources while still counting their actual allocated storage.
11. **Manifest schema versioning is incomplete.** The record lists identify fields but do not yet specify required/optional/null semantics, enums, units, integer bounds, rational normalization, unknown-field policy, or compatibility/upcaster behavior. A machine-readable schema and conformance vectors are needed before implementation.
12. **Privacy review must cover metadata, not only URL tokens.** Local paths, original filenames, container tags, probe output, worker IDs, and error messages may disclose identifiers or personal data. Define redaction/retention before preserving raw probe output or logs.

## 3. Positive properties retained

- Source-specific authority is checked before media-byte reads/hashing; URL references remain metadata-only.
- Raw source observations, derived timestamps, job attempts, and aggregate results are conceptually separated.
- Integer PTS and rational timebase are retained as authoritative; floating seconds are derivatives.
- Half-open ownership intervals separate ownership from context overlap.
- The first baseline is sequential and avoids concurrency confounding.
- Failed attempts and partial batches are retained; incomplete work is not presented as complete.
- Throughput and latency metrics are tied to explicit denominators/sample counts in principle.
- The charter keeps canonical adoption behind isolated candidate evidence, promotion review, registered-loop majority, and reviewed merge.

## 4. Adversarial scenarios the eventual synthetic suite must include

- Ambiguous tuple encodings that would collide before typed/length-delimited encoding.
- Duplicate source reference IDs, reordered source lists, duplicate content under distinct references.
- Equal PTS frames at a chunk boundary; missing PTS with best-effort PTS; negative PTS; non-monotonic PTS; timebase numerator/denominator invalid or non-normalized.
- B-frame decode order differing from presentation order; missing preceding keyframe; final chunk at maximum PTS.
- One large write exceeding the storage cap between job-level checks; low free-space reserve; sparse/hard-linked/cache/temp files.
- Crash before output rename, after rename but before manifest commit, and during retry; stale attempt trying to publish after a newer attempt.
- Source mutation between pre-hash and post-hash; toolchain mismatch; partial probe output containing sensitive metadata.
- Unsupported telemetry, sparse samples, clock jumps, outliers, and p95 with small sample counts.

## 5. Disposition

**NOT_READY_FOR_IMPLEMENTATION.** The algorithm is a useful instrumentation baseline, but the P0 ambiguities must be resolved in a versioned design/manifest addendum before implementation planning. P1 requirements must be explicit before a baseline result can be called reproducible. This is a review disposition, not a canonical pipeline change, implementation authorization, or rights determination.

No checklist acceptance checkbox is advanced. No candidate is adopted, promoted, voted on, forked, or merged. OW2-BLK-006 remains active.

## 6. One new knowledge claim

See `OW2-KNOW-034` in `ledgers/KNOWLEDGE_APPLICATION_LEDGER.md`: a deterministic digest is reproducible only if its typed input tuple has an injective, versioned canonical byte encoding. This is a bounded derivation from the reviewed identifier definitions; no collision or runtime exploit was executed.

## 7. Architecture-overhead audit

The current design avoids a new runtime hop by using virtual PTS references and sequential execution. The main overhead risk is in the evidence/manifest layer: per-frame timestamp maps, raw samples, immutable attempt records, and multiple manifest revisions increase storage and write volume. Their cost is NOT_MEASURED. The proposed P0 fixes add schema/version metadata and post-run verification but no new service or dependency. Measure manifest bytes, timestamp-map bytes per frame, write amplification, and verification time on authorized synthetic fixtures before choosing retention or sampling reductions; do not trade away raw evidence needed to reproduce p50/p95 or audit retries.

## 8. Next bounded action

Stage 6 dialectic synthesis: compare the smallest viable canonical-encoding, frame-identity, storage-quota, and atomic-publication alternatives; retain unresolved alternatives and specify only the minimum design addendum. No implementation or media access.
