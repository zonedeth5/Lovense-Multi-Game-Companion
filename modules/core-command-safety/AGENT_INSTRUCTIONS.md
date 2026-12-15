# Core Command Safety — Agent Instructions

## Quick contract — every turn

- Objective: CORE-CMD-SAFETY — define and implement the shared command-intent/policy boundary and explicit-target Stop behavior.
- Goal: all commands are typed and policy-validated before reaching the shared Lovense LAN adapter; Stop must never become an implicit all-toy command.
- Branch/workspace: community-development / modules/core-command-safety/
- Primary governance: MODULE_PRIMARY_GOVERNANCE.md (protected; only its execution checklist is autonomously mutable).
- Work checklist: WORK_CHECKLIST.md
- Queue: docs/governance/OUTSTANDING_TASKS.md
- Current source of truth: TASK_HANDOFF.md
- Shared contracts: docs/ARCHITECTURE.md; docs/SAFETY.md; docs/LOVENSE_INTEGRATION.md; architecture/contracts/COMMAND_INTENT_CONTRACT.md
- Disabled operations: device actuation; live-game/account operation; process attachment; original game-file inspection/modification/execution; anti-cheat interaction; traffic manipulation; cloud routing; alternate transport; TLS bypass; broad LAN scan.
- Next tasks: TASK-CORE-001-A after TASK-CORE-BOOT-001; then TASK-CORE-001-B.

## Objective-specific feature inventory

1. Typed intent independent of UI/HTTP.
2. Single explicit target ID tied to a current validated discovery record.
3. Authorization provenance and explicit user action.
4. Parameter validation and finite activation limits.
5. Stop intent using a Stop-only protocol sentinel and target validation.
6. Priority scheduling, bounded queue, deduplication, cooldown.
7. Connection/discovery freshness and stale-state rejection.
8. Explicit result states: rejected, accepted, dispatched, acknowledged, uncertain, failed.
9. Fail-closed handling for timeout, disconnect, malformed response, and uncertain delivery.
10. Audit records that omit secrets and private identifiers.
11. Mock adapter and deterministic offline contract tests.
12. Shared interface compatibility and module isolation.

## Mandatory work method

1. Fetch current constitution first; then follow docs/governance/ATOMIC_READ_MAP.md.
2. Resolve one eligible queue task and its dependencies. Claim it before work.
3. Read the relevant checklist row, handoff, and source/contract pointers.
4. Keep work offline and isolated. Use mocks/synthetic fixtures only.
5. For implementation, write failing deterministic tests first where feasible, then implement the smallest change.
6. Retain raw test output, environment, command, and limitations.
7. Update checklist, queue, handoff, source register, and root footer as applicable.
8. Fetch back every changed file before claiming persistence.

## Domain-specific skill routing

- Contract/architecture design: load an installed brainstorming skill if available.
- Implementation: load an installed test-driven-development skill before code changes.
- Debugging: load systematic-debugging skill for unexpected behavior.
- Completion: load verification-before-completion before claiming tests/builds/fixes complete.
- Current bootstrap is documentation-only; no coding skill invocation is applicable.

## Source hierarchy

Official Lovense documentation first; then peer-reviewed papers/white papers; then pinned open-source repositories/tests/licenses; then standards/KBs; forums only as leads. Current known official reference: https://developer.lovense.com/docs/standard-solutions/standard-api. Preserve retrieval date and exact claim; re-check before any implementation depending on current API behavior.

## Safety and acceptance

Follow MODULE_PRIMARY_GOVERNANCE.md Sections 5–8. Never send commands to a device. Do not assume HTTP acknowledgement proves physical stop. Do not treat a Stop request as guaranteed interruption of every in-flight command. Do not disable TLS validation or broaden transport scope. Separate technical feasibility, platform policy risk, and implementation disposition.

## Acceptance outputs

- Typed intent and validated target policy contract.
- Deterministic tests for missing, blank, unknown, stale, and valid targets.
- Tests for authorization, Stop sentinel, queue priority, duplicate/cooldown, timeout, malformed response, and uncertain state.
- Raw results and reproducible test command.
- Explicit deferred joint-verification list.


## User-authorized focus-pair operating amendment — 2026-12-14

This user-directed amendment assigns this worker to the shared core application and command-safety module only. It does not change protected foundations or core safety invariants.

**Assigned worker:** Checklist Worker 01 (Automation_106fa334452c8191a6d7c5d8a0489521).

**Active focus pair**
1. TASK-CORE-001-D-SESSION-SNAPSHOT-A — bind discovery snapshot generation to the current bridge session at admission before grant consumption.
2. TASK-CORE-001-D-SESSION-SNAPSHOT-B — revalidate snapshot/receipt/current session at dispatch before adapter entry.

