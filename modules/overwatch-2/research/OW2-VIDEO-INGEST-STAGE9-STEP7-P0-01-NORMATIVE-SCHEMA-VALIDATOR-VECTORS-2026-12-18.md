# OW2 Video Ingestion — Stage 9 Step 7: P0-01 Normative Schema, Validator Contract, and Conformance Vectors

- **Task:** TASK-OW2-VIDEO-INGEST-001
- **Run/counters:** Run 7 / Global Cycle 190 / Overwatch Module Cycle 189; turn-local sequence preserved as Turn 2 for this manual continuation; root counters are not incremented.
- **Stage:** Stage 9 Step 7 of the task-local synthesis sequence.
- **Disposition:** DESIGN / DEFINITION / DERIVATION / STATIC_REPOSITORY_REVIEW. NOT CANONICAL; NOT IMPLEMENTED; NOT TESTED; NO MEDIA BYTES.
- **Preflight:** OW2-PTR-TASK-OW2-VIDEO-INGEST-001; PROCEED_WITH_LIMITS for repository-only schema/validator specification. OW2-BLK-006 remains ACTIVE and continues to hold rights-dependent media, annotation truth, real-data evaluation/training, empirical transfer, production and live use.

## 1. Governing inputs

- Constitution v1.3: blob `30997c74d967e44928452b6bff6d5010cd786617`.
- Atomic Read Map: blob `8280562c112a334d11b6c8851144dc39125581b1`.
- MOD-OW2 governance v1.2: blob `3984cc159aaea8a3ab611ddd9430af71b95c8cf2`.
- Shared Agent Knowledge complete read: opening blob `c8aba16a6d7df6a696fcc8570f11f5d168a7f192`.
- Stage 9 Step 4 P0-01 requirements: blob `37648220babdeae63007ac3e17402d23acfab762`.
- Formal Definitions Register A5: blob `214290720bdaefd62dd84892f29a74ce22887625`.
- Step 6 selected identity design: OW2-CID-CBOR-1 / RFC 8949 §4.2.1. Cross-language golden vectors remain NOT_RUN.

The Stage 4 P01-01..P01-36 matrix and Step 4 validator requirements were used as the requirements baseline. P0-02 primary ordinal ownership and P0-03 typed measurement semantics are preserved. P0-04 publication durability remains separate.

## 2. New machine-readable artifacts

1. `modules/overwatch-2/video-ingestion/OW2_VIDEO_INGEST_MANIFEST_SCHEMA_DRAFT_0.2.0.schema.json`
   - JSON Schema draft 2020-12; current blob `e7c1b61705f60ffdcb3a3aa52e114cdbb46f8fe5`.
   - Defines record unions for SourceReference, TimestampMapRevision, ChunkPlanRevision, ChunkOwnership, Job, Attempt, ValidationResult, PublicationRevision and AnnotationSidecarRevision.
   - Defines metric VALUE/UNAVAILABLE union, rational pairs, provenance envelope and provisional/NOT_COMPUTED ID state.
   - `unevaluatedProperties: false` closes the top-level record after union evaluation.
   - Status: STRUCTURAL SCHEMA DRAFT; not canonical and not validated by a JSON Schema engine.

2. `modules/overwatch-2/video-ingestion/OW2_P0_01_CONFORMANCE_VECTORS_0.2.0.json`
   - Current blob `8e31a4d38de6ea2148ccb36bb2b404239c2123d3`.
   - Exactly 36 machine-readable vector descriptors mapped one-to-one to P01-01..P01-36.
   - Each descriptor records scenario, synthetic mutation kind, seed 0, expected disposition, semantic/error code, evidence class DEFINITION, and execution_status NOT_RUN.
   - These are deterministic fixture specifications, not executable fixtures or observed results.

## 3. Normative semantic-validator contract

The validator is a pure function over immutable input records and a pinned validator revision. It MUST NOT mutate, repair, normalize ambiguities, fetch external resources, access media, or emit derived IDs. It returns a structured ValidationResult and stable ordered diagnostics.

### 3.1 Required phases and order

