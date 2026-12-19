# OW2-PAIR-001.e — Stage 3 Formal Decomposition of Perceptual-Neighbor Relation

**Run:** 2 / Global Cycle 100 / Turn 1  
**Stage:** 3 of 9 — Formal decomposition  
**Task:** OW2-PAIR-001.e  
**Disposition:** DERIVED CONTRACT PROPOSAL; NOT IMPLEMENTED; NOT TESTED; NOT PROMOTED

## 1. Semantic separation

Define the candidate relation as an advisory edge between two asset records, not an identity assertion.

Let A be the set of immutable asset identifiers and let C ⊆ A×A×M×R×S×T×P×Q be candidate records, where:
- M = representation method identifier;
- R = immutable representation/model revision;
- S = similarity score with declared direction/range;
- T = threshold-set identifier and decision parameters;
- P = provenance/evidence pointer;
- Q = review state and reviewer evidence.

A candidate edge does not imply equality of asset bytes, common capture/source group, common temporal event, or semantic-label equivalence.

## 2. Proposed record

`PerceptualNeighborCandidate`:
- `candidate_id`: stable deterministic ID derived from canonical pair ordering plus method/revision/threshold-set identity; it identifies this candidate assessment, not an event.
- `left_asset_id`, `right_asset_id`: distinct immutable asset IDs, canonicalized lexicographically for undirected comparison; self-edges rejected.
- `relation_kind`: fixed enum `PERCEPTUAL_NEIGHBOR_CANDIDATE`.
- `method_id`, `method_revision`: required non-empty immutable identifiers.
- `score`: finite numeric value; valid range and higher/lower-is-more-similar direction declared by method metadata, never assumed globally.
- `threshold_set_id`: immutable threshold-policy revision; nullable only for explicitly unthresholded retrieval candidates.
- `transform_profile_id`: explicit crop/resize/color/augmentation assumptions; `NONE` must be explicit.
- `left_source_group_id`, `right_source_group_id`, `left_split_id`, `right_split_id`: copied as observed audit context, never modified by this relation.
- `evidence_ref`: immutable pointer to source record, feature artifact, or audit output; no private bytes copied into the relation.
- `status`: `CANDIDATE`, `REVIEWED_LINK`, or `REJECTED_LINK`; transition requires separate review evidence and actor/time provenance.
- `created_at`, `producer_id`, `schema_version`: provenance/version fields.

## 3. Invariants

1. **Non-authority:** candidate status cannot change asset identity, source-group membership, split membership, annotation status, event identity, or f4 temporal coordinates.
2. **No automatic promotion:** only an explicit review event with provenance may move CANDIDATE to REVIEWED_LINK or REJECTED_LINK. REVIEWED_LINK means a human-reviewed relation of the stated kind, not necessarily same-event truth.
3. **No score comparability assumption:** scores from different methods/revisions/threshold sets are not directly comparable unless a separately validated calibration contract says so.
4. **Unknown preservation:** absent, malformed, non-finite, or incompatible score/provenance produces UNKNOWN/ABSTAIN, not a negative result.
5. **Symmetry and identity:** pair canonicalization prevents duplicate undirected edges; self-edges are invalid. If directionality is later needed, define a distinct relation type.
6. **Temporal isolation:** timestamps, frame indices, and clock domains are not inferred from visual similarity. f4 receives temporal evidence only from its existing validated temporal-source contract.
7. **Split isolation:** cross-split candidates may raise a leakage-review flag but cannot rewrite split membership or merge groups.
8. **Determinism:** canonical IDs and serialization are invariant to input ordering; evidence and policy revisions remain part of identity.
9. **Auditability:** every candidate retains method, revision, score, threshold policy, transform assumptions, source/split context, and evidence reference.

## 4. f3 → f4 interface

f3 may emit a read-only collection of candidate edges alongside its existing provenance/source-group/semantic audit result. f4 may carry these edges as diagnostic metadata for audit/reporting. The existing f3 admission decision remains the sole eligibility boundary for observations entering f4. Candidate edges cannot satisfy or bypass f3 admission. The f4 grouper must neither consume candidate edges as temporal adjacency nor treat REVIEWED_LINK as same-event identity.

## 5. Acceptance and falsification cases

Future synthetic integration tests should cover:
- identical asset bytes with distinct IDs: exact-identity audit handles it; perceptual candidate remains separate evidence;
- similar assets across source groups/splits: candidate flag preserved; groups/splits unchanged;
- same source group but low similarity: source grouping remains authoritative;
- different method/revision/threshold-set scores: no cross-method comparison;
- NaN/infinity/missing score or evidence: UNKNOWN/ABSTAIN;
- unknown review status or absent review provenance: cannot promote;
- candidate relation survives f3→f4 composition unchanged;
- input permutation produces identical canonical candidate IDs;
- candidate edge cannot create f4 event membership or temporal coordinates.

The contract is falsified if any candidate record can change f3 admission, source-group/split identity, annotation status, f4 temporal grouping, or event identity without a distinct independently reviewed contract.

## 6. Limits

This is a formal design derivation only. It does not show that a perceptual-neighbor detector is useful or accurate on Overwatch imagery. No threshold, model, representation, dataset, real-world event truth, or production schema is selected. No code/tests/CI/benchmark were run. Runtime/storage/review overhead is unmeasured.

## 7. Evidence classification

- **DERIVATION:** relation schema and invariants follow from separating asset identity, similarity evidence, source lineage, annotation semantics, and temporal identity.
- **EXTERNAL:** Stage 2 visual leakage research informs why similarity should be recorded separately.
- **OBSERVATION:** existing f4 grouping path composes f3 semantic/provenance/source-group checks (static repository inspection).
- **EMPIRICAL:** none.
