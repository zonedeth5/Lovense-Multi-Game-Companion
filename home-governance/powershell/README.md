# Offline PowerShell Checklist Runners

These scripts cover the seven items in the active Overwatch focus pair: OW2-PAIR-001.a through .g. Each item has a dedicated .ps1 launcher. Run-All-Offline.ps1 invokes all seven in order and records each exit code so the user can batch-run the checks later.

## Run

From the repository root, use PowerShell or right-click an individual script and choose Run with PowerShell. The scripts do not change execution policy. If local policy blocks them, run them from an already-authorized PowerShell session rather than bypassing policy.

## Current readiness

The runner expects these future offline Python entrypoints:

| Item | Expected entrypoint | Purpose |
|---|---|---|
| .a | modules/overwatch-2/tools/dataset-audit/validate_provenance_contract.py | IMPLEMENTED AS DRAFT POC; validates canonical-record shape and synthetic fixtures. |
| .b | modules/overwatch-2/tools/dataset-audit/validate_source_groups.py | Validator implemented; CLI flags required by shared launcher are not yet implemented, so this launcher is not batch-ready. |
| .c | modules/overwatch-2/tools/dataset-audit/validate_semantic_status.py | IMPLEMENTED AS SYNTHETIC POC; semantic abstention, lineage, and composed .a/.b gate. |
| .d | modules/overwatch-2/tools/dataset-audit/group_temporal_events.py | Deterministic temporal grouping on synthetic records. |
| .e | modules/overwatch-2/tools/dataset-audit/run_pair_adversarial_tests.py | Combined leakage, duplicate, missing-label, ordering, boundary, and abstention tests. |
| .f | modules/overwatch-2/tools/dataset-audit/evaluate_event_metrics.py | Synthetic event-level metrics and raw outputs. |
| .g | modules/overwatch-2/tools/dataset-audit/audit_pair.py | Recursive pair-level acceptance and artifact audit. |

**Current result:** .a, .b, and .c have offline synthetic validator code. .a and .c expose the CLI contract used by the shared launcher; .b currently lacks that CLI and will fail until repaired. Items .d–.g remain unimplemented and return BLOCKED_NOT_IMPLEMENTED. No launcher has been executed on Windows in this project turn.

When implemented, each entrypoint must accept --offline --synthetic-only --report-json <path>, return 0 only on pass, nonzero on failure, and write a machine-readable report. The shared helper writes console output and a per-item log under artifacts/offline-checks/. No script may invoke a game, client, provider, bridge, device, network capture, or private dataset.

## Exit codes

- 0: offline synthetic check passed.
- 1: implemented check failed or execution error.
- 2: blocked because the implementation or Python runtime is unavailable.

No PowerShell/Windows execution has been performed by the authoring agent. The user-run batch is a future verification gate.
