# OW2 Video Ingestion — Stage 9 Step 7: P0-01 Normative Record Schema, Validator Contract, and Conformance Vectors

**Task:** TASK-OW2-VIDEO-INGEST-001  
**Pointer:** OW2-PTR-TASK-OW2-VIDEO-INGEST-001  
**Stage:** 9 of 9 — Step 7  
**Disposition:** NORMATIVE CANDIDATE v0.2 / DESIGN ONLY / NOT IMPLEMENTED / NOT TESTED / NOT CANONICAL  
**Scope:** P0-01 only. P0-04 platform durability remains separate and open.

## 1. Authority, inputs, and preserved decisions

This candidate derives from and preserves the following branch artifacts:

- Stage 7 logical measurement schema v0.1: `eef7bbdb03de4b8833a7069f6f1e181ff5acbd7c`.
- Stage 8 adversarial review: `557b52d0759317879e47b150142b5963efe0191e`.
- Stage 9 Step 2 P0-02 ordinal ownership: `887221a887fed83517669f101a72dfba9d1dc409`.
- Stage 9 Step 3 P0-03 typed nullable measurements: `1083ca0d82c73aec6dd11c8269a4bcd038c239a3`.
- Stage 9 Step 4 P0-01 requirements: `37648220babdeae63007ac3e17402d23acfab762`.
- Stage 9 Step 5 adversarial crosswalk: `39015bac02b3fe4d8b72fe1d8ebf6179dce0c14f`.
- Stage 9 Step 6 identity/serialization decision: `9d0e6d72fbe501c6590beec87574df5a3f2cab84`.
- Formal Definitions Register v0.1, including amendment A5: `214290720bdaefd62dd84892f29a74ce22887625`.

Stage 7 v0.1 and all preceding reports remain immutable. This candidate does not select a decoder, chunk duration, worker count, physical segmentation method, target filesystem, quota implementation, or publication durability protocol. It does not authorize media acquisition.

## 2. Normative profile and record envelope

The machine-readable schema is `OW2-VIDEO-INGEST-SCHEMA-v0.2.json`. The conformance-vector packet is `OW2-VIDEO-INGEST-P01-CONFORMANCE-VECTORS-v0.2.json`.

- Schema identifier: `org.lovense.ow2.video-ingest`.
- Schema version: integer `2`.
- JSON Schema dialect: Draft 2020-12 for structural validation.
- Canonical identity profile: `OW2-CID-CBOR-1`, using the restricted RFC 8949 §4.2.1 profile selected in Stage 9 Step 6. This is a design selection, not cross-language conformance.
- JSON is the inspection/interchange representation. It is not the canonical identity byte representation.
- Unknown fields are rejected in canonical records. No permissive unknown-field acceptance. A future extension requires a successor schema version and an explicitly declared extension namespace.
- Integers are exact. Floating-point values are prohibited in identity-bearing and measurement-value fields. Rational values are represented as two integers `[numerator, denominator]`, denominator positive and fraction reduced.
- All records are immutable revisions. Corrections create a new revision with explicit parent references; they do not mutate or overwrite an earlier revision.

Every record has this envelope:

| Field | Requirement |
|---|---|
| `schema_id` | Required exact constant `org.lovense.ow2.video-ingest`. |
| `schema_version` | Required positive integer; this candidate is version 2. |
| `record_type` | Required closed enum: `SourceReference`, `MediaObjectRevision`, `TimestampMapRevision`, `ChunkPlanRevision`, `ChunkOwnership`, `Job`, `Attempt`, `WorkerObservation`, `ValidationResult`, `PublicationRevision`, `AnnotationSidecarRevision`. |
| `record_revision_id` | Required typed identity state: `COMPUTED` with full `sha256:<64 lowercase hex>`, or `NOT_COMPUTED` with a closed reason. It is NOT_COMPUTED until OW2-CID-CBOR-1 cross-language golden vectors and malformed-input tests pass. |
| `parent_revision_refs` | Required array; empty only for root SourceReference records. Each reference identifies relation, record type, and exact parent identity state. |
| `created_at_utc` | Required RFC 3339 UTC timestamp; processing time, never source/event time. |
| `provenance` | Required task/run/worker/toolchain/config evidence envelope. Missing optional telemetry is typed unavailable, not zero. |
| `payload` | Required object whose shape is selected by `record_type`. |

### 2.1 Identity-state union

