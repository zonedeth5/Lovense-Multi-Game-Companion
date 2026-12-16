# Stage 8 F7 permutation-invariance verification — 2026-12-16

## Scope and disposition

- Run 6 / Global Cycle 162 / Overwatch Module Cycle 161 / Turn 1.
- Task: `TASK-OW2-SRC-005-REMEDIATION-001`; pointer `OW2-PTR-F7-COMPARATOR-BOUNDARY-001`.
- Scope: F7 only; exact approved synthetic v2 adapter source/test paths. No F8/F9, parent-task expansion, product integration, real/private assets, training, live game/provider/account/network, bridge, device, or actuation.
- Result: combined permutation-invariance test and exact-commit CI are GREEN_VERIFIED. No source change was made in this turn.

## Exact revision and CI evidence

- Test-only commit: `34670239383d9abd6032a57e19e64a0efa2c7a96`.
- Test blob: `7faf9ed49bee8a98d217a4c166c4f3b5b678d4c1`.
- Source blob unchanged: `1b033b3db3953b54d1e3946f98dfa42bcbbf07f4`.
- New regression: `test_digest_and_returned_evaluations_are_invariant_under_combined_multi_axis_permutation`. It reverses multi-reference evidence at global and component scopes, global predicate order, component order, and component-predicate order; it compares the digest and complete returned atomic evaluation records and checks canonical evidence ordering.
- GitHub Actions run `49792197864`, job `153402372382`, “OW2 Eligibility Oracle Targeted Tests”: SUCCESS. Raw log confirms 57 tests ran and OK; `python -m py_compile eligibility_oracle.py eligibility_envelope_v2.py` completed successfully.
- GitHub Actions run `49792191004`, job `153402347239`, “OW2 eligibility envelope v2 contract tests”: SUCCESS. Raw log confirms v1 compatibility 40/40, v2 contract 45/45, and `python -S -m py_compile` across v1/v2 source and test modules completed successfully.
- Both runs are associated with the exact test-only commit. The new regression name appears in both raw logs. Logs and job step summaries were fetched and inspected.

## Residual mutation-boundary review

- Static review of source blob `1b033b3db3953b54d1e3946f98dfa42bcbbf07f4` confirms exact built-in string validation for the evidence sort-key fields and exact built-in `EvidenceReference.status` validation.
- Construction and evaluator revalidation enforce exact concrete `EvidenceReference`, `PredicateInput`, and `ComponentInput` types before nested evidence sorting. The evaluator revalidates the request graph before evaluation/canonicalization.
- The accepted threat boundary remains the one documented in the F7 authorization preflight: this adapter does not claim protection against arbitrary same-process code, concurrent mutation, or unrestricted low-level mutation of exact built-in instances. No snapshot architecture or broader mutation-hardening scope is inferred or added.
- This is a scoped static review, not a proof against arbitrary Python runtime interference. No benchmark or runtime performance measurement was performed.

## Claims, safety, and acceptance

- New scientific claim: `NO_NEW_CLAIM`. Existing `OW2-KNOW-028` remains certified as a bounded derivation/static review and unpromoted; `ADAPT-OW2-033` remains proposed and unpromoted.
- Process adaptation: `NO_NEW_PROCESS_ADAPTATION`; no reusable workflow-quality or efficiency gain was measured.
- Runtime/resource overhead: `NOT_MEASURED`.
- Evidence class: `OBSERVATION` from exact-commit CI logs plus `STATIC_REVIEW` of the current source boundary.
- F7 permutation regression: `GREEN_VERIFIED`. Nested-record boundary slice: prior exact-commit GREEN remains valid. Overall parent remediation acceptance and checklist state are not silently changed by this test-only verification; no acceptance checkbox was modified in this turn.
- Rights and trust gates remain `UNKNOWN / DEFERRED`; live-use authorization remains `NOT_EVALUATED`; `OW2-BLK-006` remains active for real/private assets, rights, truth, training, production, and live use.

## Next bounded action

Proceed to Stage 9 persistence and recursive audit: reconcile the F7 evidence against the active checklist/queue/handoff, perform the required structural audit, and update/fetch back the complete root YAML footer as the final repository action. Do not touch F8/F9.
