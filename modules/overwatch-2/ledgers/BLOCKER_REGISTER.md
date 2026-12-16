# Overwatch 2 Blocker Register

Status: ACTIVE REGISTER — Run 2 / Global Cycle 96 / Turn 22.
Purpose: make unresolved dependencies visible, owned, evidence-linked, and independently processable. A blocker is not cleared by elapsed time, adjacent progress, or an unverified status report.

## Processing contract

For each blocker, preserve a stable ID and record: scope, severity/priority, affected acceptance criteria, dependency, owner, evidence required, next bounded action, status, resolution evidence, and closure reviewer.
Process one blocker per dedicated bounded turn. A blocker may be RESOLVED, DEFERRED_WITH_REASON, or REJECTED_AS_NOT_A_BLOCKER; never silently delete it. Re-open if new evidence invalidates closure.
Do not block independent safe work merely because a separate decision is pending. Do not bypass a blocker to claim completion.

## Active blockers

| ID | Blocker | Priority | Status | Evidence required | Next bounded action |
|---|---|---:|---|---|---|
| OW2-BLK-001 | Corrected MatchingGraphInputBoundary implementation plan lacks explicit user approval. | P1 | RESOLVED — USER_APPROVAL_RECEIVED | Explicit user approval of exact plan blob ab0d597b620a5126808423bf6b9a7fb0ec8424c8, including the proposed 6×6 cap, recorded in Run 4 / Global Cycle 141 closure addendum. | Approval gate satisfied; implementation remains subject to separate BLK-002 processing, BLK-005 exact-revision evidence, tests-first plan, and all safety gates. |
| OW2-BLK-002 | Proposed 6×6 exhaustive-search cap lacks measured performance evidence. | P1 | EVIDENCE_PENDING — PERFORMANCE_EVIDENCE_ONLY | Exact user approval of the 6×6 cap is recorded; still required: exact-revision synthetic benchmark with raw latency/memory results and predeclared acceptance thresholds. | Defer closure until approved boundary is implemented and benchmarked in an authorized offline environment. |
| OW2-BLK-003 | OW2-PAIR-001.c/.d/.e prerequisite traceability to OW2-EXP-001.f3/.f4 work was not reconciled. | P1 | RESOLVED — TRACEABILITY_RECONCILED | Exact checklist rows, current source/test blob IDs, dependency chain, and historical synthetic CI evidence recorded in Turn 24 closure receipt. | No further traceability action; canonical .c/.d/.e checkboxes remain open until the conjunctive pair acceptance gate passes. |
| OW2-BLK-004 | User-reported read-only script execution has no captured command, output, exit code, or artifact identity in the repository record. | P2 | EVIDENCE_PENDING | User-provided or repository-stored read-only run result; do not infer write capability or implementation. | Request/import the exact read-only result and classify what it verified. |
| OW2-BLK-005 | Committed matching-oracle script execution and exact committed-revision test evidence remain unverified. | P1 | NOT_RUN_OR_NOT_RECORDED | Exact commit/file identity, raw case results, test command, exit status, environment, and reproducible fetchback. | Inspect test harness and run only the authorized offline/synthetic verification after plan gate is satisfied. |
| OW2-BLK-006 | Annotation truth / metric policy and real-data transfer remain unestablished. | P1 | EXTERNAL_EVIDENCE_GATE | Authorized annotation policy, provenance, truth adjudication, and predeclared evaluation protocol. | Keep project/production promotion blocked; document exact evidence needed without using real/private data. |

## Closure rules

- User-decision blockers require an explicit user decision; a worker cannot self-approve them.
- Evidence blockers require inspectable artifacts and exact identities, not narrative claims.
- Safety/rights status remains UNKNOWN / DEFERRED unless independently established; this register grants no rights or live-use authorization.
- Stage 9 recursive audit must verify blocker IDs, status transitions, evidence links, and absence of orphaned/open blockers marked complete.

## Turn 22 disposition

- Inventory created from the current root footer and Turn 21 handoff.
- No blocker resolved by this inventory.
- Read-only script execution is recorded as USER_REPORTED / EVIDENCE_PENDING; no repository write or implementation is inferred.
- Next dedicated blocker-processing turn: OW2-BLK-003 prerequisite traceability, unless a higher-priority user decision or new evidence changes the queue.


## Turn 24 closure — OW2-BLK-003 prerequisite traceability