1. **Envelope and schema:** reject unknown schema/version, record type, missing required fields, undeclared fields, duplicate serialized map keys, wrong scalar types, out-of-range integers and invalid encodings.
2. **Identity and lineage:** resolve each parent to an exact immutable revision; enforce source/map/plan/chunk/job/attempt/result/annotation ancestry; reject cross-source, cross-stream or incompatible revision references. If identity inputs are unknown, ID state must be NOT_COMPUTED.
3. **Timestamp map:** preserve decoder presentation order; validate signed integer PTS and positive rational timebase; validate unique decoder output indices, explicit segments, contiguous eligible ordinals, equal-PTS group membership and quarantine rules.
4. **Ownership:** validate half-open ordinal intervals; strict positive length; one presentation segment per chunk; no equal-PTS split; typed terminal boundary; context-only references are non-owning; each eligible frame has exactly one owner or is excluded by an explicit quarantine; exact union only when map completeness is COMPLETE.
5. **Measurements:** enforce the metric-local tagged union. VALUE requires value/origin/unit/evidence/method; UNAVAILABLE requires closed reason and has no value/origin/unit. Zero is a valid VALUE. Rational pairs require denominator > 0 and reduced form. Derived metrics bind formula revision and dependencies; propagate unavailable dependencies and ZERO_DENOMINATOR without epsilon substitution.
6. **Annotation sidecar:** enforce immutable source/map/frame/chunk lineage, allowed label states, direct evidence for OBSERVED, method and uncertainty for INFERRED, valid clock/timebase intervals, stable event identity across chunks and append-only adjudication. AMBIGUOUS/MISSING/UNDEFINED/ORDER_UNRESOLVED cannot become positive truth by coercion.
7. **Job and attempts:** stable idempotency key for same declared input/config; attempts are distinct append-only records; retries never overwrite prior attempts/results; failed attempts remain visible.
8. **Publication:** output remains invisible until immutable output/manifest digests and commit marker are verified against a selected durability profile. No P0-04 durability conclusion is permitted here.
9. **Completeness and result:** NOT_RUN, PARTIAL, COMPLETE, FAILED, QUARANTINED and INCOMPLETE_COVERAGE remain distinct; partial/incomplete evidence cannot pass a complete-coverage predicate.

Diagnostic ordering is deterministic: phase order, then record input order, then JSON Pointer path bytewise lexicographic order, then stable error code. Diagnostics must contain code, path, expected constraint, observed type/class (not raw sensitive value), and implicated revision ID when available.

### 3.2 Stable error-code vocabulary (draft)

- Envelope/identity: `SCHEMA_UNKNOWN_VERSION`, `RECORD_TYPE_UNKNOWN`, `FIELD_REQUIRED`, `FIELD_UNKNOWN`, `DUPLICATE_MAP_KEY`, `SCALAR_TYPE_INVALID`, `INTEGER_OUT_OF_RANGE`, `ID_PROFILE_NOT_CONFORMANCE_CERTIFIED`, `ID_REQUIRED_FIELD_UNKNOWN`.
- Lineage/time: `LINEAGE_PARENT_MISSING`, `LINEAGE_CROSS_SOURCE`, `LINEAGE_REVISION_MISMATCH`, `TIMEBASE_INVALID`, `PTS_MISSING_NOT_QUARANTINED`, `PRESENTATION_ORDER_INVALID`, `SEGMENT_BOUNDARY_MISSING`, `ELIGIBLE_ORDINAL_NOT_CONTIGUOUS`, `EQUAL_PTS_GROUP_SPLIT`.
- Ownership: `OWNERSHIP_RANGE_INVALID`, `OWNERSHIP_DUPLICATE_PRIMARY_OWNER`, `OWNERSHIP_COVERAGE_GAP`, `CHUNK_CROSSES_SEGMENT`, `TERMINAL_BOUNDARY_INVALID`, `CONTEXT_COUNTS_AS_OWNER`, `INCOMPLETE_MAP_CANNOT_PASS_COMPLETE`.
- Measurement: `METRIC_TAG_INVALID`, `METRIC_VALUE_HAS_UNAVAILABLE_REASON`, `METRIC_UNAVAILABLE_HAS_VALUE`, `METRIC_REASON_UNKNOWN`, `METRIC_RATIONAL_INVALID`, `METRIC_ZERO_DENOMINATOR`, `METRIC_DEPENDENCY_UNAVAILABLE`, `METRIC_ESTIMATE_UNCERTAINTY_MISSING`, `METRIC_UNIT_LINEAGE_MISSING`.
- Annotation/job/publication: `ANNOTATION_LINEAGE_MISMATCH`, `ANNOTATION_OBSERVED_EVIDENCE_REQUIRED`, `ANNOTATION_STATE_PROMOTION_FORBIDDEN`, `ANNOTATION_CLOCK_INCOMPATIBLE`, `ATTEMPT_OVERWRITE`, `JOB_IDEMPOTENCY_CONFLICT`, `PUBLICATION_COMMIT_MARKER_UNVERIFIED`, `PUBLICATION_DURABILITY_PROFILE_MISSING`.

