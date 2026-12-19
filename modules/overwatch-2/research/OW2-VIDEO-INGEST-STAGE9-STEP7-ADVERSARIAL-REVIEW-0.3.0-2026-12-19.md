# OW2 Video Ingestion — Stage 9 Step 7 Second Adversarial Review of Draft 0.3.0

- **Task:** TASK-OW2-VIDEO-INGEST-001
- **Run/counters:** Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / root Turn 1 preserved; manual continuation sequence 4.
- **Review ID:** OW2-P0-01-ADVERSARIAL-REVIEW-0.3.0-2026-12-19
- **Disposition:** REVIEW_COMPLETE / REMEDIATION_REQUIRED / NOT_CANONICAL / NOT_ENGINE_VALIDATED / NOT_EXECUTED.
- **Scope:** Static second-pass review of JSON Schema Draft 2020-12 successor schema 0.3.0, metric registry v1.0.0, and all 36 P01 vector descriptors. No validator implementation, schema-engine run, vector execution, media access, or canonical change.

## 1. Exact inputs and integrity

| Artifact | Path | Git blob | Static handling |
|---|---|---|---|
| Manifest schema 0.3.0 | `modules/overwatch-2/video-ingestion/OW2_VIDEO_INGEST_MANIFEST_SCHEMA_DRAFT_0.3.0.schema.json` | `7cd561692356e630d0e6c8ac2abfa0049124a735` | fetched; JSON.parse PASS |
| Metric registry v1.0.0 | `modules/overwatch-2/video-ingestion/OW2_VIDEO_METRIC_REGISTRY_v1.0.0.json` | `36ace79207674f2161db775785b70068cc798e14` | fetched; JSON.parse PASS |
| Conformance vectors 0.3.0 | `modules/overwatch-2/video-ingestion/OW2_P0_01_CONFORMANCE_VECTORS_0.3.0.json` | `f228eced3680887ca715f88234c5d8697ce1f9d2` | fetched; JSON.parse PASS |

The three blob identities match the Stage 9 Step 7 successor report and Formal Definitions Register amendment A8. The schema declares Draft 2020-12 and has 11 record branches. Each record payload is closed with `additionalProperties: false`; each root `oneOf` branch uses `unevaluatedProperties: false`. The dialect uses `prefixItems` for rational tuples and `unevaluatedProperties` for composed branch closure. These are valid Draft 2020-12 constructs by specification design; no JSON Schema engine or metaschema validation was run, so implementation compatibility remains NOT_TESTED.

## 2. Cross-artifact checks

- **Record types:** 11 schema branches: SourceReference, MediaObjectRevision, TimestampMapRevision, ChunkPlanRevision, ChunkOwnership, Job, Attempt, WorkerObservation, ValidationResult, PublicationRevision, AnnotationSidecarRevision.
- **Metric names:** all 25 registry names match the schema's `$defs.metric_name.enum` exactly; no missing or extra names.
- **Unavailable reasons:** schema metric reason enum and registry reason vocabulary match exactly.
- **Registry revision:** schema constant `OW2-VIDEO-METRIC-REGISTRY-v1.0.0` matches registry revision.
- **Vector packet:** 36 unique IDs P01-01..P01-36, schema path/version 0.3.0 match the reviewed schema. P01-26 contains separate P01-26a unknown-version and P01-26b duplicate-serialized-key subcases. P01-01/P01-02 contain independent expected-frame oracle specifications.
- **Execution status:** all 36 descriptors are NOT_RUN. They are descriptors with scenario, fixture kind, seed, expected disposition and evidence class; they do not yet contain executable fixture payloads or a generator. P01-01/P01-02 oracle specifications are not decoder results.
- **Dependency graph:** four dependency symbols are not defined as metric entries: `shard_wall_time_samples`, `required_event_intervals`, `eligible_frame_evidence`, `accepted_annotation_count`. These may be non-metric inputs, but no typed input registry, unit, producer, provenance, or missingness contract is supplied in v1.0.0.

## 3. Findings

### F01 — Date-time format is annotation under the declared default dialect (HIGH)

**Paths:** `/$defs/envelope/properties/created_at_utc`; `/$defs/optional_datetime/oneOf/0/properties/value`; `/oneOf/6/.../started_at_utc`; `/oneOf/6/.../ended_at_utc`; `/oneOf/7/.../observed_at_utc`.