- **Disposition:** RESOLVED — TRACEABILITY_RECONCILED. This closes only the documentation/lineage ambiguity named by this blocker. It does not mark .c, .d, .e, f3, f4, or the full focus pair complete.
- **Canonical checklist rows:** `modules/overwatch-2/WORK_CHECKLIST.md` rows OW2-PAIR-001.c (preserve unknown/ambiguous labels and prevent conversion to positive event ground truth), .d (deterministic temporal grouping with explicit onset/offset and grouping-window semantics), and .e (combined-pipeline adversarial tests for leakage, duplicates, missing labels, ordering, boundary cases, and abstention). All three canonical checkboxes remain unchecked because pair-level acceptance is conjunctive.
- **Dependency chain verified from current source imports and documentation:**
  1. **.a provenance envelope** — `modules/overwatch-2/tools/dataset-audit/validate_provenance_contract.py` blob `52e68f958e780ee2ca8f01fc02bf271c8cf6f3b8`; test `tests/test_provenance_contract.py` blob `976c2dd619540093e4638b8791904ba4da4c355b`.
  2. **.b source-group / duplicate / cross-version audit** — `validate_source_groups.py` blob `8ecee861bdb9671d2f877211324bd40632530011`; test `tests/test_source_groups.py` blob `052d6afd95c6b3a5affe0bd0195020872acc5d05`. It consumes the .a provenance envelope.
  3. **.c semantic-state and lineage gate** — `validate_semantic_status.py` blob `d14449c1e1ad9d9e0999f67ebd7cef1aba29079a`; test `tests/test_semantic_status.py` blob `42187816841bc4dd47d653af14acae1212254e7d`. Current source imports .a `validate_record` and .b `audit_source_groups`; unknown/ambiguous/unreviewed/rejected states abstain rather than becoming positive truth.
  4. **.d TEMP-A temporal grouping** — `temporal_grouping.py` blob `d2c1796112f23d9d3f357f293827898556df02c6`; test `tests/test_temporal_grouping.py` blob `6d89bacefc26bab0a34721fe0f813a2e852b938a`. Current source imports .c `audit_semantic_status`; frame-index-only grouping partitions by source group, timebase, source clock, and normalized label.
  5. **.e composed f3/f4 integration tests** — `tests/test_f3_f4_integration.py` blob `a94331c1402001eaea30c80e9f72a366e975ef96`. Current tests call the .d grouping entry point and exercise upstream provenance/semantic gates, source-group/split leakage, duplicate bytes, abstention, partitions, input permutation, uncertainty/lineage retention, and fixed-gap false-merge/fragmentation counterexamples.
- **CI evidence independently re-fetched:**
  - .c semantic-state checkpoint: Actions run `49460047674`, head `bc61f5ad7efc083886f684a6cd0edc2f35a4179b`, completed SUCCESS; synthetic test and Python compile steps SUCCESS. Checklist checkpoint records 16 focused cases.
  - .d TEMP-A checkpoint: Actions run `49463393004`, head `8ca4b513cbd3526fbabf136c9fa9e66d81d7cbcf`, completed SUCCESS; synthetic test and Python compile steps SUCCESS. Checklist checkpoint records 18 focused tests and 85/85 repository tests.
  - .e integration checkpoint: Actions run `49467123752`, head `b009a1186341a441ac6ad4ad798727005befc793`, completed SUCCESS; synthetic test and Python compile steps SUCCESS. Checklist checkpoint records 10 integration tests and 95/95 repository tests.
- **Downstream f3/f4 connection:** f3 admission/provenance and semantic eligibility gate feeds f4 TEMP-A grouping; .e is the composed regression layer. Event-level metric evaluation is downstream and separately represented by the canonical .f task.
- **Evidence limits:** All cited acceptance evidence is synthetic/structural. No real annotation truth, real-data transfer, frame-rate conversion, millisecond accuracy, Windows execution, performance benchmark, training, live game/provider, bridge/device, or production readiness is established. The metric evaluator keeps false-events/minute NOT_COMPUTED without verified frame-rate mapping.
- **Issue-ID correction:** The canonical checklist defines `OW2-PAIR-001.f` as event-level metrics. The separate matching-objective oracle is now named `OW2-MATCHING-ORACLE-001` in the pointer registry. Historical references are preserved and explicitly superseded; no IDs or historical records were deleted.
- **Closure reviewer:** Static repository reconciliation by current assistant turn; no independent reviewer recorded.


### Turn 24 identifier addendum

