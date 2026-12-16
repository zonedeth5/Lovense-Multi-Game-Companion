# Stage 8 F7 — Nested-Record Boundary Correction and Exact-Commit Verification

**Run:** 6  
**Global cycle / Overwatch module cycle / turn:** 159 / 158 / 1  
**Worker:** ChatGPT / Manual Integrated Coding Agent (MOD-OW2)  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001 — F7 only  
**Branch:** community-development

## Scope and preflight

The user-approved F7 scope covers only:
- `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py`
- `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`

OW2-BLK-007 is resolved only for this bounded source/test scope. OW2-BLK-006 remains an external evidence gate for real/private assets, rights, evidence truth, training, production, and live-use claims. F8/F9, parent-task expansion, product integration, live game/provider/account/network, bridge, device, and actuation are excluded.

## Root-cause evidence

The exact test-only commit `a565ce736937cbf728e1c3606b48efb165824383` placed five nested-record regressions inside the test class and before the `unittest.main()` guard. The preceding commit `91ead71b5b3fcff96574688473af2e298bc96f1b` had placed those methods below the guard; its green workflow did not discover the regressions and is not counted as evidence for them.

The corrected exact-revision RED was observed in:
- Actions run `49788334801`, job `153389136092`
- Actions run `49788334770`, job `153389136382`

The v2 suite ran 44 tests and produced four expected assertion failures plus one error. The failures established that EvidenceReference subclasses were accepted by PredicateInput, PredicateInput subclasses by ComponentInput and EnvelopeRequest, and nested subclasses survived evaluator revalidation. The stateful EvidenceReference subclass reached canonical evidence sorting and raised its custom RuntimeError. The v1 compatibility suite passed 40/40 in run `49788334801`. Compile was skipped after the v2 RED. Test blob: `b6a1c8a2246005930e2347407c7249cfa84215f3`.

## Minimal source correction

The existing exact built-in-string check for `EvidenceReference.status` was retained. Four permissive nested-record checks were changed to exact concrete-type checks:
- PredicateInput requires `type(ref) is EvidenceReference`.
- ComponentInput requires `type(item) is PredicateInput`.
- EnvelopeRequest requires `type(p) is PredicateInput` for global predicates.
- EnvelopeRequest requires `type(c) is ComponentInput` for components.

The evaluator already re-runs these constructor invariants at its boundary, so the same exact-type predicates also reject low-level post-construction nested-record substitution before sort-key reads. No new layer, dependency, snapshot mechanism, bridge path, or device capability was added.

**Source commit:** `e8ef7c111ad5a3bcd521116db2cfe1f994b675aa`  
**Source blob:** `1b033b3db3953b54d1e3946f98dfa42bcbbf07f4`  
Exact commit fetchback verified; all four exact-type guards present.

## Exact-commit GREEN evidence

Both Actions workflows ran on exact source-fix commit `e8ef7c111ad5a3bcd521116db2cfe1f994b675aa` and completed successfully:

- Run `49788477511`, job `153389626241`: v1 compatibility 40/40; v2 contract 44/44; v1/v2 compile passed.
- Run `49788477599`, job `153389626741`: combined targeted suite 56/56; compile passed.

Raw job logs were fetched and inspected. These are OBSERVATION from synthetic/offline Python 3.12.16 GitHub Actions, not empirical game, bridge, rights, or production evidence.

## Disposition

- Nested-record type rejection and evaluator revalidation: **GREEN_VERIFIED** on the exact source-fix commit.
- Status-string comparator guard: previously GREEN_VERIFIED on exact commit `7d201d21da02158aa4f5d985e95e3a0e9aed882e`.
- F7 overall: **OPEN / ACCEPTANCE_NOT_PASSED** pending explicit reconciliation of the remaining canonical permutation-invariance acceptance cases and any residual mutation boundary.
- No checklist acceptance checkbox changed; no claim promoted.
- OW2-KNOW-028 remains certified bounded DERIVATION + STATIC_REVIEW and unpromoted. ADAPT-OW2-033 remains proposed / not promoted.
- NO_NEW_SCIENTIFIC_CLAIM. No new process adaptation.
- Runtime latency, memory, CPU, allocation, I/O, synchronization, and benchmark effects remain NOT_MEASURED.

## Next bounded action

Audit the existing exact-revision tests for full permutation-invariance coverage across evidence references, predicate order, component order, returned atomic evaluation order, and digest stability. Add only a missing F7 test in the approved test file, observe exact-commit RED before any further source change, and keep F8/F9 excluded.
