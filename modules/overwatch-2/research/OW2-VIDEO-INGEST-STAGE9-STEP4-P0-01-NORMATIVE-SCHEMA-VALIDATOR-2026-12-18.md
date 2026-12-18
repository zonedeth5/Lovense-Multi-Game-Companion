# OW2 Video Ingestion — Stage 9 Step 4: P0-01 Normative Manifest Schema and Semantic Validator Requirements

**Task:** TASK-OW2-VIDEO-INGEST-001  
**Scope:** P0-01 only — synthesize the settled P0-02 ordinal-ownership and P0-03 typed-measurement semantics into normative, machine-enforceable schema and validator requirements.  
**Disposition:** DESIGN / DERIVATION / STATIC_REPOSITORY_REVIEW; NOT IMPLEMENTED; NOT TESTED; NOT CANONICAL; NO MEDIA BYTES.

## 1. Inputs and preserved authority

- Stage 7 candidate schema v0.1: `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE7-CANDIDATE-CONTRACT-BENCHMARK-SCHEMA-v0.1-2026-12-17.md`, blob `eef7bbdb03de4b8833a7069f6f1e181ff5acbd7c`.
- Stage 9 Step 1 dependency order: `OW2-VIDEO-INGEST-STAGE9-STEP1-P0-DEPENDENCY-ORDER-2026-12-17.md`, blob `57a7ba14ff305a7313ca882d86205583811af8d3`.
- Stage 9 Step 2 P0-02 ordinal ownership: blob `887221a887fed83517669f101a72dfba9d1dc409`.
- Stage 9 Step 3 P0-03 typed nullable measurements: blob `1083ca0d82c73aec4f0c2a39f7f0176f19b4da31`.
- Canonical source/video catalog and temporal-envelope math reference: `modules/overwatch-2/research/OVERWATCH_VIDEO_INGESTION_CANDIDATES_2026-12-18.md`, community-development branch. Preserve its event-time uncertainty model and source provenance; it does not replace this chunk ownership contract.
- User-provided BUILD-006K synthetic transcript: CPU FFmpeg synthetic encode and FFprobe inspection passed; PyAV and Decord each decoded 20 frames; the CFR synthetic timestamp comparison passed with max absolute difference (4.768371586472142\times10^{-8}) seconds. This is USER_REPORTED transcript evidence for one 320×180, 10-fps, 2-second synthetic clip only. It does not validate VFR, B-frame edge cases, discontinuities, chunk ownership, real media, labeling, sustained throughput, GPU paths, or launcher correctness.

Stage 7 v0.1 and all earlier reports remain unchanged. No canonical encoding, decoder, platform, chunk duration, worker count, storage allocator, or publication profile is selected here.

## 2. Normative record boundary

The v0.2 candidate shall define distinct, versioned record types. A record must not combine independent lifecycle entities into one mutable row.

1. **SourceReference** — stable catalog/source identity, canonical URL/video ID, metadata observation, rights/authority state, permitted operations, and source revision. Metadata discovery is not media-byte authorization.
2. **MediaObjectRevision** — exact acquired-byte identity and immutable byte/hash metadata, only if a separately authorized acquisition exists. Before acquisition, content hash and byte measurements are unavailable, not guessed.
3. **TimestampMapRevision** — exact source revision, stream, pinned decoder/toolchain fingerprint, presentation-order policy, per-output-frame timestamps, eligible ordinals, equal-PTS groups, presentation segments, quarantined frames, and completeness.
4. **ChunkPlanRevision** — deterministic plan identity, source/timestamp-map parent revisions, ownership policy, target sizing parameters, and context policy.
5. **ChunkOwnership** — one immutable primary-owner assignment over a half-open eligible ordinal interval within exactly one presentation segment. Context overlap is a separate non-owning reference.
6. **Job / Attempt / WorkerObservation** — idempotent job identity, append-only attempts, worker/toolchain/config revisions, status, timing/resource measurements, and failure/retry lineage.
7. **ValidationResult** — exact validator revision, input record revisions, coverage/uniqueness/timestamp checks, raw case outcomes, and explicit pass/fail/deferred disposition.
8. **PublicationRevision** — immutable staged output and manifest digests plus commit-marker/durability evidence. P0-04 platform durability remains unresolved.
9. **AnnotationSidecarRevision** — downstream, independently versioned event/label records referencing immutable source, timestamp-map, frame, and chunk identities. It is not embedded as mutable chunk metadata and cannot change chunk ownership.

