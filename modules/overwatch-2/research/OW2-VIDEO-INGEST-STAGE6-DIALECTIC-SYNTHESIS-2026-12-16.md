# OW2 Video Ingestion — Stage 6 Dialectic Synthesis

**Run:** 7  
**Global cycle:** 180  
**Overwatch module cycle:** 179  
**Turn:** 1  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Stage:** 6 of 9 — dialectic synthesis  
**Inputs:** first-batch algorithm v0.1 blob `417f0fb5ac75d02576d8dfb17ad5d1f622f9ec09`; Stage 5 adversarial review blob `2abb3a90546af763abfc4895694c8b8413178309`.

## 1. Scope and evidence

This is a design-level comparison of alternatives for the five P0 issues. It does not implement or amend the canonical pipeline. Evidence is STATIC_REVIEW + DERIVATION; no media bytes, private assets, runtime, tests, benchmark, or external service were used. No implementation readiness is granted.

The synthesis separates:
- **Invariant:** property every acceptable design must satisfy.
- **Candidate:** one possible mechanism.
- **Selection:** provisional design recommendation for a later isolated candidate specification, not canonical adoption.
- **Open dependency:** fact or platform property requiring verification before implementation.

## 2. Decision matrix

| P0 issue | Candidate A | Candidate B | Provisional selection | Why / residual risk |
|---|---|---|---|---|
| Deterministic IDs | RFC 8785-style canonical JSON with a strict typed schema and integers only | Deterministic CBOR (RFC 8949) with a fixed schema | **B, conditionally** | CBOR has explicit integer/byte/text types and deterministic encoding. Still requires a fixed schema, canonical map ordering, rejection of floats/indefinite lengths/unknown fields, schema version and domain tag. JSON remains a viable simpler alternative if the accepted value domain is constrained and canonicalization is fully specified. |
| Frame identity | PTS-only identity | Per-stream ordinal identity with PTS/DTS as attributes | **B** | PTS is a time coordinate and may repeat or be absent. A pinned reference decode sequence can provide unique within-revision identity; toolchain/map revision must be recorded because ordinals may vary across decoders. |
| Chunk boundary ties | Split equal-PTS frames by ordinal | Keep all equal-PTS frames together; snap to the next distinct PTS | **B for time-based chunks** | Preserves half-open PTS semantics and avoids arbitrary split of simultaneous timestamps. May create uneven chunk durations; that is measurable and preferable to silent duplicate/loss. Incomplete/ambiguous timestamps must be excluded from claimed complete coverage. |
| Storage cap | Poll free space before/after jobs | Enforce a quota at the write boundary on a dedicated workspace/filesystem | **B** | Polling is advisory and cannot prevent one large write from crossing the cap. A real filesystem/project quota or equivalent hard bounded allocator is required. Platform support is an implementation gate. |
| Atomic publication | Rename output and manifest without a commit protocol | Same-filesystem staging + durable flush + unique immutable revision + commit marker | **B** | Rename alone does not establish durable multi-file transaction semantics. A commit marker whose manifest hash is verified gives readers a clear committed/uncommitted distinction. fsync/rename guarantees are filesystem/platform-specific and must be verified. |

## 3. Minimum candidate design contract

### 3.1 Canonical identifier bytes

1. Define a schema per identifier type: `batch_id`, `source_ref_id`, `chunk_id`, `job_id`, and `result_revision_id`.
2. Use deterministic CBOR as the provisional encoding candidate, constrained to a fixed typed structure; encode PTS, stream index, counts, and timebase numerator/denominator as bounded integers. Encode hashes as byte strings, not ambiguous hex text; encode text as normalized UTF-8 only where text is required.
3. Include a fixed domain tag and identifier-schema version in every preimage. Do not reuse the same domain across different ID types.
4. Reject floats, non-finite numbers, indefinite-length items, duplicate map keys, unknown schema versions, and out-of-range integers. Canonical map ordering and deterministic encoding must follow the pinned deterministic-CBOR profile.
5. For `batch_id`, sort unique source-reference IDs by their canonical encoded byte representation. Duplicate reference IDs are invalid; identical content under distinct reference IDs remains two references to one deduplicated immutable content object.
6. Publish positive and negative test vectors before implementation: same logical input → same bytes/digest; any accepted typed-field change → different preimage bytes; input order permutations → same batch identity after canonical sort; schema/domain change → distinct namespace.

**Open:** select and pin the exact deterministic-CBOR profile/library and cross-language conformance vectors. RFC 8949's existence does not by itself establish library conformance.

