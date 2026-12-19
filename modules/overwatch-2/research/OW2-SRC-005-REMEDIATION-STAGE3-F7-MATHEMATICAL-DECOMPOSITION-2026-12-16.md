# OW2-SRC-005 Remediation — Stage 3 Mathematical Decomposition: F7 Canonical Evaluation Ordering

**Date:** 2026-12-16  
**Run:** 5  
**Global cycle:** 146  
**Overwatch module cycle:** 145  
**Turn:** 1  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Stage:** 3 of 9 — mathematical decomposition  
**Branch:** `community-development`  
**Status:** DERIVATION_COMPLETE_WITH_LIMITS; CURRENT_IMPLEMENTATION_STATICALLY_CONSISTENT; EXECUTION_NOT_RUN; ACCEPTANCE_NOT_PASSED  
**Evidence class:** DEFINITION + DERIVATION + STATIC_REVIEW

## 1. Bounded scope and preflight

This stage formalizes F7 only: deterministic ordering of the returned atomic predicate-evaluation records. It does not reassess F8/F9, change source or tests, run the suite, or make a production/authorization claim.

- Current branch head at opening: `8a323de3a2216c9cfa78cc18fd298a9fbf517fdd`.
- Current adapter blob: `3b753461b58d0c23562a89f8cd61d93b7af817d2`.
- Current test blob: `4d11bbacd2b6e996e6fe1209f53310edcfced997`.
- Stage 2 research report: `46d3664da8f3f4eeea96c7ac35325911963283ea`.
- User-authorized transfer of the remediation child to the manual Integrated Coding Agent is already recorded in the sign-in register and handoff. Worker03 history is preserved; the parent source-rights task and OW2-PAIR-001.e/.f remain outside this transfer.
- Issue pointer `OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001` resolves, but its registry description is stale (F1–F6 rather than current F7–F9). This is a governance metadata discrepancy, not a blocker to the bounded F7 derivation. No pointer record was edited in this stage.
- Blocker preflight: BLK-001 resolved; BLK-002 user-decision/performance issue is unrelated to F7; BLK-003 resolved; BLK-004 evidence pending but unrelated; BLK-005 matching-oracle execution evidence is unrelated; BLK-006 remains an external gate for real/private assets, truth, rights, production and live use, not for formal synthetic derivation. No blocker status changed. Decision: PROCEED_WITH_LIMITS.

## 2. Mathematical model

Let the accepted request emit a finite set (E) of atomic predicate-evaluation records. For each record (e), define:

[
k(e) = (e.scope, e.scope_id, e.predicate_name).
]

The implementation's sort key is this three-string tuple. The contract is valid if:

1. every record has a key consisting of non-empty strings;
2. no two distinct emitted records share a key;
3. the comparison relation over each key field is fixed, deterministic, and total; and
4. the set of records and all record values are held constant while input collection order is permuted.

The output sequence is (S(E)=operatorname{sort}_{k}(E)).

## 3. Key-uniqueness derivation from the current schema

The current adapter enforces the following constraints before returning a result:

- Global predicate names are unique and must exactly equal the fixed global baseline.
- Component identifiers are unique.
- Within each component, predicate names are unique and must exactly equal the fixed component baseline.
- Every global record has scope `global` and scope ID `global`.
- Every component record has scope `component` and its owning component ID.

Consider two emitted records (e_1,e_2) with (k(e_1)=k(e_2)).

- If their scopes differ, equality is impossible because the first key elements differ.
- If both are global, their scope IDs are both `global`; equality of the third element would mean duplicate global predicate names, rejected by validation.
- If both are component-scoped, equality of scope IDs means the same component ID; equality of predicate names would mean a duplicate predicate name within that component, rejected by validation.
- A global and component record cannot collide even if a component ID is literally `global`, because their scope fields differ.

Therefore the validated emitted key is injective over the emitted record set. This proof depends on the exact current validation rules; it is not a claim about arbitrary caller-created records outside the evaluator's validation boundary.

## 4. Total-order and permutation-invariance result

Python string comparison orders strings lexicographically by their Unicode code-point sequence. This is a deterministic total order for the exact strings presented to this implementation. Python tuple comparison is lexicographic: compare the first field; if equal, compare the second; if equal, compare the third. The product order is therefore total and transitive over the key domain.

Because keys are unique, no two records tie on the complete sort key. The sort's stability property is consequently irrelevant: no equal-key pair can retain a caller-dependent relative order.

For any permutation (pi) of the same accepted record multiset (E), with the same record values:

[
operatorname{sort}_{k}(pi(E)) = operatorname{sort}_{k}(E).
]

Thus the returned evaluation tuple is permutation-invariant under the stated assumptions. If the canonical digest is also in scope, the current payload builder independently sorts global predicates, components, component predicates, evidence references, and effective evaluations before serialization; that is supporting static evidence, not a substitute for the F7 returned-tuple contract.

## 5. Complexity

Let (m) be the number of accepted components. The schema emits (n=5+2m) predicate evaluations. Sorting has comparison complexity (O(n\log n)) and requires storage for the emitted records and sort operation. No wall-clock, memory, or resource-safety conclusion follows from this asymptotic bound. No performance benchmark was run.

## 6. Adversarial counterexamples and falsifiers

