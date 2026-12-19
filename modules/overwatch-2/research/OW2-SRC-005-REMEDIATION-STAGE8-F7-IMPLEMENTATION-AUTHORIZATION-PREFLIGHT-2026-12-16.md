# Run 5 / Global Cycle 152 — Stage 8 F7 Implementation-Scope and Authorization Preflight

- Date: 2026-12-16.
- Module: MOD-OW2; Overwatch Module Cycle 151; Turn 1.
- Task reference: `TASK-OW2-SRC-005-REMEDIATION-001`.
- Claim/adaptation: `OW2-KNOW-028` / `ADAPT-OW2-033`.
- Branch: `community-development`; branch head observed during preflight: `f1b898e03fcaeb7aa8dad37c07a908e2c5227498`.
- Stage: 8 of 9 — F7 architecture adaptation.
- Result: **BLOCKED_FOR_SOURCE_TEST_MODIFICATION — USER_SCOPE_APPROVAL_REQUIRED**. Preflight and design specification complete; no source or test change.

## 1. Exact task-scope reconciliation

The existing canonical pointer `OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001` explicitly describes its scope as remediation of Stage 9 findings **F1–F6** in the canonical synthetic eligibility envelope. Its default gate permits synthetic-only design, tests, and implementation, but that gate is scoped to the pointer's F1–F6 objective.

The Stage 1 plan for `TASK-OW2-SRC-005-REMEDIATION-001` likewise decomposes F1–F6: global predicate schema, atomic result traceability, policy/inventory trust boundary, timezone validation, malformed UNKNOWN evidence references, and non-vacuous substitution tests. It does not specify the later F7 canonical comparator-boundary work.

The user-authorized transfer to the manual continuation covers ownership of this remediation child only. The retrieved prior user wording authorizes taking over/continuing the child nondestructively or forked; it does not explicitly authorize expanding the child from F1–F6 to the later F7 source/test changes. The parent `TASK-OW2-SRC-005` and unrelated `OW2-PAIR-001.e/.f` work remain outside the transfer.

**Decision:** ownership transfer is VERIFIED; authorization for the exact F7 source/test scope is **NOT ESTABLISHED**. Do not treat continuation, task transfer, or a request to perform the preflight as implementation approval.

## 2. Current exact source/test state

- Source: `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py`; blob `c71dc36ed431f707ed11b880d68f2739fe856cc7`.
- Test: `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`; blob `57ebf72a5976c37596e9888ceb4dcac2519be377`.
- Source/test blobs match the Stage 7 certification baseline; no source/test mutation was made in this turn.

Static observations from those exact blobs:

1. `EvidenceReference.__post_init__` accepts `status` with `isinstance(status, str)` plus allowed-set membership. `status` is used directly as the final element of `_evidence_sort_key`.
2. `PredicateInput.__post_init__` accepts nested evidence records with `isinstance(ref, EvidenceReference)`.
3. `ComponentInput.__post_init__` accepts nested predicates with `isinstance(item, PredicateInput)`.
4. `EnvelopeRequest.__post_init__` accepts nested global predicates/components with `isinstance`.
5. `_revalidate_request` directly invokes the dataclass `__post_init__` methods on nested caller-owned objects without first requiring exact concrete types. A stateful subclass can therefore affect attribute reads during validation/revalidation and later evaluation/sort-key construction.
6. Existing tests cover a component-ID string subclass, ordinary malformed input, and some `object.__setattr__` mutation cases. They do not cover the full status-subclass and nested-record subclass/re-read matrix.

Evidence class: STATIC_REVIEW. No test, compile, CI, benchmark, or runtime executed in this turn.

## 3. Exact proposed F7-only adaptation (NOT AUTHORIZED TO APPLY YET)

If the user explicitly authorizes this exact bounded scope, the proposed minimal contract is:

- Require `type(status) is str` for `EvidenceReference.status` before allowed-set membership; do not silently coerce.
- At each composition boundary, require exact concrete types for nested `EvidenceReference`, `PredicateInput`, and `ComponentInput` records before any field access that could invoke subclass behavior.
- At evaluator revalidation, validate exact concrete nested types throughout the request graph before invoking nested `__post_init__` methods or reading sort-key fields.
- Preserve the existing public schema, status vocabulary, digest semantics for ordinary built-in values, v1 compatibility, and all F8/F9 behavior. Do not introduce a snapshot architecture unless a separate compatibility/threat-model decision requires it.
- Do not claim protection against arbitrary same-process code, low-level mutation/concurrency of exact instances, or cross-language ordering.

## 4. Tests-first plan if authorized