- `COMPUTED`: exactly `{state:"COMPUTED", value:"sha256:<64 lowercase hex>"}`.
- `NOT_COMPUTED`: exactly `{state:"NOT_COMPUTED", reason_code:<closed reason>}`.
- Closed not-computed reasons: `IDENTITY_INPUT_UNKNOWN`, `IDENTITY_INPUT_AMBIGUOUS`, `PROFILE_NOT_CONFORMANT`, `PARENT_ID_UNAVAILABLE`, `UNSUPPORTED_SOURCE_ADAPTER`.
- No null, empty string, zero, placeholder digest, truncated digest, or guessed identity may stand in for an unavailable identity.
- During this design stage, all proposed record IDs and identity-dependent references remain NOT_COMPUTED. A validator must not certify a fully linked operational/publication result while a required identity is NOT_COMPUTED.

### 2.2 Type-specific identity projection

The Stage 9 Step 6 profile remains the sole identity decision. Each type uses a closed identity projection and domain-separated envelope; mutable descriptive and operational fields are excluded.

| Entity | Identity-bearing projection |
|---|---|
| SourceReference | Platform namespace, artifact type, canonicalization profile, canonical source identity. |
| MediaObjectRevision | SourceReference identity plus SHA-256 of exact authorized media bytes. |
| TimestampMapRevision | Exact source/content parent, stream selector, decoder/toolchain fingerprint, presentation-order policy, rational timebase, ordered frame-table digest, eligibility/quarantine policy revision. |
| ChunkPlanRevision | Timestamp-map parent, algorithm/version, exact planning parameters, ownership/equal-PTS policy, ordered planned-range digest. |
| ChunkOwnership | Chunk-plan parent, presentation segment, inclusive start ordinal, exclusive end ordinal. |
| Job | ChunkOwnership parent, operation, processor build, config digest, expected output schema. |
| Attempt | Job parent, execution identity, monotonically increasing attempt ordinal. Each retry is a distinct revision. |
| WorkerObservation | Attempt parent, observation sequence, metric-set identity and measurement method revision. |
| ValidationResult | Exact input revision set, validator build/revision, conformance case-set revision and outcome digest. |
| PublicationRevision | Result parent, immutable output digests, manifest digest and commit-marker digest. |
| AnnotationSidecarRevision | Source/map parents, annotation schema, adjudication revision and ordered evidence-reference digest. |

## 3. Record-type payload contracts

The JSON Schema contains the structural field definitions. The following cross-field rules are normative semantic requirements.

### 3.1 SourceReference

Required: `source_kind`, `source_namespace`, `artifact_type`, `canonicalization_profile`, `canonical_source_identity`, `metadata_revision`, `authority`.

- `source_kind`: `URL_REFERENCE` or `LOCAL_FIXTURE`.
- A URL reference can be registered and metadata inspected only within the permitted metadata boundary. URL discovery does not authorize media bytes.
- Authority is an explicit typed record: status, owner/authority basis, purpose, allowed operations, expiry/review state and evidence reference. `UNKNOWN`, `NOT_EVALUATED`, `EXPIRED`, or missing scope cannot pass media-byte admission.
- Never put signed query tokens, credentials, personal identifiers, or unrestricted local paths in public manifests/logs.
- Source-reference identity excludes title, description, uploader display name, view count, retrieval time and local path.

### 3.2 MediaObjectRevision

Required: `source_reference_ref`, `content_sha256`, `byte_length`, `immutable_object_ref`, `acquisition_record_ref`.

- This record exists only after separately authorized acquisition of exact bytes.
- SHA-256 is 64 lowercase hex; byte length is a nonnegative integer.
- Content identity proves byte equality only. It does not prove authenticity, rights, ownership, permission, or legal validity.
- A duplicate content digest may reuse stored bytes while preserving distinct SourceReference records and their authority lineage.

### 3.3 TimestampMapRevision

Required: `source_reference_ref`, optional `media_object_ref` where bytes exist, `stream_index`, `decoder_fingerprint`, `presentation_order_policy`, `timebase`, `frame_table`, `segments`, `map_status`, `counts`.

