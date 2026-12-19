# Stage 9 Step 7 follow-up — second adversarial static review of P0-01 schema 0.3.0

- Task: TASK-OW2-VIDEO-INGEST-001
- Counters: Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / root Turn 1 preserved; manual continuation sequence 4.
- Stage: Stage 9 Step 7 follow-up; adversarial static review only.
- Branch: community-development. Existing task claim began at 758f8fcc7613a0c3fa89c67989aa2504fd77f192; preflight receipt commit 43d2c3bdce952374580f626fd63da1e1578359c8. A redundant sign-in was also recorded during this continuation at 4fe03aa7ab3dc34e9c8aa3a73d5e3c6fabb9dcb4. Current branch advanced to 90e8e12ec0e62bd7bb093c13dcce21720de96ea4 during review.
- Governance: Constitution v1.3, Atomic Read Map, full MOD-OW2 governance v1.2, AGENT_INSTRUCTIONS, Shared Agent Knowledge, queue, checklist, formal definitions, blocker register, pointer receipt, handoff and root footer reviewed.
- Blocker preflight: OW2-PTR-TASK-OW2-VIDEO-INGEST-001. PROCEED_WITH_LIMITS for static schema/registry/vector review. OW2-BLK-006 ACTIVE; media/rights-dependent work remains HOLD. P0-04 remains OPEN.
- Exact inputs: schema blob 7cd561692356e630d0e6c8ac2abfa0049124a735; metric registry blob 36ace79207674f2161db775785b70068cc798e14; vector packet blob f228eced3680887ca715f88234c5d8697ce1f9d2; formal definitions blob faaafca4bb9ea6ae6d7c497554a95538a64bb448; successor report blob 27c3e7166a5cd111bc28cad77a4d3fd6d3f6561f.

## 1. Static checks that passed

- Draft 2020-12 dialect and version 0.3.0 declared; eleven record branches present.
- Top-level oneOf is discriminated by record_type; branch payloads close unknown payload keys; unevaluatedProperties:false is used at each record branch.
- Typed identity union distinguishes COMPUTED from NOT_COMPUTED.
- Rational tuples have exactly two integer elements and positive denominator.
- Frame-row conditionals require eligible frames to have present PTS and frame ordinal, and quarantined frames to carry a reason and omit ordinal. Missing PTS forces quarantine.
- Metric VALUE/UNAVAILABLE states are disjoint; ESTIMATED values require estimator revision and uncertainty.
- Annotation records preserve label states and conditional evidence/method/abstention requirements.
- Schema, registry and vector packet pins agree on schema 0.3.0 / metric registry v1.0.0.
- Vector packet contains P01-01 through P01-36 exactly once: 36 unique IDs, no gaps or duplicates. P01-26 has two subcases; P01-01 and P01-02 specify independent oracle IDs and expected frame sequences.
- All 36 vectors and both oracle specifications remain NOT_RUN. This is descriptor-integrity evidence, not execution evidence.

The use of unevaluatedProperties around in-place applicators is consistent with Draft 2020-12 annotation propagation in principle; it still requires a conforming engine check. Official Core §11.3: https://json-schema.org/draft/2020-12/json-schema-core.

## 2. Findings requiring successor amendment or explicit semantic gate

### F-01 — Signed-int64 bounds are numerically incorrect (HIGH)

In $defs.rational.prefixItems[0] and $defs.timestamp.properties.value, the schema uses minimum -9223372036854776000 and maximum 9223372036854776000. Intended signed-int64 bounds are -9223372036854775808 and 9223372036854775807. The schema therefore permits values outside signed int64 by 192 below and 193 above. This is a concrete schema defect, not a runtime observation. JSON Schema's data model defines numbers as arbitrary-precision base-10 decimals; see Core §§4.2.1 and 6.3: https://json-schema.org/draft/2020-12/json-schema-core.

Required correction: use exact decimal boundary literals, or specify a decimal-string encoding with matching grammar and canonicalization. Do not silently clamp. Add lower/upper boundary vectors for rational numerator and timestamp, including one-beyond-bound failures.

### F-02 — Metric registry and metric instances are not cross-constrained (HIGH)

The 25-entry registry records unit, value_kind, domain, definition, allowed_origins and unavailable_reasons. However, no entry has a dependencies field or formula, despite Formal Definitions A8/DEF-SCHEMA-003 describing derived dependency declarations. The generic metric schema accepts integer or rational for every metric; unit is any nonempty string and is not constrained to the registry unit; value_kind and domain are not enforced against the value; and no dependency DAG or input lineage is encoded. Thus the schema can admit a syntactically valid decode_throughput_fps value with an incompatible unit or value representation.

Required correction: reconcile A8's claim with the actual registry. Add formula/dependency declarations for derived metrics (or mark them NOT_DEFINED and correct A8), then define semantic checks binding metric name to pinned registry entry, value kind, unit, domain, origin and dependencies. Include unit-mismatch, wrong-value-kind, out-of-domain, missing-dependency, dependency-unavailable and zero-denominator cases.

### F-03 — COMMITTED publication can structurally carry null commit evidence (HIGH)

