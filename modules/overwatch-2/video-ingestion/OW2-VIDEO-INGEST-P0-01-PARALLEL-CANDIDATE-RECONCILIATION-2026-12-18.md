# OW2 Video Ingestion — Parallel P0-01 Candidate Reconciliation

**Date:** 2026-12-18  
**Scope:** Static adversarial comparison of the branch's two independently drafted P0-01 schema/vector candidates.  
**Disposition:** REVIEW COMPLETE WITH OPEN DESIGN GAPS / NO CANONICAL SELECTION / NO IMPLEMENTATION.

## 1. Inputs

### Candidate A — registered Stage 9 Step 7 draft

- Report: `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP7-P0-01-NORMATIVE-SCHEMA-VALIDATOR-VECTORS-2026-12-18.md`; blob `83658025f952526a245f1b59b95e0c6c02169417`.
- Schema: `modules/overwatch-2/video-ingestion/OW2_VIDEO_INGEST_MANIFEST_SCHEMA_DRAFT_0.2.0.schema.json`; blob `e7c1b61705f60ffdcb3a3aa52e114cdbb46f8fe5`.
- Vectors: `modules/overwatch-2/video-ingestion/OW2_P0_01_CONFORMANCE_VECTORS_0.2.0.json`; blob `8e31a4d38de6ea2148ccb36bb2b404239c2123d3`.
- Formal Definitions A6: blob `308a14e17eb5c3745d14a8e1c6e4137c335a4b2b`.

### Candidate B — supplemental parallel draft created in this session

- Report: `modules/overwatch-2/video-ingestion/OW2-VIDEO-INGEST-STAGE9-STEP7-P0-01-NORMATIVE-SCHEMA-VALIDATOR-2026-12-18.md`; current blob `51b32e7d4d046c399b674990a5dafcd4ee017b6f`.
- Schema: `modules/overwatch-2/video-ingestion/OW2-VIDEO-INGEST-SCHEMA-v0.2.json`; current blob `bda214f60636f81d4b7c193ab1007d55677ace4a`.
- Vectors: `modules/overwatch-2/video-ingestion/OW2-VIDEO-INGEST-P01-CONFORMANCE-VECTORS-v0.2.json`; blob `ef80f5755bb782d716e8b20739570acdcbebbf64`.

Both candidates are DRAFT / NOT_CANONICAL / NOT_TESTED. Candidate B was created independently after Candidate A's work had already been committed on the same branch. Both are preserved; no file was deleted or overwritten, and no canonical choice is made here.

## 2. Vector-set integrity

- Candidate A: 36 descriptors; IDs P01-01 through P01-36 are each present exactly once; all execution states are NOT_RUN.
- Candidate B: 36 descriptors; IDs P01-01 through P01-36 are each present exactly once; all execution states are NOT_RUN.
- Both are machine-readable test plans, not executable fixtures or generators.
- No JSON Schema engine, semantic validator, unit test, compile, CI, benchmark, media read, or playback was run.

## 3. Candidate A — adversarial findings

### A-01 — Required parent lineage is not structurally required

`recordBase` requires schema ID/version, record type, record revision ID and provenance, but `parent_revision_ids` is optional. The Step 4 contract says every record carries parent revision references. Root SourceReference records may use an empty array; child record types should require the appropriate parent reference(s). The schema also lacks an explicit record creation timestamp distinct from provenance observation time.

**Required successor change:** require `parent_revision_ids` in the envelope; add `created_at_utc`; add type-specific parent cardinality/role constraints. Keep parent resolution in the semantic validator.

### A-02 — Revision references are opaque strings

The `revisionRef` definition is a non-empty string. It does not encode the referenced record type or distinguish a computed hash ID from a provisional/uncomputed reference. This weakens structural lineage checks and makes ambiguous references easier to express.

**Required successor change:** use a typed reference object with relation, record type, and identity state; require exact immutable revision resolution in the semantic validator. If a provisional local locator is allowed during draft authoring, label it explicitly as noncanonical and prevent it from passing operational lineage validation.

### A-03 — Two lifecycle record types from Step 4 are absent

The Step 4 normative boundary explicitly separates `MediaObjectRevision` and `WorkerObservation` from `SourceReference` and `Attempt`. Candidate A defines nine record types but omits both.

**Required successor change:** add MediaObjectRevision (exact authorized byte digest, byte length, immutable object/acquisition reference) and WorkerObservation (attempt parent, worker/process scope, monotonic observation sequence/time, sampling interval/provider, raw sample reference and typed metrics). Do not collapse worker samples into a mutable Attempt row.

### A-04 — Job idempotency key is absent from the Job payload

The validator prose requires a stable idempotency key for the same declared input/configuration, but the Job schema has no `idempotency_key` field.

**Required successor change:** add a required idempotency key bound to ownership, operation, processor build, config digest and output schema; add semantic conflict detection.

### A-05 — Frame-row conditional invariants are semantic-only and frame fields are incomplete

The frame rows include decoder output index, PTS state/value, timebase, eligibility state, frame ordinal, segment ID, equal-PTS group ID and quarantine reason. They do not structurally express the conditional combinations. The inspected row contract also lacks distinct DTS/packet index/keyframe metadata that the first-batch algorithm requires.

**Required successor change:** add schema conditionals:
- ELIGIBLE requires PTS present, exactly one ordinal, and no quarantine reason.
- QUARANTINED requires no ordinal and a closed quarantine reason.
- PTS missing cannot be eligible.
- Decoder output index is unique and rows are ordered by it.
Add DTS, packet index and keyframe metadata as separate fields when available; unavailable values must remain typed rather than silently omitted where required by the selected profile. Preserve segment-scoped equal-PTS group identity.

