# Stage 5 — Adversarial review of metamorphic relations and accepted-input boundary

- Run 6 / Global Cycle 169 / Overwatch Module Cycle 168 / Turn 1.
- Task: TASK-OW2-TEST-002-REPLAY-DIFF-001 / OW2-TEST-003.a.
- Stage: 5 of 9 — adversarial review only; no source/test implementation.
- Opening branch HEAD: 68eeea11e9e76eca977c08b5ea0f8c48eb9c3f66.
- Sign-in commit: a055a660674f9ce4414d7d48674c246ebd8ca9bf.
- Exact source blobs reviewed: comparator 5ceee9033973ed8f0cb54c231999e13dea294d27; focused tests 6658e19af610c31c38ab006488430dacaff17606.
- Disposition: FORMAL_RELATIONS_VALID_ONLY_ON_RESTRICTED_JSON_DOMAIN; DIRECT_PYTHON_CALL_DOMAIN_UNDER-SPECIFIED; TEST_EXECUTION_STILL_BLOCKED. No source/test changes.

## 1. Executive conclusion

The four relations are mathematically sound when their preconditions are made explicit. Stage 3's original wording was too broad if read as applying to every Python object accepted by the function's current `isinstance` checks. The comparator is designed for normalized JSON envelopes, but the callable Python API admits a wider object domain than strict JSON values. Several such values can fail during sorting or serialization, or make output behavior depend on custom Python methods.

This is a contract-boundary finding, not a claim that JSON CLI inputs commonly trigger the problem. The CLI uses Python's `json.loads`, which itself accepts non-standard `NaN` and `Infinity` constants by default. Therefore even the CLI boundary is not fully strict RFC JSON without an explicit parse-constant rejection policy.

No issue was dynamically reproduced in Stage 5. The runner blocker remains. All findings below are static derivations from the exact source revision.

## 2. Actual implementation contract inspected

The comparator:
- requires the outer replay to satisfy `isinstance(records, list)`;
- requires each envelope to satisfy `isinstance(record, dict)`;
- rejects missing and extra envelope keys;
- checks fixed schema/game/source/disposition/adapter/health values;
- checks `event_id` and `event_type` with `isinstance(..., str)`;
- checks `sequence` with exact `type(value) is int` and non-negative;
- validates `observed_at` as a timezone-aware ISO-8601 string;
- constrains optional game-mode and event-time values to string or null;
- requires a non-empty evidence-reference string and non-empty payload dict;
- rejects duplicate event IDs within each input;
- indexes records by event ID;
- compares complete records using `json.dumps(..., sort_keys=True, separators=(",", ":"))`;
- sorts shared, added, and removed IDs using Python string ordering;
- returns sorted ID-based arrays and count fields.

It does not recursively validate payloads as strict JSON, reject non-finite floats, require exact built-in list/dict/string types, or normalize Unicode/case/whitespace in event IDs. Array order in a nested payload remains significant; object key order is canonicalized by sorted-key serialization. Semantic `sequence` values are compared as ordinary record fields; they are not used to sort events.

## 3. Relation-by-relation adversarial disposition

### MR-1 — Identity

**Law.** For a valid input replay A in the restricted domain, D(A,A) has before=after=|A|, every event ID unchanged, and empty added, removed, and changed arrays. All static metadata fields retain their fixed values.

**Necessary preconditions.**
- A is a finite list of valid envelopes.
- Event IDs are unique within A.
- IDs are exact built-in strings for the broad direct-call API, or otherwise constrained to ordinary JSON-decoded strings with no overridden comparison/hash behavior.
- Every compared record is a JSON-safe tree supported by the canonical serializer; no cycles, custom serialization hooks, mixed incomparable mapping keys, or non-finite numeric values.
- Input is stable during the call (no concurrent mutation).

**Adversarial checks.**
- Empty A is already covered, but it is a weak identity case: all result categories are empty and it does not exercise record matching or serialization.
- Non-empty identity is not directly covered.
- Duplicate IDs and malformed envelopes are rejected; MR-1 does not apply to invalid inputs.
- Same object references are not required; two independently constructed but serialization-equivalent envelopes should classify as unchanged.
- Dict insertion-order changes do not constitute a record change because keys are sorted. Nested array permutation does constitute a record change.
- Distinct ID strings that differ by case, whitespace, or Unicode normalization remain distinct. The implementation does not normalize them.

**Falsifier.** Any valid restricted-domain A for which D(A,A) reports a non-unchanged ID, nonzero added/removed/changed count, or inconsistent before/after count.

**Disposition:** KEEP. Add a non-empty identity case only if a later authorized tests-first stage has a runner.

### MR-2 — Direction reversal

Let R=D(A,B), and R'=D(B,A).

**Exact transformation.**
- `R'.counts.before = R.counts.after`
- `R'.counts.after = R.counts.before`
- `R'.counts.unchanged = R.counts.unchanged`
- `R'.counts.added = R.counts.removed`
- `R'.counts.removed = R.counts.added`
- `R'.counts.changed = R.counts.changed`
- `R'.unchanged_event_ids = R.unchanged_event_ids`
- `R'.added = R.removed` and `R'.removed = R.added`, preserving the exact record snapshots
- `R'.changed` has the same event IDs and order; for each entry, `before` and `after` are exchanged exactly.
- Fixed metadata fields remain identical.