These are one end-to-end session-binding invariant. A snapshot admitted under one bridge session must not authorize dispatch under another. Missing, stale, or mismatched generation must fail closed; rejected admission must not consume a grant; rejected dispatch must produce zero adapter calls. Continue the active A CI/root-cause correction first, then B after A is accepted. Preserve active claims and do not duplicate work.

**Development method:** one bounded slice per turn, offline only. Use deterministic tests, mocks, simulation, static checks, and exact-commit CI. Do not weaken explicit target, consent, exact-action grant, single-use replay, queue, Stop, uncertain-delivery, TLS, or authorization invariants. No device actuation, live bridge operation, game/account access, or alternate transport.

**Pair convergence:** build cross-feature integration tests for unbound/mismatched/matching snapshots, generation rollover between admission and dispatch, grant preservation on admission rejection, zero adapter entry on dispatch rejection, concurrent dispatch, and service reconstruction. Continue until A and B are connected and adversarially tested; then record pair review.

**Knowledge ledger:** Append exactly one source/knowledge claim per completed turn to ledgers/KNOWLEDGE_APPLICATION_LEDGER.md, or one explicit NO_NEW_CLAIM record with actual search scope. Record provenance, exact claim, scope, methods, evidence class, assumptions, uncertainty, counterevidence, falsifiers, I/P/V/E, core implication, adaptation tests, and status. Keep source, adaptation, and promotion records separate. Never promote without the shared gate.

**Mandatory persistence:** Every user-visible project response ends with the complete YAML_PERSISTENCE_STATE_FOOTER.yaml contract. Preserve all fields/history, valid YAML 1.2, UNKNOWN/NOT_RUN/NOT_COMPUTED for unavailable values, and exactly one next bounded action. Recursive full-checklist audit is second-to-last; footer update plus exact fetch-back is final repository action.


## User-directed single-feature operating amendment — 2026-12-15

This amendment supersedes the 2026-12-14 focus-pair amendments as the ACTIVE task-selection and convergence strategy. The earlier amendments remain historical records; do not delete or silently rewrite them. Module ownership, protected governance, safety rules, and real dependencies remain unchanged.

**Operating rule:** Work on exactly one feature at a time. Do not require a second feature to converge or close as a condition for completing the active feature. Select one stable feature ID, define its boundary and acceptance criteria, then complete its source/input mapping, canonical I/O contract, feature-specific translation adapter, smallest vertical slice, tests, and evidence record before moving to another feature. Internal components and dependencies are allowed; parallel pair convergence is not the work-selection rule.

**Canonical I/O:** Follow `docs/governance/SINGLE_FEATURE_IO_OPERATING_STANDARD_v0.1.md`. Keep source-specific payloads separate from normalized feature records, algorithm-specific inputs, and canonical result records. Preserve stable IDs, schema/feature/adapter/algorithm versions, provenance, units, labels/targets, group/split lineage, uncertainty, abstention, and exact transform history. Inputs and targets must remain separate to prevent training leakage. Unknown or unsupported values must not be guessed.

**Algorithm/Colab path:** When an algorithm is appropriate, translate the canonical record through one explicit versioned adapter. Compare against a simple baseline and preserve dataset snapshot, split/group lineage, code, algorithm, config, seed, runtime, raw outputs, and metrics. Use Google Colab only when the user-authorized PC/browser controller or direct Colab session is actually connected and verified. If unavailable, record COLAB_EXECUTION=BLOCKED_NO_CONNECTED_CONTROLLER and continue with offline schema/adapter preparation. Never claim training, GPU access, or Colab execution without exact runtime evidence. Do not ask the user to run local commands when they have said they cannot.

**Current module focus:** Continue within this worker's assigned module, but select one feature only. For Worker01, do not treat session-snapshot admission and dispatch revalidation as a mandatory active pair; choose the next single feature/task under existing safety dependencies. For Worker02, do not treat lifecycle and mode/context as a mandatory active pair; choose one feature and preserve mode/lifecycle dependency checks where relevant. For Worker03, do not treat f3 source-group integrity and f4 temporal grouping as a mandatory active pair; select one feature and retain data leakage and label-truth controls where relevant.

**Knowledge/persistence:** Keep exactly one new claim per completed turn, or an explicit NO_NEW_CLAIM with actual search scope. Keep source claims, adaptations, and promotions separate. Update task handoff and root YAML footer every turn. Preserve the recursive checklist audit as the second-to-last action and root footer update plus exact fetch-back as the final repository action. Record one next bounded feature action.