The schema uses `format: date-time` but declares the default Draft 2020-12 meta-schema and no custom `$vocabulary` selecting format-assertion. Draft 2020-12 separates format-annotation from format-assertion; the default dialect uses format-annotation. A conforming default validator therefore need not reject an invalid date-time string. The `_utc` field names also do not require a UTC offset of Z rather than another valid offset.

**Required disposition:** either use a documented custom dialect/validator configuration that asserts date-time, or make the semantic validator parse RFC 3339 date-time values and enforce the UTC policy explicitly. Record the exact validator/version/configuration. Add malformed-date, offset, leap-second, and non-Z cases. No assertion is claimed from the current schema alone.

### F02 — Signed-int64 numeric bounds exceed the signed-int64 domain (HIGH)

**Paths:** `/$defs/rational/prefixItems/0`, `/$defs/rational/prefixItems/1`, `/$defs/timestamp/oneOf/0/properties/value`.

The raw JSON numeric literals are `-9223372036854776000` and `9223372036854776000`. The signed-int64 limits are `-9223372036854775808` and `9223372036854775807`. The declared minimum is lower and maximum is higher than the intended domain. Consequently the schema accepts values outside signed-int64 if interpreted as exact JSON numbers. Some JavaScript-based parsers also round integers above 2^53; the eventual validator/serializer must use lossless integer parsing and prove cross-language behavior.

**Required disposition:** correct the numeric literals in a new versioned draft and test both exact boundaries plus one-beyond values. Preserve integer lexemes or use a lossless JSON number implementation; do not claim int64 enforcement from the current draft.

### F03 — Derived metric dependencies contain four undefined input symbols (HIGH)

**Path:** registry `derived_metric_dependencies`.

- `load_imbalance_ratio` depends on `shard_wall_time_samples`.
- `event_interval_coverage` depends on `required_event_intervals` and `eligible_frame_evidence`.
- `annotation_yield_per_processed_minute` depends on `accepted_annotation_count`.

None is one of the 25 metric names. If they are raw/non-metric inputs, their schema, unit, producer, source lineage, completeness and unavailable behavior are absent. If they are intended to be metrics, they are missing from the registry and schema enum.

**Required disposition:** add a separately typed dependency-input registry or add the missing entries as metrics. Validate dependency graph closure and unit-compatible derivations. Include absent/partial input and dependency-unavailable cases.

### F04 — Authority status and allowed operations are not structurally coupled (HIGH)

**Path:** `/$defs/authority`.

The AUTHORIZED branch requires PRESENT evidence/basis/purpose/expiry/retention fields, but does not require a non-empty `allowed_operations`. Conversely, UNKNOWN, NOT_EVALUATED, EXPIRED, REVOKED, OUT_OF_SCOPE and DENIED may still carry non-empty `allowed_operations`. A consumer that reads the operation list without independently checking status could interpret an unapproved operation as permitted.

**Required disposition:** make the policy fail closed: non-AUTHORIZED states must have an empty operation list; AUTHORIZED must have a non-empty list and all required authority evidence. Enforce expiry/revocation at use time. Add a truth table for every status × operation-list combination.

### F05 — Uncertainty union does not encode all declared uncertainty kinds (HIGH)

**Path:** `/$defs/uncertainty`.

ABSOLUTE_BOUNDS, CONFIDENCE_INTERVAL and EMPIRICAL_QUANTILES require lower/upper values. CONFIDENCE_INTERVAL requires confidence_level. STANDARD_ERROR requires no numeric standard-error value at all; the object can consist only of kind/unit/method/evidence. EMPIRICAL_QUANTILES does not encode the quantile probabilities associated with lower/upper. No schema condition enforces lower ≤ upper, confidence level in (0,1], unit compatibility, or a nonnegative error magnitude.

**Required disposition:** define a kind-specific shape: a scalar standard-error estimate; quantile levels/labels for empirical quantiles; bounded confidence level; and semantic ordering/unit/range rules. Add minimal valid and invalid examples for every kind.

### F06 — Frame quarantine reason can contradict PTS state (MEDIUM)

**Path:** `/$defs/frameRow/allOf`.