The installed TDD skill was read. Its mandatory rule is: write a test, observe the expected RED failure, then make the minimal implementation change. No production code may precede a correctly failing test.

Required exact-revision RED cases:

1. An allowed-value `str` subclass overriding `__lt__` is rejected by `EvidenceReference` construction.
2. An otherwise valid evidence record mutated after construction with `object.__setattr__` to carry that status subclass is rejected by evaluator revalidation.
3. `EvidenceReference`, `PredicateInput`, and `ComponentInput` subclasses are rejected at every applicable parent-composition boundary.
4. Substituting nested subclasses into an otherwise valid request after construction is rejected before their custom attribute access is invoked.
5. A stateful `__getattribute__` analogue cannot make validation and later sort-key reads observe different values because the subclass is rejected before nested field reads.
6. Built-in `CURRENT`, `REVOKED`, and `UNKNOWN` values retain existing meanings; invalid built-in statuses remain rejected.
7. Existing component-ID subclass regression remains green after the fix.
8. Equivalent accepted evidence sets remain permutation-invariant.
9. v1 compatibility remains unchanged.

After a correctly observed RED, implement only the smallest boundary checks. Then run the focused v2 regressions, complete v2 and v1 suites, and compilation against exact fetched revisions. Preserve commands, environment, raw outputs, exit codes, CI run identities, and exact blob/commit identities. No CI or test execution is claimed here.

## 5. Blocker preflight

Pointer resolution: existing pointer `OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001` maps to F1–F6. A separate F7-specific pointer is added in the pointer register so the F7 scope is not silently folded into or substituted for the F1–F6 pointer.

- OW2-BLK-001 — RESOLVED; unrelated MatchingGraphInputBoundary plan.
- OW2-BLK-002 — USER_DECISION_PENDING; unrelated matching-oracle cap/performance.
- OW2-BLK-003 — RESOLVED; unrelated f3/f4 prerequisite traceability.
- OW2-BLK-004 — EVIDENCE_PENDING; unrelated user-reported read-only script.
- OW2-BLK-005 — NOT_RUN_OR_NOT_RECORDED; unrelated matching-oracle execution.
- OW2-BLK-006 — EXTERNAL_EVIDENCE_GATE; constrains real/private assets, annotation truth, rights, training, production, and live-use. It does not prohibit isolated synthetic code work, but those claims remain excluded.
- OW2-BLK-007 — **USER_DECISION_PENDING**; F7 source/test scope expansion beyond the documented F1–F6 child pointer/plan has no explicit user approval for the exact proposed changes.

Preflight decision: **PROCEED_WITH_LIMITS for documentation and synthetic design only; HOLD source/test modification pending explicit user approval of the F7 scope below.** No unrelated blocker status changes.

## 6. Safety, architecture, process, and claim accounting

- Offline synthetic adapter only. No real/private assets, training, game/provider/account/network, bridge, device, or actuation accessed.
- Rights UNKNOWN / DEFERRED; trust gates UNKNOWN; operational authorization NOT_EVALUATED.
- No new service, dependency, sorting layer, snapshot layer, or middleware is approved or introduced. Snapshotting remains a separate alternative only if the threat model/compatibility requirement changes.
- Runtime, latency, memory, CPU, I/O, allocation, and benchmark overhead NOT_MEASURED.
- **NO_NEW_SCIENTIFIC_CLAIM:** Stage 8 applies the already-certified OW2-KNOW-028 design claim; no new scientific proposition is introduced.
- `ADAPT-OW2-033` remains PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- No checklist acceptance checkbox changed.

## 7. Exact approval required to unblock

User approval is required for the following bounded source/test change only:

> Authorize F7-only changes on `community-development` to the synthetic v2 adapter source `eligibility_envelope_v2.py` and its test file `test_eligibility_envelope_v2.py`: add tests-first rejection of non-built-in `EvidenceReference.status` values; exact concrete-type enforcement for nested EvidenceReference, PredicateInput, and ComponentInput objects at construction/composition and evaluator revalidation boundaries; and regressions for post-construction mutation, stateful subclass attribute access, ordinary status values, and permutation invariance. Require observed RED before source edits, minimal implementation only, and exact-revision v2/v1 test plus compile verification. No F8/F9, parent task, product integration, real data, live game, bridge, device, or actuation changes.

Until this approval is explicit, do not edit the source or test files. The next action after approval is the first RED regression only.

## 8. Stage result

Stage 8 preflight is complete with a user-decision blocker. F7 remains OPEN / ACCEPTANCE_NOT_PASSED; no source/test changes; tests/compile/CI NOT_RUN; no promotion. The parent remediation remains OPEN.
