# OW2-SRC-005 Remediation — Stage 6 F7 Dialectic Synthesis

- Date: 2026-12-16.
- Run 5 / Global Cycle 150 / Overwatch Module Cycle 149 / Turn 1.
- Scope: F7 only; residual `EvidenceReference.status` comparator-domain gap in the synthetic v2 eligibility adapter.
- Disposition: **COMPLETE_WITH_LIMITS — DESIGN SYNTHESIS ONLY; F7 OPEN; NO IMPLEMENTATION IN THIS STAGE**.

## Evidence baseline

Stage 5 inspected source blob `c71dc36ed431f707ed11b880d68f2739fe856cc7`, test blob `57ebf72a5976c37596e9888ceb4dcac2519be377`, and adversarial report blob `fecb222fb5560779c4adee36f2fb47d25cc146ad`. Stage 4 targeted CI runs `49769116338` and `49769116346` remain valid for earlier coverage but do not cover a hostile `EvidenceReference.status` subclass. No Stage 6 test, compile, CI, benchmark, or runtime was executed.

## Competing designs

### A. Exact built-in-string validation at construction

Require `type(status) is str` before checking membership in the allowed status set.

- Establishes one fixed comparator domain, consistent with the existing `_required_text` boundary.
- Smallest change; preserves literal status values; no silent transformation; rejects unsupported subclass behavior before it reaches `_evidence_sort_key`.
- Compatibility cost: callers supplying `str` subclasses would now be rejected. No subclass-support contract was identified in the inspected module governance or Stage 5 source/test review.

### B. Explicit canonicalization to built-in strings

Convert at the boundary, validate the canonical value, and store only that value.

- Could preserve a broader caller input surface while ensuring the stored sort-key field is a built-in string.
- Requires a defined conversion primitive and ordering of conversion versus membership validation. Silent coercion may hide malformed inputs, call unintended subclass behavior, and make stored value differ from supplied value.
- No current compatibility requirement or normalization contract is evidenced. Do not silently choose this route.

### C. Sort-key-only canonical projection

Leave the record unchanged and derive a built-in key value only during sorting.

- Could isolate the comparator at one sort site.
- Leaves invalid subclass values inside typed records, duplicates policy in the sort path, and risks divergence among consumers. Larger and less coherent than constructor validation.
- Not preferred absent a requirement to preserve subclass values.

## Synthesis

**Preferred design: Option A**, conditional on the absence of a documented subclass-compatibility requirement. Add exact built-in-string validation in `EvidenceReference.__post_init__`, matching the existing text boundary. If a concrete supported caller requires subclasses, pause and define an explicit, testable canonicalization contract before implementation.

This is a design recommendation, not implementation authorization or test evidence. The next implementation stage must remain test-first: add a regression for an allowed-status subclass whose `__lt__` is overridden; observe RED on the exact revision; then apply only the one-field guard; verify the focused test, complete v2/v1 compatibility suites, and compilation on exact revisions.

## Acceptance checks for implementation stage

1. Built-in allowed status is accepted and preserved exactly.
2. Built-in disallowed status is rejected.
3. Allowed-value `str` subclass with overridden `__lt__` is rejected before entering the sort key.
4. Ordinary evidence references sort permutation-invariantly.
5. Existing component-ID subclass regression remains green.
6. Revalidation does not re-admit mutated/replaced invalid status.
7. v1 compatibility remains unchanged; v2 suite and compile pass.
8. No F8/F9 semantics, trust gates, authorization, production paths, or device/bridge behavior change.

## Falsifiers and limits

A documented subclass-preservation contract falsifies the assumption behind Option A. Any accepted subclass reaching a canonical key, permutation-dependent output for the same accepted evidence set, or revalidation bypass falsifies conformance. Cross-language collation, Unicode normalization, causal ordering, runtime performance, and production behavior remain outside scope.

## Blocker preflight and safety

Pointer: `OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001`; stale descriptive text is already recorded in the pointer registry. Preflight decision: **PROCEED_WITH_LIMITS** for offline/documentary synthesis only. BLK-001 RESOLVED; BLK-002 USER_DECISION_PENDING; BLK-003 RESOLVED; BLK-004 EVIDENCE_PENDING; BLK-005 NOT_RUN_OR_NOT_RECORDED for separate matching-oracle work; BLK-006 EXTERNAL_EVIDENCE_GATE constrains real-data, rights, annotation-truth, production, and live-use claims. No blocker status changed.

Rights UNKNOWN / DEFERRED; trust gates UNKNOWN; authorization NOT_EVALUATED. No real/private assets, training, live game, provider, account, network, bridge, device, or actuation accessed.

## Claims and architecture

