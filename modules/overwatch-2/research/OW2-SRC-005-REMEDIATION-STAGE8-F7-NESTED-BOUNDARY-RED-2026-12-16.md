# OW2-SRC-005 Remediation — Stage 8 F7 Nested-Record Boundary RED

- **Run:** 6
- **Global cycle:** 159
- **Overwatch module cycle:** 158
- **Turn:** 1
- **Stage:** 8 of 9 — Architecture Adaptation
- **Task:** `TASK-OW2-SRC-005-REMEDIATION-001`, F7 only
- **Pointer:** `OW2-PTR-F7-COMPARATOR-BOUNDARY-001`
- **Disposition:** **EXPECTED RED VERIFIED; SOURCE FIX NOT STARTED; F7 ACCEPTANCE OPEN.**
- **Branch:** `community-development`
- **Test-only commit:** `a565ce736937cbf728e1c3606b48efb165824383`
- **Test blob:** `b6a1c8a2246005930e2347407c7249cfa84215f3`
- **Source blob at test commit:** `94fa0b94173fb795d77b5697818ca00fd0be5576` (unchanged)

## 1. Scope and authorization

The user previously authorized the exact F7-only two-file scope in response to the implementation authorization preflight: synthetic v2 adapter source and its test file; exact concrete nested-type validation and status comparator validation; tests-first RED; minimal implementation; exact-revision v2/v1 and compile verification. This turn changed only the test file. F8/F9, parent-task expansion, product integration, real/private data, live game/provider/account/network, bridge, device, and actuation remain excluded.

## 2. Test-first changes

Added five regressions to `test_eligibility_envelope_v2.py`:

1. `test_predicate_input_rejects_evidence_reference_subclasses`
2. `test_component_input_rejects_predicate_input_subclasses`
3. `test_envelope_request_rejects_nested_predicate_and_component_subclasses`
4. `test_evaluator_revalidates_exact_nested_record_types_after_frozen_bypass`
5. `test_stateful_evidence_reference_subclass_is_rejected_before_sort_key_read`

The fifth test models a stateful `__getattribute__` implementation that returns an ordinary built-in string during initial validation and a comparator-overriding string subclass on a later canonical sort-key read. It deliberately mutates a frozen request graph with `object.__setattr__` to exercise evaluator-boundary revalidation. This is a repository test, not a claim about arbitrary Python process isolation.

## 3. Test-authoring correction and exact evidence

The first test-only commit, `91ead71b5b3fcff96574688473af2e298bc96f1b`, placed the new methods after the module's `if __name__ == "__main__": unittest.main()` guard. The methods were therefore not discovered by the first CI attempt; its green result is invalid for these five new cases and is not counted as RED/GREEN evidence. The test file was corrected in the next commit by moving the main guard to end-of-file. Exact fetchback of the corrected test blob is verified.

Corrected exact-revision CI for `a565ce736937cbf728e1c3606b48efb165824383`:

- **Run 49788334801** — workflow “OW2 eligibility envelope v2 contract tests”; job `153389136092`; conclusion FAILURE. v1 compatibility step passed 40 tests. v2 step ran 44 tests: 4 failures and 1 error. The four expected failures were missing `ValueError` rejections for nested `EvidenceReference`/ `PredicateInput`/ `ComponentInput` subclasses and evaluator revalidation after frozen-object substitution. The stateful subclass test raised its deliberate `RuntimeError` from the comparator during canonical sorting, confirming the invalid object reached the sort-key path. Compile step was skipped after the test failure.
- **Run 49788334770** — workflow “OW2 Eligibility Oracle Targeted Tests”; job `153389136382`; conclusion FAILURE. The focused nested-boundary tests were discovered and failed on the same expected paths. The combined test command stopped before compilation.

Raw job logs were fetched and inspected. The corrected test file was fetched back at blob `b6a1c8a2246005930e2347407c7249cfa84215f3`. No source edit occurred in this turn.

## 4. Finding and next minimal source boundary

The RED establishes that current constructors/evaluator still admit subclasses at the nested-record boundaries. The smallest candidate correction, subject to exact tests, is:

- In `PredicateInput.__post_init__`, require `type(ref) is EvidenceReference` for each evidence reference.
- In `ComponentInput.__post_init__`, require `type(item) is PredicateInput` for each predicate.
- In `EnvelopeRequest.__post_init__`, require exact `PredicateInput` and `ComponentInput` values in the respective sequences.
- At evaluator revalidation, validate the entire nested graph's exact concrete types before calling nested `__post_init__` methods or reading any nested fields. Ensure this ordering is explicit and fail-closed.
- Preserve the existing `type(status) is str` guard, status vocabulary, digest semantics for ordinary values, v1 compatibility, and F8/F9 behavior.

Do not broaden this into an immutable snapshot architecture: the approved minimal scope selected exact concrete types under the documented no-subclass-compatibility assumption. Exact types do not defend against deliberate low-level mutation or concurrent mutation of exact instances; that remains outside this bounded claim.

## 5. Evidence, claim, and safety status

- **Evidence:** OBSERVATION from exact GitHub Actions logs and fetchback; the design rationale remains DERIVATION + STATIC_REVIEW under `OW2-KNOW-028`.
- **RED:** VERIFIED for nested-record subclass admission and stateful later-read behavior.
- **GREEN:** NOT_RUN; source fix not started.
- **v1 compatibility:** 40/40 passed in run 49788334801 before the v2 failure.
- **v2:** 44 tests, 4 failures + 1 error, expected RED.
- **Compile:** NOT_RUN on the corrected commit because the workflow skips compile after test failure.
- **Performance/runtime/live game:** NOT_RUN / NOT_MEASURED.
- **Claim:** NO_NEW_SCIENTIFIC_CLAIM. `OW2-KNOW-028` remains certified as bounded DERIVATION + STATIC_REVIEW, unpromoted. `ADAPT-OW2-033` remains PROPOSED / NOT_PROMOTED pending complete F7 acceptance.
- **Blockers:** `OW2-BLK-007` remains resolved for the approved F7 source/test scope only. `OW2-BLK-006` remains active for real/private assets, rights, truth, training, production, and live-use claims. Other blockers unchanged and unrelated.
- **Safety:** offline synthetic CI only; no real/private assets, training, game/provider/account/network, bridge, device, or actuation. Rights UNKNOWN / DEFERRED; trust gates UNKNOWN; live-use authorization NOT_EVALUATED.

## 6. Stage result

**Stage 8 turn result:** COMPLETE_WITH_LIMITS — tests-only F7 nested-boundary RED established.  
**Source changes:** NONE this turn.  
**F7:** OPEN / ACCEPTANCE_NOT_PASSED.  
**Parent remediation:** OPEN.  
**Promotion:** NONE.  
**Next bounded action:** implement only the minimal exact concrete nested-type guards in the approved v2 source file, preserving the status guard; then run exact-commit focused tests, full v2, v1 compatibility, and compile. Do not touch F8/F9.