The schema requires QUARANTINED when PTS is MISSING, but it does not require `quarantine_reason = MISSING_PTS` in that case. It also permits `quarantine_reason = MISSING_PTS` when PTS is PRESENT. Thus the state/eligibility relationship is only partially enforced.

**Required disposition:** add reciprocal conditionals (or a semantic rule with explicit stable error code) so MISSING_PTS is equivalent to PTS MISSING, and test both contradictory directions.

### F07 — Frame-row schema identifier has no declared resource identity in this artifact (MEDIUM)

**Paths:** `/oneOf/2/.../frame_table/row_schema_id`; `/$defs/frameRow`.

The frame table requires `org.lovense.ow2.video-ingest.frame-row.v3`, while the reviewed schema's only resource `$id` is the manifest URI `urn:lovense:ow2:video-ingest:manifest:0.3.0`. The internal `$defs.frameRow` has no separate `$id` or resolvable resource mapping to the declared row-schema identifier.

**Required disposition:** either publish a separately versioned frame-row schema with that exact resource ID and pin its digest, or change the field to an unambiguous internal definition URI/resource reference. Add a resolution test.

### F08 — TimestampMapRevision permits omission of its decoded media object reference (MEDIUM)

**Path:** `/oneOf/2/.../payload`.

`media_object_ref` is declared but not required, although TimestampMapRevision requires decoder fingerprint, timebase and a decoded frame-table artifact. The record can therefore structurally claim a decoded timestamp map without identifying the immutable media object that was decoded.

**Required disposition:** require the media-object reference for decoder-derived maps, or define a distinct, explicit metadata-only map type that cannot claim decoded frame evidence. Test missing and wrong-type media references.

### F09 — Publication state does not constrain commit-marker/durability fields (MEDIUM)

**Path:** `/oneOf/9/.../payload`.

Nullable `commit_marker_sha256` and `durability_profile_ref` permit the P01-36 deferred-publication case. However, the schema also permits COMMITTED with either or both fields null, and permits STAGED/ABORTED/VALIDATED_UNCOMMITTED with a non-null marker. State-dependent publication invariants are not encoded.

**Required disposition:** define and enforce the publication-state truth table. COMMITTED must require verified marker digest and selected durability profile; non-committed states must not be interpreted as published. Keep P0-04 open until the platform-specific durability contract is selected and verified.

### F10 — Semantic validator obligations need explicit, testable contracts (MEDIUM)

The following cannot be established by the current structural schema and must be assigned explicit semantic rules, stable error codes and adversarial vectors:

1. relation ↔ record_type compatibility for revision references; exact parent cardinality/type and immutable revision resolution;
2. identity-profile certification before any COMPUTED ID is accepted (P01-25); identity objects currently carry no profile identifier;
3. positive sample interval; rational reduction; metric-specific value kind, unit, domain and allowed origin; uncertainty unit/range/order;
4. frame-table digest/count reconciliation, unique decoder indices, presentation ordering, segment ranges and counts;
5. chunk ownership start < end, segment containment, equal-PTS group integrity, exact disjoint ownership union only for complete maps, and non-owning context references;
6. Job idempotency conflicts, immutable attempts, retry ancestry and monotonic attempt ordinals;
7. Annotation source/timestamp lineage, clock compatibility, event identity across chunks, evidence sufficiency, OBSERVED/INFERRED/abstention rules, ADJUDICATED evidence/reviewer linkage and interval ordering;
8. ValidationResult consistency: PASS cannot coexist with failed/deferred required checks or unresolved errors; check IDs and error codes need stable registries and deterministic ordering.

These are semantic responsibilities, not evidence that the schema itself is invalid. They must be specified before a semantic validator can be accepted.

### F11 — Annotation evidence minima may prevent faithful MISSING/UNDEFINED records (REVIEW REQUIRED)

**Path:** `/oneOf/10/.../events/items`.

Every event requires non-empty `evidence_frame_refs` and `evidence_spans`, including MISSING and UNDEFINED labels. If those states mean that no supporting frame evidence exists, the schema cannot represent them without inventing evidence. If they mean only “label absent” while visual evidence exists, the current shape may be valid. The semantic meaning is not explicit enough to decide.

**Required disposition:** define the intended meaning of MISSING versus UNDEFINED, then add separate vectors for evidence-present and evidence-absent forms. Do not relax the evidence requirement until that distinction is resolved.