- PTS is a signed integer paired with a positive rational timebase. DTS, packet index, decode submission order, and decoder output order are distinct fields.
- Each decoder output receives a monotonically increasing `decoder_output_index` in the pinned decoder's presentation output order.
- Eligible frames receive contiguous zero-based `frame_ordinal` values within the timestamp-map revision. Quarantined frames have no ordinal and carry a closed reason.
- Frame identity is map-revision scoped: (timestamp-map revision, stream index, decoder output index). Do not emit frame hash IDs before the identity profile passes conformance.
- A new presentation segment begins at stream start, an explicit source/decoder discontinuity, or a PTS decrease relative to the previous eligible output frame. Never sort frames to conceal a PTS decrease.
- Missing PTS remains represented as a typed missing state and quarantined. Negative PTS is valid. A large positive PTS gap alone does not start a new segment.
- Consecutive eligible frames with equal PTS in one segment form an indivisible equal-PTS group. Equal PTS in different segments are distinct groups. Decoder output index is the stable tie order under the pinned decoder revision.
- For a complete map: decoded count = eligible count + quarantined count; every decoder output is classified exactly once. Otherwise map status cannot be COMPLETE.

### 3.4 ChunkPlanRevision and ChunkOwnership

Required plan fields: timestamp-map parent, algorithm/version, target sizing, boundary policy, equal-PTS policy, context policy, and ordered chunk ownership references.

Required ownership fields: timestamp-map parent, chunk-plan parent, segment ordinal, `start_frame_ordinal`, `end_frame_ordinal_exclusive`, terminal-boundary kind, and context-only references.

- Primary ownership is a half-open ordinal range `[start_frame_ordinal,end_frame_ordinal_exclusive)`.
- Both ordinals are nonnegative integers and end > start.
- Each ownership range lies wholly inside exactly one presentation segment.
- Default time-based planning cannot split an equal-PTS group.
- Terminal boundary is a closed enum: `ORDINAL_BOUNDARY`, `SEGMENT_END`, `DOMAIN_END`. For DOMAIN_END the exclusive ordinal is exactly the eligible-frame count N; never synthesize max_pts + 1.
- PTS bounds are derived summaries only. They never override ordinal ownership.
- Context overlap is a separate non-owning reference set; it does not change the ownership union, owned-frame counts, or event truth.
- For each complete segment domain E: `E = disjoint_union(C_i)`. Every eligible ordinal has exactly one primary owner. Missing, duplicated, cross-segment, quarantined-owned, and split-equal-PTS assignments invalidate the plan.
- If the map is incomplete, plan coverage is INCOMPLETE_COVERAGE even when all currently known eligible ordinals are owned.

### 3.5 Job, Attempt, and WorkerObservation

