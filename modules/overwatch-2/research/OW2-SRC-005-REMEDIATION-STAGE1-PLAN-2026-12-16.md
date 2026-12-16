# OW2 Typed Eligibility Envelope Remediation Implementation Plan

> **For agentic workers:** Execute this plan task-by-task using the repository's native GitHub workflow. Each implementation step requires a fresh tests-first cycle and exact fetchback. No product integration is authorized by this plan.

**Goal:** Bring the synthetic eligibility envelope into conformance with the Stage 3 seven-dimension, component-aware contract while preserving a strict non-authorization boundary.

**Architecture:** Separate five asset/purpose-wide predicates from two per-component predicates; preserve every atomic decision and its evidence mapping in the immutable result; bind policy and component inventory identity to a host-controlled trust boundary. The adapter remains a structural/synthetic evaluator and cannot authenticate evidence truth or legal authority by itself.

**Tech Stack:** Python 3.13; standard-library dataclasses, datetime, hashlib/json, unittest.

**Spec:** `modules/overwatch-2/research/OW2-SRC-005-STAGE3-MULTIVALUED-ELIGIBILITY-DECOMPOSITION-2026-12-16.md`; adversarial findings in `research/OW2-SRC-005-STAGE9-ADVERSARIAL-REVIEW-2026-12-16.md`.

## Global Constraints

- Preserve strong-Kleene T/F/U aggregation; UNKNOWN must never be coerced to TRUE.
- Stage 3 predicates are: I(a), L(c,p), A(c), P(a,p), D(a,p), R(a,p), and S(a,p).
- Global predicates: `asset_identity`, `platform_access`, `privacy_publicity`, `retention`, `purpose_scope`.
- Per-component predicates: `license`, `authority`.
- The component inventory must be exact for the bound asset revision; no missing or unlisted component may silently pass.
- T/F evidence references must be typed; NOT_APPLICABLE requires a non-empty reason and evidence reference; UNKNOWN remains U.
- Evaluation results must preserve all atomic predicate values, applicability, N/A rationale, and exact predicate-to-evidence links.
- Evidence timestamps and evaluation timestamps must be timezone-aware; evidence observed after evaluation is rejected.
- Policy/inventory digests bind supplied content but do not authenticate its authority. A trusted host-owned resolver/registry is a separate trust boundary and must be explicitly identified.
- No real/private assets, annotations, weights, screenshots, or personal data; no training, inference, redistribution, production, live game/provider/account/network, bridge, device, or actuation.
- No legal conclusion, source permission, rights determination, or operational authorization may be inferred.
- Keep duplicate candidate files `typed_envelope.py` and `test_typed_envelope.py` preserved as NOT_CANONICAL / NOT_INTEGRATED.

## Review Focus

1. A request with all per-component predicates TRUE but one missing global predicate must reject; otherwise global rights dimensions can be omitted.
2. A result must reproduce the aggregate from returned atomic states and their exact evidence references, including N/A reasons.
3. A caller-created permissive policy must not be represented as trusted merely because its version string or digest is self-consistent.
4. An inventory missing a component or containing an unregistered extra component must reject for the exact asset revision.
5. Evidence with a future timestamp, naive timestamp, malformed reference, or revoked status must not support TRUE.
6. Tests must mutate actual requests/policies and assert the resulting binding/digest changes; comparisons to unrelated literals are insufficient.

---

## Current branch preflight and finding reconciliation

**Branch head at plan creation:** `862ea80c85a72e220ff477b4b0f48306705515ba`.

The Stage 9 review was based on adapter/test blobs `b916448ad3eb6b409b99588e39701a8c5cdbc6ef` / `790b9d552148a99ad403da54843bb58df3e2385c`. The current branch has since changed to adapter/test blobs `ad9c5583e9271ec6beb15ad5a02b279a2d253017` / `9615c34e30a5384f88ad08e41ac8657f1c302e61`. The Stage 9 report is retained as a historical review, not silently rewritten.