- OW2-KNOW-028 appended as DERIVATION + STATIC_REVIEW; unpromoted.
- ADAPT-OW2-033 appended; proposed, not implemented or tested.
- NO_NEW_PROCESS_ADAPTATION; no process improvement claimed.
- No new layer, service, dependency, or sorting mechanism justified. Runtime, latency, memory, CPU, I/O, and benchmark overhead NOT_MEASURED.
- No checklist acceptance checkbox changed.

## Next action

**Stage 7 — Claim Certification:** certify OW2-KNOW-028 provenance, scope, derivation, evidence state, uncertainty, limitations, counterevidence, falsifiers, and non-promotion. Keep F8/F9 excluded.

 
## Stage 6 reconciliation addendum — nested-record attribute-read bypass

A final ledger reconciliation surfaced an additional Stage 5 counterexample recorded in the ADAPT-OW2-032 addendum and the architecture-overhead audit: nested dataclass subclasses are currently admitted through `isinstance`. A stateful `__getattribute__` implementation can return a built-in string when validation reads a field and a comparison-overriding `str` subclass when evaluation later reads the sort key. An isolated analogous Python model was recorded as SIMULATION; it is not repository execution or evidence of production exploitation. This finding was present in the current adaptation/architecture records and was omitted from the first Stage 6 synthesis pass. This addendum supersedes the earlier report's narrower statement that constructor-level status validation alone was a sufficient bounded follow-up.

### Revised alternatives

- **A. Exact concrete-type boundary:** require exact `EvidenceReference`, `PredicateInput`, and `ComponentInput` types at every accepted nested-record boundary, and exact built-in strings for every caller-controlled sort-key field. This blocks subclass overrides at the typed boundary and is likely the smallest change. It does not defend against deliberate mutation of exact instances through low-level same-process mechanisms or concurrent mutation outside the ordinary frozen-dataclass contract.
- **B. Immutable internal snapshot:** read each caller-supplied field once, validate it, convert only required scalar values to canonical built-in immutable values, and construct private exact-type internal records. Evaluation and sorting then use only that snapshot, never re-reading caller-owned objects. This better isolates the evaluator from stateful attribute access and later caller mutation, but adds a copy/construction step, code surface, and unmeasured memory/latency cost. It must not preserve arbitrary subclass objects or invoke their custom conversion hooks.
- **C. Sort-key-only projection:** still rejected as insufficient because it does not prevent invalid values from remaining in typed records and cannot by itself prevent stateful attribute access from changing values between validation and key construction.

### Revised synthesis

For the currently documented synthetic adapter contract, **Option A is the minimal preferred boundary** if the threat model is unsupported subclass polymorphism and ordinary frozen-record use. It must include exact concrete-type checks for every nested record type and exact built-in-string checks for every sort-key field, not just `EvidenceReference.status`. If same-process adversarial mutation or concurrent caller mutation is in scope, Option A is insufficient; use Option B and evaluate its copy/immutability cost with paired synthetic tests. The project has not yet selected or validated that stronger threat model. Do not claim general same-process isolation.

### Additional acceptance/falsification checks

1. Subclasses of all three nested record types are rejected at the public boundary, including a stateful `__getattribute__` subclass.
2. Every field read for validation is the same canonical value used downstream, or a private snapshot value is used downstream.
3. No caller-owned nested record or mutable collection is retained by the evaluator if Option B is selected.
4. A post-validation mutation attempt cannot change the evaluated/sorted values under the selected threat model.
5. The existing status-subclass and component-ID-subclass regressions remain covered.
6. If exact-type checks are selected, explicitly document that hostile low-level mutation/concurrent mutation of exact instances is outside the guarantee; if that exclusion is unacceptable, select and test snapshotting.

### Revised disposition

The Stage 6 synthesis is now **COMPLETE_WITH_LIMITS** for both identified comparator-boundary classes. Option A remains the smallest recommendation under the narrow subclass-polymorphism threat model; Option B is the required alternative if hostile same-process mutation is in scope. No implementation, tests, compile, CI, benchmark, or runtime were performed. OW2-KNOW-028 is supplemented by this scope correction; F7 remains OPEN pending Stage 7 certification and later test-first implementation.


## Addendum — reconcile the final Stage 5 nested-record counterexample

This addendum supersedes the narrower Stage 6 scope in the original synthesis. The authoritative Stage 5 report is now blob 872615046de0a5ff39c10010bdb583cf86323e84. Its final addendum records two distinct F7 comparator-domain counterexamples:

1. **Direct status-field path:** EvidenceReference.status is accepted using isinstance(str) and membership in the allowed set, then enters _evidence_sort_key. A comparison-overriding str subclass can therefore survive the current boundary.
2. **Nested-record re-read path:** EvidenceReference, PredicateInput, and ComponentInput subclasses are accepted at nested-record boundaries through isinstance. A stateful __getattribute__ subclass can expose a built-in value during validation/revalidation and a different comparison-overriding value when a later sort-key read occurs. The Stage 5 report records an isolated analogous Python model, not an execution against the repository adapter.

The source/test baseline remains unchanged: adapter blob c71dc36ed431f707ed11b880d68f2739fe856cc7 and test blob 57ebf72a5976c37596e9888ceb4dcac2519be377. The Stage 5 analogue is SIMULATION + STATIC_REVIEW, not repository test evidence or a production exploit.

### Additional competing designs

**A1. Strict exact-type boundaries for values and nested records — preferred minimal contract**

- Require type(status) is str before allowed-set membership.
- Require exact concrete types for nested EvidenceReference, PredicateInput, and ComponentInput records at every parent-constructor boundary and again during evaluator revalidation. The top-level EnvelopeRequest already uses an exact-type check.
- Continue requiring exact built-in strings for all caller-controlled scalar fields used in canonical sort keys.
- Re-run the exact concrete-type and field validations before evaluation, so object.__setattr__ replacement/mutation is rejected before sorting.
- Keep status meanings and all F8 semantics unchanged.

This rejects unsupported nested record subclasses rather than allowing user-defined attribute access to participate in validation and later sort-key reads. It is the smallest coherent boundary change if no supported caller contract requires dataclass subclassing.

**A2. One-time immutable validated snapshot — defensible alternative if subclass inputs must remain supported**

At evaluator entry, read each caller-owned nested field once, capture it in local scalar/tuple values, validate the captured values, and construct package-owned exact-type internal records. Evaluation, canonical sorting, digest construction, and returned records must use only this snapshot; no later field reads may return to caller-owned objects.

This can neutralize stateful attribute access while preserving a broader input-wrapper surface. It is materially more involved: every nested field and sequence must be captured exactly once, the snapshot must preserve the intended public semantics, and all later outputs must derive from the snapshot. It also adds copying/allocation and has no demonstrated need in the current contract.

**B. Explicit status canonicalization alone — insufficient for the full finding**

Converting status to a built-in literal could close the direct status-field path only if conversion semantics are explicit and safely avoid invoking caller-defined behavior. It does not by itself prevent stateful nested-record subclasses from changing other fields between validation and later reads. To be sufficient, it must be combined with a complete snapshot strategy.

**C. Sort-key-only canonical projection — reject as a complete boundary**

A local built-in key can isolate one comparison, but leaving caller-controlled subclass instances in typed records risks inconsistent digest, aggregation, return, or later consumer behavior. It also does not neutralize stateful nested-record reads unless the projection itself is a complete one-time snapshot used by every downstream operation.

### Updated synthesis

The preferred design is **A1: exact built-in scalar types plus exact concrete nested record types**, enforced both when records are composed and at evaluator revalidation. This recommendation is conditional on the absence of a documented requirement to accept dataclass or str subclasses. The existing module contract and reviewed tests do not establish such a compatibility requirement.

If the product owner later requires custom record subclasses, use A2 as a separately reviewed compatibility design; do not silently coerce or partially canonicalize values. The previous status-only recommendation is therefore necessary but not sufficient on its own.

### Tests-first acceptance plan for the later implementation stage

1. A custom str subclass with allowed status content and overridden __lt__ is rejected by EvidenceReference construction.
2. A valid EvidenceReference mutated with object.__setattr__ to carry that status subclass is rejected by evaluator revalidation.
3. EvidenceReference, PredicateInput, and ComponentInput subclasses are rejected at each nested composition boundary and if substituted into an otherwise valid request before evaluation.
4. A stateful __getattribute__ nested-record analogue cannot cause a different object or scalar to be observed after validation; under A1 it must be rejected by exact concrete-type checks.
5. Built-in CURRENT, REVOKED, and UNKNOWN values retain their current meanings; built-in invalid statuses remain rejected.
6. Existing component-ID subclass regression remains green.
7. Evidence-reference and returned-record permutations remain canonical for the same accepted built-in inputs.
8. v1 compatibility remains unchanged; the focused RED/GREEN, full targeted v2/v1 suites, compilation, exact-blob fetchback, and CI evidence are required before F7 closure.

No Stage 6 source/test edits, tests, compilation, CI, benchmark, or runtime measurement were performed. F7 remains OPEN / ACCEPTANCE_NOT_PASSED until both the direct status path and nested-record boundary are implemented and verified on exact revisions. F8 evidence-status semantics and F9 timestamp canonicalization remain expressly outside this synthesis.
