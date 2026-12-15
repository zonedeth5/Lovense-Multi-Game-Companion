# Claim — OW2-PAIR-001.b CLI compatibility repair

- Run / cycle / turn: Run 2 / Global Cycle 96 / Overwatch Module Cycle 64 / Turn 4.
- Date: 2026-12-15.
- Claimant: ChatGPT inline continuation; manual continuation, not a scheduled Worker03 run.
- Worker coordination: Checklist Worker 03 automation prompt amended separately on 2026-12-15; this manual task does not claim that automation executed.
- Task: Make the existing .b source-group validator compatible with the shared offline PowerShell launcher.
- Dependencies: OW2-PAIR-001.b source-group validator and synthetic provenance fixture; shared launcher contract in home-governance/powershell/Invoke-OfflineItem.ps1.
- Bounded scope: Add the standard --offline --synthetic-only --report-json CLI contract to validate_source_groups.py and one subprocess regression test. Keep the validator's audit semantics unchanged.
- Status: COMPLETE_FOR_SYNTHETIC_CLI_POC; WINDOWS_EXECUTION_NOT_RUN.
- RED evidence: GitHub Actions run 49461609123 / job 152259779966 failed exactly because the CLI did not create its JSON report (67 tests, one expected regression failure).
- GREEN evidence: GitHub Actions run 49461823478 / job 152260494595 SUCCESS on code commit `e4349579eff6ab4198d50ea9dce661595f47014`; 67/67 tests PASS and explicit py_compile PASS.
- Artifacts: `modules/overwatch-2/tools/dataset-audit/validate_source_groups.py` blob `8ecee861bdb9671d2f877211324bd40632530011`; `tests/test_source_groups.py` blob `052d6afd95c6b3a5affe0bd0195020872acc5d05`.
- Acceptance:
  1. CLI runs from a working directory other than the module directory.
  2. It reads only the committed synthetic smoke fixture by default.
  3. It writes a machine-readable JSON audit report to the requested path, creating parent directories.
  4. It prints a concise result and exits 0 for valid audit, nonzero for invalid or execution failure.
  5. Existing source-group unit tests and full repository dataset-audit suite pass; explicit py_compile includes the validator.
  6. No network, private dataset, game/client/provider/account/process, bridge, device, or live operation.
- Rationale: The shared PowerShell runner always supplies these three CLI arguments and requires a report file. The .b module currently exposes only a Python function, so its launcher cannot execute it.
- Evidence class: DEFINITION + DERIVATION + SIMULATION; synthetic CI verified. No empirical/live evidence.
- Limitations: A synthetic fixture run does not establish real-data validity, Windows PowerShell execution, semantic duplicate detection, f3 production integration, f4 temporal grouping, training, or publisher permission.
- Next: Create the Overwatch feature-exploration register comparing distinct passive/active observation and temporal grouping methods before .d implementation.