Each record carries `schema_id`, `schema_version`, `record_type`, `record_revision_id` (or explicit NOT_COMPUTED), parent revision references, creation provenance, and validator compatibility. Unknown schema versions fail closed. Unknown fields are rejected in canonical validation unless a future schema explicitly defines an extension namespace; display/export projections may omit fields but cannot rewrite canonical evidence.

## 3. Timestamp map and frame identity requirements

### 3.1 Frame identity and ordering

- Timestamp-map identity is revision-scoped to exact source reference/content identity, video stream index, decoder/toolchain fingerprint, presentation-order policy, timestamp interpretation, and eligibility rules.
- Every decoder output receives a monotonically increasing `decoder_output_index` in the pinned decoder's presentation output order.
- Preserve packet index, DTS, PTS, rational timebase, decoder output index, and relevant side data separately. DTS/decode submission order is not the chunk ownership coordinate.
- Eligible frames receive contiguous zero-based `frame_ordinal` values within one timestamp-map revision. The logical identity is `(timestamp_map_revision_id, stream_index, decoder_output_index)`; do not emit a content-derived frame ID before the canonical ID preimage grammar is frozen.
- PTS is a signed integer. Timebase is an exact rational pair `(num, den)`, with `den > 0`. Floating-point seconds are derived display values only and must never replace integer PTS/timebase in identity or ownership.

### 3.2 Segments, ties, and quarantine

- Begin a new presentation segment at stream start, an explicit source/decoder discontinuity, or a PTS decrease relative to the previous eligible output frame.
- Never sort output frames to conceal non-monotonic presentation order. Preserve sequence and record the segment transition.
- Missing-PTS frames remain represented in the map as quarantined, receive no eligible ordinal, and carry a closed quarantine reason.
- Negative PTS is valid. A large positive PTS gap is recorded but does not itself create a segment.
- Consecutive eligible frames with identical PTS within one segment form an indivisible equal-PTS group. Equal PTS in different segments are distinct groups.
- The decoder output index is the deterministic tie order inside an equal-PTS group, scoped to the pinned map revision.

### 3.3 Chunk ownership

- Primary ownership uses eligible frame ordinals, not approximate floating timestamps.
- Every ordinary chunk owns `[start_frame_ordinal, end_frame_ordinal_exclusive)`, where both boundaries are integers and the end is greater than the start.
- A chunk's owned ordinal range must lie wholly within exactly one presentation segment.
- Default time-based chunk boundaries must not split an equal-PTS group.
- Context overlap is a set of referenced frames for worker context only. It is never primary ownership and never increments owned-frame counts.
- A frame has exactly one primary owner or is explicitly quarantined. Duplicate primary ownership is invalid.
- Terminal boundaries are typed: `ORDINAL_BOUNDARY`, `SEGMENT_END`, or `DOMAIN_END`. The domain terminal ordinal is N (one past the last eligible ordinal); do not synthesize `max_pts + 1`.
- PTS start/end values on a chunk are derived summaries from the owned ordinal endpoints and retain their timebase; they do not override ordinal ownership.

### 3.4 Coverage invariant

Let E be the set of eligible frame ordinals, Q the set of quarantined decoded frames, and C_i the primary-owned ordinal set of chunk i. A complete map and plan must establish:

`E = disjoint_union_i(C_i)`

The validator separately checks:
- `sum(|C_i|) = |E|`;
- every eligible ordinal occurs exactly once;
- no quarantined frame receives an ordinal or primary owner;
- every chunk range belongs to one segment;
- no equal-PTS group is split;
- no primary-owner overlap exists;
- context-only references do not affect the ownership union.

If the timestamp map is incomplete, coverage is INCOMPLETE and cannot be reported as complete even when all currently known eligible ordinals are owned. Report decoded, eligible, quarantined, missing-PTS, repeated-PTS-group, discontinuity, and non-monotonic counts separately.