### A-06 — Nested objects are not consistently closed

The top-level `unevaluatedProperties:false` closes the record envelope, but several nested objects remain open or underspecified: frame rows, canonical identity, chunk parameters, metric uncertainty, validation error entries, annotation entries, and interval objects.

**Required successor change:** close nested objects with explicit properties/required fields or a documented extension namespace. Dynamic metric maps must bind a versioned metric registry rather than accept arbitrary unregistered metric names.

### A-07 — Estimated metric and uncertainty conditions are incomplete

The VALUE metric shape has optional `estimator_revision` and `uncertainty`; the schema does not conditionally require both when origin is ESTIMATED, nor reject estimator-only fields for other origins. The uncertainty object itself is untyped.

**Required successor change:** add if/then conditions and a typed uncertainty structure with method, unit, bounds/confidence semantics and evidence reference. Keep metric-specific units/ranges and formula dependencies in a versioned registry/semantic validator.

### A-08 — Annotation sidecar is materially under-specified

The annotation item currently exposes event ID, label state, evidence-frame references, start interval and end interval. Step 4 additionally requires event type/family, nominal interval and uncertainty, exact clock/timebase/mapping identity, evidence origin, confidence/quality, reviewer/adjudication state, abstention reason and model/reviewer revision.

**Required successor change:** add those fields, make observed/inferred requirements conditional, and replace untyped nullable interval objects with a typed PRESENT/UNAVAILABLE interval union. Cross-chunk events must preserve one event identity and multiple evidence references.

### A-09 — P01-26 merges two distinct failure causes

The vector combines unknown schema version and duplicate serialized map key under one generic expected code, while the report's draft error vocabulary lists separate codes.

**Required successor change:** retain P01-26 but represent two deterministic subcases with separate expected codes (`SCHEMA_UNKNOWN_VERSION` and `DUPLICATE_MAP_KEY`). Duplicate-key detection must occur before ordinary object construction.

### A-10 — Decoder output order is not an independent correctness oracle

P01-01/P01-02 can validate a pinned fixture contract, but a decoder's own presentation output is not automatically ground truth. Stage 5 already records the need for an independently specified expected frame map and explicit decoder equivalence criteria.

**Required successor change:** fixture generators must carry independently authored expected frame order/timestamps and compare each decoder to that oracle. Keep color/crop/rotation/timestamp normalization and duplicate-frame equivalence as separately declared dimensions. No current result proves decoder correctness.

## 4. Candidate B — strengths and remaining issues

Candidate B provides useful alternative structures:
- Eleven record types, adding MediaObjectRevision and WorkerObservation.
- Typed parent references with relation and record type.
- NOT_COMPUTED identity state with a closed reason code.
- A separate frame-row definition, explicit DTS/PTS typed timestamp states, keyframe flag, presentation segment and equal-PTS group.
- A more detailed ValidationResult with per-check dispositions and structured errors.
- A 36-vector packet that keeps the P01 IDs unique.

Candidate B is not a drop-in successor and is not promoted. It has its own unresolved issues:
1. Schema version is integer 2, while Candidate A uses semantic version string 0.2.0; select one version convention before merging.
2. Annotation nominal/uncertainty intervals allow bare null instead of a typed unavailable reason.
3. WorkerObservation metrics are a dynamic map without a closed metric-registry revision.
4. Frame-row conditional fields are documented semantically but not encoded with JSON Schema conditionals.
5. Source authority permits nullable subfields without field-specific reason semantics.
6. The external frame-table artifact is referenced by digest/schema ID, but every consumer still needs a pinned row-schema validator.
7. The candidate does not contain executable fixture payloads/generators and has not been checked by a JSON Schema engine.

## 5. Cross-candidate recommendation

Do not overwrite Candidate A or Candidate B. Build a versioned successor only after reviewing the findings above. A successor should combine:
- Candidate A's 0.2.0 versioned schema and its explicit semantic disposition states (ACCEPT_AS_UNDEFINED, ACCEPT_AS_ORDER_UNRESOLVED, DEFER_PUBLICATION).
- Candidate B's typed parent references, reason-coded NOT_COMPUTED state, separate MediaObjectRevision/WorkerObservation records and explicit frame-row structure.
- New structural conditionals for frame eligibility, metric estimates, annotation evidence and publication visibility.
- A closed nested-object policy, versioned metric registry, explicit event clock/uncertainty fields and separate P01-26 subcases.
- Independent expected-frame oracle fixtures, while retaining all original P01-01..P01-36 identifiers.

The version successor must preserve both original candidates and link them as inputs. No claim of P0-01 design completion, implementation readiness or validator conformance is warranted yet.

## 6. Preserved boundaries and evidence

- P0-04 publication durability remains OPEN; no OS/filesystem selected.
- OW2-CID-CBOR-1 remains design-only; cross-language golden vectors and malformed-input tests NOT_RUN; hash IDs NOT_COMPUTED.
- OW2-BLK-006 remains ACTIVE; rights UNKNOWN/DEFERRED; no media bytes, playback, annotation adjudication, training, empirical transfer, production or live use.
- No code, schema engine, tests, compile, CI, benchmark, simulation, Colab, provider, bridge, device or actuation was run.
- Evidence: STATIC_REPOSITORY_REVIEW + DERIVATION. No external literature or new scientific claim was added.
- Two claim slots: NO_NEW_CLAIM / NO_NEW_CLAIM; bounded scope was the branch's Stage 4/8/9 requirements and the two draft schema/vector packets.

**Next bounded action:** create a versioned successor schema draft that resolves A-01 through A-09 while preserving the two existing candidates; keep the decoder-oracle and P0-04 platform dependencies explicitly open.
