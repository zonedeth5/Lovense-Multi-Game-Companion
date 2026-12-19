# User-Requested Test Results Ledger

Status: ACTIVE; append-only.
Owner: project user / core safety test workflow.
Purpose: preserve user-requested test runs as one auditable sequence and provide a stable index to consolidated result artifacts.
Scope: offline core command-safety Java harness only. This ledger does not authorize game/account/bridge/network/device testing.

## Rules

1. Preserve each run as a distinct entry; never overwrite an earlier result.
2. A run must record timestamp (UTC), branch, source commit, runner blob, command, host/runtime summary, exit code, stdout, stderr, and evidence limitations.
3. Record test harness names, assertion/scenario counts when emitted by the harness, and whether the full canonical runner completed.
4. Distinguish local execution from GitHub Actions execution. A generated report is not proof that tests passed unless its captured exit code is zero.
5. A Git push is a separate outcome. Record whether the report was committed and pushed; never use force push or rewrite history.
6. Do not include secrets, access tokens, private endpoint addresses, account identifiers, raw personal paths, or unrelated machine inventory.
7. No live game, account, bridge, or device tests are included. Any such test requires the constitution's separate joint user-approval gate.

## Canonical collection workflow

- Runner: `scripts/test-core-command-safety.sh`
- Collector: `scripts/Collect-CoreSafetyTestResults.ps1`
- Output directory: `modules/core-command-safety/tests/results/user-requested/`
- The collector records a timestamped Markdown report with source identity, runtime summary, complete runner stdout/stderr, exit status, and optional Git commit/push result.
- By default the collector writes a local report only. Pass `-PushToGit` to stage only that report, create a normal commit, and push to `origin/community-development`. It refuses a dirty starting worktree, a different branch, or a mismatched GitHub origin. No force push.
- Email delivery is intentionally not part of the collector: it would require a separately configured mail provider and explicit recipient/credential handling. Git is the canonical durable transport.

## Test inventory

| Test ID | Harness | Purpose | Latest known evidence before this ledger |
|---|---|---|---|
| URT-CORE-001 | StopTargetValidatorTest | Explicit target, freshness, malformed/unknown/stale target behavior | 44 assertions / 10 scenarios; historical exact-commit CI |
| URT-CORE-002 | AuthorizationGrantValidatorTest | Exact-action binding, expiry, replay, shared registry | 1,088 assertions / 16 scenarios; historical exact-commit CI |
| URT-CORE-003 | CommandAdmissionQueueTest | Queue capacity, ordering, duplicate, Stop pre-emption, stale-session cancellation and ID retention | 6 scenarios; exact-commit CI run 48882775860 |
| URT-CORE-004 | CommandAdapterContractTest | Typed adapter result semantics and uncertainty | 5 scenarios; historical exact-commit CI |
| URT-CORE-005 | CommandAdmissionServiceTest | Validated target/grant admission and one-use grant behavior | 62 assertions / 7 scenarios; historical exact-commit CI |
| URT-CORE-006 | CommandDispatchGateTest | Dispatch receipt, target, session, expiry and no-call-on-denial behavior | 50 assertions / 8 scenarios; historical exact-commit CI |
| URT-CORE-007 | SessionUncertaintyLatchTest | Session-wide uncertain delivery latch, reconnect persistence, Stop exception, and pre-adapter blocking | 28 assertions / 5 scenarios; exact-commit CI run 48873252933 |
| URT-CORE-008 | SessionRecoveryCoordinatorTest | Explicit recovery gates, session-bound discovery, unresolved-outcome presentation, stale queue cancellation, and race rejection | 48 assertions / 12 scenarios; exact-commit CI run 48882775860 |

Counts for URT-CORE-001 through URT-CORE-006 are inherited from prior repository handoffs and test records. URT-CORE-007 is fresh exact-commit CI evidence recorded in URT-RUN-001; URT-CORE-008 is fresh exact-commit CI evidence recorded in URT-RUN-002. The local PowerShell collector bootstrap remains NOT_RUN.

## Run entries