## 4. Typed measurement contract

Every nullable measurement is a tagged union nested at the exact metric field. Detached global reason maps are non-authoritative.

### 4.1 VALUE variant

Required fields:
- `state: VALUE`
- non-null `value` with exact metric-specific scalar or rational type/range;
- `origin`: SOURCE_REPORTED, MEASURED, DERIVED, or ESTIMATED;
- canonical `unit`;
- `evidence_ref` and `method_ref`;
- estimator revision and uncertainty for ESTIMATED values.

A measured zero is `VALUE(0)`. Zero is never a missing sentinel. A VALUE variant cannot contain an unavailable reason.

### 4.2 UNAVAILABLE variant

Required fields:
- `state: UNAVAILABLE`;
- `reason` from the closed vocabulary: NOT_REQUESTED, NOT_ATTEMPTED, NOT_REPORTED_BY_SOURCE, SOURCE_EXPLICIT_UNKNOWN, NOT_APPLICABLE, UNSUPPORTED, REDACTED, MEASUREMENT_FAILED, INVALID_SOURCE_VALUE, INCOMPLETE_COVERAGE, ZERO_DENOMINATOR, INSUFFICIENT_SAMPLES, DEPENDENCY_UNAVAILABLE;
- optional sanitized `detail_ref`.

The UNAVAILABLE variant has no `value`, `origin`, or `unit`. A missing value must not be represented by JSON null without the tagged reason. A reason cannot be detached from the metric it qualifies.

### 4.3 Rational values and derived metrics

- Rational values are atomic numerator/denominator pairs; both are present, denominator is positive, and both are integer-typed. Half-present pairs are invalid.
- Preserve signed PTS and signed interval differences where semantically allowed; non-negative-only metrics (bytes, counts, durations) have explicit metric-specific bounds.
- A derived ratio must bind formula revision and all input metric references. If denominator is zero, use ZERO_DENOMINATOR; if an input is unavailable, use DEPENDENCY_UNAVAILABLE; never substitute zero, NaN, infinity, or a fabricated estimate.
- Partial coverage cannot satisfy a complete-coverage metric. Estimated metrics require uncertainty and estimator revision.
- Unit conversion requires an explicit conversion lineage; incompatible units cannot be aggregated or compared.

## 5. Annotation and label sidecar interface

The ingestion task owns chopping, frame/timestamp lineage, chunk manifests, workers, retries, and storage. The independent gameplay-telemetry task owns semantic labels and event relationships. The interface must therefore be immutable and reference-based:

Each annotation record must carry:
- `annotation_schema_revision`, `annotation_record_id` (NOT_COMPUTED until ID grammar is fixed), `source_revision_id`, `timestamp_map_revision_id`, `chunk_id`, and one or more `evidence_frame_refs`;
- event/engagement identifiers and event type/family;
- nominal start/end timestamps plus uncertainty intervals, exact clock/timebase and mapping revision;
- label state: OBSERVED, INFERRED, AMBIGUOUS, MISSING, UNDEFINED, or ORDER_UNRESOLVED;
- evidence origin, confidence/quality, reviewer/adjudication state, abstention reason, and model/reviewer revision where applicable.

Rules:
- A chunk boundary is not an event boundary. Events may cross chunks; use event-level references to multiple chunk/frame spans without duplicating event identity.
- Chunk overlap is context only. It cannot create duplicate event truth. Reconcile duplicate observations by stable event identity plus evidence lineage, not by overwriting one worker's record.
- OBSERVED requires direct inspectable evidence references. INFERRED must state the derivation/model and uncertainty. AMBIGUOUS, MISSING, UNDEFINED, and ORDER_UNRESOLVED must not be silently promoted to positive labels.
- Metadata/title/creator descriptions and chapter headings are source descriptions, not frame-level gameplay observations.
- Human adjudication is a separate append-only revision. Model agreement is not ground truth.
- Preserve event time and processing/ingestion time separately. Never convert an absent timestamp into zero or borrow timestamps across incompatible clocks.
- The temporal-envelope equations in the catalog math reference remain derived event-analysis semantics. They do not define chunk ownership or license causal/optimal-window claims.