| Case | Failure mechanism | Expected control / falsifier |
|---|---|---|
| Duplicate full key with differing state | Stable sort preserves input order among tied keys; returned tuple may vary | Must be rejected before sorting; any accepted duplicate key falsifies uniqueness |
| Sort only by predicate name | Same predicate names recur across components; ties remain | Full three-field key required |
| Omit scope from key | Global and component records may collide | Scope must remain part of the key |
| Locale-dependent collation | Ordering can vary by host locale | Do not use locale-sensitive comparison |
| Cross-language consumers use different collation | Python code-point order may differ from another runtime's byte/locale rules | Define a versioned cross-language comparator only if such a consumer is established |
| Unicode normalization differs | NFC/NFD spellings are distinct code-point sequences | Current contract orders exact validated strings; normalization is not silently implied |
| Causal event log is substituted for an unordered record set | Lexical key order may destroy meaningful happens-before order | Treat causal/event-log ordering as a separate contract, not F7 |
| Same key, same values but duplicate multiplicity | A set-based implementation could erase multiplicity | Preserve sequence multiplicity; do not deduplicate records as an ordering shortcut |

A direct falsifier is an accepted pair of requests containing the same semantic records in different input orders but producing different returned evaluation tuples. A second falsifier is any accepted request that produces duplicate full keys. Stage 4 must exercise these properties against the exact current blobs, retain raw test results, and record the actual command/environment/exit status.

## 7. Static correspondence to current implementation

The exact current source blob:

- validates unique global predicate names, component IDs, and per-component predicate names;
- constructs global and component records with the fixed scope labels;
- sorts the complete `evaluations` list by `(scope, scope_id, predicate_name)` before aggregation, digest construction, and return;
- sorts corresponding canonical payload collections before digest serialization.

The exact current test blob contains `test_returned_atomic_evaluations_have_canonical_order`, which reverses global predicates, component order, and component predicate order and asserts identical returned tuples and ascending keys.

This is STATIC_REVIEW only. No tests, compilation, CI, benchmark, or runtime command was executed in this stage. Existing code/test blobs predate this stage; no source or test change is attributed to this agent.

## 8. Disposition

- F7 mathematical condition: DERIVED under the explicit schema and comparator assumptions above.
- Current implementation: PRESENT in the inspected source blob.
- Regression test: PRESENT in the inspected test blob.
- Execution: NOT_RUN in this stage.
- Acceptance: NOT_PASSED until Stage 4 verifies the exact current revision.
- Cross-language comparator: unresolved and out of scope absent a concrete consumer.
- F8/F9: not assessed.
- No new production, trust, rights, or live-use conclusion. Trust gates remain UNKNOWN; authorization NOT_EVALUATED; F3 EXTERNALLY_BLOCKED.
- No source/test/workflow/checklist/blocker changes; no promotion.

## 9. Next bounded action

Stage 4 — technical verification of F7 only: run the existing deterministic permutation/order regression and any minimal missing-key adversarial cases against the exact inspected adapter/test revision, capture raw outputs and environment, and verify exact repository revision before claiming results. No live-game/account/device activity.


## Stage 3 supplemental adversarial review — custom string subclasses

**Added after the initial derivation; this supersedes the assumption in Sections 3–4 that every accepted text field necessarily has ordinary built-in `str` comparison semantics.**

The source's `_required_text` validator uses `isinstance(value, str)`. That admits user-defined subclasses of `str`. Component IDs are unrestricted non-empty text and are included directly in the F7 sort key. A subclass can override `__lt__`, making the key comparator inconsistent even though the visible string values are distinct.

Isolated Python reproduction:

```python
class Weird(str):
    def __lt__(self, other):
        return True
    __hash__ = str.__hash__

a, b = Weird("component-a"), Weird("component-b")
items = [
    ("component", a, "license_permission"),
    ("component", b, "license_permission"),
]
print(sorted(items))
print(sorted(items[::-1]))
```

Observed output:

```text
[('component', 'component-b', 'license_permission'),
 ('component', 'component-a', 'license_permission')]
[('component', 'component-a', 'license_permission'),
 ('component', 'component-b', 'license_permission')]
```

This proves the comparator is not a strict total order over the full Python object domain currently admitted by the constructor. The output changes when the input order is reversed. It is an isolated reproduction of the exact tuple-sort pattern, not a run of the repository module or suite.

**Correction to prior conclusion:** key uniqueness remains proven for the validated schema. Permutation invariance is proven only if the key fields use ordinary built-in strings (or otherwise obey a fixed total order). The current validator does not enforce that precondition. F7 is therefore not fully closed over the accepted input domain.

**Recommended minimal repair:** make the shared text primitive require `type(value) is str` (or explicitly canonicalize all accepted subclasses to built-in strings at construction, if compatibility is required). Prefer strict built-in strings because it avoids silently changing caller object types and creates one clear boundary for identifiers, digest fields, and sort keys. Add a regression test that passes a `str` subclass as a component ID and expects `ValueError`.

**Stage 4 execution constraint:** the repository execution environment is not currently available through the connected GitHub tools. A direct `git ls-remote` attempt from the local container failed because DNS/network access to github.com is unavailable. No repository tests, compilation, or CI have been run. Do not write the production fix before a failing regression test can be run. Obtain an authorized execution environment or keep the test-first implementation blocked; do not report the isolated reproduction as repository test evidence.