### 3.2 Frame identity and time domains

1. A timestamp-map revision is scoped by source-content hash, stream index, pinned demuxer/decoder/toolchain fingerprint, and mapping schema version.
2. Assign a monotonically increasing `frame_ordinal` to each emitted decoded video frame in the pinned reference decoder's output sequence. Preserve `decode_sequence` separately if it is not identical. The ordinal identifies a frame within that timestamp-map revision; it is not asserted to be a decoder-independent universal identity.
3. Preserve PTS, best-effort PTS, DTS, timebase, keyframe flag, and missing/conflict flags as separate fields. Never silently replace one timestamp source with another.
4. Partition a stream into valid time domains separated by discontinuities or ambiguous intervals. Do not create time-based chunks across a discontinuity.
5. Frames with missing or irreconcilably conflicting presentation timestamps remain explicitly unassigned/quarantined for time-based chunking. They remain in coverage accounting and prevent a COMPLETE claim unless a separately specified ordinal-based policy is adopted.

**Open:** exact frame-output ordering and timestamp precedence must be pinned to the chosen demux/decode implementation and validated on synthetic fixtures before any real-media use.

### 3.3 Boundary and ownership rule

1. Within one valid time domain, group frames by distinct integer PTS.
2. A boundary candidate that falls on a repeated PTS group is snapped to the first strictly greater distinct PTS; all frames in the equal-PTS group remain in one ownership interval.
3. Use half-open intervals over distinct PTS groups. Every accepted frame with valid PTS maps to exactly one group and one chunk. Context reads never create ownership.
4. The terminal end is an explicit end-of-domain sentinel, not an inferred `max_pts + 1` that may overflow or collide with a real timestamp.
5. If no strictly greater PTS exists, do not create a zero-length trailing chunk. Record the unsatisfied target boundary and close at the explicit domain end.
6. Validate by set equality: accepted eligible frame IDs = disjoint union of chunk-owned frame IDs. Duplicate count = 0; missing eligible frame count = 0. Quarantined/ambiguous frames are reported separately and cannot be silently dropped.

**Tradeoff:** equal-PTS grouping can skew target durations and chunk sizes. Record actual duration, frames, and bytes; do not split timestamp ties merely to hit a duration target.

### 3.4 Storage quota and reservation

1. Define the cap as **pipeline-managed allocated bytes** in a dedicated workspace, including copied immutable inputs, outputs, caches, temporary files, manifests, logs, and retained failed attempts. External read-only source files are outside the managed-byte total until copied into the workspace.
2. Use one declared unit system in config: integer bytes; display GB (decimal) or GiB only as a conversion. Never mix.
3. Enforce a hard workspace/project quota at write time. A free-space probe and per-job reservation are additional admission checks, not substitutes for the quota.
4. Maintain a separate filesystem safety reserve that is not spendable by the pipeline. Stop new work before the reserve is threatened; quota exhaustion during a write must fail closed, preserve the partial attempt record, and leave the prior committed revision untouched.
5. Count allocated blocks where the filesystem exposes them; define hardlink/reflink/sparse-file semantics for the selected platform. Do not claim a hard cap on platforms where the selected mechanism cannot enforce it.
6. The 50 GB figure remains a user planning ceiling, not a measured capacity or an approved cap value.

**Open:** platform/filesystem and quota mechanism are not selected. This is a hard implementation blocker, not a detail to guess.

### 3.5 Atomic publication and recovery

1. Create a unique staging directory under the same filesystem/volume as the final immutable revision directory.
2. Write outputs and manifest to staging; validate hashes, schema, frame ownership, and storage accounting.
3. Flush file contents and metadata using the platform's supported durability primitives; then rename the staging directory to a unique immutable revision path. Verify the actual filesystem's same-volume rename semantics.
4. Write a small commit marker last, containing the manifest digest, schema version, and result-revision ID. Flush the marker and containing directory where supported.
5. Readers accept a result only if the commit marker exists and its manifest digest and all required output hashes verify. A renamed directory without a valid marker is an uncommitted orphan and is quarantined, never auto-promoted.
6. Recovery is idempotent: scan staging and final revision directories; validate markers; preserve all attempt evidence; never overwrite a committed revision. Re-run validation before any explicit recovery action.
7. If the platform cannot provide the required durability semantics, mark crash durability unsupported and keep the candidate blocked; do not describe a best-effort rename as an atomic transaction.

**Open:** exact OS/filesystem semantics, fsync behavior, directory flush support, and rename guarantees must be established for the pinned environment.