PublicationRevision permits commit_marker_sha256 and durability_profile_ref to be null for every publication_state, including COMMITTED. No conditional schema rule requires them when state is COMMITTED. This conflicts with P01-36's intent to defer publication without a verified commit marker.

Required correction: conditionally require non-null commit marker and selected durability-profile reference for COMMITTED, plus semantic verification of the marker. Keep P0-04 OPEN; do not choose or implement a durability platform in this review.

### F-04 — Duplicate serialized map keys cannot be detected by JSON Schema after parsing (HIGH)

P01-26b correctly says duplicate serialized map keys must be detected before object materialization. The JSON Schema data model represents objects as property sets and says behavior for JSON text with duplicate keys is undefined. Once a parser materializes the object, duplicate-key evidence may already be lost.

Required correction: make duplicate-key rejection a raw-byte/parser-boundary gate before ordinary JSON object materialization. Define parser behavior, error path and a byte-level fixture. Do not claim P01-26b is covered by a JSON Schema engine. Official Core §4.2.1: https://json-schema.org/draft/2020-12/json-schema-core.

### F-05 — format: date-time is not an assertion by default (MEDIUM)

The schema uses format: date-time on timestamps. Draft 2020-12's default format-annotation vocabulary treats format as annotation; format assertion is optional and disabled by default in the standard meta-schema. A generic engine may therefore accept malformed date-time strings unless configured or supplemented.

Required correction: pin a validator configuration that asserts date-time formats, or perform deterministic application-level RFC 3339 validation with invalid-date fixtures. Do not assume $schema alone makes format an assertion. Official Validation §§7.2.1–7.2.2: https://json-schema.org/draft/2020-12/json-schema-validation.

### F-06 — Vector descriptors are not yet executable fixture packets (HIGH)

All 36 vector records contain scenario/fixture-kind/seed/expected descriptors, but most lack a complete input instance, exact mutation operation, expected JSON Pointer, parser-level byte fixture where required, and deterministic checker contract. P01-01/02 have independent oracle specifications but fixture artifacts remain NOT_GENERATED / NOT_RUN. P01-26a/b are distinct subcases but require concrete raw inputs and independent expected errors.

Required correction: preserve P01-01..P01-36 IDs while adding deterministic fixture construction/mutation specifications and exact expected outcomes. Keep decoder outputs separate from independent oracle truth. Keep vectors NOT_RUN until an actual runner executes the exact packet.

## 3. Structural versus semantic responsibility

| Invariant | JSON Schema can express | Additional semantic/pre-parser gate |
|---|---|---|
| Record type, required fields, closed payload keys | Yes | No |
| Identity union shape and digest syntax | Yes | Cross-language preimage correctness and identity-state policy |
| Rational tuple shape / positive denominator | Yes | Exact range, normalization and source-timebase compatibility |
| Frame-row state/field presence | Yes | Ordering, unique indices, contiguous ordinals, equal-PTS groups, segments and ownership |
| Metric VALUE/UNAVAILABLE shape | Yes | Registry unit/value-kind/domain match, formulas and dependency propagation |
| Annotation label-state field presence | Yes | Evidence lineage, interval ordering, clock comparability and adjudication |
| COMMITTED publication requirements | Conditional rule should be added | Verify commit marker and durability semantics |
| Duplicate serialized object keys | No, after materialization | Raw parser must reject before object construction |
| RFC3339 date-time validity | Not guaranteed by default format | Configured assertion or application parser |
| Cross-record parent type/relation compatibility | Partial shape only | Resolve immutable parent graph and enforce compatibility |

## 4. Two new bounded claims

### OW2-KNOW-049 — Signed-int64 schema limits must use exact decimal bounds

- Claim: The 0.3.0 schema's declared signed-int64 limits are wider than the intended domain by 192 below and 193 above.
- Provenance: exact schema blob 7cd561692356e630d0e6c8ac2abfa0049124a735; rational numerator and timestamp value bounds; mathematical comparison with [-9223372036854775808, 9223372036854775807].
- Evidence: DERIVATION + STATIC_REPOSITORY_REVIEW; official JSON Schema Core §§4.2.1 and 6.3.
- Assumptions/uncertainty: Intended domain is signed 64-bit integer as stated by the field design and prior definitions; no engine behavior is asserted.
- Alternative: Larger bounds may have been intended as a decimal-safe approximation; that conflicts with an exact int64 contract unless explicitly changed.
- Falsifier: A superseding formal definition specifying a wider domain and corrected boundary vectors.
- Status: SUPPORTED_STATIC_FINDING; NOT_ENGINE_VALIDATED; NOT_TESTED; NOT_PROMOTED.

### OW2-KNOW-050 — A metric registry requires semantic binding beyond a name allowlist

