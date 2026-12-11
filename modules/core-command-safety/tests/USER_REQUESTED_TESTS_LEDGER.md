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
| URT-CORE-003 | CommandAdmissionQueueTest | Queue capacity, ordering, duplicate and Stop pre-emption behavior | 5 scenarios; historical exact-commit CI |
| URT-CORE-004 | CommandAdapterContractTest | Typed adapter result semantics and uncertainty | 5 scenarios; historical exact-commit CI |
| URT-CORE-005 | CommandAdmissionServiceTest | Validated target/grant admission and one-use grant behavior | 62 assertions / 7 scenarios; historical exact-commit CI |
| URT-CORE-006 | CommandDispatchGateTest | Dispatch receipt, target, session, expiry and no-call-on-denial behavior | 50 assertions / 8 scenarios; historical exact-commit CI |

Historical counts above are inherited from prior repository handoffs and test records; this ledger does not claim a fresh execution. The next collector run must independently capture the then-current canonical runner result.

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