- Job identity is stable across retries and binds one ownership revision, operation, processor build, config digest and expected output schema.
- Attempt identity is distinct per execution; `attempt_ordinal` is positive and monotonically increasing per job. A retry references its prior attempt; it never overwrites it.
- Attempt status is a closed enum: `QUEUED`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCELLED`, `DEFERRED`.
- WorkerObservation binds to one attempt and has an immutable observation sequence. Source/event time is separate from ingest, worker and commit timestamps.
- All resource/timing measurements use the typed metric union below. Raw samples are retained by immutable reference when summary quantiles are reported.

### 3.6 ValidationResult

Required: validator revision, exact input revision references, conformance-vector packet revision, per-check outcomes, overall disposition and structured errors.

- Overall disposition: `PASS`, `FAIL`, `DEFERRED`, `NOT_RUN`.
- A PASS is scoped to the exact validator revision, exact inputs and declared checks. It is not media-rights approval or empirical game validation.
- A deferred check cannot be counted as pass. Raw case outcomes must be preserved; no aggregate-only report.

### 3.7 PublicationRevision

Required: result parent, immutable staged revision, manifest digest, output digests, commit-marker state and durability-profile reference/state.

- Publication state: `STAGED`, `VALIDATED_UNCOMMITTED`, `COMMITTED`, `ABORTED`.
- P0-04 remains OPEN. Until a target OS/filesystem durability profile is selected and verified, `COMMITTED` is forbidden; records may remain staged or validated-uncommitted.
- Readers must not expose a result before immutable output/manifest digests and the platform-specific commit protocol pass.
- This schema does not claim that rename, file flush, directory flush, or marker ordering is crash-durable on any platform.

### 3.8 AnnotationSidecarRevision

This is a downstream interface only; ingestion does not own semantic labels.

Required: source/map references, annotation schema revision, ordered event records and adjudication revision.

Each event record requires event identity state, event family/type, one or more evidence spans, nominal time and uncertainty representation, clock/timebase identity, label state, evidence origin, confidence state and review/adjudication state.

- Label state is a closed enum: `OBSERVED`, `INFERRED`, `AMBIGUOUS`, `MISSING`, `UNDEFINED`, `ORDER_UNRESOLVED`.
- OBSERVED requires inspectable evidence-frame references. INFERRED requires method/model/reviewer provenance and uncertainty. Other states cannot silently become positive ground truth.
- One semantic event may span multiple chunks while retaining one event identity and multiple evidence references. Chunk boundaries do not define event boundaries.
- Creator descriptions, video titles and chapter metadata are not observed frame-level gameplay labels.
- Human adjudication is a separate append-only revision. Model agreement is not ground truth.

## 4. Typed metric union (P0-03)

Every metric field is itself one of two variants. A detached availability map is non-authoritative.

**VALUE**
- Required: `state="VALUE"`, exact typed `value`, `origin`, `unit`, `evidence_ref`, `method_ref`.
- Origin enum: `SOURCE_REPORTED`, `MEASURED`, `DERIVED`, `ESTIMATED`.
- A measured zero is represented as VALUE(0). Zero is not a missing sentinel.
- ESTIMATED additionally requires `estimator_revision` and an uncertainty object.
- VALUE cannot contain an unavailable reason.

**UNAVAILABLE**
- Required: `state="UNAVAILABLE"` and `reason` from: `NOT_REQUESTED`, `NOT_ATTEMPTED`, `NOT_REPORTED_BY_SOURCE`, `SOURCE_EXPLICIT_UNKNOWN`, `NOT_APPLICABLE`, `UNSUPPORTED`, `REDACTED`, `MEASUREMENT_FAILED`, `INVALID_SOURCE_VALUE`, `INCOMPLETE_COVERAGE`, `ZERO_DENOMINATOR`, `INSUFFICIENT_SAMPLES`, `DEPENDENCY_UNAVAILABLE`.
- Optional: sanitized `detail_ref`.
- UNAVAILABLE cannot contain value, origin or unit.

Rational metric values are exact `[numerator, denominator]` integer pairs with denominator > 0 and reduced gcd. Signedness and nonnegative bounds are metric-specific. Derived ratios bind formula revision and all input metric references. A zero denominator yields UNAVAILABLE/ZERO_DENOMINATOR; unavailable inputs yield UNAVAILABLE/DEPENDENCY_UNAVAILABLE. Incompatible units require explicit conversion lineage. No NaN, infinity, implicit unit conversion or fabricated estimate is permitted.

## 5. Deterministic semantic-validator contract

The validator is version-pinned, deterministic, side-effect-free, and fail-closed. It returns structured errors; it never repairs, normalizes, sorts, drops, fills, or rewrites input.

Validation order is fixed:

1. **Envelope:** schema ID/version, record type, required keys, exact scalar types, integer bounds, unknown-field rejection and duplicate-key rejection.
2. **Identity:** validate identity-state union; enforce OW2-CID-CBOR-1 profile gate; reject premature computed IDs until cross-language golden vectors and malformed-input tests pass.
3. **Lineage:** resolve every parent to an exact immutable revision; reject dangling, ambiguous, cross-source, wrong-stream, or incompatible map/plan/decoder/config references.
4. **Source authority:** for any operation involving media bytes, require an explicit authority record covering the exact source, purpose, operation, validity interval and retention policy. Metadata-only reference registration is not media acquisition.
5. **Timestamp map:** validate signed PTS, positive rational timebase, unique ordered decoder indices, contiguous eligible ordinals, quarantine-without-ordinal, explicit segments, equal-PTS groups and count reconciliation.
6. **Chunk ownership:** validate half-open ranges, segment containment, equal-PTS integrity, typed terminal boundaries, non-owning context references, unique primary owner and exact eligible-set union when complete.
7. **Metric union:** validate VALUE/UNAVAILABLE exclusivity, metric-specific type/unit/range, required evidence/method refs, closed reason, estimated uncertainty, rational pairs and derived dependencies.
8. **Annotation sidecar:** validate source/map/frame/chunk lineage, allowed label states, evidence requirements, clock compatibility, uncertainty intervals, cross-chunk event identity and append-only adjudication.
9. **Attempt/retry:** validate unique attempt revisions, monotonic attempt ordinal, retry lineage, immutable outputs and stable job idempotency.
10. **Publication/completeness:** require output/manifest digests and commit marker; forbid COMMITTED while P0-04 durability is unverified; distinguish NOT_RUN, PARTIAL, COMPLETE, FAILED, QUARANTINED and INCOMPLETE_COVERAGE.

### 5.1 Stable error taxonomy

| Code | Meaning |
|---|---|
| `E_SCHEMA_VERSION` | Unknown schema ID/version. |
| `E_UNKNOWN_FIELD` | Field not declared by this schema version. |
| `E_REQUIRED_FIELD` | Required field absent. |
| `E_TYPE` | Exact type mismatch or prohibited float/null. |
| `E_RANGE` | Integer, count, byte, ordinal or timestamp outside declared range. |
| `E_DUPLICATE_KEY` | Duplicate map/object key before object construction. |
| `E_IDENTITY_STATE` | Malformed identity union or premature computed ID. |
| `E_PARENT_LINEAGE` | Parent missing, ambiguous, incompatible or cross-source. |
| `E_AUTHORITY_SCOPE` | Authority absent, invalid, expired or does not cover operation. |
| `E_FRAME_ORDER` | Decoder output ordering or index uniqueness invalid. |
| `E_ORDINAL_CONTIGUITY` | Eligible frame ordinals not contiguous. |
| `E_QUARANTINE_OWNER` | Quarantined frame has eligible ordinal or primary owner. |
| `E_SEGMENT_CROSSING` | Ownership range crosses presentation segments. |
| `E_EQUAL_PTS_SPLIT` | Chunk boundary splits an indivisible equal-PTS group. |
| `E_TERMINAL_BOUNDARY` | Invalid terminal kind or synthetic max-PTS sentinel. |
| `E_DUPLICATE_OWNER` | Frame has more than one primary owner. |
| `E_OWNERSHIP_GAP` | Eligible ordinal lacks a primary owner. |
| `E_CONTEXT_AS_OWNER` | Context-only frame counted as primary ownership. |
| `E_INCOMPLETE_AS_COMPLETE` | Incomplete map/coverage reported complete. |
| `E_METRIC_VARIANT` | VALUE/UNAVAILABLE shape or exclusivity invalid. |
| `E_METRIC_REASON` | Missing/unknown/detached unavailable reason. |
| `E_METRIC_EVIDENCE` | VALUE lacks evidence or method provenance. |
| `E_RATIONAL` | Missing, zero/negative denominator or unreduced rational. |
| `E_ZERO_DENOMINATOR` | Ratio claims numeric value despite zero denominator. |
| `E_DEPENDENCY_UNAVAILABLE` | Derived metric ignores unavailable input. |
| `E_ESTIMATE_UNCERTAINTY` | Estimate lacks estimator revision or uncertainty. |
| `E_UNIT_MISMATCH` | Incompatible units aggregated without conversion lineage. |
| `E_RETRY_OVERWRITE` | Retry mutates or replaces prior attempt evidence. |
| `E_ANNOTATION_LINEAGE` | Annotation points to incompatible source/map/frame/chunk revision. |
| `E_LABEL_PROMOTION` | Ambiguous/missing/undefined state promoted to positive truth. |
| `E_METADATA_AS_LABEL` | Creator/title/chapter metadata treated as observed gameplay evidence. |
| `E_ANNOTATION_EVIDENCE` | OBSERVED label lacks inspectable frame evidence. |
| `E_CLOCK_INCOMPATIBLE` | Timestamp arithmetic crosses incompatible clocks/timebases. |
| `E_ORDER_UNRESOLVED` | Ordering forced when uncertainty intervals overlap. |
| `E_EVENT_IDENTITY` | Cross-chunk event duplicated or identity lost. |
| `E_PUBLICATION_UNCOMMITTED` | Result exposed without a valid commit marker/durability gate. |

Each error object contains `code`, JSON-Pointer-like `path`, `record_type`, `record_revision_id`, `expected_constraint`, and sanitized `observed_class`. Do not place raw media, secrets, signed URLs or private identifiers in errors.

## 6. Machine-readable conformance vectors

The 36 vectors in `OW2-VIDEO-INGEST-P01-CONFORMANCE-VECTORS-v0.2.json` preserve the Stage 9 Step 4 P01-01..P01-36 identifiers and expected dispositions. They are specifications, not executed tests.

- Positive/conditional acceptance cases are explicitly marked; all adversarial cases carry stable expected error codes.
- Each vector binds a fixture family, a minimal mutation, the expected disposition, and the invariant being tested.
- Vectors must be implemented test-first against immutable synthetic fixtures. Expected values must be independently derived, not copied from the validator output.
- A future conformance runner must preserve raw per-vector outcomes and exact schema/validator/vector revisions. No aggregate-only pass claim.

## 7. Stage 8 P0/P1 crosswalk

| Finding | Normative resolution | Remaining status |
|---|---|---|
| S8-P0-01 schema not validator-enforceable | Versioned JSON Schema v0.2 + semantic phases + vectors | Design only; implementation/conformance open. |
| S8-P0-02 ordinal/tie/terminal ambiguity | Map-scoped decoder indices, eligible ordinals, segments, indivisible equal-PTS groups, explicit terminal kind | Design only; synthetic tests open. |
| S8-P0-03 null/reason ambiguity | Metric-local VALUE/UNAVAILABLE union and closed reasons | Design only; synthetic tests open. |
| S8-P0-04 publication durability | Publication states retain uncommitted state until target profile verified | P0-04 remains OPEN; no platform selected. |
| S8-P1-01 source identity vs content identity | Separate SourceReference and MediaObjectRevision | Design only. |
| S8-P1-02 post-hash/source mutation | Immutable source/content revision and hash lineage | Hashing media bytes remains rights-gated. |
| S8-P1-03 seek/B-frame semantics | Decoder output presentation order distinct from packet/DTS; seek anchor is diagnostic | Decoder conformance NOT_RUN. |
| S8-P1-04 metric timing/quantile definitions | Typed raw samples; nearest-rank quantiles require n and raw samples | Benchmark NOT_RUN. |
| S8-P1-05 canonical identity grammar | OW2-CID-CBOR-1 profile selected; computed IDs gated on cross-language conformance | Profile conformance NOT_RUN; IDs NOT_COMPUTED. |
| S8-P1-06 retry state machine | Immutable Attempt revisions and retry lineage | Implementation/tests open. |
| S8-P1-07 allocated-storage accounting | Managed allocated bytes distinguished from free-space observations | Platform telemetry NOT_RUN. |
| S8-P1-08 complete manifest schema | Separate typed record schemas in JSON Schema v0.2 | Design only. |
| S8-P1-09 metadata privacy | Sanitized source/authority/error references; secrets and signed URL tokens excluded | Privacy implementation review open. |

## 8. Explicit non-goals and evidence boundary

- No executable validator, encoder, chunker, decoder selector, job queue, worker, storage allocator, publication protocol or canonical pipeline change.
- No tests, compile, CI, benchmark, platform probe, media download, local media read, playback, annotation adjudication, training, Colab, live game/provider/account/network, bridge, device or actuation.
- Rights remain UNKNOWN/DEFERRED; OW2-BLK-006 remains ACTIVE.
- 50 GB remains a planning ceiling, not a measured available capacity or configured quota.
- The BUILD-006K transcript remains USER_REPORTED synthetic CFR smoke-test evidence only. It does not establish VFR, ordinal ownership, chunk correctness, throughput or Overwatch event-label accuracy.
- P0-01 design completeness is not implementation readiness, test conformance, empirical validity or permission to process media.

## 9. Acceptance and next action

This Step 7 specification slice is complete only as a documentary candidate if all three artifacts are fetched back exactly and all 36 vector IDs are present exactly once. No implementation acceptance item is closed. P0-01 implementation remains open until two independent validators conform to the same vectors and cross-language identity vectors pass.

**One next bounded action:** review the candidate schema and vector set adversarially against the Stage 8/Step 4 findings, then write the first synthetic validator tests only after the schema/vector review is accepted; keep P0-04 and media rights gates separate.


## Addendum — frame-row structural binding

The JSON Schema's `$defs.frameRow` is the row contract for the immutable frame-table artifact. Each row carries `decoder_output_index`, typed `pts` and `dts`, `keyframe`, `presentation_segment_ordinal`, and `eligibility`; `frame_ordinal`, `equal_pts_group_ordinal`, and `quarantine_reason` are conditional fields. Semantic validation enforces: ELIGIBLE requires exactly one nonnegative contiguous `frame_ordinal` and no quarantine reason; QUARANTINED requires a closed `quarantine_reason` and no eligible ordinal. Rows are stored in ascending decoder-output index order. The table manifest binds row-schema ID, encoding, artifact reference, SHA-256 and row count.

The outer record schema rejects undeclared envelope fields through Draft 2020-12 `unevaluatedProperties: false` on each record branch. Each payload also rejects undeclared fields. Duplicate-key detection must occur at the parser boundary before ordinary object construction can erase duplicate-key evidence.
