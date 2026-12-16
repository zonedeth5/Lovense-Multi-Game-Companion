# TASK-OW2-SRC-005-REMEDIATION-001 — Stage 5 adversarial review

**Run:** 3  
**Global cycle:** 121  
**Overwatch module cycle:** 120  
**Turn:** 1  
**Stage:** 5 of 9 — Adversarial review  
**Parent task:** TASK-OW2-SRC-005 (OPEN)  
**Branch:** `community-development`  
**Status:** REVIEW_COMPLETE; F1/F2/F3 REMAIN OPEN; F4/F5/F6 STRUCTURAL CHECKS PASS; ACCEPTANCE NOT PASSED  
**Evidence classes:** OBSERVATION + DERIVATION; static source/test review and separately reported synthetic CI  
**Scope:** Canonical Stage 4 adapter and tests only. No production implementation, real assets, live game, provider, account, network, bridge, or device access.

## 1. Inputs and exact identities

- Stage 3 mathematical decomposition: `1ba3871c38f8cf2a9d7b5b323b2fe8baeb5eee20`.
- Canonical adapter: `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope.py`, blob `ad9c5583e9271ec6beb15ad5a02b279a2d253017`.
- Canonical Stage 4 tests: `modules/overwatch-2/research/eligibility-oracle/test_stage4_contract.py`, blob `8dcbaacf034508faf9d7cab3bce96a88fcb39d6e`.
- Stage 4 reported result transcript: `b83c8f1aa8e2c1878da18398e416dcb9cbf68c43`; 13 tests, 8 passed, 5 expected interface failures, 0 errors; compile exit 0.
- Supplemental reference model: `modules/overwatch-2/research/test_remediation_stage4_reference_model.py`, blob `fcb84ea0b52f3f29722997512e9c8f95cffddb79`.
- Supplemental CI workflow: `.github/workflows/ow2-remediation-stage4.yml`, blob `2c1b538fc0f9669d7426c53354871a331b45169f`.
- Supplemental Actions run: `49735253610`, job `153210696447`; Python 3.12 compile passed and 18/18 reference-model tests passed. This run validates only the supplemental model, not the canonical adapter.

## 2. Findings

### F1 — Global predicate schema absent — OPEN / HIGH

The canonical `EnvelopePolicy` has one `required_predicate_names` set and the request has only component records. There is no distinct five-predicate asset-global set or global predicate record collection. The current adapter can therefore return a positive aggregate when every supplied component predicate is T even though the five global conditions are absent from the request.

**Counterexample:** Construct a policy requiring only `license` and `authority`, provide the exact declared components, and provide T for both predicates on each component. No global identity, platform-access, privacy/publicity, retention, or purpose-scope record is required by the current schema. The evaluator can return `eligibility=T` over an incomplete domain.

**Disposition:** Confirmed structural acceptance gap. The five global predicates and two component predicates must be separately represented and mandatory. Do not infer that a seven-type label means seven total instances when there are multiple components.

### F2 — Atomic result/evidence traceability absent — OPEN / HIGH

The request contains predicate-to-evidence associations, but `EligibilityEnvelopeResult` returns only one aggregate `eligibility`, a deduplicated `evidence_ids` tuple, and a deduplicated `evidence_references` tuple. It does not return a predicate evaluation record keyed by scope, scope ID, and predicate name.

**Counterexample:** Reuse the same evidence reference for several predicates, or swap two evidence references between predicates while preserving the same deduplicated evidence set. The result's evidence index does not identify which evidence supports which predicate. The digest binds the request internally but is not reversible and cannot substitute for an inspectable atomic result set.

**Disposition:** Confirmed structural acceptance gap. Return every atomic state, applicability, scope, predicate identity, rationale, and exact evidence association; independently recompute the content aggregate from those returned records.

### F3 — Policy/inventory authority and completeness remain caller-controlled — OPEN / CRITICAL

The evaluator accepts an `EnvelopePolicy` object directly from its caller. It checks matching schema/policy version strings and equality between the request component IDs and `policy.required_component_ids`. Those checks establish internal consistency only. The policy object has no policy ID, canonical policy digest, trust-root reference, resolver identity/revision, or separately sourced authenticity state. The inventory has no inventory identity, producer/attester, provenance, or independently justified completeness state.

**Counterexample A — policy substitution:** A caller constructs a new policy with the same schema/policy version labels but a smaller `required_component_ids` set or weaker `required_predicate_names`. The caller then constructs an envelope matching that weaker policy. Version-string equality and set equality can both pass. No host-controlled resolver or immutable baseline rejects the substitution.

**Counterexample B — incomplete inventory:** A caller omits a relevant component from both the envelope and its own policy's required set. Exact set equality passes even though the declared inventory may be incomplete for the exact asset revision.

**Counterexample C — N/A false certification:** `PredicateRecord` maps NOT_APPLICABLE to T when the caller supplies a non-empty reason and an `EvidenceReference` labelled CURRENT. Stage 3 explicitly states that a caller-declared CURRENT status and reason do not prove a trusted applicability decision. No policy-defined applicability rule or independently trusted scope decision is checked.

**Disposition:** Critical trust-boundary gap remains. Apply user-directed GK-005: immutable package-owned baseline schema and mandatory predicates plus host-controlled resolution of concrete policy instances from a separately provisioned trusted registry. The host trust owner, resolver, trusted root, inventory producer, and attester remain unidentified; do not invent them. Until those trust inputs exist, their states remain U. A digest is an integrity commitment, not authenticity, authority, truth, completeness, or permission.