## 4. What survived adversarial review

1. Draft 2020-12 declaration is correct; `prefixItems` and `unevaluatedProperties` are appropriate dialect features.
2. The 11 root record branches are closed at the payload boundary and root branch boundary.
3. The 25 metric-name enum and unavailable-reason vocabulary exactly match registry v1.0.0.
4. Registry revision constant matches the registry.
5. All 36 P01 identifiers are unique and present exactly once.
6. P01-26a/b are represented as separate subcases under P01-26.
7. P01-01/P01-02 declare independent oracle specifications; they are not decoder-derived expected truth.
8. P01-36 can represent a deferred publication using nullable marker/profile fields, but state/marker consistency remains a finding.

## 5. Verification matrix

| Check | Result | Evidence boundary |
|---|---|---|
| Exact GitHub fetchback identities | PASS | Three exact blobs fetched; match prior Stage 9 Step 7 report/A8 |
| JSON syntax parsing | PASS | JSON.parse on exact fetched content |
| Record branch inventory | PASS | 11 branches enumerated |
| Metric name/reason/revision crosswalk | PASS | 25 names and reason vocabulary exact match |
| Vector ID integrity | PASS | 36 unique IDs |
| P01-26 subcase structure | PASS | Two explicit subcases |
| Independent oracle descriptors | PASS | P01-01/P01-02 only |
| Draft 2020-12 metaschema/schema engine | NOT_RUN | No validator engine executed |
| Format assertion behavior | NOT_RUN | Default dialect uses annotation semantics |
| Semantic validator | NOT_IMPLEMENTED / NOT_RUN | No implementation |
| P01 vectors | NOT_EXECUTED | Descriptors only |
| Tests, compile, CI, benchmark | NOT_RUN | No execution |
| Media bytes, playback, annotation, training | NOT_RUN | Prohibited by current gate |

## 6. Priority remediation order

1. Correct signed-int64 numeric literals and define lossless parsing.
2. Close authority-status/allowed-operation semantics and default date-time assertion policy.
3. Complete uncertainty-kind representations and metric dependency input registry.
4. Resolve frame-row resource identity and TimestampMap media-object lineage.
5. Add frame quarantine reason and publication-state conditionals.
6. Specify the semantic validator contract and stable error taxonomy, then add executable fixtures/vectors. Keep all 36 current IDs stable; new subcases require additive identifiers/versioning.

## 7. Claims, adaptation and boundaries

- **OW2-KNOW-049:** EXTERNAL + DERIVATION — Draft 2020-12 default format behavior; the five date-time fields are annotations unless an assertion dialect/configuration or explicit semantic parser is selected. Source OW2-SRC-102.
- **OW2-KNOW-050:** OBSERVATION + DERIVATION — three derived metrics reference four dependency symbols absent from the 25-entry metric registry; exact registry/schema blobs above.
- **Adaptations:** ADAPT-OW2-048 and ADAPT-OW2-049 are PROPOSED / UNPROMOTED; see CLAIM_ADAPTATIONS_LEDGER.md.
- **Scientific claim slots:** 2/2 filled; no project empirical claim or media-transfer claim.
- **Shared Agent Knowledge:** NO_NEW_MEMORY_CHANGE; finding is specific to this P0-01 schema/registry packet.
- **Process improvement:** NO_NEW_PROCESS_ADAPTATION; this static review provides no measured process-quality or efficiency delta.
- **Architecture:** no runtime stage, worker, queue, service, decoder, storage system, media copy or pipeline hop added. Runtime/manifest/validator overhead NOT_MEASURED.
- **Rights and safety:** OW2-BLK-006 remains ACTIVE; rights UNKNOWN/DEFERRED. No media bytes, playback, annotation, training, empirical transfer, production, live game/provider/account/network, bridge, device or actuation.

**Disposition:** Draft 0.3.0 remains NOT_CANONICAL and REMEDIATION_REQUIRED. No schema or vector file was modified. No P0 acceptance checkbox is closed.

**Next bounded action:** prepare a versioned 0.3.1 remediation matrix/delta proposal for F01–F11, preserving 0.3.0 and all P01 IDs; do not modify the schema or implement a validator until that separate design slice is selected.