**Necessary preconditions.** A and B each satisfy the restricted valid-input domain, have unique IDs within themselves, and are stable during both calls. No requirement that their ID sets be disjoint; shared IDs are the point of the relation.

**Counterexamples / limits.**
- Duplicate IDs or malformed envelopes cause rejection, not a reversal relation.
- Without exact JSON-safe values, one direction may fail during sort/serialization; the law is not a totality guarantee for arbitrary Python objects.
- The changed list remains sorted by shared event ID; reversal does not reverse list order.
- The added and removed arrays swap exactly, not merely their ID sets.

**Falsifier.** Any mismatch in one of the count equations, record arrays, unchanged IDs, changed IDs/order, or exact before/after snapshots under the stated domain.

**Disposition:** KEEP. This is the strongest candidate for a new independent algebraic test because no current direct reversal assertion was found.

### MR-3 — Shared-disjoint extension

Let A' = A ∪ C and B' = B ∪ C, where C is a finite collection of k valid envelopes whose IDs are pairwise unique and disjoint from IDs(A) ∪ IDs(B), and each same ID maps to the same JSON serialization in both appended collections.

**Exact transformation.**
- before and after counts each increase by k;
- unchanged count increases by k;
- added, removed, and changed counts remain identical;
- added, removed, and changed record arrays remain exactly identical;
- unchanged IDs become the sorted union of the original unchanged IDs and IDs(C).

**Necessary preconditions.**
- A, B and C each satisfy the restricted valid-input domain.
- IDs are unique within each resulting input.
- IDs(C) are disjoint from both original input ID sets.
- For each c in C, the before and after records are serialization-identical; do not merely rely on Python object equality.
- C is not mutated between constructing A' and B'.

**Counterexamples / limits.**
- If an appended ID overlaps an existing ID, the comparator rejects the input as duplicate; the relation does not apply.
- If appended records share IDs but differ in any compared serialized field, those IDs become changed rather than unchanged.
- The unchanged ID list is globally sorted. New IDs can appear anywhere in that list; the old list is not necessarily a prefix or suffix.
- The relation does not require appending to the end of the Python list. Array position is irrelevant for the outer list, provided IDs remain unique and records stable.
- Count delta is k, not necessarily one.

**Falsifier.** Any change to the original added/removed/changed results, any non-k count delta in before/after/unchanged, or failure to include exactly the new IDs in unchanged.

**Disposition:** KEEP WITH STRICT DISJOINTNESS. Existing test coverage does not directly exercise this relation.

### MR-4 — Single-field mutation

Let A and B share one event ID x. Replace exactly one allowed field value in B[x] with a distinct, valid value, retaining event_id and all other fields. The mutation must alter the compact sorted-key JSON serialization.

**Expected result.** x is in changed; its changed record contains exact original and mutated snapshots; all other event classifications remain unchanged. Counts move only as required by the category transition: if x was previously unchanged, unchanged decreases by one and changed increases by one; before/after counts do not change.

**Mutable-field selection.**
- Practical valid candidates: `sequence` (non-negative exact integer), `game_mode` (string/null), `event_time_estimate` (string/null), `observed_at` (valid timezone-aware ISO string), `evidence_reference` (non-empty string), and `payload` (non-empty JSON object).
- `event_id` cannot change while retaining the same matching key.
- Fixed-value fields such as schema_version, game_id, source_class, live_use_disposition, source_adapter, and source_health cannot be mutated to another valid value under the current validator.
- `event_type` has a limited allowed set; a change between two allowed event types is valid.
- Changes only to object insertion order are not mutations under the comparator's equality relation.
- Equivalent timestamp strings with different textual offsets are still different serialized values and are classified changed; the comparator does not normalize instants.
- A nested payload array reorder is a serialized change; a nested object key reorder is not.

**Falsifier.** A distinct valid serialization for the shared ID is not classified as changed, or the changed snapshots do not exactly preserve the respective input records.

**Disposition:** KEEP, BUT NARROW. Strengthen the existing payload-mutation assertion with exact snapshots and add a semantic sequence-value mutation. Avoid a large matrix of every field unless a specific bug class justifies it.

## 4. Accepted-input boundary and static hazards

### 4.1 String subclasses

The validator uses `isinstance(event_id, str)`. A custom `str` subclass can override ordering, equality, hashing, or methods such as `strip`. The comparator subsequently uses IDs as dict/set keys and calls `sorted(...)`. Thus the accepted direct-call domain is wider than ordinary strings, and output determinism is not established for arbitrary subclasses.

The previous Stage 4 note specifically mentioned overridden comparison behavior. This is a valid static concern, but no exploit/reproduction is claimed.

**Possible contract remedies for later consideration:** require `type(event_id) is str`; alternatively normalize to a built-in string only if doing so preserves the intended exact ID contract and is documented. Exact-type validation is the simpler fail-closed choice. Do not change source in this stage.

