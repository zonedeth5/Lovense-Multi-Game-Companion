# TASK-OW2-SRC-005-REMEDIATION-001 — Stage 9 adversarial review

**Run:** 3  
**Global cycle:** 130  
**Overwatch module cycle:** 129  
**Turn:** 1  
**Stage:** 9 of 9 — post-adaptation adversarial review  
**Parent:** TASK-OW2-SRC-005 (OPEN)  
**Branch:** `community-development`  
**Status:** REVIEW_COMPLETE_WITH_IMPORTANT_FINDINGS; SYNTHETIC_SCOPE_ONLY; NOT_READY_FOR_PRODUCT_RUNTIME  
**Evidence classes:** STATIC_REVIEW + DERIVATION + prior CI OBSERVATION  
**Review target:** v2 adapter blob `e429d71712771530e859d94ac63480632eeadcea`; v2 tests blob `0a91408455b81850e70069688ed517ac4dcef931`; Stage 8 acceptance report blob `cff76d044aaf1d5ed64456b8cee94022ed935a2a`.

## 1. Review method and baseline

Read-only review of the complete v2 source and test files, approved Stage 8 plan, Stage 3 mathematical decomposition, Stage 5 prior adversarial review, Stage 6 dialectic synthesis, Stage 7 claim certification, Stage 8 acceptance report, v1 primitive, v1 compatibility CI transcript, workflow, and current task/governance records.

The Stage 8 CI evidence was independently re-read:
- Run `49741151936`, commit `4f14da064aea6561f4496cbc138b0807819a5b03`, job `153229896710`: 40 v1 tests PASS, 11 v2 tests PASS, six-module `py_compile` PASS.
- The raw CI transcript is persisted at `research/ci-results/OW2-SRC-005-STAGE8-V1-COMPATIBILITY-CI-2026-12-16.md`, blob `0c5a4ee8de41fe61c3131dc41ab19de24ce2c2e9`.
- These are prior CI observations, not tests rerun during this read-only Stage 9 review.

No code, test, workflow, or product-runtime files were modified in this review.

## 2. Strengths

1. The adapter requires exactly five global predicate names and exactly two component predicate names for every declared component; duplicate component IDs are rejected.
2. Atomic records preserve scope, scope ID, predicate name, effective T/F/U state, applicability, N/A rationale, and the exact typed evidence references.
3. The content aggregate is recomputed from the emitted atomic records rather than accepted from the caller.
4. NOT_APPLICABLE and UNKNOWN applicability conservatively map to U.
5. All four unprovisioned trust gates remain U and authorization is fixed to NOT_EVALUATED.
6. The public request has no direct policy, resolver, inventory-completeness, or trust-state injection fields.
7. The digest binds asset/revision, purpose, evaluation timestamp, component identities, predicate input/effective states, applicability, and typed evidence fields; the tested input-order and evidence-reference-order permutations produce the same digest.
8. v1 source and test blobs remain unchanged; Stage 8 compatibility CI passes.

## 3. Important findings

### S9-001 — Evidence timestamp and declared revocation are not enforced in v2

**Files:** `eligibility_envelope_v2.py:38-46, 57-63, 172-176`; v2 tests `test_eligibility_envelope_v2.py`.

- `_timestamp` verifies parseability and timezone presence, but the v2 evaluator never compares an evidence reference's `observed_at` against request `evaluated_at`. A timezone-aware evidence timestamp later than the evaluation time is accepted.
- `EvidenceReference` permits status `REVOKED`, but `_effective_state` ignores evidence-reference status. A predicate supplied as T with a typed REVOKED reference remains T in the emitted atomic record and may make content eligibility T.
- The unchanged v1 suite explicitly tests rejection of future evidence timestamps and rejection of revoked evidence supporting T/F (CI transcript test names `test_evidence_observed_after_evaluation_is_rejected` and `test_revoked_evidence_cannot_support_true_or_false`). The new v2 suite has no corresponding tests.

**Why it matters:** v2 accepts states that the previous typed adapter's contract rejected. The result is still untrusted (trust gates U), but the content aggregate can mislead downstream readers if they treat it as more than a caller-supplied synthetic calculation.

**Required disposition:** Before broader use, add explicit tests and choose conservative behavior: reject future-dated references; reject or map explicitly REVOKED support to U. Do not invent a maximum age or infer evidence truth. Caller-declared CURRENT must remain descriptive and must never establish freshness or authenticity.

### S9-002 — Returned atomic evaluation order is not canonical

**Files:** `eligibility_envelope_v2.py:203-248, 275-302, 322`; `test_eligibility_envelope_v2.py:165-177, 210-231`.

- The digest payload sorts effective evaluations, components, predicates, and evidence references.
- The returned `predicate_evaluations` tuple is assembled in caller input order and returned without sorting.
- The permutation test asserts digest equality only; it does not compare returned atomic-record ordering.

