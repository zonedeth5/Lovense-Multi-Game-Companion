# OW2-SRC-005 — Stage 4: Synthetic eligibility oracle verification

**Run:** 2  
**Global cycle:** 110  
**Overwatch module cycle:** 109  
**Stage:** 4 of 9 — Technical verification  
**Task:** TASK-OW2-SRC-005  
**Status:** COMPLETE for the synthetic truth-table oracle; NOT_IMPLEMENTED in the application; NOT_PROMOTED  
**Evidence class:** SIMULATION / deterministic synthetic test  
**Branch:** community-development

## Scope and blocker preflight

The Stage 4 scope is limited to a pure function over synthetic evidence labels T, F, and U. No asset was accessed, downloaded, processed, annotated, licensed, trained on, redistributed, or used for production.

Pointer: OW2-PTR-TASK-OW2-SRC-005. Current blocker snapshot:
- OW2-BLK-001 USER_DECISION_PENDING — NOT_RELEVANT to this isolated truth-table oracle; concerns a separate MatchingGraphInputBoundary plan.
- OW2-BLK-002 USER_DECISION_PENDING — NOT_RELEVANT; concerns a separate search cap.
- OW2-BLK-003 RESOLVED — TRACEABILITY_RECONCILED; no longer blocks this bounded oracle.
- OW2-BLK-004 EVIDENCE_PENDING — NOT_RELEVANT; concerns a separate user-reported script run.
- OW2-BLK-005 NOT_RUN_OR_NOT_RECORDED — RELATED_NOT_BLOCKING; concerns a different matching oracle. This Stage 4 run independently records its own exact synthetic results.
- OW2-BLK-006 EXTERNAL_EVIDENCE_GATE — CONSTRAINS any claim about annotation truth, real assets, or transfer; not required for a synthetic logic check.

Decision: PROCEED_WITH_LIMITS. Rights remain UNKNOWN / DEFERRED. No live game, account, provider, bridge, or device was accessed.

## Test-first record

A failing test suite was executed against a placeholder implementation before the logic was written. It reported 6 assertion failures and 3 errors, including an incorrect conjunction result and missing decision behavior. The placeholder was then replaced with the minimal implementation.

## Implemented behavior

- Strong-Kleene finite conjunction: F if any input is F; T only if all inputs are T; otherwise U.
- Empty input, invalid states, missing values, and invalid predicate names are rejected.
- An operation is permitted only when the aggregate eligibility state is T.
- U is preserved as INSUFFICIENT_EVIDENCE, not coerced to F or T.
- F is preserved as CONTRADICTED.

## Exact verification

Command: `python -m unittest -v`  
Environment: Python 3.13.  
Result: PASS — 7 tests, 0 failures, 0 errors.

The exhaustive test enumerated all 3^7 = 2,187 input combinations and checked each against the conjunction definition.

Command: `python -m py_compile eligibility_oracle.py test_eligibility_oracle.py`  
Result: PASS — no syntax errors.

## Files

- `eligibility_oracle.py` — pure synthetic decision oracle.
- `test_eligibility_oracle.py` — seven deterministic tests, including all 2,187 seven-predicate combinations.
- Test execution was performed in an isolated local temporary workspace before repository publication. Repository fetchback is required before claiming persistence.

## Limitations

This verifies the truth-table implementation only. It does not verify correctness of rights evidence, asset identity, license applicability, grantor authority, platform access, privacy, retention, purpose classification, or any real asset's eligibility. The function is not wired into the application or any acquisition pipeline.

## Next

Stage 5 of 9 — adversarial review of predicate omission, NOT_APPLICABLE handling, mapping integrity, and malformed decision records. Preserve the synthetic-only boundary.
