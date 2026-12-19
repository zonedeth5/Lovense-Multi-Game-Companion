# Offline Overwatch/Lovense PowerShell Desktop POC — Design

**Date:** 2026-12-18  
**Task:** TASK-OW2-PS1-POC-001  
**Status:** Approved direction; implementation proceeds test-first  
**Branch:** integration/ow2-lovense-ps1-successor

## Intent

Build a small, user-launched Windows PowerShell 5.1 desktop proof of concept that demonstrates the Overwatch profile workflow and the Lovense command-preview boundary without connecting to a game, network endpoint, bridge, or physical device.

The goal is a working, inspectable UI and deterministic offline model—not production device integration. The existing combined audit script is preserved as a separate audit artifact and is not treated as an application.

## User-visible behavior

One Windows Forms window provides:

- Manual profile selection: Overwatch 2 only.
- Synthetic event selection/injection with clearly marked fixture data.
- A mock Lovense device inventory with synthetic toy IDs and connection states.
- Explicit target selection from the mock inventory.
- A command-preview panel showing the exact normalized intent that would be proposed.
- A visible SIMULATION ONLY state; no request is transmitted and no device command is sent.

Startup, profile selection, event ingestion, mock-device selection, and window refresh must never create or dispatch a command. Preview requires an explicit user action.

## Safety and product boundaries

- Windows PowerShell 5.1 and built-in Windows Forms/.NET only; no third-party module requirement.
- No game process discovery, memory inspection, injection, hooks, game-file changes, traffic capture, anti-cheat interaction, or live provider access.
- No DNS, TCP, HTTP, HTTPS, WebSocket, cloud, callback, LAN scan, or direct device transport.
- No bridge startup, device discovery, pairing, command, activation, or Stop request.
- All device and event data are synthetic and in-memory.
- No raw BattleTags, account identifiers, private media, or real device identifiers.
- Default preview intensity 3; maximum 5; preview duration 2–3 seconds; explicit target required.
- Command preview is not an authorization grant and cannot be dispatched.
- Real integration remains dependent on TASK-CORE-002, the Lovense HTTPS/pairing/authorization gates, and a separate user-approved live-verification decision.

## Approaches considered

1. **Keep the legacy audit script only.** Lowest change, but it is a static/offline audit harness, not a user-facing desktop workflow.
2. **Integrate directly into the main desktop shell.** Better long-term architecture, but the shared desktop/core dependencies are not complete; this would couple the POC to unfinished components.
3. **Standalone offline-first PowerShell GUI (selected).** Reuses the requested Windows PowerShell 5.1 environment, creates a testable vertical slice, and preserves the single-bridge architecture by using only a mock boundary. It can be discarded or adapted after the shared core is ready.

## Architecture

- Pure PowerShell core module: session/profile state, synthetic event model, mock toy inventory, preview policy and normalized command-preview object.
- Thin Windows Forms UI: renders state and invokes explicit user actions.
- Synthetic fixtures: deterministic event and mock-device data.
- Legacy combined audit: preserved unchanged as an independent static audit tool.
- Tests: dependency-free PowerShell assertions runnable by Windows PowerShell 5.1; GitHub Actions may provide the Windows runner when local execution is unavailable.

The core model must not contain a network client or device adapter. The UI must not import the production Lovense adapter.

## Acceptance criteria

1. Launches under Windows PowerShell 5.1 without elevation or third-party modules.
2. Manual Overwatch profile selection works; no automatic game detection.
3. Synthetic events render with source/evidence labels.
4. Mock toy inventory and explicit target selection work.
5. Preview generation requires a separate user action and validates target, intensity, and finite duration.
6. Startup/profile/event/device-selection paths produce zero command previews unless the Preview action is invoked.
7. No network, bridge, game, account, provider, or device I/O exists in the POC.
8. Deterministic offline tests cover state transitions, invalid inputs, and no-auto-activation invariants.
9. The UI clearly labels all device state and command previews as synthetic.
10. Exact GitHub fetchback and Windows PowerShell 5.1 test evidence are recorded separately from live-device acceptance.

## Non-goals

- Production Lovense integration or physical-device actuation.
- Live Overwatch telemetry, GEP subscription, screen capture, OCR, audio capture, or video ingestion.
- TLS diagnostics; the separate TASK-POC-TLS-001 remains independent.
- Replacing the Java bridge adapter or shared core.
- Merging the legacy audit branch wholesale.

## Open limitations

The POC cannot establish real Lovense connectivity, device behavior, game-source availability, Blizzard policy approval, or production readiness. Any such claim requires a separate evidence gate.