- Canonical downstream Tier 2 issue IDs are `OW2-EXP-001.f3` (dataset-family audit) and `OW2-EXP-001.f4` (temporal event grouping/evaluation). They are not `OW2-PAIR-001.f3/.f4`.
- Canonical pair prerequisite IDs remain `OW2-PAIR-001.c/.d/.e`.
- The .a→.b→.c→.d→.e pipeline relationship to OW2-EXP-001.f3/.f4 is documented as a synthetic integration dependency, not as completion of either experiment task.
- Pointer registry updated with canonical IDs; old F3/F4 labels retained as deprecated aliases only.
- BLK-003 remains RESOLVED for traceability. This identifier correction does not change acceptance status or evidence class.


## Run 4 / Global Cycle 141 / Overwatch Module Cycle 140 / Turn 1 — OW2-BLK-001 dedicated processing

- **Blocker:** OW2-BLK-001 — corrected MatchingGraphInputBoundary implementation plan lacks explicit user approval.
- **Status:** USER_DECISION_PENDING — NOT_RESOLVED. No status transition.
- **Priority / scope:** P1; exact corrected plan approval gate before any implementation of the isolated synthetic matching-objective oracle.
- **Exact plan:** `docs/superpowers/plans/2026-12-15-matching-graph-input-boundary.md`; required and fetched blob both `ab0d597b620a5126808423bf6b9a7fb0ec8424c8`.
- **Decision owner:** user. **Gate steward:** Overwatch coding agent; cannot self-approve.
- **Dependency:** explicit approval or requested revisions tied to the exact corrected plan blob.
- **Prior decision reconciliation:** prior user approval covered the architecture/design, not implementation-plan approval. Latest “Yes the blockers sounds good” authorizes blocker processing only; it does not approve the plan.
- **Evidence reviewed:** exact plan fetchback; Run 2 / Global Cycle 96 / Turn 18 design approval and Turn 20 plan correction records in task handoff; checklist plan record; current pointer map.
- **6×6 cap:** remains separate OW2-BLK-002. This processing turn makes no cap approval, runtime, or performance claim.
- **Next bounded action:** obtain the user's explicit decision on the exact plan blob. If revisions are requested, revise and fetch back a new plan before asking for approval.
- **Implementation/tests:** NOT_AUTHORIZED by this turn; no source/test edits, tests, compile, CI, or benchmark.
- **Closure reviewer:** none independent; this is an agent-recorded blocker investigation, not a resolution.
- **Processing report:** `research/OW2-BLK-001-PROCESSING-2026-12-16.md`; created in this turn, commit `eb95f494d7da347e6c49e81c6a7787cc1605b635`; exact blob pending fetchback.
- **Safety:** documentation-only; no real/private assets, game/provider/account/network/bridge/device/actuation.


## Run 4 / Global Cycle 141 / Overwatch Module Cycle 140 / Turn 1 — OW2-BLK-001 closure

- **Blocker:** OW2-BLK-001 — corrected MatchingGraphInputBoundary implementation plan lacked explicit user approval.
- **Disposition:** RESOLVED — USER_APPROVAL_RECEIVED. The user explicitly approved the corrected implementation plan, including its proposed 6×6 exhaustive-search cap, in the current project conversation at 2026-12-16T08:39:40Z (03:39:40 America/New_York).
- **Exact plan evidence:** blob ab0d597b620a5126808423bf6b9a7fb0ec8424c8 fetched and inspected in full. It defines an isolated standard-library synthetic oracle boundary, shared immutable normalized graph input, separate MC/MT/LC objectives, exact Fraction arithmetic, deterministic validation, pre-enumeration caps, tests-first tasks, and explicit no-production/no-live boundaries. The plan itself remains PLAN_ONLY; this turn did not implement it.
- **Owner:** MOD-OW2 / Checklist Worker 03; approval authority remains the user. Approval is user-decision evidence, not technical verification.
- **Acceptance/dependencies:** OW2-BLK-001 missing-approval condition is satisfied. OW2-BLK-002 remains a separately processed blocker; the approval wording includes the 6×6 cap, but its dedicated blocker turn is not collapsed into this one. OW2-BLK-005 still requires exact committed-revision test evidence before any execution claim. OW2-BLK-006 continues to constrain real-data truth, rights, empirical transfer, production, and live-use claims.
- **Evidence class/status:** USER_DECISION; VERIFIED as a recorded explicit user decision from conversation context; plan contents OBSERVED by exact blob fetch. No tests, compilation, CI, benchmark, or implementation performed.
- **Safety:** Synthetic/offline scope only. No live game/provider/account/network, bridge, device, or actuation.
- **Next:** Dedicated Stage 8 promotion-candidate processing for OW2-PROMO-CAND-001, separately from any later processing of OW2-BLK-002.


