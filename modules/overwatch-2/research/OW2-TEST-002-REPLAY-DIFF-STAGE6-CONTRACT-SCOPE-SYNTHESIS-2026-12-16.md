# Stage 6 — Contract scope and acceptance synthesis

- **Run / cycle / turn:** Run 6 / Global Cycle 170 / Overwatch Module Cycle 169 / Turn 1.
- **Task:** TASK-OW2-TEST-002-REPLAY-DIFF-001 / OW2-TEST-003.a.
- **Worker:** MOD-OW2 / ChatGPT Manual Integrated Coding Agent.
- **Opening revision for substantive synthesis:** 6f16a47255555f8e533c4f99cab6e405dd88784d.
- **Sign-in:** SIGNIN-2026-12-16-CHATGPT-MOD-OW2-RUN6-C170-STAGE6-001; sign-in commit ff6d41647fc0e9aa8eb6f85865113184a17d2d9f.
- **Blocker preflight:** Stage 6 receipt appended to ISSUE_BLOCKER_POINTERS.md; decision PROCEED_WITH_LIMITS. OW2-BLK-005 continues to block execution claims; OW2-BLK-006 remains active for real/private/rights/truth/training/production/live claims.
- **Evidence class:** DEFINITION + DERIVATION + STATIC_REVIEW. No dynamic reproduction or execution.

## 1. Decision

**The strict JSON-safe domain is part of the replay comparator's public contract and therefore part of the feature's eventual acceptance boundary. Its implementation should be isolated as a bounded contract-hardening child task, not mixed into the metamorphic-test change set.**

This separates two questions that Stage 5 identified:

1. **Comparator semantics:** Given two valid normalized JSON replay arrays, does the event-ID keyed diff classify and report records deterministically?
2. **Input-domain enforcement:** Does the Python API and CLI reliably reject values outside that JSON domain before indexing or serialization?

The first is the feature's core behavior. The second is a distinct validation/exception-boundary concern, with its own negative-test matrix and potential traversal cost. However, the comparator cannot be declared fully accepted for its public Python API while the declared JSON precondition is neither enforced nor explicitly guaranteed by an upstream private caller. The hardening child is therefore a prerequisite to closing the parent feature's public-input acceptance, not an unrelated optional enhancement.

**Do not silently broaden the accepted domain.** The target domain should be ordinary JSON values: exact built-in list/dict/string containers and strings where required; recursively nested null, booleans, integers, finite floats, strings, lists, and string-keyed dictionaries; no cycles or custom Python objects; unique non-empty opaque event IDs within each replay; stable inputs during a call. Preserve exact event-ID text: no trimming, case folding, or Unicode normalization. Reject non-finite numeric constants at CLI parsing as well as in direct API values.

This is a proposed contract, not current implementation behavior. The present code still uses broad `isinstance` checks for list/dict/string fields, validates payload only shallowly, serializes records using sorted-key compact JSON, and calls `json.loads` without a `parse_constant` rejection. Exact source/test blobs reviewed: comparator `5ceee9033973ed8f0cb54c231999e13dea294d27`; focused tests `6658e19af610c31c38ab006488430dacaff17606`.

## 2. Scope split and acceptance relationship

| Workstream | Belongs to | Acceptance treatment |
|---|---|---|
| Event-ID set classification, sorted output, exact snapshots, counts | Core replay-diff feature | Core acceptance |
| MR-1..MR-4 under valid JSON preconditions | Core replay-diff regression suite | Core acceptance evidence |
| Recursive JSON-tree validation and exact built-in boundary | Separate contract-hardening child task | Required prerequisite for public API acceptance |
| CLI rejection of NaN/Infinity and invalid JSON constants | Same hardening child task | Required CLI-boundary acceptance |
| Runtime benchmark of recursive validation | Hardening child, only if implementation cost is material | Measurement required before any performance claim |

Do not change the current feature's schema/version or source in Stage 6. Do not create a new service, dependency, middleware, queue, copy layer, or runtime component. The proposed validator belongs at the existing comparator boundary and should fail closed with the existing documented error style.

## 3. Minimal regression suite and priority

### P0 — comparator semantics
1. **MR-2 direction reversal:** one mixed-category fixture; assert all count equations, exact added/removed array exchange, unchanged IDs, changed ordering, and exact before/after snapshot swaps. This is the highest-value new independent relation.
2. **MR-4 snapshot strengthening:** strengthen the existing classification test to assert the complete changed record's before and after envelopes, not only its event ID.
3. **MR-4 sequence mutation:** add one valid shared-ID case changing only non-negative integer `sequence`; assert it is classified as changed and snapshots differ only in that field. Do not conflate this with outer input-array permutation.
4. **MR-1 non-empty identity:** one valid non-empty replay compared with itself (or an independently constructed serialization-equivalent copy); assert all records unchanged, exact counts, sorted IDs, and empty other categories.

### P1 — input-domain enforcement (separate child task)
Use a compact table-driven negative suite covering:
- list/dict/string subclasses at the public API boundary;
- nested payload values that are not JSON-safe (custom objects, mixed/non-string keys, cycles);
- NaN and positive/negative Infinity in direct Python values;
- CLI JSON constants NaN/Infinity rejected with a deterministic nonzero exit and controlled stderr;
- ordinary nested JSON values, finite numbers, nulls, booleans, and empty/non-empty valid nested containers accepted according to the final contract.

