# Canonical Provenance/Label Record Contract — Design Draft

**Artifact ID:** OW2-PAIR-001.a-DESIGN-001  
**Version:** 0.1.0  
**Status:** DRAFT_FOR_USER_REVIEW; implementation NOT_AUTHORIZED until this complete design is approved.  
**Scope:** Offline, synthetic-only contract shared by the f3 dataset/annotation audit and f4 temporal grouping/evaluation.

## 1. Intent

Define one versioned, canonical record that preserves where an annotated observation came from, what label was supplied or reviewed, and which transformations produced the record. f3 validates and emits the record. f4 consumes only records that pass the applicable provenance and semantic gates, then emits separate temporal-group records that reference the canonical record IDs. This avoids path-only joins and prevents an image/frame detection from silently becoming a verified gameplay event.

## 2. Goals

- Stable, explicit record identity independent of export-relative file paths.
- Provenance identity and verification state represented separately from annotation meaning.
- Raw/original labels preserved; normalized labels are optional derived values with their own provenance.
- Unknown, ambiguous, conflicting, unreviewed, and rejected states remain representable and must not be coerced into positive ground truth.
- Temporal references are evidence-bearing and optional; no timestamp, frame index, clock, source group, or semantic label may be inferred when absent.
- Transformation lineage is explicit and machine-checkable.
- f4 grouping outputs remain a separate derived artifact and never overwrite source annotations.

## 3. Non-goals and anti-goals

- No game/client/runtime capture, live provider subscription, process inspection, account access, bridge calls, or device actuation.
- No private dataset download or upload. Synthetic fixtures only in this task.
- No inference that a detector class is a confirmed in-game event.
- No temporal grouping algorithm or metric implementation in OW2-PAIR-001.a; those belong to later pair items.
- No public storage of private paths, credentials, account identifiers, or identifying raw dataset metadata.

## 4. Approaches considered

| Approach | Description | Trade-off | Disposition |
|---|---|---|---|
| A — Extend current audit rows inline | Add all metadata directly to existing image/object CSV/JSON rows. | Low initial code churn, but f4 becomes coupled to f3's incidental audit-output format and image/object rows may duplicate provenance. | Not selected. |
| B — Versioned canonical nested record | A shared record with provenance, annotation, and lineage sections; f3 validates/emits, f4 consumes and references. | Requires an explicit schema and migration adapter, but establishes a stable boundary and keeps evidence semantics visible. | SELECTED by user for design. |
| C — Separate provenance sidecar | Keep current rows and add a registry joined by path or asset ID. | Less immediate change, but creates orphan/join/synchronization risks and another lifecycle authority. | Not selected. |

## 5. Proposed record shape

The exact JSON Schema and field-level constraints are implementation artifacts for the next approved step. The proposed logical shape is:

    CanonicalRecord
    ├── schema_version
    ├── record_id
    ├── provenance
    │   ├── dataset_id / dataset_version / export_id
    │   ├── asset_id / asset_sha256
    │   ├── source_group_id (nullable; never inferred from path alone)
    │   ├── split_assignment / split_evidence
    │   └── verification_status
    ├── annotation
    │   ├── annotation_id
    │   ├── original_label
    │   ├── normalized_label (optional; derived)
    │   ├── semantic_review_status
    │   ├── spatial_bounds (optional; normalized coordinates)
    │   └── temporal_reference (optional; explicit timebase/frame/timestamp/source clock)
    └── lineage
        ├── parent_record_ids
        ├── transformation_id / transformation_version
        └── evidence_refs

### 5.1 Proposed controlled states

- Provenance verification: VERIFIED, PARTIAL, UNKNOWN, CONFLICTED, REJECTED.
- Semantic review: UNREVIEWED, REVIEWED_CONFIRMED, AMBIGUOUS, UNKNOWN, REJECTED.
- Temporal reference: absent when unavailable; otherwise each provided field must identify its timebase/source and carry an explicit validity/uncertainty state. Missing values remain missing, not defaulted to zero.

These enum names are proposed and may be changed during review. A REVIEWED_CONFIRMED annotation is still not automatically an event-level ground-truth label; f4 must require its own documented event eligibility and temporal evidence rules.

## 6. f3 / f4 boundary

- f3 validates structural shape, stable identity, hash format, provenance completeness/status, duplicate/source-group evidence, split metadata, annotation semantics, and lineage references. It must report missing/ambiguous values without manufacturing replacements.
- f4 accepts only canonical records that meet the explicit pair-level admission policy. Each generated temporal group carries references to its member record_id values, grouping method/version, temporal evidence, and uncertainty. It does not mutate canonical records.
- Joining by path alone is prohibited as an identity guarantee. A path may be retained as a private local locator, but it is not the canonical identity or provenance proof.
- Source-group and cross-version leakage checks must precede split assignment and temporal grouping.

## 7. Privacy and storage

- Do not commit raw private paths, private media, user/account identifiers, tokens, or identifying metadata.
- Use synthetic identifiers and fixtures in public repository tests.
- Hashes establish byte identity only; they do not establish provenance truth, licensing, semantic correctness, or source independence.

## 8. Acceptance criteria for design approval

1. User approves the complete field contract and controlled states.
2. f3/f4 ownership and non-mutation boundary are explicit.
3. Missing, unknown, ambiguous, conflicted, and rejected values are preserved.
4. Temporal fields are optional and evidence-backed; no fabricated timestamps or frame indexes.
5. A detection label cannot become verified event ground truth solely by schema validation.
6. Privacy and offline-only constraints are explicit.
7. Later implementation plan includes JSON Schema validation, deterministic synthetic fixtures, adversarial cases, and exact readback.

## 9. Alternatives and open questions for review

- Whether source_group_id is mandatory for every record or may be null with provenance status UNKNOWN pending a later split gate.
- Whether annotation coordinates should be a tagged union for bbox/mask/keypoint, or whether the first version should constrain to bbox only.
- Whether temporal references should support only frame index plus source clock initially, or also explicit millisecond timestamps where the capture source guarantees them.
- Whether asset-level and annotation-level records should share one envelope with typed payloads or use two related schemas with a common provenance block. The current draft favors one envelope for the f3/f4 handoff but this needs review against actual f3 outputs.

## 10. Verification status

- Repository governance and current f3/f4 handoff inspected.
- No schema, code, tests, or fixtures authored in this design-only artifact.
- No private data, Windows machine, game, provider, bridge, or device accessed.
- Design approval: PENDING. Implementation: BLOCKED pending approval.