## Run 4 / Global Cycle 141 / Overwatch Module Cycle 140 / Turn 1 — OW2-BLK-001 approval-evidence reconciliation addendum

- **Superseding disposition:** RESOLVED — USER_APPROVAL_RECEIVED.
- **Reason:** prior conversation-context retrieval recovered the explicit user response “Yes” at 2026-12-16T08:39:40Z (03:39:40 America/New_York), given in direct response to a request to approve the corrected implementation plan, including the proposed 6×6 exhaustive-search cap.
- **Exact plan:** `docs/superpowers/plans/2026-12-15-matching-graph-input-boundary.md`; blob `ab0d597b620a5126808423bf6b9a7fb0ec8424c8`; current fetchback matched.
- **Approval scope:** isolated synthetic matching-objective oracle plan; strict exact Fraction threshold `0 < τ ≤ 1`; deterministic stable-ID ordering and MT tie handling; production evaluator unchanged; tests-first sequence.
- **Audit reconciliation:** the earlier Run 4 Cycle 141 provisional processing entry marked USER_DECISION_PENDING because the explicit approval was not in the visible immediate turn context. Preserve that contemporaneous entry as an audit record; this addendum supersedes its provisional disposition. The separate closure entry already appended by concurrent work is consistent with this recovered decision.
- **BLK-002:** do not close here. The explicit decision component for the 6×6 cap is evidenced, but its separate blocker also requires performance evidence; 13,327 is a combinatorial count, not measured runtime. Process BLK-002 in its own dedicated turn.
- **Implementation:** plan approval is established; no implementation, tests, compile, CI, or benchmark performed in this blocker turn. All remaining task and safety gates continue to apply.
- **Report:** `research/OW2-BLK-001-PROCESSING-2026-12-16.md`; approval-reconciliation addendum appended; latest report blob `5dcca3785b62fbcfceaf7fe5d30d25e34eb3cb61`.


### OW2-BLK-007 — F7 source/test scope expansion lacks explicit user approval

- **Priority:** P1 — user-decision gate.
- **Status:** USER_DECISION_PENDING.
- **Scope:** Proposed F7-only changes to the synthetic v2 eligibility adapter and its test file: exact built-in `EvidenceReference.status` validation; exact concrete nested EvidenceReference / PredicateInput / ComponentInput checks at composition and evaluator revalidation; tests-first regressions for status subclasses, post-construction mutation, nested subclass/stateful attribute access, ordinary statuses, and permutation invariance.
- **Origin:** Run 5 / Global Cycle 152 / Stage 8 implementation-scope/authorization preflight.
- **Why blocked:** Existing pointer `OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001` and Stage 1 plan explicitly scope the child to F1–F6. User authorization transferred ownership of that child to manual continuation but did not explicitly approve extending it to the later F7 source/test modification. The current Stage 8 request authorizes the preflight; it does not resolve this explicit approval condition.
- **Owner:** User (decision); Manual Integrated Coding Agent (MOD-OW2) (gate steward; may not self-approve).
- **Evidence required:** Explicit user approval of the exact source/test paths and bounded change listed in `research/OW2-SRC-005-REMEDIATION-STAGE8-F7-IMPLEMENTATION-AUTHORIZATION-PREFLIGHT-2026-12-16.md`.
- **Next action:** Hold source/test edits. After explicit approval, run the focused exact-revision RED regression first; only then implement the minimal change and verify v2/v1 suites and compilation.
- **Limitations:** Does not block documentation-only preflight or unrelated safe work. BLK-006 remains a separate external gate for real/private assets, rights, truth, production, and live use.
- **Resolution:** NONE. No user approval inferred; no source/test mutation or test execution.


### OW2-BLK-007 closure addendum — explicit F7 user approval