### URT-RUN-000 — Ledger and collector bootstrap

- Date: 2026-12-11
- Run/cycle: Run 1 / Global Cycle 69
- State: NOT_RUN — no test process was launched by this bootstrap task.
- Reason: this task creates the repeatable collection mechanism; the user or a local PowerShell session must invoke it in the repository checkout.
- Expected first command: `pwsh -File scripts/Collect-CoreSafetyTestResults.ps1`
- Optional Git delivery: `pwsh -File scripts/Collect-CoreSafetyTestResults.ps1 -PushToGit`
- Output path: generated on invocation under `modules/core-command-safety/tests/results/user-requested/`.
- Limitations: GitHub connector access cannot execute the user's local PowerShell environment; no email account or recipient was assumed.


### URT-RUN-001 — Session uncertainty latch exact-commit CI

- **Date/time (UTC):** 2026-12-11T20:51:59Z.
- **Run/cycle/turn:** Run 1 / Global Cycle 71 / Core Turn 2.
- **State:** SUCCESS — GitHub Actions workflow run 48873252933, job java-safety completed successfully at 2026-12-11T20:52:16Z.
- **Branch:** community-development.
- **Source commit:** d47732d51409af3291d62f35ab17f2cab7fe1f46.
- **Canonical runner:** scripts/test-core-command-safety.sh; Git blob 8e44e4bb42df84f05d53c77a1bc09f7974a2b4a9.
- **Command:** bash scripts/test-core-command-safety.sh.
- **Environment:** GitHub Actions ubuntu-latest; workflow configured for Temurin Java 21. Exact patch version was not returned by the inspected run metadata.
- **Exit status:** 0 (workflow step and job SUCCESS).
- **Results:** target validator 44 assertions / 10 scenarios; authorization grant validator 1,088 assertions / 16 scenarios; queue 5 scenarios; adapter contract 5 scenarios; admission 62 assertions / 7 scenarios; dispatch gate 50 assertions / 8 scenarios; session uncertainty latch 28 assertions / 5 scenarios. Exact committed Git blob identity verification PASS before the Java suite.
- **Raw output:** retained in GitHub Actions run logs at https://github.com/zonedeth5/Lovense-Multi-Game-Companion/actions/runs/48873252933. The connector returned job/step status but not the complete stdout/stderr text; this ledger does not claim a local raw-log mirror.
- **Git delivery:** test source/runner/workflow are committed; this ledger entry is appended separately. No local collector execution or separate push from the user's machine.
- **Evidence limits:** exact-commit CI unit/synthetic evidence only. No local PowerShell execution; no live game, account, network, bridge, or device test.

### URT-RUN-002 — Explicit session recovery exact-commit CI

- Date/time (UTC): 2026-12-11T21:47:50Z to 2026-12-11T21:48:07Z.
- Run/cycle/turn: Run 1 / Global Cycle 72 / Core Turn 1.
- State: SUCCESS — GitHub Actions workflow run 48882775860, job java-safety.
- Branch: community-development.
- Source commit: 390c7c1aa6d01e06f54b998958c23d20b849811f.
- Canonical runner: scripts/test-core-command-safety.sh; Git blob fd5ec7ecdbb4d11719ffdf6a3b638252a569fbb5.
- Command: bash scripts/test-core-command-safety.sh.
- Environment: GitHub Actions ubuntu-latest; Temurin Java 21.0.13+2.
- Exit status: 0; exact blob identity verification and complete canonical runner passed.
- Results: target 44 assertions / 10 scenarios; grants 1,088 / 16; queue 6 scenarios; adapter 5; admission 62 / 7; dispatch 50 / 8; latch 28 / 5; recovery 48 / 12.
- Raw output: exact stdout and job logs retained in GitHub Actions run logs: https://github.com/zonedeth5/Lovense-Multi-Game-Companion/actions/runs/48882775860. No local raw-log mirror is claimed.
- Evidence limits: exact-commit CI synthetic evidence only. No local PowerShell collector execution; no live bridge, network, game/account, or device test.

