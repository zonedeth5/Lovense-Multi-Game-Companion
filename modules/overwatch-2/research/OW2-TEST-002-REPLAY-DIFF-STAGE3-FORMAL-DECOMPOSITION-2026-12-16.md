# Stage 3 — Formal decomposition of replay-diff metamorphic relations

- **Run / cycle / turn:** Run 6 / Global Cycle 167 / Overwatch Module Cycle 166 / Turn 1.
- **Task:** `TASK-OW2-TEST-002-REPLAY-DIFF-001` / `OW2-TEST-003.a`.
- **Stage:** 3 of 9 — formal decomposition only.
- **Opening branch head:** `a805676bdaba3940b31d6638312e1a4e3535d673`; Stage 3 sign-in commit: `8f3331089563eef53be850d8e0bd2caccad8509d`.
- **Disposition:** `STAGE3_FORMAL_SPEC_COMPLETE_WITH_LIMITS; FOUR_RELATIONS_FORMALIZED; NO_SOURCE_OR_TEST_CHANGES`.
- **Evidence classes:** DEFINITION + DERIVATION + STATIC_REVIEW. The paper remains EXTERNAL methodological support only.
- **Safety:** offline synthetic replay envelopes only. No real/private assets, training, game/provider/account/network/process, bridge, device, or actuation.

## 1. Exact implementation contract reviewed

Current comparator and focused test blobs were fetched from `community-development`:

| Artifact | Blob |
|---|---|
| `poc/offline-replay/compare_replays.py` | `5ceee9033973ed8f0cb54c231999e13dea294d27` |
| `poc/offline-replay/test_compare_replays.py` | `6658e19af610c31c38ab006488430dacaff17606` |
| `poc/offline-replay/replay.py` | `f404c31d2e98e988111107fb7ac2a6acb9d8ff80` |
| `poc/offline-replay/lifecycle.py` | `caf3786e18a4286e9e63d41a751c6a169b2fb72e` |
| `poc/offline-replay/test_replay.py` | `326d7439bfd8e0e74a16b6dda47c8a9a42073d46` |
| `poc/offline-replay/test_lifecycle.py` | `b64988464cc8371ed756567a90be479306f77bf8` |

The comparator validates each record before indexing. Accepted inputs are JSON-compatible arrays of objects with exactly the allowlisted envelope fields; schema/game/source/disposition/adapter/health markers must match the offline OW2 constants; IDs must be non-empty strings and unique within each input; event types must be one of the two supported types; sequence must be a non-negative exact integer; timestamps must be timezone-aware ISO-8601 strings; optional mode/time-estimate fields must be string or null; evidence reference must be non-empty; and payload must be a non-empty object. Empty arrays are valid. Duplicate IDs are rejected even when the duplicate records are byte-for-byte/logically identical.

The comparator does **not** enforce sequence monotonicity or uniqueness across distinct event IDs. That is a producer/lifecycle concern, not a comparator precondition. It does not sort records by `sequence`. It indexes by `event_id`, compares full records using `json.dumps(record, sort_keys=True, separators=(",", ":"))`, and sorts output categories by event ID.

For valid inputs, let:
- (A) be the before-array and (B) the after-array;
- (I_A), (I_B) be their unique event-ID sets;
- (r_A(i)), (r_B(i)) be the records indexed by ID;
- (J(r)) be the comparator's sorted-key compact JSON serialization.

Define:
- (U = {i in I_A cap I_B : J(r_A(i)) = J(r_B(i))}) (unchanged);
- (C = {i in I_A cap I_B : J(r_A(i)) \ne J(r_B(i))}) (changed);
- (P = I_B \setminus I_A) (added);
- (M = I_A \setminus I_B) (removed).

The output is the canonical sorted representation of these four disjoint categories:
- `unchanged_event_ids`: sorted IDs in (U);
- `added`: full (r_B(i)) records for sorted IDs in (P);
- `removed`: full (r_A(i)) records for sorted IDs in (M);
- `changed`: sorted objects `{event_id, before: r_A(i), after: r_B(i)}` for IDs in (C).

The count identities are:
- (|A| = |U| + |C| + |M|)
- (|B| = |U| + |C| + |P|)

These identities are direct consequences of unique IDs and the disjoint partition of each ID set. They are useful invariant checks, not substitutes for category-content assertions.

## 2. Formal metamorphic relations