- **Date / task:** 2026-12-16; Run 6 / Global Cycle 156; TASK-OW2-SRC-005-REMEDIATION-001, F7 only.
- **Superseding status:** **RESOLVED — USER_APPROVAL_RECEIVED**, limited strictly to the F7 source/test paths and change set enumerated in the Stage 8 authorization preflight.
- **User decision:** “You may begin f7.” The decision was given directly in response to the pending F7 authorization gate; the immediately preceding preflight enumerated the exact two paths, exact nested-type/status validation changes, required tests-first RED, and explicit exclusions.
- **Authorized paths:** `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py`; `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`.
- **Boundaries:** F7 only; no F8/F9, parent task, product integration, real data, live game/provider/account/network, bridge, device, or actuation. BLK-006 remains active for real/private assets, rights, truth, training, production, and live-use claims.
- **Evidence:** USER_DECISION, verified from the current conversation; report `OW2-SRC-005-REMEDIATION-STAGE8-F7-RED-TEST-2026-12-16.md`.
- **Implementation state:** One test-only regression committed (test blob `c598ce213337bf76b059036bc0511cf33e097668`); exact fetchback verified. Test execution NOT_RUN; expected RED NOT_ESTABLISHED; source unchanged at `c71dc36ed431f707ed11b880d68f2739fe856cc7`.
- **Closure meaning:** only the user-approval blocker is resolved. F7 acceptance remains OPEN / NOT_PASSED until the required RED/GREEN and regression verification gates pass.
- **Next:** execute the focused RED regression against commit `f29c531707f9aaa44ecbf07733dff50cafb55853`; do not edit source before observed RED.


## Stage 9 approval-scope reconciliation — F7 scalar enum extension

- **Superseding disposition:** OW2-BLK-007 RESOLVED for the exact F7 two-file scope, including `PredicateInput.state` and `PredicateInput.applicability` exact built-in string validation.
- **User decision:** explicit approval in the current conversation authorized tests-first regressions and exact-commit CI for these two fields. The source correction changed only the two validation guards.
- **Evidence:** RED commit `4482159b464066bed903bb1730bc8f1d44eb9223`; GREEN source commit `6cb7aa10b996e5c2f2512a9578154b6f6066bf66`; exact source/test blobs `19edcf3d1223b8cde51936e0d24ad2989327388f` / `78e2265e3853aad843e2122ab6f3469554589989`; Actions GREEN `49793794133` and `49793794035`, raw logs inspected.
- **Closure meaning:** user-approval gate only, bounded to the exact F7 paths and fields. OW2-BLK-006 remains active; no rights, real-data, training, production, or live-use approval is inferred.


## Run 6 / Global Cycle 173 / Overwatch Module Cycle 172 / Turn 1 — OW2-BLK-002 dedicated processing

- **Disposition:** DEFERRED_WITH_REASON — PERFORMANCE_EVIDENCE_NOT_AVAILABLE. The explicit user decision component is satisfied; the performance-evidence component remains open.
- **Status correction:** The active summary row is superseded from USER_DECISION_PENDING to EVIDENCE_PENDING — PERFORMANCE_EVIDENCE_ONLY. The earlier wording is retained in this addendum/history and was not silently erased.
- **Decision evidence:** OW2-BLK-001 closure and approval-reconciliation addendum record explicit user approval of exact plan blob `ab0d597b620a5126808423bf6b9a7fb0ec8424c8`, including the 6×6 cap.
- **Technical evidence:** reference oracle blob `2ad16cb9260ecb20db1be24fc0673c407841046d` enumerates matchings recursively and has no 6×6 cap or performance instrumentation. Planned boundary and test paths were absent (GitHub 404): `modules/overwatch-2/experiments/matching_graph_input_boundary.py`, `modules/overwatch-2/experiments/test_matching_graph_input_boundary.py`. Objective comparison design blob `1779b818d80ff4e33fd4e22a2a32befbd47d9f3b` remains DESIGN COMPLETE / NOT EXECUTED.
- **Derivation:** a complete 6×6 bipartite graph has 13,327 partial one-to-one matchings including empty; this is a combinatorial count, not a runtime or memory bound.
- **Evidence limits:** no benchmark, tests, compile, CI, runtime, or raw performance evidence was run or found in the inspected artifacts. No implementation was performed.
- **Required closure evidence:** implement approved isolated boundary; pre-enumeration cap tests; benchmark exact committed revision on declared environment and sparse/dense cases; preserve raw elapsed-time/peak-memory distributions and adverse tails; predeclare acceptance thresholds; exact fetchback.
- **Report:** `research/OW2-BLK-002-PROCESSING-2026-12-16.md`; blob `effbabd64cc2a1e212c72db6d9d0b0a5e4980b43`.
- **Safety:** offline/documentary only; no live game/provider/account/network, bridge, device, or actuation; no rights or production authorization inferred.