- Claim: A closed metric-name allowlist plus generic metric value schema does not enforce per-metric unit, value kind, domain or dependency semantics; these require an explicit semantic validator or a more expressive contract.
- Provenance: schema blob 7cd561692356e630d0e6c8ac2abfa0049124a735; registry blob 36ace79207674f2161db775785b70068cc798e14; Formal Definitions A8 blob faaafca4bb9ea6ae6d7c497554a95538a64bb448.
- Evidence: DERIVATION + STATIC_REPOSITORY_REVIEW.
- Assumptions/uncertainty: Registry entries are intended to be normative, not descriptive only; semantic validator is not implemented.
- Alternative: If registry is informational only, remove claims that it normatively constrains metric instances and document that weaker contract.
- Falsifier: A pinned semantic validator or revised schema rejecting mismatched unit/value-kind/domain/dependency cases with deterministic errors.
- Status: SUPPORTED_DESIGN_GAP; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED.

## 5. Vector integrity and acceptance gates

- Vector IDs: 36; unique 36; missing 0; duplicates 0.
- P01-26 subcases: 2 (26a unknown schema version; 26b duplicate raw serialized map key).
- Independent oracle descriptors: 2 (CFR-20 and B-frame-6).
- Execution status: all 36 NOT_RUN.
- Metric registry entries: 25; duplicate names 0; dependency declarations found 0.
- Record branches: 11.
- JSON syntax/readback: previously PASS; exact blobs re-fetched in this review. No JSON Schema engine, semantic validator, parser duplicate-key fixture, executable vector runner, test, compile, CI or benchmark was run.

## 6. Disposition

Stage 9 Step 7 second adversarial static review: COMPLETE_WITH_DESIGN_GAPS. Schema 0.3.0 remains DRAFT / NOT_CANONICAL / NOT_ENGINE_VALIDATED. Do not promote or implement it based on this review.

Next bounded objective: prepare an additive schema 0.4.0 amendment plan addressing F-01 through F-06, preserving 0.3.0, Candidates A/B and every P01 identifier. Separate schema assertions, raw parser gates and semantic validator rules. No implementation, engine execution, vector execution or media access in that planning slice.

## 7. Evidence and safety

- Evidence: DEFINITION + DERIVATION + STATIC_REPOSITORY_REVIEW + EXTERNAL_STANDARD.
- No arXiv search in this bounded review; no arXiv claims are fabricated.
- No media bytes, playback, acquisition, annotation, training, empirical transfer, live game/provider/account/network, Lovense bridge, device or actuation.
- OW2-BLK-006 ACTIVE; rights UNKNOWN/DEFERRED; P0-04 OPEN.
- No schema, registry, vector, canonical pipeline or production artifact modified.
- Architecture/runtime overhead NOT_MEASURED; no process-efficiency improvement claimed.


## Addendum A — cross-review reconciliation and claim-ID collision correction (2026-12-19)

A parallel same-scope review was appended to the Formal Definitions Register as amendment A9 and recorded in report blob af9300b7c7b98794e805106f08540d8883579573. That report and A9 are later repository evidence than the A8 snapshot used at the opening of this review.

### Corrections to this report

1. **Metric dependency correction:** The registry does contain a top-level derived_metric_dependencies map. The earlier statement that the registry has no dependency declarations is superseded. The precise gap is that three derived metrics reference four dependency symbols not defined among the 25 metric entries: shard_wall_time_samples, required_event_intervals, eligible_frame_evidence, accepted_annotation_count. The registry does not specify whether these are raw inputs or omitted metrics, nor provide their type/unit/producer/lineage/missingness contract. Separately, the generic metric schema still does not enforce per-name value_kind, unit or domain against the pinned registry.
2. **Claim-ID collision:** The A9 review already assigns OW2-KNOW-049 to the EXTERNAL + DERIVATION format-annotation finding (source OW2-SRC-102), and OW2-KNOW-050 to the OBSERVATION + DERIVATION undefined metric-dependency-input finding. The two claim entries appended by this report under those same IDs are duplicate assignments and are superseded as claim records. They are not additional claims and must not be counted toward the per-turn quota. The canonical claim definitions are the A9 entries in KNOWLEDGE_APPLICATION_LEDGER.md.
3. The signed-int64 finding remains a valid static report finding but is not assigned a separate claim ID in this turn; the two claim slots are already occupied by canonical OW2-KNOW-049/050.
4. The next handoff is superseded by the later A9 decision: prepare a versioned 0.3.1 remediation matrix/delta proposal for A9 findings F01–F11, preserving 0.3.0 and all P01 identifiers. Do not modify schema files or implement a validator in that planning slice.

### Additional A9 findings incorporated into the review boundary

The A9 report also records: authority status/allowed-operation coupling; incomplete uncertainty-kind shapes; contradictory frame quarantine reason/PTS combinations; unresolved frame-row schema resource identity; optional media-object reference on decoded timestamp maps; explicit semantic-validator rules/stable error codes; and MISSING/UNDEFINED annotation evidence-minimum ambiguity. These findings are not erased by this report's narrower F-01..F-06 list. Use A9's F01–F11 as the authoritative consolidated remediation set.

**Consolidated disposition:** schema 0.3.0 remains DRAFT / NOT_CANONICAL / REMEDIATION_REQUIRED. No engine, semantic validator, parser fixture, vector execution, tests, compile, CI, benchmark or media work was performed.