### MR-1 — Identity

**Preconditions**
1. (X) is a valid comparator input: every record passes the current envelope validator and all IDs are unique.
2. The same logical JSON array is supplied as both arguments.

**Required result**
- (D(X,X)) has all IDs in `unchanged_event_ids`, in sorted order.
- `added`, `removed`, and `changed` are empty.
- `counts.before = counts.after = counts.unchanged = |X|`; the other category counts are zero.
- Fixed result metadata remains unchanged.

**Falsifiers**
- Any ID is not unchanged, any other category is non-empty, or any count differs.
- A duplicate or malformed record is silently accepted rather than rejected (validation behavior is a separate negative assertion).

**Limitations**
- Identity is undefined as a successful diff for invalid inputs; the comparator raises `ValueError`.
- A same-array identity test is not evidence of correctness for the individual record validator.

### MR-2 — Direction reversal

**Preconditions**
1. (A) and (B) are independently valid inputs with unique IDs.
2. The comparison (D(A,B)) succeeds.

**Required transformation**
For (R=D(A,B)) and (R'=D(B,A)):
- before/after counts exchange; unchanged count is identical;
- (R'.added = R.removed) and (R'.removed = R.added), including exact full record values;
- `unchanged_event_ids` is identical;
- the set and order of changed IDs is identical;
- each changed entry keeps its ID and exchanges `before` and `after` exactly;
- changed count is identical; added and removed counts exchange;
- fixed result metadata is identical.

This is an involution: applying reversal twice returns the original result.

**Falsifiers**
- Added/removed fail to exchange; any changed snapshot is not swapped exactly; unchanged IDs change; or counts violate the exchange equations.

**Limitations**
- This relation cannot establish that either input is semantically true. It only checks the comparator's symmetry.

### MR-3 — Shared disjoint extension

**Preconditions**
1. (A) and (B) are valid inputs.
2. (R) is a finite set/list of valid records with unique IDs.
3. Every ID in (R) is disjoint from (I_A \cup I_B).
4. The exact same records in (R) are appended to both arrays; each record is JSON-compatible.

**Required transformation**
Let (A^+=A mathbin{+!!+} R), (B^+=B mathbin{+!!+} R), and (k=|R|):
- the original added, removed, and changed records remain exactly unchanged;
- the original unchanged IDs remain present and the new IDs (I_R) are added to the sorted unchanged-ID set;
- `counts.before`, `counts.after`, and `counts.unchanged` each increase by (k);
- added, removed, and changed counts remain unchanged;
- all fixed metadata remains unchanged.

**Falsifiers**
- Any pre-existing category changes; a shared new record is not unchanged; counts do not increase as specified; or an ID collision causes an invalid successful result instead of duplicate-ID rejection.

**Limitations**
- The disjointness condition is essential. If an appended ID already exists on either side, duplicate rejection or a different classification may occur; that is not a counterexample to the relation because its precondition is violated.

### MR-4 — Single-field mutation sensitivity

**Preconditions**
1. (A) and (B) are valid inputs with unique IDs.
2. A selected ID (i) exists in both inputs.
3. Construct (B') by changing exactly one compared, mutable field in (r_B(i)), leaving its `event_id) and every other record unchanged.
4. The mutated record still passes the comparator validator and remains JSON-compatible.
5. Its canonical serialization differs: (J(r_B(i)) \ne J(r'_B(i))).

**Required transformation**
- (i) is classified as changed in (D(A,B')), with exact original and mutated records preserved in `before` and `after`.
- All classifications for IDs other than (i) are unchanged.
- Category counts change only as required by the original classification of (i): if it was unchanged, unchanged decreases by one and changed increases by one; if it was already changed, changed remains one; added/removed are unaffected.

**Mutable-field boundary**
Potential valid mutation targets include `sequence` (another non-negative exact integer), `observed_at` (another timezone-aware ISO-8601 value), `game_mode` / `event_time_estimate` (string or null), `evidence_reference` (non-empty string), `payload` (another non-empty JSON object), and `event_type` (the other allowed event type). The comparator checks only that payload is a non-empty object; it does not enforce event-type-specific payload shape.

The following are not valid one-field mutation cases under the current validator: changing `event_id` while claiming the ID is shared; changing fixed schema/game/source/disposition/adapter/health markers; making payload empty; using a negative, boolean, or non-integer sequence; or making timestamps naive/invalid. Changing `event_id` instead yields a removed ID plus an added ID, not a changed record.

**Falsifiers**
- A valid one-field change with different canonical serialization is reported unchanged or disappears from the result.
- Exact before/after snapshots are not preserved.
- An unrelated ID's classification changes.

**Limitations**
- This relation tests sensitivity of full-record equality, not semantic correctness of a changed event. It does not prove that the comparator validates every domain-specific payload rule.

## 3. Existing-test redundancy and gaps

| Relation / property | Existing coverage | Stage 3 assessment |
|---|---|---|
| Identity | Empty-input test checks zero category counts only; no non-empty (D(X,X)) case. | Non-empty identity adds distinct coverage. |
| Direction reversal | No direct reverse-call relation test. | Non-redundant; high-value algebraic consistency check. |
| Shared-disjoint extension | No direct common-extension test. | Non-redundant; checks independence of unrelated shared IDs. |
| Field mutation | Main classification test mutates a payload value and checks that the ID is changed; it does not assert exact before/after snapshots or other mutable fields. | Partially covered. Strengthen with exact snapshot assertions and at least one semantic-sequence-field mutation. A broad all-fields matrix is optional, not required for the first slice. |
| Array-order invariance | One test reverses both input arrays and asserts identical output. | Already represented; preserve it. Do not describe it as changing event sequence values. |

### Critical distinction: array order versus semantic sequence

Array-order permutation changes only the order in which records are supplied. The comparator's ID indexing and sorted output make that order irrelevant for valid unique-ID inputs.

Changing an envelope's integer `sequence` value is different: `sequence` is part of the full record serialization and therefore is compared. A valid changed sequence value must make a shared ID `changed`, even though the comparator does not sort by sequence or check sequence monotonicity. The replay producer and lifecycle reducer do enforce sequence-order constraints in their own paths; those constraints must not be silently attributed to `compare_replays`.

## 4. Recommended minimal test plan

Retain direct expected-output tests as the primary oracle and add only the smallest useful relation set:
1. **Identity:** one non-empty valid input; assert sorted unchanged IDs, empty other categories, and exact counts.
2. **Direction reversal:** a fixture containing all four categories; compare the two calls structurally and assert exact snapshot swaps and count exchange.
3. **Shared-disjoint extension:** append two valid fresh IDs to both inputs; assert all prior categories remain byte-for-byte/logically equal and only unchanged IDs/counts grow.
4. **Field mutation:** retain the existing payload-change case but assert full before/after snapshots; add a valid `sequence` mutation for a shared ID and assert changed classification. A table-driven set of other mutable fields may be added only if later mutation analysis shows a gap.
5. **Array-order invariance:** keep the existing test; broader permutations are optional and should not duplicate MR-1 through MR-4.

Candidate fault probes for later tests-first evaluation:
- exchange the implementation's added and removed set differences;
- omit or corrupt one changed record's `before` / `after` snapshot;
- omit a shared extension from unchanged IDs/counts;
- compare records while accidentally ignoring `sequence`;
- emit category records in input order rather than canonical event-ID order.

A candidate is useful only if it detects a plausible comparator fault not already caught by the current direct assertions. No mutation score or effectiveness improvement is claimed at this stage.

## 5. Stage decision

- **Formalization:** MR-1 through MR-4 are mathematically specified under explicit validator and uniqueness preconditions.
- **Selection:** retain all four as candidate tests, but treat MR-4 as a targeted strengthening of existing payload-change coverage rather than a wholly new behavior.
- **Array order:** existing permutation test is retained; it is not conflated with semantic `sequence` mutation.
- **Implementation:** NOT_AUTHORIZED_IN_STAGE_3; no source, test, schema, dependency, checklist acceptance, or runtime change.
- **Verification:** no test, compile, CI, benchmark, or runtime was executed in Stage 3. Historical focused 12/12 remains historical and is not fresh evidence.
- **Claim:** one bounded DEFINITION + DERIVATION claim is recorded as OW2-KNOW-031; UNPROMOTED.
- **Adaptation:** ADAPT-OW2-035 remains PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED pending later test-first execution and evidence of incremental fault detection.
- **Next bounded action:** Stage 4 — turn this formal specification into an explicit test-only execution plan and confirm runner/CI feasibility; do not edit source or tests unless the later stage's scope and execution path are explicitly satisfied.
