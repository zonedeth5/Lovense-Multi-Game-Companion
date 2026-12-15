# Claim — OW2-PAIR-001.b CLI compatibility repair

- Run / cycle / turn: Run 2 / Global Cycle 96 / Overwatch Module Cycle 64 / Turn 4.
- Date: 2026-12-15.
- Claimant: ChatGPT inline continuation; manual continuation, not a scheduled Worker03 run.
- Worker coordination: Checklist Worker 03 automation prompt amended separately on 2026-12-15; this manual task does not claim that automation executed.
- Task: Make the existing .b source-group validator compatible with the shared offline PowerShell launcher.
- Dependencies: OW2-PAIR-001.b source-group validator and synthetic provenance fixture; shared launcher contract in home-governance/powershell/Invoke-OfflineItem.ps1.
- Bounded scope: Add the standard --offline --synthetic-only --report-json CLI contract to validate_source_groups.py and one subprocess regression test. Keep the validator's audit semantics unchanged.
- Acceptance:
  1. CLI runs from a working directory other than the module directory.
  2. It reads only the committed synthetic smoke fixture by default.
  3. It writes a machine-readable JSON audit report to the requested path, creating parent directories.
  4. It prints a concise result and exits 0 for valid audit, nonzero for invalid or execution failure.
  5. Existing source-group unit tests and full repository dataset-audit suite pass; explicit py_compile includes the validator.
  6. No network, private dataset, game/client/provider/account/process, bridge, device, or live operation.
- Rationale: The shared PowerShell runner always supplies these three CLI arguments and requires a report file. The .b module currently exposes only a Python function, so its launcher cannot execute it.
- Evidence class: DEFINITION + DERIVATION + SIMULATION once tests pass; implementation status initially CLAIMED / NOT_RUN.
- Limitations: A synthetic fixture run does not establish real-data validity, Windows PowerShell execution, semantic duplicate detection, f3 production integration, f4 temporal grouping, training, or publisher permission.
- Next: Verify the new CLI regression test fails against the current function-only implementation, then implement the minimal entrypoint and verify the full suite.
