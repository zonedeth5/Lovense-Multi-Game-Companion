# OW2-SRC-005 v2 — Stage 3 Adversarial Review

**Date:** 2026-12-16  
**Run:** 4  
**Global cycle:** 135  
**Overwatch module cycle:** 134  
**Turn:** 1  
**Stage:** 3 of 9 — adversarial review of the Stage 2 remediation  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Branch:** `community-development`  
**Status:** REVIEW COMPLETE; TWO ADDITIONAL CANONICALIZATION DEFECTS OPEN  
**Evidence class:** STATIC_REVIEW + independent minimal ordering reproduction; no repository test execution in this stage

## 1. Provenance and scope

Reviewed the current branch versions of:

- `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py` — blob `9e2da4feb0561b787f6bca4e341f3fcb1a1d709e`.
- `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py` — blob `cf2abda9389b3e6e7bbb68bc1bc004d84f6e78cf`.
- `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope.py` — v1 blob `ad9c5583e9271ec6beb15ad5a02b279a2d253017`.
- Stage 2 implementation report — blob `9e6e2ae1875ac9a5dc7f2d877de9e26d569828ad`.

The Stage 2 report records test-first commit `fbf45476520392018a8482043e6c5b4c0a57f558`, implementation commit `8a665420b9b13e31b1e02ace0f5be5e615b6d648`, and targeted GitHub Actions run `49744156353`. The workflow API independently returned that run as COMPLETED / SUCCESS for the implementation commit. The report states that the v1 primitive and typed-envelope compatibility tests and v1/v2 compile step passed. The green workflow's full raw stdout was not available; no raw transcript is claimed.

The implementation was already present on the branch at the start of this Stage 3 turn. It is treated as pre-existing work; this review did not modify source or tests.

## 2. Rechecked Stage 2 controls

The following controls are present in the inspected v2 source:

- Complete returned top-level predicate evaluations are sorted by `(scope, scope_id, predicate_name)`.
- Applicable T/F predicates reject evidence references whose caller-supplied status is not CURRENT.
- Evidence timestamps later than the caller-supplied evaluation timestamp are rejected.
- Evaluation and evidence timestamps are normalized to UTC with fixed microsecond serialization in the digest.
- Package-owned schema and predicate-baseline IDs are included in the canonical digest payload and result metadata.
- Fixed trust gates remain U; trusted eligibility remains U; authorization remains NOT_EVALUATED.

These are structural and deterministic-input controls. CURRENT is not authenticated, timestamp comparison is not trusted-clock validation, and digest output is not a signature or authorization credential.

## 3. Additional adversarial findings

### F10 — Nested evidence-reference tuples remain caller-order dependent (MEDIUM)

The evaluator sorts the outer `PredicateEvaluation` records, but each record receives `item.evidence_references` directly. That tuple is not sorted before it is exposed in the returned result.

**Counterexample:** A predicate with two valid CURRENT references, supplied in opposite tuple order, yields the same canonical digest but returns different `PredicateEvaluation.evidence_references` tuple order.

**Impact:** The complete result object is still not permutation invariant. Consumers that serialize, compare, cache, or render returned nested references can observe different results for equivalent requests.

**Required remediation:** Canonically sort evidence references in the returned `PredicateEvaluation` records using a documented stable key. Add a test that reverses a multi-reference tuple and asserts equality of the complete returned evaluation records, not only equality of the digest.

### F11 — Digest canonicalization sorts timestamps before normalizing them (MEDIUM)

`_canonical_evidence_payloads` sorts references using the original `ref.observed_at` string, then `_evidence_payload` converts each timestamp to normalized UTC. The sort key therefore uses a different representation from the serialized payload.

**Counterexample:** Two references share evidence ID, source ID, and source revision; represent the same instant with different timezone strings; and have different statuses while attached to a U predicate. Reassigning the equivalent timestamp spellings between those statuses can reverse the raw-string sort order. After normalization, the timestamp fields are equal but the status order differs, producing a different serialized list and digest for a semantically equivalent reference set.

An independent minimal reproduction of the sorting/normalization sequence confirmed the ordering discrepancy. This was not a run of the repository's test suite.

**Impact:** Multi-reference digest canonicalization is not invariant to equivalent timestamp spellings in all supported inputs, despite F9's single-reference equivalence test passing.

**Required remediation:** Sort evidence payloads by canonicalized fields, including `_canonical_timestamp(ref.observed_at)`, rather than the raw timestamp string. Add a regression test with multiple U-state references sharing the first identity fields, equal instants in different offsets, and distinct statuses; permute timestamp spellings and assert equal digests.

## 4. Existing tests and coverage gap

The Stage 2 tests cover top-level predicate ordering, status rejection for T/F predicates, future timestamps, single-reference equivalent timestamp offsets, schema/baseline domain separation, and malformed component inventories.

They do not currently assert:
- nested returned evidence-reference order invariance; or
- multi-reference digest invariance when equal instants use different textual offsets and later sort-key fields differ.

No repository tests, compilation, full CI, benchmark, or live validation were run during this Stage 3 static review.

## 5. Disposition

- Stage 2 R1–R5 implementation remains present and its dedicated CI run is recorded as green.
- F7/F8/F9 and supplemental R1–R5 requirements are implemented within the offline synthetic boundary, subject to the two additional canonicalization findings above.
- F10 and F11 remain OPEN; acceptance is not yet passed.
- v1 source and tests remain protected. The current v1 typed-envelope source blob matches the Stage 2 report's recorded unchanged blob.
- F3 remains EXTERNALLY_BLOCKED. Policy authenticity, inventory authenticity, inventory completeness, subject binding, evidence truth, rights, and trusted time remain UNKNOWN/U as previously bounded.
- No new scientific claim is proposed. No process adaptation is promoted.

## 6. Next bounded action

Prepare a narrow additive v2 follow-up for F10/F11: canonicalize nested returned evidence-reference tuples and sort digest references by normalized timestamp fields. Add tests first, run targeted CI, preserve v1, then request another adversarial review. No source edits are authorized by this review artifact alone.