**Why it matters:** Stage 3 §6 requires the complete sorted set of atomic records and states that input order must not change a canonical result/digest. The digest is canonical, but the returned result sequence is not. Two semantically equivalent requests can return different record sequences.

**Required disposition:** Sort the final atomic records by a documented stable key such as `(scope, scope_id, predicate_name)` before both digest construction and return. Add a test comparing the complete returned record sequence across global, component, predicate, and evidence permutations.

### S9-003 — Digest does not explicitly bind a schema/baseline version

**Files:** `eligibility_envelope_v2.py:203-257, 308-310`.

- The canonical payload includes request/result fields and fixed trust gates, but no explicit adapter schema identifier/version or predicate-baseline version.
- The module filename implies v2, but the digest itself is not self-describing and cannot distinguish otherwise identical payloads evaluated under a later schema version if the same fields and outputs are retained.

**Why it matters:** Stage 3 §6 requires schema and policy identity context in the result and digest; Stage 6 §5 calls for binding schema version and policy identity. Without a schema-version field in the canonical payload, cross-version digest interpretation depends on external commit/path provenance.

**Required disposition:** Add an explicit schema/baseline identifier to the canonical digest domain and returned metadata before any cross-version persistence or interchange. Keep this separate from authenticity: a version string is identity metadata, not proof of trusted distribution.

### S9-004 — Component-inventory rejection cases are under-tested

**Files:** `test_eligibility_envelope_v2.py:83-110`; implementation `eligibility_envelope_v2.py:268-292`.

The test named `test_missing_extra_duplicate_and_empty_records_are_rejected` exercises global missing/extra/duplicate predicates and component empty/missing predicates. It does not directly test:
- extra component predicate;
- duplicate component predicate;
- duplicate component ID;
- empty component inventory.

The implementation contains guards for these conditions, so this is a regression-coverage gap rather than a demonstrated failing path.

**Required disposition:** Add one focused test per case and ensure the error is raised before a partial result/digest can be emitted.

## 4. Trust-boundary limitation — not a Stage 8 synthetic failure, but a production blocker

The package-owned predicate constants are module attributes and can be rebound by arbitrary code executing in the same Python process. More generally, same-process hostile code can monkeypatch the evaluator itself. Therefore this module is not a security boundary against malicious in-process code.

This is not repaired by renaming constants with a leading underscore. The production boundary must rely on a trusted package/distribution path and a host-controlled composition boundary; where callers are genuinely untrusted code, isolate the evaluator in a process or service they cannot mutate. Stage 6 already states that package immutability is relative to a reviewed release and that host trust/bootstrap remains external.

F3 remains EXTERNALLY_BLOCKED. No host trust owner, trusted registry/bootstrap, resolver identity, inventory producer/attester, trusted applicability authority, or source-owner authority has been identified. All trust gates remain U. No production resolver should be fabricated to close this gap.

## 5. Behaviors considered and set aside

- Legal ownership, licensing, and source-owner authority: outside this adapter review; no authoritative source is provisioned.
- Evidence truth, authenticity, and independent freshness: outside the synthetic adapter; caller labels are not trusted evidence.
- Maximum evidence age, expiry interval, revocation propagation, and trusted-clock policy: no policy owner or threshold selected; do not invent one.
- Inventory completeness and authoritative subject binding: externally blocked by missing producer/attester and trust owner.
- Production resolver, registry, key bootstrap, signature verification, and package release trust: design dependencies only; not implemented.
- Live game, provider/account/network, bridge, device, actuation, and product-runtime integration: explicitly prohibited for this task's review scope.

## 6. Assessment

**Ready to merge for product-runtime or trust-enforcement use? NO.**

**Acceptable as an isolated synthetic research adapter? YES, with the documented limitations and no downstream interpretation as trusted eligibility or permission.**

**Review disposition:** Stage 9 adversarial review is complete with four important findings and one production trust-boundary limitation. Stage 8 remains complete only for its approved synthetic schema/traceability acceptance boundary. This review does not revoke the Stage 8 test result; it narrows the readiness claim and identifies hardening required before broader use.

## 7. Required follow-up

One bounded next action: implement tests-first v2 hardening for S9-001 and S9-002, then add component adversarial tests for S9-004. Add schema-version digest binding (S9-003) before cross-version persistence. Keep the module synthetic-only, preserve v1 unchanged, keep all trust gates U, and keep authorization NOT_EVALUATED.

**Claims:** NO_NEW_SCIENTIFIC_CLAIM. `OW2-KNOW-025` remains UNPROMOTED; `ADAPT-OW2-030` remains PARTIALLY_IMPLEMENTED / NOT_PROMOTED. Parent `TASK-OW2-SRC-005` remains OPEN.
