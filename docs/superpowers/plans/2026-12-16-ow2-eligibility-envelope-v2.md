# OW2 Synthetic Eligibility Envelope v2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an offline-only, versioned v2 eligibility adapter that closes the synthetic schema/traceability gaps F1 and F2 while keeping all unprovisioned trust states U and authorization NOT_EVALUATED.

**Architecture:** Preserve the current v1 adapter and its tests unchanged. Add a self-contained v2 module with a package-owned fixed baseline of five global predicate types and two component predicate types, immutable atomic evaluation records, independent content-aggregate recomputation, and a deterministic digest. Since the host trust owner, registry/resolver, inventory producer/attester, and trusted applicability authority remain unidentified, v2 must not accept caller-supplied trust states or resolver objects; policy authenticity, inventory authenticity, inventory completeness, and subject binding remain U. NOT_APPLICABLE remains effectively U.

**Tech Stack:** Python standard library; existing pure `eligibility_oracle.conjunction`; `unittest`; no new dependencies.

**Spec:** `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE3-MATHEMATICAL-DECOMPOSITION-2026-12-16.md` §§3–7, 9–10; `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE6-DIALECTIC-SYNTHESIS-2026-12-16.md` §§4–7; `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE7-CLAIM-CERTIFICATION-2026-12-16.md` §§3–7; user-selected GK-005 in `docs/governance/SHARED_AGENT_KNOWLEDGE.md`.

## Global Constraints

- Offline/synthetic inputs only; no real/private assets, live game/provider/account/network, bridge, device, or actuation.
- Preserve v1 source/tests and existing history; v2 is additive and not integrated into the product runtime.
- Required global predicate types are exactly: `asset_identity`, `platform_permission`, `privacy_subject_constraints`, `retention_deletion`, `purpose_scope`.
- Required component predicate types are exactly: `license_permission`, `grantor_authority`, for each declared component.
- For m declared components, preserve n(m)=5+2m atomic evaluations; reject missing, extra, duplicate, or malformed required records.
- Each atomic result preserves scope, scope ID, predicate name, effective T/F/U state, applicability, N/A rationale, and exact typed evidence references.
- Independently recompute content eligibility from returned atomic records; reject any mismatch.
- No caller-supplied policy object, trust state, inventory-completeness assertion, resolver, or authority setter may establish trust.
- Policy authenticity, inventory authenticity, inventory completeness, and subject binding remain U until an actual separately provisioned trust process exists; no such process is selected or implemented here.
- NOT_APPLICABLE must remain effectively U without trusted applicability authority, even when a reason and caller-labelled CURRENT evidence reference are supplied.
- `authorization` is fixed to `NOT_EVALUATED` on every result path.
- No legal-rights, evidence-truth, production, live-use, or operational-authorization conclusion is in scope.

## Review Focus

1. Caller omits or adds one global predicate while all component predicates are T; validation must reject the incomplete/altered schema.
2. One component omits or duplicates a required component predicate; validation must reject it without borrowing another component's result.
3. Caller marks a predicate NOT_APPLICABLE with a reason and CURRENT label; effective state must remain U.
4. Caller attempts to pass or mutate trust states; the public v2 API must expose no such input and results must retain U trust states.
5. Reordered inputs must preserve the digest, while changes to asset revision, purpose, predicate state, component identity, or evidence association must change it.

---

### Task 1: Add v2 contract tests

**Files:**
- Create: `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`
- Test against: `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py` (not yet present)

**Interfaces:**
- Import the intended v2 request, predicate, component, evidence, and evaluation API from `eligibility_envelope_v2`.
- Expected result fields: `content_eligibility`, `trusted_eligibility`, `policy_authenticity`, `inventory_authenticity`, `inventory_completeness`, `subject_binding`, `predicate_evaluations`, `evaluation_digest`, and `authorization`.

- [ ] **Step 1: Write tests for fixed global/component predicate inventories and per-component completeness.** Assert missing, extra, duplicate, and empty required records are rejected.
- [ ] **Step 2: Write tests for atomic traceability and independent aggregate recomputation.** Use literal expected records and verify exact evidence references remain attached to their original scope/predicate.
- [ ] **Step 3: Write tests for conservative applicability and trust.** N/A remains U; all four trust fields remain U; trusted eligibility cannot become T from caller data; authorization remains NOT_EVALUATED.
- [ ] **Step 4: Write tests for deterministic binding.** Input permutations preserve the digest; asset revision, purpose, component, predicate, and evidence mutations change it.
- [ ] **Step 5: Run the v2 test module to verify RED.**

Run from `modules/overwatch-2/research/eligibility-oracle`:
`python -S -m unittest -v test_eligibility_envelope_v2`

Expected: import/API failures because the v2 module and contract are not implemented; no syntax errors in the test file.

### Task 2: Implement the minimal v2 adapter

**Files:**
- Create: `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py`
- Test: `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`

**Interfaces:**
- Define immutable typed inputs for evidence references, predicate inputs, component inputs, and the envelope request.
- Define immutable `PredicateEvaluation` output records with `scope`, `scope_id`, `predicate_name`, `state`, `applicability`, `not_applicable_reason`, and `evidence_references`.
- Define `evaluate_envelope_v2(request)` returning the required separate content/trust fields and deterministic digest.
- Use the package-owned predicate-name constants; do not accept a policy object or trust-state values.

- [ ] **Step 1: Implement strict typed input validation and fixed predicate inventories.**
- [ ] **Step 2: Normalize applicability; map NOT_APPLICABLE and UNKNOWN to effective U.**
- [ ] **Step 3: Build canonical atomic result records with exact evidence associations.**
- [ ] **Step 4: Recompute content eligibility from atomic records and calculate trusted eligibility using fixed U trust gates.**
- [ ] **Step 5: Canonically serialize the full normalized request/result binding and calculate SHA-256.**
- [ ] **Step 6: Run the v2 tests to verify GREEN.**

Run:
`python -S -m unittest -v test_eligibility_envelope_v2`

Expected: every v2 contract test passes.

### Task 3: Verify compatibility and preserve evidence boundaries

**Files:**
- No v1 source/test modifications.
- Add a raw test transcript only after the exact test command has run.

- [ ] **Step 1: Run the pure primitive regression suite.** Record exact test count/result; do not conflate it with v2 coverage.
- [ ] **Step 2: Compile v2 source and tests.** Run `python -S -m py_compile eligibility_envelope_v2.py test_eligibility_envelope_v2.py`.
- [ ] **Step 3: Confirm v1 files are unchanged by comparing their fetched Git blob identities before and after the v2 work.**
- [ ] **Step 4: Record that full repository CI, host trust resolution, real assets, evidence truth, rights, and live validation remain NOT_RUN/UNKNOWN/BLOCKED.**
- [ ] **Step 5: Commit the v2 source, tests, and raw transcript as additive files; exact-fetch every changed path.**

## Acceptance Boundary

Stage 8 may be reported complete only for the additive synthetic v2 schema/traceability adaptation if all v2 tests and compile checks pass, v1 blobs remain unchanged, atomic records independently reproduce the content aggregate, trust states remain U, and authorization remains NOT_EVALUATED. F3 remains externally blocked; Stage 9 adversarial review is still required. No claim promotion or product-runtime integration is authorized by this plan.