## 6. Canonical ID and serialization dependency

Stage 8 P1-05 canonical ID preimage grammar remains unresolved. Therefore this P0-01 proposal does not choose JSON, CBOR, or another canonical byte encoding and does not permit final deterministic hash IDs to be claimed.

Before emitting hash-derived IDs, a successor must freeze:
1. canonical serialization/profile and version;
2. type-specific domain separation;
3. exact field inclusion and ordering;
4. integer/rational/string normalization rules;
5. duplicate-key and unknown-field handling;
6. parent-revision inclusion rules;
7. cross-language golden byte/hash vectors and malformed-input rejection.

Until then, IDs that depend on the unresolved grammar are explicitly NOT_COMPUTED / UNAVAILABLE. Human-readable provisional IDs may be used only as noncanonical labels and cannot be mistaken for content-addressed identity.

## 7. Semantic validator requirements

The validator is deterministic, side-effect-free, version-pinned, and returns structured errors rather than repairing input.

Required validation phases:
1. **Envelope:** schema ID/version, record type, required keys, unknown-key policy, exact scalar types, integer ranges, duplicate-key rejection.
2. **Lineage:** all parent refs resolve to exact immutable revisions; source/map/plan/decoder/config revisions match; no dangling or cross-source references.
3. **Timestamp map:** signed PTS; positive rational timebase denominator; decoder output indices unique/ordered; eligible ordinals contiguous; quarantined frames have no ordinal; segment boundaries explicit; equal-PTS groups valid.
4. **Chunk ownership:** half-open ordinal ranges valid; each chunk within one segment; equal-PTS group not split; terminal boundary typed; context refs non-owning; no duplicate owner; exact eligible-set union when complete.
5. **Measurement union:** VALUE and UNAVAILABLE are mutually exclusive; exact required fields; zero valid only as VALUE; reason closed; no detached reason; rational pairs complete; derived formula and dependencies resolve.
6. **Annotation sidecar:** immutable frame/chunk lineage; allowed annotation states; observed/inferred provenance distinction; uncertainty intervals valid; event identity preserved across chunks; adjudication append-only; no unknown/ambiguous state silently becomes positive.
7. **Attempt/retry:** attempt IDs/revisions distinct; retries append; failed attempts retained; no output overwrite; job idempotency key resolves to the same declared input/config lineage.
8. **Publication:** result invisible until immutable revision, hashes, commit marker, and platform durability profile pass. P0-04 defines target-specific durability; this proposal does not certify it.
9. **Completeness:** distinguish NOT_RUN, PARTIAL, COMPLETE, FAILED, QUARANTINED, and INCOMPLETE_COVERAGE; a partial map cannot pass complete coverage.

Errors must be stable machine-readable codes with JSON-pointer-like paths, expected type/constraint, observed type/value class (redacted), and source record revision. The validator must not include raw media, secrets, or private identifiers in error text.

## 8. Minimum synthetic conformance matrix (specification only)