- **F1 — OPEN / CRITICAL:** Current adapter still applies one predicate set to every component; it does not separately require the five global predicates.
- **F2 — OPEN / CRITICAL:** Current result exposes an aggregate and an evaluation digest, but not the atomic predicate records and per-predicate evidence associations needed to independently reproduce the aggregate. A digest is a commitment, not a substitute for the underlying decision record.
- **F3 — PARTIALLY ADDRESSED / HIGH:** Current adapter now requires exact equality between component IDs and the caller-supplied policy set, and the digest commits to the supplied policy. The policy itself remains caller-supplied; a self-consistent digest does not authenticate a trusted policy source or asset inventory. A host-owned policy/inventory resolver remains a required external trust boundary.
- **F4 — ADDRESSED IN CURRENT SOURCE; REVERIFICATION REQUIRED:** Current adapter requires timezone-aware timestamps and tests include naive timestamp rejection.
- **F5 — ADDRESSED IN CURRENT SOURCE; REVERIFICATION REQUIRED:** Current UNKNOWN branch validates a non-null evidence reference's type; regression coverage exists.
- **F6 — PARTIALLY ADDRESSED:** New tests exercise digest changes across revision, purpose, component set, and evidence revision, but the earlier vacuous `test_result_changes_when_revision_purpose_or_component_set_changes` remains and should be replaced or removed.

Two commits after the Stage 9 baseline added UNKNOWN evidence-reference validation and additional adversarial tests. The current code also adds evidence status, exact component-set comparison, timezone validation, future-evidence rejection, and a binding digest. These are observed branch-state differences; this Stage 1 plan does not claim they were independently rerun in this turn.

## File map

- Modify: `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope.py` — typed request, policy, inventory, result and evaluator.
- Modify: `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope.py` — canonical regression/adversarial suite.
- Preserve unchanged: `eligibility_oracle.py` — pure T/F/U primitive.
- Do not integrate: `typed_envelope.py`, `test_typed_envelope.py` — duplicate non-canonical candidate.
- Create: a versioned host-policy/inventory boundary contract if Stage 2–6 establish a defensible interface.
- Create: a Stage 8 implementation receipt and Stage 9 persistence/audit receipt after implementation.

## Task 1: Separate global and component predicate inventories

**Files:**
- Modify: `eligibility_envelope.py`
- Test: `test_eligibility_envelope.py`

**Interfaces:**
- `EnvelopePolicy.required_global_predicate_names: FrozenSet[str]`
- `EnvelopePolicy.required_component_predicate_names: FrozenSet[str]`
- `EligibilityEnvelope.global_predicates: Tuple[PredicateRecord, ...]`
- `ComponentRecord.predicates` contains only the exact per-component predicate set.

- [ ] Write `test_rejects_missing_global_predicate`: omit each required global predicate in turn and assert ValueError.
- [ ] Write `test_rejects_unlisted_global_predicate`: add an unknown global predicate and assert ValueError.
- [ ] Write `test_global_unknown_remains_unknown`: all other predicates T, one global U; result U.
- [ ] Write `test_global_false_dominates_unknown`: include F and U; result F.
- [ ] Write `test_each_component_requires_exact_license_authority_pair`: missing/extra per-component predicate rejects.
- [ ] Run the new tests against the current adapter; record RED with exact failing tests.
- [ ] Implement the split global/per-component schema with exact set equality.
- [ ] Run targeted tests and full isolated suite; preserve raw output and exit codes.

## Task 2: Preserve atomic predicate-to-evidence traceability in results

**Files:**
- Modify: `eligibility_envelope.py`
- Test: `test_eligibility_envelope.py`

**Interfaces:**
- Add frozen `PredicateEvaluation` with `scope_component_id: Optional[str]`, `predicate_name`, `state`, `applicability`, `not_applicable_reason`, and `evidence_reference`.
- Add `EligibilityEnvelopeResult.predicate_evaluations: Tuple[PredicateEvaluation, ...]`.
- Keep `evaluation_digest` as a commitment over the complete normalized input/policy, not as a replacement for predicate-level data.

