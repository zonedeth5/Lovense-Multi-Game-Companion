# Stage 4 — Test-only execution plan and runner feasibility

- Run 6 / Global Cycle 168 / Overwatch Module Cycle 167 / Turn 1.
- Task: TASK-OW2-TEST-002-REPLAY-DIFF-001 / OW2-TEST-003.a.
- Stage: 4 of 9 — technical verification planning and execution-path feasibility only.
- Opening branch HEAD: c5a1b310918491e1fdaca446021d78ded217bcbd.
- Sign-in commit: 19819a633d5974b176cbcc80b2274d2db479a9f7.
- Final disposition: BLOCKED_FOR_EXECUTION — no authorized runner exposed and no existing workflow targets this replay-diff test path. No source or test changes.

## 1. Exact revision inspected

| Artifact | Blob |
|---|---|
| `modules/overwatch-2/poc/offline-replay/compare_replays.py` | `5ceee9033973ed8f0cb54c231999e13dea294d27` |
| `modules/overwatch-2/poc/offline-replay/test_compare_replays.py` | `6658e19af610c31c38ab006488430dacaff17606` |
| `modules/overwatch-2/poc/offline-replay/replay.py` | `f404c31d2e98e988111107fb7ac2a6acb9d8ff80` |
| `modules/overwatch-2/poc/offline-replay/lifecycle.py` | `caf3786e18a4286e9e63d41a751c6a169b2fb72e` |
| `modules/overwatch-2/poc/offline-replay/test_replay.py` | `326d7439bfd8e0e74a16b6dda47c8a9a42073d46` |
| `modules/overwatch-2/poc/offline-replay/test_lifecycle.py` | `b64988464cc8371ed756567a90be479306f77bf8` |

All six paths were fetched from `community-development`. Existing focused test file contains 12 test methods. This count is a static source count, not a fresh execution result.

## 2. Runner and CI feasibility

- Repository tree contains five Actions workflows: core command safety, OW2 dataset audit, OW2 eligibility envelope v2, OW2 eligibility v2, and OW2 remediation Stage 4.
- None of their path filters, working directories, or test commands target `modules/overwatch-2/poc/offline-replay/**`.
- Existing OW2 Python workflows use Python 3.12, but that does not establish an execution path for this test suite.
- GitHub Actions runs queried for the Stage 3 final commit `c5a1b310918491e1fdaca446021d78ded217bcbd`: zero runs returned.
- The available GitHub connector exposes read operations and workflow-job inspection/rerun, but no workflow-dispatch or arbitrary runner-execution operation. No local repository workspace or Python runner is available in this turn.
- `modules/overwatch-2/poc/offline-replay/TEST_PLAN.md` does not exist at the inspected branch revision (GitHub contents API returned 404).
- Therefore no authorized exact-revision execution path was established. No tests, compile, CLI smoke, or CI run was attempted.

## 3. Proposed execution sequence — pending an authorized runner

Run from repository root or set the working directory explicitly to `modules/overwatch-2/poc/offline-replay`. Prefer Python 3.12 to align with the existing OW2 synthetic workflows; this is a proposed environment, not a verified requirement.

1. Baseline focused suite:
   `python -S -m unittest -v test_compare_replays`
2. Adjacent regression suite:
   `python -S -m unittest -v test_replay test_lifecycle`
3. Combined suite:
   `python -S -m unittest -v test_compare_replays test_replay test_lifecycle`
4. Syntax compilation:
   `python -S -m py_compile compare_replays.py replay.py lifecycle.py test_compare_replays.py test_replay.py test_lifecycle.py`
5. CLI smoke (only if fixture paths are verified at execution time): invoke `compare_replays.py BEFORE.json AFTER.json`, capture stdout/stderr/exit status, parse stdout as JSON, and compare to an independently specified expected output. Do not invent fixture paths or reuse a private/real asset.
6. Preserve exact commit SHA, Python version, command, exit code, raw stdout/stderr, test count, and artifact hashes. No benchmark is required for this test-only stage.

A later narrowly scoped workflow candidate could use `workflow_dispatch` plus push/PR path filters for the offline-replay directory, checkout the triggering commit, set up Python 3.12, run the three unittest commands and py_compile above, and upload raw logs. This is a proposal only; no workflow was created or triggered.

## 4. Test additions proposed for a later authorized tests-first stage

Keep direct expected-output assertions primary. Candidate additions:
- MR-1: non-empty identity with mixed event IDs; assert exact result metadata, all IDs unchanged, and empty other categories.
- MR-2: mixed added/removed/changed/unchanged fixture; compare `D(A,B)` with `D(B,A)`; assert exact record equality, exact changed before/after reversal, and count exchange.
- MR-3: append at least two valid fresh IDs, disjoint from both inputs, identically to both; assert existing classifications unchanged and only unchanged IDs/counts grow.
- MR-4: strengthen the existing payload-mutation test with exact before/after snapshots; add a valid `sequence` mutation with stable event ID and assert changed classification.
- Retain the existing array-order permutation test; do not conflate array order with semantic `sequence`.
- Keep current negative validation tests and empty-input test.

No mutation-testing score or incremental fault-detection benefit is assumed. A small later mutation probe set may check swapped set differences, omitted/corrupted changed snapshots, shared-extension omission, ignored sequence mutation, and input-order-dependent output.

## 5. Static issue requiring adversarial review before finalizing MR-2 domain

The current validator checks `event_id` with `isinstance(value, str)`, then IDs are sorted for output. JSON-decoded CLI inputs produce built-in strings, but direct calls to the Python function can supply a `str` subclass. A subclass may override comparison behavior while still passing this validator. This means the Stage 3 metamorphic laws are not established over every Python object currently accepted by the public function signature without a narrower domain condition or validator hardening. This is a static risk observation, not an executed reproduction. Stage 5 should challenge this boundary and specify whether the contract is JSON-decoded data only or requires exact built-in string IDs. No source change is authorized by this report.

## 6. Acceptance and safety

Execution gate is NOT_MET: no authorized runner/path available. Source/test edits remain gated.
- Source/test/schema/dependency/checklist changes: NONE.
- Tests / compile / CLI / CI: NOT_RUN.
- Runtime / benchmark: NOT_RUN.
- Claims: OW2-KNOW-031 remains UNPROMOTED / NOT_TESTED; ADAPT-OW2-035 remains PROPOSED / FORMALIZED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- Rights UNKNOWN / DEFERRED; trust gates UNKNOWN; live-use authorization NOT_EVALUATED; OW2-BLK-006 remains active for real/private/rights/truth/training/production/live claims; F8/F9 untouched.
- No game, account, provider, network, process, bridge, device, or actuation activity.

## 7. Next bounded action

Stage 5 adversarial review of the formal relations and accepted-input boundary, including the `str` subclass issue, empty/duplicate/invalid inputs, JSON serialization edge cases, ordering, and relation-specific counterexamples. Do not edit source/tests unless a later explicit stage and execution gate authorize it.
