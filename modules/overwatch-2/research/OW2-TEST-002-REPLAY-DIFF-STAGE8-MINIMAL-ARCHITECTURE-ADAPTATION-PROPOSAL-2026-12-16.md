# Stage 8 — Minimal additive architecture adaptation proposal

- **Run / cycle / turn:** Run 6 / Global Cycle 172 / Overwatch Module Cycle 171 / Turn 1.
- **Task:** `TASK-OW2-TEST-002-REPLAY-DIFF-001` / `OW2-TEST-003.a`.
- **Stage:** 8 of 9 — minimal additive architecture adaptation proposal.
- **Branch:** `community-development`.
- **Observed branch head before this report:** `4c3b77f0267ddb9f2a2c2ef6943cf701b837e0ed`.
- **Evidence basis:** Stage 6 contract-scope synthesis, Stage 7 claim certification, current comparator/test static fetchback, and Stage 7 execution-gate disposition.
- **Disposition:** `PROPOSAL_ONLY; NO_IMPLEMENTATION; EXECUTION_GATE_STILL_BLOCKED`.

## 1. Decision summary

Recommend the smallest additive change as a **test-only extension to the existing offline comparator test module**. Do not add a runtime component, dependency, service, adapter, schema version, CLI option, or new execution path.

The proposal is limited to the already synthesized P0 comparator-semantic relations:

1. MR-2 direction reversal.
2. MR-4 stronger field-mutation assertions, including exact before/after snapshots and a valid sequence-number mutation.
3. MR-1 identity on a non-empty valid replay.

Keep the existing outer-array permutation test. Defer MR-3 shared-disjoint extension unless later mutation evidence demonstrates incremental value.

## 2. Proposed architecture delta

**Runtime architecture delta: NONE.**

| Layer | Proposed change | Runtime effect |
|---|---|---|
| `compare_replays.py` | None | None |
| Existing focused test module | Add narrowly scoped relation tests; strengthen existing mutation assertions | None |
| Replay producer / lifecycle reducer | None | None |
| Dependencies / schemas / CLI / workflows | None | None |
| Strict JSON-safe validation | Separate prerequisite child task, not this patch | Not implemented here |

This is additive because it adds test coverage without changing the production-facing comparator contract or deleting/replacing existing tests. It is deliberately not a runtime architecture expansion.

## 3. Exact proposed test contracts

### P0-A — Direction reversal (MR-2)

For valid before/after snapshots A and B:

- Added IDs in D(A,B) equal removed IDs in D(B,A), and vice versa.
- Unchanged ID set is identical in both directions.
- Changed ID set is identical.
- For each changed ID, the reversed result's `before` record equals the forward result's `after` record, and vice versa.
- Before/after counts exchange.
- Category counts obey the same reversal.

Use a fixture containing at least one added, one removed, one changed, and one unchanged ID. Assert exact records and sorted ID order, not only aggregate counts.

### P0-B — Field mutation strengthening (MR-4)

For one ID present in both snapshots:

- Mutate one valid payload field and assert the ID is changed.
- Assert the full `before` and `after` snapshots are preserved exactly.
- In a separate case, mutate the valid non-negative integer `sequence` value and assert changed classification with exact snapshots.
- Do not conflate JSON array permutation with changing the semantic `sequence` field.

The mutation must be serialization-distinct under the comparator's documented canonical JSON comparison. Keep all other fields constant.

### P0-C — Non-empty identity (MR-1)

For a valid non-empty replay X with unique event IDs:

- D(X,X) has no added, removed, or changed records.
- Every input event ID appears exactly once in `unchanged_event_ids`.
- `before` and `after` counts equal the input length.
- Unchanged IDs are in deterministic lexical order.

The empty-input identity case is already covered by existing tests and should remain.

## 4. Explicitly excluded work

- MR-3 shared-disjoint extension: deferred pending incremental value evidence.
- Recursive strict JSON-safe input validation: separate prerequisite child task.
- Rejecting Python subclasses/custom objects, cycles, non-string mapping keys, non-finite floats, and JSON parser NaN/Infinity: separate hardening scope.
- Comparator source changes, producer/lifecycle changes, new dependencies, schema changes, live integrations, provider/device paths, and performance claims.
- No checklist acceptance checkbox is changed by this proposal.

## 5. Execution gate and implementation conditions

Stage 7 recorded that no authorized runner or matching workflow had been established. Therefore:

- No source or test implementation is authorized by this proposal.
- No test, compile, CLI, CI, mutation, benchmark, or runtime result is claimed.
- Preserve the execution blocker until a matching authorized runner/workflow is identified and its invocation is documented.
- Once the gate is resolved, run tests-first on an isolated change, capture exact-revision raw output, then run the focused comparator suite and combined replay/lifecycle regression suite.
- A RED result must be attributable to the intended assertion; unrelated fixture/setup failures do not count as evidence for the relation.
- Only mark acceptance after exact-revision GREEN evidence, fetchback, and recursive checklist reconciliation.

## 6. Assumptions, alternatives, and falsifiers

**Assumptions**
- The comparator's current event-ID keyed classification and canonical JSON equality are the intended semantics.
- Valid fixtures stay within the existing accepted envelope domain.
- Existing tests remain unchanged except for additive assertions/cases.

**Alternative**
- Add a reusable metamorphic/property-testing framework. Rejected for this slice because it adds dependencies and maintenance cost before evidence of need. Hand-authored deterministic fixtures are sufficient for the three P0 laws.

**Falsifiers / reasons to revise**
- A valid counterexample under the specified preconditions.
- Evidence that reversal or identity assertions are redundant with existing tests and do not detect additional injected faults.
- A field mutation that is not serialization-distinct or violates the accepted envelope domain.
- Test maintenance cost materially exceeds the additional fault classes detected.
- Discovery that the documented comparator contract differs from the assumptions above.

## 7. Architecture and evidence accounting

- New runtime components/dependencies: NONE.
- Runtime latency, CPU, memory, allocation, I/O: NOT_MEASURED.
- Test execution cost: NOT_MEASURED.
- Evidence class: DEFINITION + DERIVATION + STATIC_REVIEW.
- Dynamic reproduction: NOT_RUN.
- Tests / compile / CLI / CI / mutation / benchmark: NOT_RUN.
- Claim promotion: NONE.
- `OW2-KNOW-032`: CERTIFIED_WITH_LIMITS, UNPROMOTED; no empirical test claim.
- `ADAPT-OW2-035`: PROPOSED / FORMALIZED / ADVERSARIALLY_REFINED / SCOPE_SYNTHESIZED / CERTIFIED_WITH_LIMITS / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

## 8. Safety

Offline synthetic repository fixtures only. No real/private assets, training, live game, provider, account, network, process, bridge, device, or actuation access. Rights remain UNKNOWN / DEFERRED; trust gates UNKNOWN; live-use authorization NOT_EVALUATED. `OW2-BLK-006` remains active. F8/F9 remain outside scope.

## 9. Stage result and next action

**Stage 8 result:** MINIMAL_TEST_ONLY_ADAPTATION_PROPOSED; NO_RUNTIME_ARCHITECTURE_CHANGE; IMPLEMENTATION_BLOCKED_PENDING_AUTHORIZED_RUNNER.

**Next:** Stage 9 — reconcile the complete task evidence, blockers, checklist acceptance, claims/adaptation status, and handoff. Do not implement or mark acceptance while the execution gate remains blocked.
