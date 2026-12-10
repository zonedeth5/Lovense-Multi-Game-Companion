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