Codes are a proposed closed vocabulary for implementation review. They are not yet a released API or compatibility promise.

## 4. P0-02 / P0-03 and identity preservation

- Ownership remains eligible frame ordinals in half-open intervals `[start_frame_ordinal, end_frame_ordinal_exclusive)`.
- Context overlap is non-owning.
- Equal-PTS groups remain indivisible within a presentation segment.
- Negative PTS is permitted; missing PTS is quarantined; PTS decreases require a segment boundary; positive gaps alone do not.
- Metric missingness is a tagged UNAVAILABLE value with a closed reason, never a bare null or numeric zero.
- Hash IDs remain NOT_COMPUTED unless OW2-CID-CBOR-1 is reproduced cross-language and malformed/duplicate-key inputs are rejected. This draft schema does not certify ID conformance.

## 5. Conformance-vector mapping

The 36 descriptors cover: CFR agreement; B-frame ordering; equal-PTS split; negative/missing/decreasing/gapped PTS; segment-scoped ties; duplicate/gapped/cross-segment ownership; terminal-boundary and context ownership; incomplete coverage; metric zero/null/tag/reason/rational/dependency/estimate/unit cases; premature hash IDs; unknown schema/duplicate keys; retry overwrite; annotation lineage, event continuity, invalid promotion, metadata-vs-frame evidence, missing evidence, incompatible clocks and unresolved ordering; cross-chunk event identity; and publication commit-marker absence.

Expected dispositions are specifications only. No vector was executed. Some scenarios intentionally return ACCEPT_AS_UNDEFINED, ACCEPT_AS_ORDER_UNRESOLVED, or DEFER_PUBLICATION rather than coercing the state to success/failure.

## 6. Adversarial review and limitations

- JSON Schema structural validation cannot prove cross-record uniqueness, set-union coverage, equal-PTS group integrity, parent existence, retry immutability or publication atomicity. These remain semantic-validator responsibilities.
- JSON Schema `format` assertion behavior varies by implementation; the semantic validator MUST explicitly parse and validate date-time/URI formats rather than rely on annotation-only format handling.
- This draft's frame-level conditional requirements (PTS present iff pts_state=PRESENT; no ordinal when QUARANTINED; ordinal required when ELIGIBLE) require semantic checks and may be further expressed with schema conditionals in a successor.
- Rational reduction by gcd, source-specific canonical identity, stream consistency, segment monotonicity, exact owner union, and metric-specific numeric bounds are semantic checks.
- The vector file describes deterministic mutation cases but does not yet contain complete fixture payloads or executable generators. It is a machine-readable test plan, not a runnable test suite.
- The schema and vector files were parsed/serialized as JSON by the repository tooling path; no JSON Schema validator, unit test, compile, CI or benchmark was run.
- No source media, private files, account, live game, bridge or device was accessed. No acquisition authority or rights status changed.

## 7. Claims, process and architecture

- New scientific claims: **NO_NEW_CLAIM** (two claim slots unfilled). Search scope: current repository's Step 4 requirements, Stage 9 roadmap/handoff, formal definitions A5, P0-02/P0-03 semantics and blocker/pointer registers; no external literature search or experiment performed.
- Existing OW2-KNOW-047/048 and ADAPT-OW2-041/042 remain unchanged and unpromoted.
- Shared Agent Knowledge: NO_NEW_MEMORY_CHANGE; this is a task-specific schema draft, not a new cross-loop governance rule.
- Process improvement: NO_NEW_PROCESS_ADAPTATION; no measured reusable process gain.
- Architecture: no new runtime hop, worker, queue, service, decoder, storage layer or media copy. Schema validation cost, manifest bytes at scale, diagnostic volume and runtime overhead are NOT_MEASURED.

## 8. Acceptance status and next handoff

P0-01 design is advanced but **NOT CERTIFIED COMPLETE**. Remaining design gaps include complete fixture payloads/generators, explicit schema conditionals, full per-record strict-field closure and a reviewed stable error-code registry. Implementation acceptance additionally requires pinned JSON Schema engine plus semantic validator, exact positive/negative tests, cross-language CBOR vectors and malformed-input tests. P0-04 remains a separate platform durability task. OW2-BLK-006 remains ACTIVE.

**Next bounded action:** adversarially inspect this 0.2.0 schema and vector set against the 36 Stage 4 cases, enumerate missing conditionals/required fields and correct only the draft specification; do not implement or execute tests.
