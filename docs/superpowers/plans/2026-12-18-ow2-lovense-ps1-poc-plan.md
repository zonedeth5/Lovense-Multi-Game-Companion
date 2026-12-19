# Offline Overwatch/Lovense PowerShell Desktop POC — Implementation Plan

> Execution mode: native in-session implementation. Work is split into bounded test-first slices; each slice is verified before advancing.

**Goal:** Deliver the approved offline-first Windows PowerShell 5.1 GUI defined in `docs/superpowers/specs/2026-12-18-ow2-lovense-ps1-poc-design.md`.

**Architecture:** Pure PowerShell core module, dependency-free offline tests, synthetic fixtures, thin Windows Forms UI, and a separate preserved legacy audit script. No live game, provider, network, bridge, or device path.

## Task 1 — Session and preview model (test-first)

- [ ] Write `tests/powershell/Test-Ow2LovenseCore.ps1` with assertions for:
  - initial state is IDLE, profile unset, no selected target, no preview, and no dispatch;
  - manual profile selection changes only the profile;
  - synthetic event ingestion records a fixture and does not preview or dispatch;
  - mock device selection requires an explicit known fixture ID and does not preview or dispatch;
  - Preview action requires an explicit known target;
  - default intensity is 3; accepted intensity range is 1–5;
  - preview duration is finite and limited to 2–3 seconds;
  - missing/unknown target, intensity outside 1–5, and duration outside 2–3 seconds are rejected;
  - every result is a preview-only object with dispatch=false and transport=NONE.
- [ ] Run the tests on Windows PowerShell 5.1 and observe the expected RED because the core module does not yet exist.
- [ ] Implement only the functions required by the tests in `src/powershell/Ow2LovenseCore.psm1`.
- [ ] Re-run the exact test command and record GREEN only from observed output.

## Task 2 — Synthetic fixture contract

- [ ] Add a versioned fixture file with a small Overwatch event set and mock toy inventory.
- [ ] Validate fixture schema, stable synthetic IDs, event-type allowlist, and no personal/account identifiers.
- [ ] Add malformed, duplicate, unknown, and empty fixture tests.
- [ ] Preserve fixture evidence as SIMULATION; no real gameplay truth is implied.

## Task 3 — Windows Forms UI

- [ ] Add a one-window GUI with manual Overwatch profile selection, synthetic event list, mock toy list, preview controls, and read-only output.
- [ ] Make the SIMULATION ONLY status persistent and visually explicit.
- [ ] Ensure no event handler calls network, bridge, game, process, or device APIs.
- [ ] Ensure startup, selection, event ingestion, and refresh cannot create a preview; only the Preview button can.
- [ ] Add UI-state tests or deterministic event-handler tests for the no-auto-activation invariant.

## Task 4 — Launcher and documentation

- [ ] Add a relative-path launcher using `powershell.exe -NoProfile`; no elevation and no persistent execution-policy changes.
- [ ] Document prerequisites, launch instructions, mock-only behavior, limitations, and how to run tests.
- [ ] Keep the existing `poc/LAN-GUI/Lovense-LAN-POC.ps1` and `poc/tls-diagnostic` artifacts unchanged.

## Task 5 — Verification and handoff

- [ ] Run all POC tests under Windows PowerShell 5.1 and preserve exact raw output.
- [ ] Add/verify a Windows PowerShell 5.1 GitHub Actions workflow if the repository's existing workflow setup supports it.
- [ ] Static-scan new files for prohibited network/device/game operations.
- [ ] Fetch back every changed path and verify exact content.
- [ ] Update task queue, module checklist, handoff, and root footer; do not mark the POC complete if any acceptance item is unverified.

## Review focus

- PowerShell 5.1 syntax and .NET Framework compatibility.
- PowerShell array unrolling and hashtable/object property semantics.
- Preview object must not expose a dispatch method or adapter handle.
- UI event handlers must not call a transport or launch external processes.
- Missing, malformed, duplicate, stale, and unknown synthetic records must fail closed.
- No command is inferred from profile selection or event arrival.

## Acceptance boundary

Passing offline tests establishes only the synthetic model/UI contract. It does not establish Lovense endpoint interoperability, physical-device behavior, game-source permission, Blizzard policy approval, or production integration.