### 4.2 Dict/list subclasses and custom mappings

The outer list and record checks also use `isinstance`. Subclasses may override iteration, key access, membership, or mutation behavior. The function's annotations do not enforce runtime types. A stricter direct-call contract could require exact built-in list and dict objects.

### 4.3 Nested payload serialization domain

Payload validation checks only that payload is a non-empty dict. It does not recursively validate JSON values. Direct Python callers can pass:
- non-string object keys (including mixed key types that may be incomparable under `sort_keys=True`);
- custom objects that JSON encoding cannot serialize;
- cyclic structures;
- non-finite floats;
- custom containers or values with serialization behavior.

These may raise exceptions outside the CLI's currently caught exception tuple, or produce non-standard JSON encodings. The CLI's `json.loads` accepts NaN/Infinity by default in Python unless `parse_constant` rejects them. This is a separate strictness issue from string subclasses.

**Scope implication:** define the intended public contract as strict JSON data, not arbitrary Python object graphs. If the contract must be RFC-compliant JSON, reject non-finite constants and require string object keys recursively. The current implementation does not fully enforce that contract.

### 4.4 Event-ID normalization and sorting

IDs are not stripped, case-folded, or Unicode-normalized. The validator only rejects strings whose `strip()` result is empty. Consequently, leading/trailing whitespace in a non-empty ID is retained, and case or canonically equivalent Unicode spellings remain distinct. Sorting uses Python's lexicographic string ordering, not locale-aware collation.

This is deterministic for built-in strings but should be documented as an exact opaque-ID policy. No normalization should be added silently because it could merge IDs or change identity semantics.

### 4.5 Numeric and JSON equality

The comparator uses serialized representation, not Python structural equality. Thus `1` and `1.0` serialize differently; `-0.0` and `0.0` also serialize differently; nested object key order is ignored; nested array order is preserved. The intended semantics are representation-sensitive canonical JSON comparison, not mathematical numeric equivalence.

## 5. Revised domain definition for all four relations

For the laws to be treated as total over the declared input domain, use this restricted domain in future test specifications:

1. Outer replay is an exact built-in list.
2. Every envelope is an exact built-in dict with the exact allowed key set.
3. Every event_id is an exact built-in str, non-empty after strip, and unique per replay.
4. Every recursively nested value is a JSON-compatible built-in value: null, bool, int, finite float, str, list, or dict with exact built-in string keys; no cycles or custom objects.
5. Existing envelope field validators pass.
6. Inputs remain immutable during each comparator call.
7. For MR-3, appended IDs are disjoint from both original replay ID sets and appended records are serialization-identical across both inputs.

This is a proposed contract domain, not the currently enforced contract. The CLI should also reject NaN/Infinity if strict RFC JSON is intended. These requirements should be converted into implementation decisions only after explicit authorization and an executable verification path.

## 6. Existing-test overlap and recommended minimal future suite

| Candidate | Existing coverage | Recommendation |
|---|---|---|
| MR-1 non-empty identity | Empty identity only | Add one non-empty mixed-record identity test |
| MR-2 reversal | None direct | Add one mixed-category reversal test with exact arrays/snapshots/counts |
| MR-3 shared-disjoint extension | None direct | Add one two-record disjoint extension test |
| MR-4 payload mutation | Payload mutation exists; snapshots not asserted exactly | Strengthen exact before/after assertions |
| Sequence mutation | Not directly covered | Add one valid sequence mutation case |
| Outer array permutation | Already covered | Retain; do not duplicate |
| Nested object key permutation | Implicitly supported by serializer; not directly tested | Optional only if contract clarity warrants |
| Strict JSON tree validation | Not covered recursively | Separate contract decision; do not fold into metamorphic suite without scope approval |

Recommended priority if implementation is later authorized: MR-2; strengthen MR-4 and sequence mutation; MR-1; MR-3. Keep the suite small and avoid redundant cases.

## 7. Claims, verification and safety

- Stage 5 evidence class: DEFINITION + DERIVATION + STATIC_REVIEW.
- No dynamic reproduction, tests, compile, CLI, CI, benchmark, or runtime measurement.
- OW2-KNOW-031 remains UNPROMOTED / NOT_TESTED; this review refines its preconditions, not its promotion state.
- ADAPT-OW2-035 remains PROPOSED / FORMALIZED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- Runner blocker from Stage 4 remains unresolved.
- No source/test/schema/dependency/workflow/checklist acceptance changes.
- Rights UNKNOWN / DEFERRED; trust gates UNKNOWN; live-use authorization NOT_EVALUATED; OW2-BLK-006 active; F8/F9 untouched.
- Offline synthetic scope only; no game/account/provider/network/process/bridge/device access or actuation.

## 8. Next bounded action

Stage 6 should reconcile this restricted JSON-domain contract with the existing task acceptance criteria and decide whether the minimal test additions are justified. Preserve the runner blocker; do not edit source/tests or relax the acceptance gate. If the user authorizes a contract hardening proposal, prepare it separately with exact validation semantics and negative tests, but do not implement without an authorized execution path.