### F4 — Timezone-naive timestamps — STRUCTURAL CHECK PASS

The current adapter's `_timestamp` rejects parsed timestamps without timezone information. The Stage 4 test `test_timezone_naive_evidence_is_rejected` covers this behavior.

**Limit:** This does not establish a freshness-age policy or canonical UTC normalization. The project has not selected a maximum evidence age. Keep freshness policy deferred rather than inventing a threshold.

### F5 — Malformed UNKNOWN evidence reference — STRUCTURAL CHECK PASS

For UNKNOWN applicability, the current `PredicateRecord` permits no evidence reference or a typed `EvidenceReference`; a non-null object of another type is rejected. The Stage 4 malformed-reference test covers a string supplied in place of the typed reference.

**Limit:** This is type validation, not verification of evidence truth, source authority, or freshness.

### F6 — Vacuous substitution test — TARGETED TEST REPLACED

The current Stage 4 mutation test evaluates changed request objects and compares their returned digests with the baseline. It changes asset revision, purpose under an expanded policy, component inventory under an expanded policy, and evidence identity/revision. The permutation test reverses component and predicate order and asserts digest invariance.

**Disposition:** The prior vacuous-test defect is addressed for these tested mutations. This does not prove all semantically relevant policy/inventory/trust fields are bound; F3 remains open.

## 3. Supplemental reference-model cross-check

The new supplemental model has 18 tests and passed its GitHub Actions run. It provides useful executable checks for:
- five global predicate types plus two component-scoped predicate types per component;
- exact inventory matching and duplicate rejection;
- exhaustive seven-value strong-Kleene conjunction;
- separate content and caller-provided trust-gate aggregation;
- atomic output preservation and aggregate recomputation;
- UNKNOWN evidence-reference type validation;
- timezone-aware timestamp parsing/UTC normalization;
- order-invariant digest and selected input mutations;
- fixed `authorization=NOT_EVALUATED`.

It is **not** the canonical adapter, does not import or execute the canonical adapter, and does not close F1/F2/F3. In particular, its `policy` and `trust` arguments are caller-supplied dictionaries; a caller can set trust gates to T. Its N/A test uses a caller-supplied boolean `na_trusted`. These are specification fixtures, not a host trust resolver or trusted evidence path. Treat the 18/18 result as synthetic reference-model verification only.

## 4. Test adequacy and residual counterexamples

1. **Policy identity mutation is not policy authenticity.** A changed digest when a policy field changes demonstrates binding, not authority.
2. **Declared inventory equality is not completeness.** The required set and supplied set can be jointly incomplete.
3. **N/A is a trust-sensitive positive state.** A caller-supplied reason and CURRENT label cannot establish that the predicate is genuinely out of scope.
4. **Aggregate result is not independently auditable.** A digest cannot reconstruct the predicate-to-evidence mapping.
5. **Freshness is not fully specified.** Rejecting future timestamps and naive timestamps does not define expiry, revocation freshness, or maximum age; no threshold should be invented.
6. **Positive trusted eligibility must not imply operation permission.** Keep authorization fixed to NOT_EVALUATED, including after all synthetic trust gates are T.

## 5. Acceptance disposition

| Finding | Stage 5 disposition | Required next work |
|---|---|---|
| F1 | OPEN | Implement separate mandatory global and component predicate schemas/records. |
| F2 | OPEN | Implement atomic result records with exact predicate-to-evidence links and recomputation. |
| F3 | OPEN / CRITICAL | Define host resolver and trusted inventory boundary; preserve U until actual trust owner and producer are provisioned. |
| F4 | STRUCTURAL CHECK PASS | Retain timezone-aware validation; freshness policy remains deferred. |
| F5 | STRUCTURAL CHECK PASS | Retain UNKNOWN reference type validation; evidence truth remains unverified. |
| F6 | TARGETED TEST FIXED | Retain non-vacuous mutation and permutation tests; extend after schema/trust model is versioned. |

**Overall:** Stage 5 review complete; TASK-OW2-SRC-005-REMEDIATION-001 remains IN_PROGRESS; parent TASK-OW2-SRC-005 remains OPEN; acceptance NOT_PASSED. No canonical adapter changes. No new scientific claim. OW2-KNOW-025 remains UNPROMOTED. ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / NOT_PROMOTED.

## 6. Process and safety record

- The Stage 5 sign-in was already present before this continuation. Its shared-read receipt and issue-scoped preflight were appended after the two supplemental Stage 4 model/CI files had been committed. This is a sequencing deviation; the files are preserved and explicitly noncanonical.
- No additional code or tests were changed during the Stage 5 review.
- No real/private assets, personal data, live game, game account, provider, network traffic, bridge, device, or actuation was accessed.
- Rights, source-owner authority, evidence truth, and live-use permission remain UNKNOWN / UNREVIEWED. No permission is inferred.
- Runtime, memory, latency, storage, and production overhead are NOT_MEASURED.

## 7. Next stage

**Stage 6 of 9 — dialectic synthesis:** compare the competing trust-boundary designs (caller-supplied policy, embedded immutable baseline, host-resolved policy, and the user-selected hybrid), preserve unresolved host trust-owner/inventory-producer dependencies, and synthesize only the design choices supported by the current evidence. No implementation in Stage 6.