Avoid one test per arbitrary custom class if a table-driven case proves each distinct rejection branch. Keep failure messages stable enough to diagnose but avoid overfitting tests to incidental wording.

### P2 — optional relation
- **MR-3 shared-disjoint extension:** retain as a candidate, but defer unless Stage 7/8 demonstrates a specific comparator fault class not already detected by direct assertions and MR-2/MR-4. Its extra fixture and maintenance cost are not justified by current evidence alone.

### Retain existing coverage
- Keep the existing outer-array permutation test; it checks input-order invariance and is not a substitute for MR-2 or a semantic sequence mutation.
- Keep direct expected-output classification tests as the primary oracle.
- Keep duplicate-ID, schema, required-field, source/disposition, and sequence-type rejection tests.

## 4. Static criteria versus dynamic acceptance

**Can be established by static reasoning now**
- The exact set-theoretic equations for MR-1..MR-3 and serialization-sensitive condition for MR-4.
- Event IDs are matching keys and output sort keys; current implementation does not normalize them.
- `sequence` is compared as a record field and is not used as a comparator sort key.
- The current tests already cover basic categories, duplicate IDs, selected invalid envelope fields, and outer-array permutation; they do not directly assert reversal, non-empty identity, or exact changed snapshots.
- A recursive JSON validator adds a traversal over each input tree; no new product runtime component is inherently required.
- The runner gap is independent of the static contract conclusion.

**Requires exact-revision dynamic verification**
- Actual validator behavior for subclasses, custom objects, cycles, mixed keys, non-finite floats, and malformed nested trees.
- CLI behavior for NaN/Infinity and controlled error/exit status.
- MR-2/MR-4/MR-1 regressions against the committed comparator.
- RED evidence for each meaningful regression, minimal GREEN fix if authorized, focused and combined replay/lifecycle suites, compile, and exact-commit fetchback.
- Validation traversal performance and test-maintenance cost, if a performance claim is proposed.

No dynamic reproduction, tests, compile, CLI, CI, benchmark, or runtime was run in this Stage 6 turn. Stage 4's runner blocker remains unresolved; no authorized local runner, matching workflow, or workflow-dispatch path has been established.

## 5. Adversarial checks and falsifiers

- A valid JSON-domain counterexample to any MR equation falsifies the corresponding law.
- If the task's actual public API is explicitly narrowed to private callers that guarantee JSON-only values, recursive validation may be reconsidered as a separate API-contract concern; that guarantee must be documented and verified, not assumed.
- If exact built-in enforcement rejects valid inputs that the declared JSON contract intends to support, revise the contract or validator design before implementation.
- If nested validation is bypassable through subclasses, custom mappings, mutation during validation, or parser constants, the hardening acceptance fails.
- If validation materially increases runtime cost, measure against a pinned baseline and evaluate whether a prevalidated internal representation can preserve correctness with lower repeated traversal. No optimization should weaken the accepted-domain guarantee.
- If MR-2/MR-4/MR-1 do not detect a fault beyond current direct assertions, remove redundant cases rather than inflate the suite.

## 6. Claims and adaptation state

- OW2-KNOW-031: remains UNPROMOTED / NOT_TESTED.
- OW2-KNOW-032: remains DERIVATION + STATIC_REVIEW; UNPROMOTED / NOT_TESTED. Stage 6 clarifies the claim's project implication; it does not create empirical evidence.
- ADAPT-OW2-035: PROPOSED / FORMALIZED / ADVERSARIALLY_REFINED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. The comparator metamorphic tests remain separate from the JSON-domain hardening child.
- No new claim is added; the existing OW2-KNOW-032 is sufficient for this bounded conclusion.

## 7. Architecture-overhead audit

- Runtime pipeline unchanged: fixture JSON → replay validation/normalization → offline synthetic envelopes → pure event-ID comparator.
- No dependency, process, service, middleware, queue, provider, bridge, device, copy layer, or schema change.
- P0 tests add only paired synthetic fixtures and result assertions; P1 hardening may add an O(n) traversal in the total number of nested JSON values. This is a structural complexity estimate, not a measured cost.
- Runtime latency, CPU, memory, allocations, I/O, peak working set, package size, test duration, and maintenance cost remain NOT_MEASURED.
- Disposition: NO_ARCHITECTURE_CHANGE; retain execution blocker.

## 8. Stage disposition and next action

**Stage 6 outcome:** CONTRACT_SCOPE_SYNTHESIZED_WITH_LIMITS. Strict JSON-domain enforcement is a prerequisite of public API acceptance, but should be implemented as a separately scoped child task with independent negative tests. Core comparator metamorphic tests remain a small P0 suite. No implementation is authorized by this Stage 6 synthesis, and no source/test/checklist acceptance state changes.

**Next bounded action:** Stage 7 — certify the exact claim scope and evidence status for OW2-KNOW-032 and ADAPT-OW2-035; keep all dynamic acceptance and runner gates open.