| ID | Fixture / adversarial input | Expected result |
|---|---|---|
| P01-01 | 20-frame CFR fixture with matching PyAV/Decord frame count and timestamps | Accept timestamp-map equivalence for this fixture only |
| P01-02 | B-frame decode/presentation order differs from packet order | Preserve presentation output order; DTS remains diagnostic |
| P01-03 | Equal PTS group spans a proposed chunk boundary | Reject split ownership or move boundary to group edge |
| P01-04 | Negative PTS | Accept signed PTS |
| P01-05 | Missing PTS frame | Quarantine; no eligible ordinal or owner |
| P01-06 | PTS decrease | Start a new presentation segment; do not sort |
| P01-07 | Large positive PTS gap without discontinuity signal | Preserve gap within same segment |
| P01-08 | Same PTS appears in different segments | Treat as distinct equal-PTS groups |
| P01-09 | Two chunks own the same ordinal | Reject duplicate primary ownership |
| P01-10 | Eligible ordinal is unowned | Reject complete coverage |
| P01-11 | Chunk crosses segment boundary | Reject |
| P01-12 | Domain terminal boundary represented as max_pts + 1 | Reject |
| P01-13 | Context overlap frame counted as primary-owned | Reject |
| P01-14 | Incomplete map reported as complete | Reject |
| P01-15 | Measured zero with valid evidence/method | Accept VALUE(0) |
| P01-16 | Null metric without metric-local reason | Reject |
| P01-17 | VALUE variant with unavailable reason | Reject |
| P01-18 | UNAVAILABLE variant with a value | Reject |
| P01-19 | Unknown unavailable reason | Reject |
| P01-20 | Rational denominator zero or absent | Reject |
| P01-21 | Derived ratio with zero denominator | Accept only as UNAVAILABLE/ZERO_DENOMINATOR |
| P01-22 | Derived metric references unavailable input | Accept only as UNAVAILABLE/DEPENDENCY_UNAVAILABLE |
| P01-23 | Estimate without uncertainty/estimator revision | Reject |
| P01-24 | Incompatible units aggregated without conversion lineage | Reject |
| P01-25 | Hash ID emitted while canonical preimage grammar is unfrozen | Reject or require NOT_COMPUTED |
| P01-26 | Unknown schema version or duplicate map key | Reject |
| P01-27 | Retry overwrites prior attempt result | Reject |
| P01-28 | Annotation references a different source/map revision | Reject |
| P01-29 | Annotation crosses chunk boundaries but retains one event identity and multiple evidence refs | Accept |
| P01-30 | AMBIGUOUS/MISSING annotation promoted to positive ground truth | Reject |
| P01-31 | Metadata chapter/title treated as observed gameplay frame label | Reject |
| P01-32 | Annotation has no evidence frame refs | Reject OBSERVED state; permit explicit MISSING/UNAVAILABLE record if schema allows |
| P01-33 | Timestamp interval endpoints use incompatible clocks | Mark UNDEFINED; reject numeric delta |
| P01-34 | Event uncertainty interval straddles zero for ordering | ORDER_UNRESOLVED, not forced order |
| P01-35 | Event spans two adjacent chunks with duplicate context overlap | Deduplicate by event identity/evidence lineage; preserve one event |
| P01-36 | Publication lacks validated commit marker | Keep invisible/uncommitted |

These are acceptance requirements to implement later, not executed test results.

## 9. P0-01 completion criteria and remaining dependencies

P0-01 can be marked design-complete only when:
- a normative schema/profile is written with all record types and conditional constraints;
- a deterministic validator contract and stable error-code taxonomy are frozen;
- positive/negative conformance vectors are machine-readable;
- P0-02 and P0-03 semantics are mapped without contradiction;
- canonical IDs are either frozen with cross-language vectors or explicitly unavailable;
- ingestion/annotation ownership boundaries remain separate;
- Stage 8 adversarial findings are traced to explicit schema/validator rules.

Still outside P0-01:
- **P0-04:** platform-specific publication durability and crash recovery; target OS/filesystem must be selected.
- **P1-05:** canonical ID preimage grammar and serialization profile.
- **Implementation:** no validator, manifest writer, chunker, decoder selector, or worker implementation is changed by this report.
- **Empirical validation:** VFR, B-frame, discontinuity, equal-PTS, GPU, 50 GB throughput/storage, and real label accuracy remain untested.
- **Rights/truth:** OW2-BLK-006 remains ACTIVE; no media acquisition or annotation adjudication is authorized.

## 10. Evidence classification and claim disposition

- **DEFINITION / DERIVATION / STATIC_REPOSITORY_REVIEW:** normative requirements derived from the Stage 7–9 artifacts.
- **USER_REPORTED OBSERVATION:** BUILD-006K synthetic transcript values listed in Section 1; no direct local execution by this worker.
- **SIMULATION:** none performed in this turn.
- **EMPIRICAL:** none.
- **External literature claims:** none ingested this turn; no full-text paper was reviewed. The two-claim target is not filled by unsupported assertions. Record two NO_NEW_CLAIM slots with the bounded search scope “no literature search; P0-01 synthesis only.”

**One next bounded action:** Stage 9 Step 5 — adversarially crosswalk every Stage 8 P0/P1 finding to the P0-01 schema/validator requirements, focusing on canonical ID grammar and metric/ownership edge cases; no implementation or media access.