- [ ] Write `test_result_contains_every_global_and_component_predicate`; assert exact count and stable scope IDs.
- [ ] Write `test_result_recomputes_aggregate_from_returned_predicates`; recompute with `conjunction` and compare.
- [ ] Write `test_result_preserves_predicate_evidence_mapping`; assert each T/F/N/A item retains the exact reference and N/A reason.
- [ ] Run tests against current adapter; record RED.
- [ ] Implement immutable predicate-level result records and deterministic ordering.
- [ ] Run targeted tests and full isolated suite.

## Task 3: Define the policy and inventory trust boundary

**Files:**
- Modify: `eligibility_envelope.py` only if the Stage 2–6 decision supports a structural contract.
- Test: `test_eligibility_envelope.py`.
- Create: module policy/inventory boundary contract only after the research and dialectic stages.

**Interfaces to decide before implementation:**
- Stable `policy_id`, `policy_version`, canonical policy digest, and registry source/revision.
- Stable `inventory_id`, asset ID/revision, inventory source/revision, and canonical inventory digest.
- A host-owned resolver interface that supplies the expected policy/inventory identity from a trust-controlled source. Do not accept a digest computed solely from the same untrusted request as proof of authenticity.
- Explicit result state distinguishing `STRUCTURE_VALID` from `POLICY_AUTHENTICITY_VERIFIED`; absent a trusted resolver, authenticity remains `NOT_VERIFIED` and product integration remains blocked.

- [ ] Write substitution tests using a weak policy with the same version string and a mismatched expected trusted digest; assert rejection.
- [ ] Write inventory substitution tests for missing, extra, and wrong-revision components; assert rejection.
- [ ] Write a boundary test proving a self-computed digest alone does not mark policy authority verified.
- [ ] Do not invent a signing algorithm, key owner, registry, expiry interval, or trust root; Stage 2 research and Stage 6 synthesis must establish these or leave F3 externally blocked.
- [ ] If no authoritative host trust source is available, record F3 as BLOCKED/EXTERNAL and retain the non-authorizing adapter.

## Task 4: Replace vacuous substitution tests and verify existing hardening

**Files:**
- Modify: `test_eligibility_envelope.py`.

- [ ] Replace `test_result_changes_when_revision_purpose_or_component_set_changes` with independent changed-request assertions or remove it if fully superseded by stronger digest tests.
- [ ] Keep and rerun tests for timezone-aware timestamps, future evidence rejection, malformed UNKNOWN evidence references, revoked evidence, exact component inventory, digest stability under ordering, and digest changes across revision/purpose/component/evidence/policy changes.
- [ ] Run all primitive and envelope tests together; require zero failures.
- [ ] Run `python -m py_compile eligibility_oracle.py eligibility_envelope.py test_eligibility_oracle.py test_eligibility_envelope.py`; require exit 0.
- [ ] Fetch exact committed source/test blobs and rerun those exact contents before claiming persistence/verification.

## Task 5: Acceptance and limits

- [ ] Verify F1 global predicate completeness.
- [ ] Verify F2 result-level reproducibility from returned atomic records.
- [ ] Verify F3 only to the extent a host-owned trusted policy/inventory resolver exists; otherwise explicitly BLOCK F3 and keep product integration disabled.
- [ ] Verify F4/F5 against current committed source/tests.
- [ ] Verify F6 substitution tests mutate real inputs and assert real result changes.
- [ ] Confirm no API/result field implies legal permission or operational authorization.
- [ ] Preserve OW2-KNOW-025 as UNPROMOTED unless its separate promotion gate passes; do not promote ADAPT-OW2-030 from synthetic tests alone.
- [ ] Do not close TASK-OW2-SRC-005 while source-by-source rights, owner authority, privacy, retention, and BLK-006 evidence gates remain open.

## Stage 1 decision

Plan and preflight only. No code was modified in this stage. Next numbered stage is Stage 2 — orthogonal concept research on trusted policy distribution/registry trust anchors and exact asset-inventory provenance; do not select cryptographic trust mechanisms without primary-source evidence and a clear host trust owner.
