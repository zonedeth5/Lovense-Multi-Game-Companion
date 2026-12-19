# OW2-SRC-005 Remediation — Stage 5 F7 Adversarial Review

- Date: 2026-12-16.
- Run 5 / Global Cycle 149 / Overwatch Module Cycle 148 / Turn 1.
- Branch: `community-development`; starting head `c07fd951b32930c2b32ebf5dd3cdb2ada68b02c1`.
- Scope: F7 comparator-domain hardening only, synthetic v2 eligibility adapter.
- Disposition: **STAGE5_REVIEW_INCOMPLETE_WITH_FALSIFYING_COUNTEREXAMPLE; F7 NOT_CLOSED; PARENT_REMEDIATION OPEN**.

## 1. Exact artifacts inspected

- Source: `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py`, blob `c71dc36ed431f707ed11b880d68f2739fe856cc7`.
- Tests: `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`, blob `57ebf72a5976c37596e9888ceb4dcac2519be377`.
- Stage 4 verification report: blob `68431f5ffd02159693c1bf75d6d4e8754f526c25`.
- Current CI evidence remains the two targeted Actions runs recorded in Stage 4: `49769116338` and `49769116346`. This Stage 5 turn did not rerun tests.

## 2. Adversarial review

### 2.1 Returned-evaluation ordering key

The returned evaluation sort key is `(item.scope, item.scope_id, item.predicate_name)`. Static tracing shows:
- `scope` is assigned from fixed built-in literals (`"global"`, `"component"`);
- global `scope_id` is the fixed built-in literal `"global"`;
- component `scope_id` comes from `ComponentInput.component_id`, checked by exact-type `_required_text`;
- `predicate_name` is checked by exact-type `_required_text`.

For ordinary, non-subclassed dataclass instances, the current exact-string boundary covers these returned-record key fields. The component-ID regression covers one important path.

### 2.2 Residual evidence-reference ordering key — F7 counterexample

The evidence-reference sort key is `(evidence_id, source_id, source_revision, canonical_observed_at, status)`.

The first three fields pass through `_required_text`; canonical timestamp is newly generated as a built-in string. However, `EvidenceReference.__post_init__` validates `status` with:

```python
if not isinstance(self.status, str) or self.status not in _EVIDENCE_STATUSES:
    raise ValueError(...)
```

This still accepts a `str` subclass whose equality/hash behavior matches the allowed literal (for example, `"CURRENT"`) while its `__lt__` is overridden. The accepted subclass then reaches `_evidence_sort_key` as the final tuple field. Therefore the exact-type hardening does not cover every comparator field in the adapter's canonical evidence sort.

This is a **STATIC_REVIEW + DERIVATION** finding. No exploit script or repository test was executed in this turn. It is a counterexample to the claim that all sort-key string fields are restricted to built-in strings, not evidence of production exploitation.

### 2.3 Revalidation and object-type boundary

`_revalidate_request` re-runs the dataclass `__post_init__` methods, which is useful against ordinary post-construction mutation. It uses `isinstance` checks for nested `EvidenceReference`, `PredicateInput`, and `ComponentInput` objects. This turn did not establish a separate exploitable bypass through dataclass subclasses or overridden attribute access; that possibility remains a review question, not a confirmed defect. The immediate falsifying case is the status field and is sufficient to keep F7 open.

### 2.4 Test coverage

The current regression `test_component_id_rejects_str_subclasses_with_custom_ordering` tests only a custom component-ID subclass. No matching regression was found for a custom `EvidenceReference.status` subclass entering `_evidence_sort_key`. Stage 4's passing 38-test v2 suite therefore does not close this uncovered input path.

## 3. Smallest defensible follow-up

- Add a focused test that constructs an `EvidenceReference` with a `str` subclass representing an allowed status and overriding `__lt__`; require rejection at construction.
- Apply exact built-in-string validation to `status` (or convert to a built-in string under an explicit compatibility contract; do not silently normalize).
- Inspect every field in every canonical sort key against the validator used at its construction boundary.
- Run the focused regression RED, apply the minimal guard only after RED, then run the v2 suite, v1 compatibility suite, and compilation on exact revisions.
- Keep this entirely offline/synthetic. Do not change F8/F9 or trust/authorization semantics in this task slice.

No source or test file was changed in Stage 5. No tests, compile, CI, benchmark, or runtime were executed. Existing Stage 4 green evidence remains valid for the earlier tested revisions and test coverage; it does not cover this newly identified status-field gap.

## 4. Architecture-overhead audit

No new layer, service, dependency, or sort mechanism is indicated. The defect is a missing type-boundary check on one field already participating in an existing tuple sort. Runtime, memory, CPU, I/O, latency, and benchmark overhead remain NOT_MEASURED. Proposed correction is one validator predicate plus one focused regression test.

## 5. Evidence, limits, and next action

- Evidence: STATIC_REVIEW + DERIVATION; exact source/test blob fetchback.
- Status: F7 remains OPEN / ACCEPTANCE_NOT_PASSED until the status-field path is fixed and exact-revision tests pass.
- Rights, evidence truth, policy/inventory trust, subject binding, and authorization remain UNKNOWN / NOT_EVALUATED.
- No real/private assets, training, live game, provider, account, network, bridge, device, or actuation accessed.
- No new external paper was suitable for this narrow Python comparator-boundary falsification; no external literature claim is made.
- Next bounded action: **Stage 6 dialectic synthesis** is not yet due until the Stage 5 finding is reconciled with competing boundary-hardening options and the task's required sequence; immediate implementation must wait for the next authorized stage and the test-first gate.


## Addendum — nested-record subclass can bypass one-time exact-field validation

- Additional adversarial path: The current container constructors and evaluator revalidation use isinstance for nested EvidenceReference, PredicateInput, and ComponentInput values. A subclass can override __getattribute__ and return a built-in string during the constructor/revalidation reads, then return a comparison-overriding str subclass when the evaluator later reads the same field for a sort key. ComponentInput.component_id is read after revalidation when component IDs are collected and later used in canonical ordering; the current code does not re-run _required_text at each such read.
- Minimal analogue: An isolated Python model of the same validation/read sequence accepted a nested ComponentInput subclass whose first two component_id reads returned a built-in string and whose later read returned a str subclass. The later value reached the sort-key read. This is SIMULATION of the analogous object-boundary pattern, not execution against the repository adapter and not a production exploit.
- Implication: Exact validation of EvidenceReference.status is necessary but may not be sufficient. The review should also close or explicitly reject nested dataclass subclass instances, or snapshot validated scalar values into exact internal records once and use only that snapshot. Candidate minimal boundary: exact concrete-type checks for nested EvidenceReference, PredicateInput, and ComponentInput objects, alongside exact built-in-string validation for status; tests should cover both direct status subclasses and a stateful nested-record subclass.
- Status: Stage 5 adversarial review is now COMPLETE_WITH_FALSIFYING_COUNTEREXAMPLES for F7. F7 remains OPEN / ACCEPTANCE_NOT_PASSED. No source/test changes, repository tests, compile, CI, benchmark, or runtime were performed in Stage 5. Stage 6 dialectic synthesis is next; no implementation before the prescribed test-first stage.