## 4. Cross-feature coupling

These P0 decisions are not independent:

- Canonical encoding feeds batch, chunk, job, and result IDs; schema/domain version must also appear in the manifest and commit marker.
- Frame identity feeds boundary assignment, coverage reconciliation, retry idempotency, and output validation.
- Boundary policy determines the exact set of owned frames and therefore the numerator for throughput, useful-frame fraction, and rework.
- Storage quota must include staging and failed attempts; publication/recovery therefore directly affects quota accounting.
- Commit markers are only trustworthy when their manifest/output digests use the canonical identifier/hash contract.
- A frame-map revision change invalidates dependent chunk plans and results; the dependency chain must be explicit and append-only.

No candidate is internally complete if it solves one P0 item while leaving these dependencies implicit.

## 5. Alternatives retained and reasons not selected

- **Canonical JSON:** retained as a valid alternative if strict typed schema and canonical number handling are proven. Not selected provisionally because CBOR offers explicit byte/text/integer types for this mixed binary/rational metadata.
- **PTS-only frame identity:** rejected for identity; retained as an authoritative temporal attribute where present.
- **Split equal-PTS groups by ordinal:** retained only as a future explicitly named ordinal-partitioning mode; not suitable as the default time-interval policy.
- **Free-space polling alone:** rejected as a hard-cap mechanism; retained as an admission/monitoring signal.
- **Single rename as transaction:** rejected as a full multi-file crash protocol; retained as one step inside the commit-marker protocol.
- **SQLite transactional manifest:** retained as an alternative for a later implementation comparison, but not selected now because it adds a database/runtime dependency and still requires careful coordination with external output files and quota accounting.

## 6. Verification plan before implementation

No tests were run in this stage. The next design/verification package must specify synthetic conformance cases for:
- deterministic CBOR cross-run and cross-language test vectors; malformed and ambiguous encodings; duplicate source refs; order permutations; domain/schema separation;
- repeated/missing/conflicting/non-monotonic/negative PTS; B-frame ordering; discontinuities; timestamp ties; terminal-domain boundaries; integer bounds;
- set-equality ownership proof over accepted frame IDs; quarantined frame accounting; no zero-length chunks;
- quota exhaustion during a single large write, cache/temp/log growth, retained failed attempts, sparse/hard-linked files, and reserve protection;
- crash injection before/after flush, rename, manifest visibility, and commit marker; stale retry publication; idempotent recovery;
- source mutation during processing and post-run hash mismatch.

All conformance tests must run on synthetic fixtures first, with exact code revision, environment, raw outputs, and test results. Media-byte tests require the separate source-specific rights/authority gate.

## 7. Stage disposition

**DIALECTIC_SYNTHESIS_COMPLETE_WITH_OPEN_PLATFORM_DEPENDENCIES; NOT_READY_FOR_IMPLEMENTATION.**

The recommended minimum candidate is:
- deterministic CBOR with typed, versioned, domain-separated schemas;
- per-map-revision frame ordinals plus preserved PTS/DTS attributes;
- equal-PTS group ownership with half-open intervals and explicit domain end;
- hard write-time quota on a dedicated managed workspace;
- same-filesystem staging, durable flush, immutable revision rename, and hash-checked commit marker.

This is a proposal for an isolated candidate specification only. It does not modify the original algorithm, canonical pipeline, protected governance, or user rights/authority status.

## 8. One new knowledge claim

See `OW2-KNOW-035` in `ledgers/KNOWLEDGE_APPLICATION_LEDGER.md`: a PTS-only half-open interval cannot uniquely partition distinct decoded frames when multiple frames share the same PTS unless an explicit tie-group rule is defined. This is a design derivation, not an observed media defect.

## 9. Architecture-overhead audit

No new service or worker concurrency is introduced by the recommended design. Added costs are canonical encoding, frame-ordinal mapping, hard-quota accounting, output/manifest hashing, durable flushes, and recovery scans. Their CPU, storage, and latency costs are NOT_MEASURED. The most likely overhead hotspot is repeated hashing/manifest writes; do not weaken immutability or drop raw attempt samples before measuring. Later synthetic benchmarks should isolate each overhead term and report bytes/frame, hash throughput, fsync/rename latency, quota-check cost, recovery scan time, and write amplification.

## 10. Next bounded action

Stage 7 — convert the selected minimum design into a versioned, isolated candidate contract and machine-readable manifest schema, preserving the alternatives and open platform gates. Do not implement code or access media until the candidate contract is independently reviewed and the applicable source/authority gates are met.
